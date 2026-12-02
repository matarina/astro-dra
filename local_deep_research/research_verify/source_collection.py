"""Small, topic-independent corrections to LDR source identity and feedback."""
from contextlib import contextmanager
from contextvars import ContextVar
from time import monotonic

from .publisher_identity import source_piis
from .retrieval import academic_snippet
from .source_identity import with_identity


_SOURCE_SCOPE: ContextVar[tuple[object, int | None, float] | None] = ContextVar(
    "subagent_source_scope", default=None,
)


@contextmanager
def subagent_source_scope(collector, generation, deadline):
    token = _SOURCE_SCOPE.set((collector, generation, deadline))
    try:
        yield
    finally:
        _SOURCE_SCOPE.reset(token)


def subagent_scope_is_open():
    scope = _SOURCE_SCOPE.get()
    if scope is None:
        return True
    collector, generation, deadline = scope
    return generation == getattr(collector, "_collection_generation", None) and monotonic() < deadline


def require_open_source_scope(collector: object, generation: int | None) -> None:
    """Check under the collection lock before mutating shared evidence."""
    scope = _SOURCE_SCOPE.get()
    if scope is not None and scope[0] is collector:
        _, opened_generation, deadline = scope
        if opened_generation != generation or monotonic() >= deadline:
            raise RuntimeError("Subagent source collection scope expired")


def sources_for_draft(current, accumulated, draft):
    """Keep current hits and recover only uniquely indexed sources cited in prose.

    This resolves explicit syntax, not scientific relevance or entailment. Do
    not widen to the whole archive or mutate the collector/previous records.
    """
    from copy import deepcopy
    from .citation_display import cited_indices
    from .evidence import SourceLookup

    selected = list(current or [])
    lookup = SourceLookup([*selected, *(accumulated or [])])
    current_ids = {int(source["index"]) for source in SourceLookup(selected).records()}
    requested = cited_indices(draft or "")
    recovered, missing, ambiguous = [], [], []
    for index in requested:
        if index in lookup.ambiguous_indices:
            ambiguous.append(index)
        elif (source := lookup.find_by_index(index)) is None:
            missing.append(index)
        elif index not in current_ids:
            selected.append(deepcopy(source))
            recovered.append(index)
    return selected, {
        "scope": "citation_index_lookup_only",
        "requested_ids": requested, "recovered_ids": recovered,
        "missing_ids": missing, "ambiguous_ids": ambiguous,
        "current_source_count": len(current or []), "selected_source_count": len(selected),
        "status": "incomplete" if missing or ambiguous else "resolved" if requested else "no_citations",
    }


class CollectionOffset(int):
    """Keep the original integer API and attach feedback for this call only."""


def finish_registration(collector, sources):
    """Attach requested journal evidence before scheduling full-text decisions, under the collector lock."""
    request = getattr(collector, "task_plan", {}).get("registration_jif")
    if request:
        from .jcr_adapter import attach_registration_metric
        eligible = []
        for source in sources:
            receipt = attach_registration_metric(collector, source, request)
            if request.get("minimum") is not None and receipt["passes_threshold"] is not True:
                source["_registration_access"] = ("jif_unverified" if receipt["passes_threshold"] is None
                                                  else "outside_jif_threshold")
            else:
                eligible.append(source)
        sources = eligible
    if sources and (access := getattr(collector, "registration_access", None)):
        access.submit(sources)


