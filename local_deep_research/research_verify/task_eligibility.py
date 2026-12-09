"""A single source-scoped eligibility ledger for a constrained research task."""

from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
import json
import re

from .jcr_adapter import passes_threshold
from .source_identity import canonical_url, identity_fields, identity_provenance
from .task_plan import BIBLIOGRAPHIC_LANGUAGE_CODES
from .structured_output import object_reply
from .textutil import first_year, publication_date_bounds


def has_eligibility_constraints(plan):
    return bool(plan.get("eligibility") or plan.get("publication_years")
                or plan.get("report_publication_years") or plan.get("publication_languages"))


def assess_eligibility(handler, plan, documents, sources, trace, candidate_ids, *, journal_selection=None):
    from .evidence import Artifact, Chunk, locate_quote
    from .generation import _source_blocks

    # A single sentence can establish several independent requirements.
    criteria = {i: entry["criterion"] for i, entry in enumerate(plan.get("eligibility", []), 1)
                if isinstance(entry.get("criterion"), str) and entry["criterion"].strip()}
    years = plan.get("report_publication_years") or plan.get("publication_years")
    selection = journal_selection or {}
    languages = set(plan.get("publication_languages", {}).get("codes", ()))
    ledger, reviewable = {}, set()
    for source in sources:
        index = int(source["index"])
        if index not in candidate_ids:
            continue
        status, reasons = "pending", []
        receipt = (source.get("_jcr_check") or {}) if selection else {}
        metric = (receipt.get("impact_factor") if receipt.get("status") == "found"
                  and receipt.get("requested_metric_year") == selection["year"] else None)
        year = first_year(source)
        if years and years.get("start_date"):
            bounds = publication_date_bounds(source)
            if bounds and (bounds[1] < years["start_date"] or bounds[0] > years["end_date"]):
                reasons.append("outside_requested_publication_dates")
                status = "excluded"
            elif not bounds or bounds[0] < years["start_date"] or bounds[1] > years["end_date"]:
                reasons.append("publication_date_unverified")
        elif years and year is not None and not years["start"] <= year <= years["end"]:
            reasons.append("outside_requested_publication_years")
            status = "excluded"
        if passes_threshold(metric, selection.get("minimum"), selection.get("operator", ">=")) is False:
            reasons.append("below_confirmed_impact_threshold")
            status = "excluded"
        if years and year is None:
            reasons.append("publication_year_unverified")
        if selection.get("minimum") is not None and metric is None:
            reasons.append("impact_factor_unverified")
        if languages and status != "excluded":
            proof = identity_provenance(source)
            reported = source.get("language")
            values = reported if isinstance(reported, list) else [reported]
            codes = {BIBLIOGRAPHIC_LANGUAGE_CODES.get(value.strip().lower(), value.strip().lower())
                     for value in values if isinstance(value, str)}
            if any(not isinstance(value, str) for value in values):
                codes.add("")
            if (proof.get("status") != "confirmed" or proof.get("provider") not in {"pubmed", "europepmc"}):
                codes = set()
                article = source.get("_publisher_language") or {}
                if (proof.get("status") != "conflict"
                        and (doi := identity_fields(source).get("doi")) and doi == article.get("doi")
                        and (url := canonical_url(source.get("link") or source.get("url")))
                        and url == article.get("url") and source.get("title") == article.get("title")):
                    tag = str(article.get("code") or "").strip().lower()
                    if re.fullmatch(r"[a-z]{2,3}(?:-[a-z0-9]{2,8})*", tag):
                        from babel.core import get_global

                        aliases = get_global("language_aliases")
                        primary = tag.split("-", 1)[0]
                        declared = aliases.get(primary, primary)
                        # A localized landing page can omit other published languages.
                        codes = {code for code in languages if aliases.get(code, code) == declared}
            if not codes & languages:
                if codes and all(len(code) == 3 and code.isascii() and code.isalpha()
                                 and code not in {"und", "mul", "zxx", "mis"} for code in codes):
                    reasons.append("outside_requested_publication_languages")
                    status = "excluded"
                else:
                    reasons.append("publication_language_unverified")
        ledger[index] = {"status": status, "reasons": reasons, "criteria": {},
                         "publication_year": year, "impact_factor": metric}
        if status != "excluded":
            reviewable.add(index)
    if not criteria and (years or selection or languages):
        for index in reviewable:
            if not ledger[index]["reasons"]:
                ledger[index]["status"] = "confirmed"
    if not reviewable or not criteria:
        trace.record("task_eligibility", {"sources": ledger})
        return ledger
    pdf_bodies = {int(source["index"]): body for source in sources
                  if int(source["index"]) in reviewable
                  and source.get("_body_acquisition") == "retrieved_repository_pdf"
                  and isinstance((body := source.get("fetched_content")), str) and body}
    batches, batch, chars = [], {}, 0
    criterion_query = "\n".join(criteria.values())
    user_request = getattr(handler, "task_question", None) or ""
    for index, block in _source_blocks(documents, criterion_query):
        if index not in reviewable:
            continue
        if batch and chars + len(block) > 45_000:
            batches.append(batch)
            batch, chars = {}, 0
        batch[index] = block
        chars += len(block)
    if batch:
        batches.append(batch)

    def check(batch):
        prompt = f"""Check explicit inclusion criteria, independently, using only the same
paper's metadata and original passages. For each source ID and criterion ID,
return supported, contradicted or unknown. Use one to three short, exact and
continuous original spans. Put separately located evidence in separate items.
For a joint criterion, quote evidence for each required method or condition.
If the request requires those methods or conditions to be combined, the
evidence must establish the requested relationship within the reported study.
Separate benchmarks or demonstrations do not establish a combined study.
Keep the study context. Never combine two nonadjacent spans into one quotation.
Use the original request to interpret the criteria. Check the purpose and
design of this work when the request specifies a study type. A tool benchmark,
protocol, review or secondary analysis can be eligible when requested.
Authors citing another study does not verify use in this study. Leave unknown
if absence from a supplied excerpt is the only evidence. Additional requested
report fields should be checked later and do not determine eligibility.
When a criterion specifies a publication kind or status, check that part independently from
what the study did. A method quotation cannot establish publication status. Cite the exact
bibliographic metadata or other supplied publication evidence for this version, including
when its status contradicts the requirement. Database indexing and journal issue metadata
alone do not establish peer review. Where this publication requirement is unresolved, use
unknown. Where the request allows preprints or leaves publication type open, do not add a
publication restriction.
Return only JSON {{"checks": [{{"source_id": 1, "criterion_id": 1,
"status": "supported", "quotes": ["first exact span", "second exact span"]}}]}}.

Original user request: {user_request}
Criteria: {json.dumps(criteria, ensure_ascii=False)}

Sources:
""" + "\n\n".join(batch.values())
        trace.record("task_eligibility_request", {"source_ids": list(batch), "prompt": prompt})
        try:
            response = object_reply(handler._invoke_text(prompt, trace=trace, stage="task_eligibility"))
        except Exception as exc:
            trace.record("task_eligibility_unavailable", {"sources": list(batch), "error_type": type(exc).__name__})
            return None
        checked = {}
        checks = response.get("checks")
        if not isinstance(checks, list):
            trace.record("task_eligibility_unavailable", {"sources": list(batch), "error_type": "checks_not_list"})
            return None
        for item in checks:
            if not isinstance(item, dict):
                continue
            index, criterion = item.get("source_id"), item.get("criterion_id")
            status = item.get("status")
            quotes = item.get("quotes", [item.get("quote")])
            if type(index) is not int or index not in batch or type(criterion) is not int or criterion not in criteria:
                continue
            if status not in ("supported", "contradicted") or not isinstance(quotes, list) or not quotes:
                continue
            locations = []
            block = batch[index]
            for quote in quotes:
                if not isinstance(quote, str) or not quote.strip():
                    break
                start = block.find(quote)
                if start < 0 and re.match(r"[a-z][a-z]+\s+[A-Za-z]", quote):
                    sentence_case = quote[0].upper() + quote[1:]
                    if block.count(sentence_case) == 1:
                        quote = sentence_case
                        start = block.find(quote)
                if start < 0 and index in pdf_bodies:
                    header, marker, remainder = block.partition("BEGIN SOURCE TEXT\n")
                    body, end, _ = remainder.rpartition("\nEND SOURCE TEXT")
                    if not marker or not end:
                        break
                    body_start = len(header) + len(marker)
                    span = locate_quote(
                        quote, Artifact("fetched_content", "body", block),
                        [Chunk(body_start, body_start + len(body), body)], index, str(index),
                        pdf_layout=True,
                    )
                    # Keep only unique PDF line-wrap matches. The ledger uses
                    # the original characters and position shown to the reader.
                    if (span is None or "\n" not in span.quote
                            or " ".join(span.quote.split()) != " ".join(quote.split())
                            or span.quote not in pdf_bodies[index]):
                        break
                    quote, start = span.quote, span.start
                if start < 0:
                    break
                locations.append({"quote": quote, "source_block_start": start})
            if len(locations) != len(quotes):
                continue
            result = {"status": status, **locations[0]}
            if len(locations) > 1:
                result["additional_evidence"] = locations[1:3]
            entries = checked.setdefault(index, {})
            if criterion in entries and entries[criterion]["status"] != status:
                entries[criterion] = {"status": "unknown"}
            else:
                entries[criterion] = result
        return checked

    if batches:
        with ThreadPoolExecutor(max_workers=min(3, len(batches))) as pool:
            futures = [pool.submit(copy_context().run, check, batch) for batch in batches]
            for batch, future in zip(batches, futures):
                checked = future.result()
                if checked is None:
                    for index in batch:
                        ledger[index]["reasons"].append("criterion_check_unavailable")
                    continue
                for index, checks in checked.items():
                    item = ledger[index]
                    item["criteria"] = checks
                    if any(c["status"] == "contradicted" for c in checks.values()):
                        item["status"] = "excluded"
                    elif not item["reasons"] and set(checks) == set(criteria) and all(
                        c["status"] == "supported" for c in checks.values()
                    ):
                        item["status"] = "confirmed"
    trace.record("task_eligibility", {"sources": ledger})
    return ledger


