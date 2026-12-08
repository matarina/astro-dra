"""Resolve papers without full text before choosing writing materials."""

import os
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from threading import Lock
from time import monotonic, sleep
from urllib.parse import parse_qs, quote, urljoin, urlsplit

from bs4 import BeautifulSoup

from .evidence_fetch import EvidenceFetcher, from_epmc
from .headed_article import observed_access_barrier, public_article_body, publisher_backmatter_only
from .pmc_identity import nature_article_metadata, publisher_article_ids, publisher_html_view, publisher_preview_text
from .public_browser import MAX_WAIT, fetch_page
from .record_identity import bind_record_provenance
from .source_evidence import _body_available
from .source_identity import canonical_url, identity_fields, identity_provenance, source_kind, url_identifiers

_BODY_STATES = {
    "retrieved_full_text", "retrieved_publisher_text", "retrieved_repository_pdf",
}
_PAPER_KINDS = {
    "academic_record", "doi_record", "europepmc_record", "pmc_record",
    "preprint", "publisher_article", "pubmed_record",
}
_BROWSER_SLOT = Lock()


def is_paper(source):
    return bool(identity_fields(source) or source_kind(source) in _PAPER_KINDS)


def has_article_body(source):
    status = source.get("_body_acquisition")
    if status:
        body = source.get("fetched_content") or source.get("body")
        return (status in _BODY_STATES and bool(body)
                and not (status == "retrieved_publisher_text" and publisher_backmatter_only(body)))
    kind = str(source.get("content_type") or "").casefold().replace("-", "_")
    return kind in {"full_text", "fulltext", "body"} and _body_available(source)


def _has_abstract(source):
    return bool(source.get("abstract") or (
        source.get("content_type") == "abstract" and (source.get("content") or source.get("full_content"))
    ))


def _store_body(source, article):
    if receipt := article.get("record_provenance"):
        if (identity_provenance(source)["status"] != "conflict"
                and bind_record_provenance(source, identity_fields(source), receipt)["status"] == "confirmed"):
            if not source.get("record_provenance"):
                source["record_provenance"] = receipt
            for field in ("journal", "pubdate", "epubdate"):
                if not source.get(field) and (value := article.get(field)):
                    source[field] = value
    source.update(
        fetched_content=article["body"], _body_url=article["url"],
        _body_acquisition=article["status"], _body_pmcid=article.get("pmcid"),
        _body_version=article.get("version", "unknown"),
        _body_sections=article.get("sections", []),
        _body_references=article.get("references", {}),
        _archive_supplements=article.get("archive_supplements", {}),
        _article_route_complete=True,
    )
    if links := article.get("author_data_links"):
        source["author_data_links"] = links
    # Any previously extracted preview passages describe a different input.
    source.pop("_evidence_passages", None)
    source.pop("_focused_reread", None)