class SourceCollectionMixin:
    def citation_for_numeric_reference(self, number):
        """Resolve an index first, or a unique PMID already in this research."""
        from .source_identity import identity_fields
        with self._lock:
            if any(str(r.get("index")) == str(number) for r in self._all_links):
                return number
            matches = {int(r["index"]) for r in self._all_links if r.get("index")
                       and identity_fields(r).get("pmid") == str(number)}
            return matches.pop() if len(matches) == 1 else number

    def article_source_for_url(self, url):
        from .source_identity import canonical_url
        with self._lock:
            return getattr(self, "_article_urls", {}).get(canonical_url(url))

    def article_fetch_lock(self, index):
        from threading import Lock
        with self._lock:
            if not hasattr(self, "_article_locks"):
                self._article_locks = {}
            return self._article_locks.setdefault(str(index), Lock())

    def find_or_add_result(self, result, engine_name="web"):
        return super().find_or_add_result(with_identity(result), engine_name)

    def _identity_keys(self, result):
        keys = super()._identity_keys(result)
        if result.get("_repository_record"):
            # Keep the cited manuscript and journal copy as distinct evidence
            # views until publication groups the shared DOI.
            keys = [key for key in keys if key.startswith("url:")]
        proof = result.get("identity_provenance") or {}
        piis = source_piis(result, proof)
        if proof.get("status") == "conflict" or len(piis) > 1:
            return []
        if piis:
            keys.append("serial_pii:" + next(iter(piis)))
        return keys

    def _find_duplicate(self, result):
        keys = self._identity_keys(result)
        identifiers = {k.split(":", 1)[0]: k for k in keys
                       if k.startswith(("doi:", "pmid:", "pmcid:", "serial_pii:"))}
        for key in keys:
            if key.startswith("title:"):
                continue
            existing = self._identity_map.get(key)
            if existing is None:
                continue
            old = {k.split(":", 1)[0]: k for k in self._identity_keys(existing)
                   if k.startswith(("doi:", "pmid:", "pmcid:", "serial_pii:"))}
            if any(old[name] != identifiers[name] for name in old.keys() & identifiers.keys()):
                continue
            return existing
        return None

    def _merge_duplicate(self, existing, incoming):
        existing_record = existing.get("record_provenance") or {}
        incoming_record = incoming.get("record_provenance") or {}
        if (existing_record.get("provider") == "europepmc"
                and incoming_record.get("provider") == "pubmed"
                and (pmid := incoming_record.get("record_id"))
                and pmid == existing_record.get("identifiers", {}).get("pmid")):
            from .textutil import publication_date_bounds

            issue_bounds = publication_date_bounds({"pubdate": existing.get("pubdate")})
            pubmed_bounds = publication_date_bounds({"pubdate": incoming.get("pubdate")})
            # An explicit day from the same PubMed record can refine a compatible
            # partial issue date. Preserve existing exact dates and conflicts.
            if (issue_bounds and pubmed_bounds and pubmed_bounds[0] == pubmed_bounds[1]
                    and issue_bounds[0] < issue_bounds[1]
                    and issue_bounds[0] <= pubmed_bounds[0] <= issue_bounds[1]):
                existing["pubdate"] = incoming["pubdate"]
        relations = list(existing.get("related_articles") or [])
        for relation in incoming.get("related_articles") or []:
            if relation not in relations:
                relations.append(relation)
        old_attempts = existing.get("_body_attempts", [])
        promote_title = (incoming.get("title") and incoming.get("identity_status") == "confirmed"
                         and existing.get("identity_status") not in {"confirmed", "conflict"})
        super()._merge_duplicate(existing, incoming)
        if promote_title:
            existing["title"] = incoming["title"]
            existing.update(with_identity(existing))
        if incoming.get("_screened_task") and incoming.get("relevance_filter_status") == "screened":
            existing["_screened_task"] = incoming["_screened_task"]
            existing["relevance_filter_status"] = "screened"
        if passages := incoming.get("_evidence_passages"):
            from .semantic_evidence import merge_passages
            existing["_evidence_passages"] = merge_passages(
                existing.get("_evidence_passages", []), passages)
        if incoming.get("_article_route_complete") and incoming.get("fetched_content"):
            existing["_body_references"] = incoming.get("_body_references", {})
            existing["_body_sections"] = incoming.get("_body_sections", [])
            existing["_archive_supplements"] = incoming.get("_archive_supplements", {})
            for field in ("fetched_content", "_body_url", "_body_version"):
                if field in incoming:
                    existing[field] = incoming[field]
        if status := incoming.get("_body_acquisition"):
            existing["_body_acquisition"] = status
        if attempts := incoming.get("_body_attempts"):
            existing["_body_attempts"] = [*old_attempts, *attempts]
        if incoming.get("_article_route_complete"):
            from .source_identity import canonical_url
            if not hasattr(self, "_article_urls"):
                self._article_urls = {}
            attempts = incoming.get("_body_attempts", [])
            conflicting_requests = {event["request_url"] for event in attempts
                                    if event.get("status") == "alternate_version" and event.get("request_url")}
            for event in attempts:
                if event.get("status") == "candidate_requested" and event["url"] not in conflicting_requests:
                    key = canonical_url(event["url"])
                    previous = self._article_urls.setdefault(key, existing)
                    if previous is not existing:
                        self._article_urls[key] = None  # ambiguous locator
        # Fetch tools use find_or_add_result, which also calls this hook while
        # holding the collector lock. A duplicate after reset is evidence for
        # the current call too; reuse its ID and return the retained record.
        if not any(item is existing for item in self._results):
            self._results.append(existing)
        link = existing.get("link") or existing.get("url")
        if link and link not in self._sources:
            self._sources.append(link)
        if relations:
            existing["related_articles"] = relations
        request = getattr(self, "task_plan", {}).get("registration_jif")
        if request:
            receipt = self.journal_checks.get(int(existing["index"]), {}).get(request["year"], {})
            if (receipt.get("missing_reason") == "journal_identity_missing"
                    and any(incoming.get(field) for field in
                            ("journal", "journal_ref", "container_title", "issn", "eissn", "essn"))):
                # A URL can be registered before its bibliographic record arrives.
                if existing.get("_registration_access") == "jif_unverified":
                    finish_registration(self, [existing])
                else:
                    from .jcr_adapter import attach_registration_metric

                    attach_registration_metric(self, existing, request)
        metadata_only = (existing.get("content_type") == "metadata"
                         and existing_record.get("provider") in {"europepmc", "pubmed"}
                         and incoming_record.get("provider") in {"europepmc", "pubmed"})
        if ((existing.get("abstract") or metadata_only)
                and any(existing.get(k) for k in ("doi", "pmid", "journal"))):
            # Render identity from the retained record, not a second header
            # embedded in an independently selected longer snippet.
            existing["snippet"] = academic_snippet(existing, existing.get("abstract"))

    def add_results(self, results, engine_name="web"):
        with self._lock:
            require_open_source_scope(self, getattr(self, "_collection_generation", None))
            offset = CollectionOffset(len(self._all_links))
            comparison = getattr(self, "task_plan", {}).get("journal_metric_comparison") or {}
            offset.metric_comparison_year = comparison.get("year")
            offset.added = offset.reused = offset.excluded = 0
            offset.flagged = 0
            offset.flagged_sources = []
            offset.unregistered = []
            returned = []
            returned_ids = set()
            new_sources = []
            for raw in results:
                if not isinstance(raw, dict):
                    continue
                record = with_identity(raw)
                if record.get("publication_status") not in {None, "formal"}:
                    offset.flagged += 1
                    offset.flagged_sources.append({
                        "index": record.get("index"),
                        "status": record.get("publication_status"),
                        "reason": record.get("publication_status_reason"),
                        "url": record.get("link") or record.get("url"),
                    })
                existing = self._find_duplicate(record)
                if existing is not None:
                    self._merge_duplicate(existing, record)
                    if not any(item is existing for item in self._results):
                        self._results.append(existing)
                    offset.reused += 1
                    record = existing
                elif len(self._results) >= self._max_results:
                    offset.unregistered.append(record)
                    # A later item in this same batch can still be a known hit.
                    continue
                else:
                    record["index"] = str(len(self._all_links) + 1)
                    record["source_engine"] = engine_name
                    if "link" not in record and "url" in record:
                        record["link"] = record["url"]
                    self._results.append(record)
                    self._all_links.append(record)
                    if record.get("link"):
                        self._sources.append(record["link"])
                    for key in self._identity_keys(record):
                        self._identity_map[key] = record
                    offset.added += 1
                    new_sources.append(record)
                if record.get("index") not in returned_ids:
                    returned.append(record)
                    returned_ids.add(record.get("index"))
            finish_registration(self, new_sources)
            results[:] = returned
            offset.limit = self._max_results
            return offset


def format_collection_results(results, offset, original_formatter):
    if not isinstance(offset, CollectionOffset):
        return original_formatter(results, offset)
    pending = offset.unregistered
    status = f"{len(pending)} not registered"
    if pending:
        status += " because the source budget is full"
    lines = [f"Search hits: {offset.added} newly registered, {offset.reused} already registered, {status}."]
    if any(r.get("relevance_filter_status") in {"unavailable", "screening_incomplete"} for r in results):
        lines.append("Some candidates were returned while relevance screening was unavailable; "
                     "they have not passed that screening.")
    if results:
        lines.append(original_formatter(results, offset))
    if pending:
        lines.append(f"Source budget: {offset.limit}. The following hits have no citation IDs. "
                     "They are search hits, not a zero-result search; their URLs can be fetched if needed.")
        for record in pending:
            lines.append(f"Unregistered: {record.get('title', '')} "
                         f"({record.get('link') or record.get('url') or ''})\n"
                         f"{str(record.get('snippet') or '')[:1200]}")
    if getattr(offset, "flagged", 0):
        lines.append(
            f"{offset.flagged} hits were retained with provenance warnings; "
            "they are not formal citation records until identity is confirmed."
        )
    return "\n\n".join(lines)