def eligibility_lists(ledger, sources, *, metric_order=None):
    confirmed, pending = [], []
    for source in sources:
        index = int(source["index"])
        if index not in ledger:
            continue
        status = ledger[index]["status"]
        if status == "confirmed":
            confirmed.append(index)
        elif status == "pending":
            pending.append(index)
    if metric_order:
        direction = 1 if metric_order == "ascending" else -1
        # Ranking alone leaves papers with missing metrics eligible. Keep
        # them after the ranked records, in their original relative order.
        def sort_key(index):
            metric = ledger[index]["impact_factor"]
            return (metric is None, direction * metric if metric is not None else 0)

        confirmed.sort(key=sort_key)
    return confirmed, pending


def missing_supporting_quotes(ledger, confirmed, views):
    """Supply original assertions lost when a writer view was compacted."""
    receipts = {}
    for index in confirmed:
        if index not in views:
            continue  # This source was checked for a different writing batch.
        present = views[index]["block"]
        for assessment in ledger[index]["criteria"].values():
            if assessment["status"] != "supported":
                continue
            for evidence in [assessment, *assessment.get("additional_evidence", [])]:
                quote = evidence.get("quote")
                if quote and quote not in present:
                    receipts[index, quote] = {"source_id": index, "quote": quote,
                                              "source_block_start": evidence["source_block_start"]}
    return list(receipts.values())


def carry_eligibility_quotes(material, quotes):
    """Keep validated originals in the actual source-scoped prompt view."""
    from .generation import SourceMaterial
    from .synthesis_trace import text_digest

    grouped = {}
    for row in quotes:
        grouped.setdefault(row["source_id"], []).append(row)
    rendered = str(material)
    views = dict(material.views)
    for index, rows in grouped.items():
        view = views[index]
        addition = "\n\n" + "\n\n".join(
            f"ORIGINAL PASSAGE (admission evidence, expanded source offset {row['source_block_start']}):\n{row['quote']}"
            for row in rows
        )
        text = view["text"] + addition
        original_block = view["block"]
        block = original_block.replace(f"BEGIN SOURCE TEXT\n{view['text']}\nEND SOURCE TEXT",
                                       f"BEGIN SOURCE TEXT\n{text}\nEND SOURCE TEXT", 1)
        rendered = rendered.replace(original_block, block, 1)
        views[index] = {**view, "text": text, "block": block, "model_view_chars": len(text),
                        "model_view_sha256": text_digest(text), "admission_evidence": rows}
    return SourceMaterial(rendered, views)