def _browser_locations(source, client):
    known = identity_fields(client.resolved_record or {})
    known.update(identity_fields(source))
    doi, pmcid, pmid = (known.get(key) for key in ("doi", "pmcid", "pmid"))
    locations = []
    if pmcid:
        locations.append(f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/")
    locations.extend(getattr(client, "open_article_urls", []))
    for item in (client.resolved_record or {}).get("fullTextUrlList", {}).get("fullTextUrl", []):
        if item.get("documentStyle") == "html" and item.get("url"):
            locations.append(item["url"])
    if doi:
        locations.append(f"https://doi.org/{quote(doi, safe='/')}")
    link = source.get("link") or source.get("url")
    if link:
        locations.append(link)
    if not locations and pmid:
        locations.append(f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/")
    return known, locations


def _abstract_index(url):
    page = urlsplit(url)
    return page.hostname == "pubmed.ncbi.nlm.nih.gov" or (
        page.hostname in {"europepmc.org", "www.europepmc.org"}
        and page.path.casefold().startswith("/article/med/")
    )


def _doi_resolver_locations(page, final_url, doi):
    """Read article links declared by the Chinese DOI registration resolver."""
    target = urlsplit(final_url)
    resolver_doi = parse_qs(target.query).get('doi', [])
    if (not doi or target.hostname not in {'chndoi.org', 'www.chndoi.org'}
            or target.path.casefold() != '/resolution/handler'
            or len(resolver_doi) != 1 or resolver_doi[0].casefold() != doi):
        return []
    document = BeautifulSoup(page, 'html.parser')
    location_index = document.get_text(' ', strip=True)
    if '多重解析地址选择页面' not in location_index or doi not in location_index.casefold():
        return []
    return list(dict.fromkeys(
        href for node in document.select('a[href]')
        if (href := node['href']).startswith('https://')
        and node.get_text(strip=True).startswith(href)
    ))[:4]


def _inspect_browser(source, client, path):
    known, locations = _browser_locations(source, client)
    publisher_candidates = [row["url"] for row in getattr(client, "events", ())
                            if row.get("status") == "publisher_browser_candidate"
                            and urlsplit(row["url"]).scheme == "https" and not _abstract_index(row["url"])]
    locations.extend(publisher_candidates)
    proxy_path = os.environ.get("DRA_PROXY_BROWSER_SOCKET")
    proxy_retry_url = next(iter(publisher_candidates), None) if proxy_path else None
    proxy_recheck_scheduled = False
    initial_locations = set(locations)
    pending = deque(locations)
    attempts, visited, barriers = [], set(), set()
    retry_url = None
    while pending or ((retry_url or proxy_retry_url) and not barriers):
        retrying = not pending
        proxy_retry = retrying and proxy_retry_url is not None
        if proxy_retry:
            url, proxy_retry_url = proxy_retry_url, None
        elif retrying:
            url, retry_url = retry_url, None
        else:
            url = pending.popleft()
        key = canonical_url(url)
        if not key or (key in visited and not retrying):
            continue
        visited.add(key)
        linked = url_identifiers(url, declared_doi=known.get("doi"))
        if any(known[k] != linked[k] for k in known.keys() & linked.keys()):
            continue
        attempt = {"url": url}
        attempts.append(attempt)
        try:
            client.permit(url=url)
            with _BROWSER_SLOT:
                browser_path = path
                if proxy_retry:
                    attempt["transport"] = "configured_search_proxy"
                    browser_path = proxy_path
                deadline = monotonic() + MAX_WAIT * 2
                while True:
                    page, final_url, kind = fetch_page(browser_path, url, MAX_WAIT, click=False)
                    if kind != "browser_busy" or monotonic() >= deadline:
                        break
                    sleep(0.5)
            attempt.update(final_url=final_url, outcome=kind)
            client.permit(url=final_url)
            if kind in {"access_challenge", "render_timeout", "navigation_failed"}:
                if proxy_retry and not proxy_recheck_scheduled:
                    proxy_retry_url = url
                    proxy_recheck_scheduled = True
                elif not retrying and retry_url is None:
                    retry_url = url
        except (OSError, ValueError, TypeError, KeyError) as exc:
            attempt.update(outcome="browser_error", error_type=type(exc).__name__)
            continue
        visited.add(canonical_url(final_url))
        ids, _ = publisher_article_ids(page)
        if not known and kind in {"html", "rendered_page", "publisher_preview"}:
            locator_record = nature_article_metadata(page, url, final_url)
            if locator_record:
                ids = identity_fields(locator_record)
                known.update(ids)
                source.update(ids)
                if not source.get("title"):
                    source["title"] = locator_record["title"]
        final_ids = url_identifiers(final_url, declared_doi=known.get("doi"))
        actual = {**final_ids, **ids}
        common = actual.keys() & known.keys()
        if any(signals[k] != known[k] for signals in (ids, final_ids)
               for k in signals.keys() & known.keys()):
            attempt["outcome"] = "identity_mismatch"
            continue
        if kind in {'html', 'rendered_page'} and url in initial_locations:
            pending.extendleft(reversed(_doi_resolver_locations(page, final_url, known.get('doi'))))
            market = urlsplit(final_url)
            if (market.hostname == 'sage.cnpereading.com' and market.path in {'', '/'}
                    and (doi := linked.get('doi', '')).startswith('10.1177/')):
                pending.appendleft(f'https://sage.cnpereading.com/doi/{quote(doi, safe="/")}')
        preview = publisher_preview_text(page)
        host = urlsplit(final_url).hostname
        record_only = _abstract_index(final_url)
        if common and not record_only and preview is None and kind in {"html", "rendered_page"}:
            if text := public_article_body(page, source.get("abstract")):
                _store_body(source, {"body": text[:500_000], "url": final_url,
                                     "status": "retrieved_publisher_text",
                                     "pmcid": known.get("pmcid"), "version": (
                                         "archive" if host == "pmc.ncbi.nlm.nih.gov" else
                                         "preprint" if source_kind(source) == "preprint" else "publisher_link"
                                     )})
                attempt["outcome"] = "body_retrieved"
                return "body_retrieved", attempts
        if (kind in {"html", "rendered_page"} and observed_access_barrier(page) == "paywall"
                and not public_article_body(page, source.get("abstract"))):
            kind = "paywall"
        if kind == "human_verification":
            if record_only:
                attempt["outcome"] = "index_human_verification"
            else:
                barriers.add("human_verification")
        elif kind == "paywall" or preview is not None:
            # A payment page can redirect away from article metadata. The input
            # must be a verified identifier route or the page must identify it.
            if common or any(known.get(k) == v for k, v in linked.items()):
                barriers.add("paywall")
                attempt["outcome"] = "paywall"
        if common and page and kind in {"html", "rendered_page", "publisher_preview"}:
            _, summary, links = publisher_html_view(page, final_url)
            if summary and not _has_abstract(source):
                source.update(abstract=summary, _abstract_url=final_url)
            for node in BeautifulSoup(page, "html.parser").select(
                'meta[name="citation_full_html_url"][content], .full-text-links a.link-item[href]'
            ):
                links.append(urljoin(final_url, node.get("content") or node["href"]))
            # Article pages sometimes link back to each other. Follow the
            # article's declared full-text links from the initial locations.
            if url in initial_locations:
                pending.extend(link for link in links if canonical_url(link) not in visited)
    # A verified paywall is decisive for the article even if an alternate
    # index also presents a challenge. Keep both observations in the receipt.
    if "paywall" in barriers:
        return "paywall", attempts
    if "human_verification" in barriers:
        return "human_verification", attempts
    return "unresolved", attempts


def prepare_article_access(sources, settings, trace):
    """Try every paper without a body and retain its observed browser outcome."""
    path = os.environ.get("DRA_PUBLIC_BROWSER_SOCKET")
    pending = [
        source for source in sources
        if not source.get("_fulltext_access") and not has_article_body(source)
        and is_paper(source)
    ]
    trace.record("article_access_start", {"source_ids": [s.get("index") for s in pending]})
    from local_deep_research.security.egress.audit_hook import get_active_context, set_active_context

    egress = get_active_context()
    if egress is not None:
        settings = {**settings, "_egress_context": egress}

    def read(source):
        if source.get("_body_acquisition") == "retrieved_publisher_text":
            body = source.get("fetched_content") or source.get("body")
            if publisher_backmatter_only(body):
                source["_body_acquisition"] = "retrieved_publisher_preview"
        client = EvidenceFetcher(settings, seconds=24, requests=10, allow_browser=False,
                                 browser_interactions=False)
        try:
            article = client.source_article(source)
        except Exception as exc:
            client.events.append({"status": "http_retrieval_error", "error_type": type(exc).__name__})
            article = None
        resolved = {**identity_fields(client.resolved_record or {}), **(article or {}).get("identifiers", {})}
        known = identity_fields(source)
        shared = known.keys() & resolved.keys()
        pii_checked = any(event.get("status") == "pii_matched" for event in client.events)
        index_record = from_epmc(client.resolved_record) if client.resolved_record else None
        locator_checked = any(event.get("status") == "publisher_locator_matched" for event in client.events)
        if (resolved and (shared or pii_checked or locator_checked) and identity_provenance(source)["status"] != "conflict"
                and all(known[key] == resolved[key] for key in shared)):
            source.update({key: value for key, value in resolved.items() if not source.get(key)})
            locator = index_record.get("journal_locator") if index_record else None
            if index_record and (not source.get("record_provenance") or (locator and not source.get("journal_locator"))):
                metadata = {
                    "title": source.get("title") or index_record["title"],
                    "record_provenance": index_record["record_provenance"],
                }
                record = {**source, **metadata}
                proof = bind_record_provenance(
                    record, identity_fields(record), metadata["record_provenance"],
                )
                if proof["status"] == "confirmed":
                    if not source.get("record_provenance"):
                        source.update(metadata)
                    if locator and not source.get("journal_locator"):
                        source["journal_locator"] = locator
            if not source.get("title"):
                title = (article or {}).get("title") or (client.resolved_record or {}).get("title")
                if title:
                    source["title"] = title
        if not _has_abstract(source):
            if abstract := client.archive_abstract:
                source.update(abstract=abstract["text"], _abstract_url=abstract["url"])
            elif index_record and index_record["abstract"]:
                source.update(abstract=index_record["abstract"], _abstract_url=index_record["link"])
        if article and article.get("body") and article["status"] in _BODY_STATES:
            _store_body(source, article)
            status, attempts = "body_retrieved", []
        elif any(event.get("status") == "pii_identity_conflict" for event in client.events):
            status, attempts = "identity_conflict", []
        elif path:
            try:
                status, attempts = _inspect_browser(source, client, path)
            except (OSError, ValueError, TypeError, KeyError) as exc:
                status, attempts = "unresolved", [{"outcome": "browser_error", "error_type": type(exc).__name__}]
        else:
            status, attempts = "unresolved", []
        if status != "body_retrieved" and any(
            event.get("status") == "abstract_only" and event.get("article_type") == "abstract"
            for event in client.events
        ):
            status = "standalone_abstract"
        receipt = {"source_id": source.get("index"), "status": status,
                   "abstract_available": _has_abstract(source),
                   "browser_attempts": attempts, "http_attempts": client.events}
        if not path and status != "body_retrieved":
            receipt["browser_skipped"] = "not_configured"
        source["_fulltext_access"] = receipt
        source["_body_attempts"] = [*source.get("_body_attempts", []), *client.events]
        trace.record("article_access_result", receipt)
        return status

    with ThreadPoolExecutor(max_workers=6, initializer=set_active_context, initargs=(egress,)) as executor:
        jobs = [executor.submit(copy_context().run, read, source) for source in pending]
        outcomes = Counter(job.result() for job in jobs)
    trace.record("article_access_finish", {"checked": len(pending), "outcomes": dict(outcomes)})
