"""Shared retrieval transport and the explicitly selected biomedical sources."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
import email.utils
import fcntl
import os
from html.parser import HTMLParser
from pathlib import Path
import threading
import time
import xml.etree.ElementTree as ET
import copy


def html_text(value):
    """Read inline scientific markup without losing text after nested tags."""
    class Text(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.parts = []
            self.inline = []
            self.tables = []
            self.hidden = 0

        def emit(self, text):
            target = self.inline[-1][2] if self.inline else (
                self.tables[-1]["cell"] if self.tables and self.tables[-1]["cell"] is not None else self.parts)
            target.append(text)

        def handle_starttag(self, tag, attrs):
            tag = tag.rsplit(":", 1)[-1]
            if tag in {'script','style'}:
                self.hidden += 1
                return
            if self.hidden:return
            tag = {"row": "tr", "entry": "td"}.get(tag, tag)
            if tag == "table":
                self.tables.append({"rows": [], "row": [], "cell": None, "spans": {}, "attrs": {}, "header":False})
            elif self.tables and tag in {"td", "th"}:
                self.tables[-1]["cell"] = []
                self.tables[-1]["attrs"] = dict(attrs)
                if tag == "th":self.tables[-1]["header"] = True
            if tag in {"sup", "sub"}:
                self.inline.append([tag, tag, []])
            elif tag == "xref" and dict(attrs).get("ref-type") == "bibr":
                self.inline.append([tag, "article-ref", []])
            if tag in {"p", "br", "h2", "h3", "h4", "div", "li"}:
                self.emit("\n")

        def handle_endtag(self, tag):
            tag = tag.rsplit(":", 1)[-1]
            if tag in {'script','style'} and self.hidden:
                self.hidden -= 1
                return
            if self.hidden:return
            tag = {"row": "tr", "entry": "td"}.get(tag, tag)
            if self.tables and tag in {"td", "th"}:
                t = self.tables[-1]
                value = " ".join("".join(t["cell"] or []).split()).replace("|", "\\|")
                def span(name):
                    try: return max(1, min(100, int(t["attrs"].get(name, 1))))
                    except (TypeError, ValueError): return 1
                t["row"].append((value, span("colspan"), span("rowspan")))
                t["cell"] = None
            elif self.tables and tag == "tr":
                t = self.tables[-1]; cells = []; column = 0
                def pending():
                    nonlocal column
                    while column in t["spans"]:
                        value, left = t["spans"].pop(column)
                        cells.append(value)
                        if left > 1: t["spans"][column] = (value, left - 1)
                        column += 1
                for value, cols, rows in t["row"]:
                    pending()
                    for _ in range(cols):
                        cells.append(value)
                        if rows > 1: t["spans"][column] = (value, rows - 1)
                        column += 1
                pending()
                while t['spans'] and column <= max(t['spans']):
                    if column not in t['spans']:
                        cells.append('');column += 1
                    else:pending()
                if cells: t["rows"].append(cells)
                t["row"] = []
            elif self.tables and tag == "table":
                t = self.tables.pop(); rows = t["rows"]
                if rows:
                    width = max(map(len, rows))
                    lines = ['| ' + ' | '.join(row + [''] * (width - len(row))) + ' |' for row in rows]
                    if t['header']:lines.insert(1, '| ' + ' | '.join(['---'] * width) + ' |')
                    self.emit('\n' + '\n'.join(lines) + '\n')
            if self.inline and self.inline[-1][0] == tag:
                _, kind, parts = self.inline.pop()
                value = "".join(parts)
                # Preserve untyped super/subscripts, do not guess whether
                # they are references, exponents, charges, or identifiers.
                label = {"sup": "superscript", "sub": "subscript"}.get(kind, kind)
                text = value if kind == "sup" and "[article-ref:" in value else f" [{label}:{value}]"
                self.emit(text)
            if tag in {"p", "h2", "h3", "h4", "div", "li"}:
                self.emit("\n")

        def handle_data(self, data):
            if not self.hidden:self.emit(data)

    parser = Text()
    parser.feed(value or "")
    parser.close()
    parser.hidden = 0
    # Malformed HTML still retains its text and formatting role.
    while parser.inline:
        parser.handle_endtag(parser.inline[-1][0])
    while parser.tables:
        if parser.tables[-1]['cell'] is not None:parser.handle_endtag('td')
        if parser.tables[-1]['row']:parser.handle_endtag('tr')
        parser.handle_endtag('table')
    return "\n".join(" ".join(line.split()) for line in "".join(parser.parts).splitlines() if line.strip())


def xml_text(element):
    node = copy.copy(element)
    node.tail = None
    return html_text(ET.tostring(node, encoding="unicode"))


def epmc_contributors(record):
    """Keep byline order and only the affiliation links supplied for each author."""
    names = []
    affiliations = {}
    for author in (record.get("authorList") or {}).get("author", []):
        name = author.get("fullName") or author.get("collectiveName")
        if not name:
            continue
        names.append(name)
        for item in (author.get("authorAffiliationDetailsList") or {}).get("authorAffiliation", []):
            if affiliation := item.get("affiliation"):
                group = affiliations.setdefault(affiliation, [])
                if name not in group:
                    group.append(name)
    if not names and record.get("authorString"):
        names.append(record["authorString"])
    return {"authors": names, "authors_by_affiliation": affiliations}


def publication_descriptors(record):
    """Format indexed fields without inferring them from the title or abstract."""
    lines = []
    for field, label in (("language", "Publication language"), ("publication_types", "Publication types")):
        values = record.get(field)
        if isinstance(values, str):
            values = [values]
        if isinstance(values, (list, tuple)):
            text = ", ".join(v.strip() for v in values if isinstance(v, str) and v.strip())
            if text:
                lines.append(f"{label}: {text}")
    return lines


def academic_snippet(record, abstract):
    """Expose identity and available abstract to the existing Agent formatter."""
    lines = [f"Title: {record.get('title', '')}",
             f"Journal: {record.get('journal', '')}", f"Date: {record.get('pubdate', '')}",
             f"DOI: {record.get('doi', '')}", f"PMID: {record.get('pmid', '')}"]
    if locator := record.get("journal_locator"):
        lines.append("Citation locator (as indexed): " + " ".join(str(locator).splitlines()))
    lines.extend(publication_descriptors(record))
    lines.append("Evidence level: abstract" if abstract else "Evidence level: metadata only")
    if abstract:
        lines.append("Abstract: " + abstract[:8000])
        if len(abstract) > 8000:
            lines.append("[Abstract truncated for tool display; complete text retained in source record.]")
    else:
        lines.append("Abstract unavailable.")
    if record.get("related_articles"):
        from .source_relations import notice_url
        lines.append("Publisher-supplied publication relationships:")
        for relation in record["related_articles"]:
            lines.append(f"{relation.get('relation_type', '')}: {notice_url(relation)} (notice text not implied by metadata)")
    return "\n".join(lines)


EUROPEPMC_CONFIG = {
    "module_path": ".engines.search_engine_europepmc",
    "class_name": "EuropePMCSearchEngine",
    "display_name": "Europe PMC",
    "description": (
        "Search Europe PMC life-sciences publications and abstracts. Use Europe PMC "
        "Boolean and field syntax (FIRST_PDATE for publication dates). Apply restrictions "
        "according to the request. Results include publication types and abstracts."
    ),
    "requires_api_key": False,
    "requires_llm": True,
    "is_public": True,
    "is_scientific": True,
    "agent_enabled": True,
    "use_in_auto_search": True,
    "default_params": {},
}

_LOCK = threading.Lock()
_LAST: dict[str, float] = {}


def pace(service: str, interval: float, *, directory=None, clock=time.monotonic,
         sleep=time.sleep):
    """Coordinate local engine/worker request starts using the shared data dir.

    Other deployments sharing the outbound IP need their own coordination.
    """
    directory = Path(directory or os.environ.get("LDR_DATA_DIR", "/data")) / ".request-pacing"
    with _LOCK:
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        descriptor = os.open(directory / (service + ".lock"),
                             os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        with os.fdopen(descriptor, "r+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            value = handle.read().strip()
            try:
                previous = float(value) if value else _LAST.get(service, 0.0)
            except ValueError:
                previous = 0.0
            now = clock()
            if previous > now:  # stale monotonic value from before a reboot
                previous = 0.0
            wait = max(0.0, previous + interval - now)
            if wait:
                sleep(wait)
            now = clock()
            handle.seek(0)
            handle.truncate()
            handle.write(str(now))
            handle.flush()
            _LAST[service] = now


def _retry_delay(response, attempt, maximum=15.0):
    value = response.headers.get("Retry-After", "")
    try:
        delay = float(value)
    except (TypeError, ValueError):
        try:
            delay = email.utils.parsedate_to_datetime(value).timestamp() - time.time()
        except (TypeError, ValueError, OverflowError):
            delay = 2 ** attempt
    return max(0.0, delay) if maximum is None else min(maximum, max(0.0, delay))


class EmptySearches:
    """Remember confirmed database zeroes for the current research run."""

    def __init__(self):
        self.zeroes = set()
        self.locks = {}
        self.lock = threading.Lock()


_search_failures = ContextVar("search_failures", default=None)
_empty_searches = ContextVar("empty_searches", default=None)
_search_zero = ContextVar("search_zero", default=None)
_search_deadline = ContextVar("search_deadline", default=float("inf"))


def _search_time_left():
    remaining = _search_deadline.get() - time.monotonic()
    if remaining <= 0:
        _record_failure("search", "subtask deadline")
        raise TimeoutError("Subtask search time window has ended")
    return remaining


@contextmanager
def database_search(engine, endpoint, params):
    cache = _empty_searches.get()
    if cache is None:
        yield False, lambda: None
        return
    key = (engine, endpoint, tuple(sorted(
        (name, str(value)) for name, value in params.items() if name != "api_key"
    )))
    with cache.lock:
        lock = cache.locks.setdefault(key, threading.Lock())

    def confirm_zero():
        cache.zeroes.add(key)
        if (status := _search_zero.get()) is not None:
            status.add("zero")

    if not lock.acquire(timeout=min(threading.TIMEOUT_MAX, _search_time_left())):
        _search_time_left()
        raise TimeoutError("Timed out waiting for an identical database request")
    try:
        _search_time_left()
        cached = key in cache.zeroes
        if cached and (status := _search_zero.get()) is not None:
            status.add("cached")
        yield cached, confirm_zero
    finally:
        lock.release()


@contextmanager
def observe_search_requests(empty_searches=None, zero_status=None, *, deadline=float("inf")):
    """Keep terminal service errors in the current tool invocation."""
    failures = set()
    token = _search_failures.set(failures)
    cache_token = _empty_searches.set(empty_searches)
    zero_token = _search_zero.set(zero_status)
    deadline_token = _search_deadline.set(deadline)
    try:
        yield failures
    finally:
        _search_deadline.reset(deadline_token)
        _search_zero.reset(zero_token)
        _empty_searches.reset(cache_token)
        _search_failures.reset(token)


def _record_failure(service, reason):
    failures = _search_failures.get()
    if failures is not None:
        failures.add(f"{service} ({reason})")


def empty_search_message(engine, query, failures, zero_status=()):
    if failures:
        return (f"Search incomplete for '{query}'. Failed requests: "
                + ", ".join(sorted(failures))
                + ". No usable records were delivered. Try another available source.")
    if zero_status:
        repeat = " This exact database request already returned zero hits." if "cached" in zero_status else ""
        return (f"{engine} returned zero hits for '{query}'.{repeat} "
                "Change the query or use another source before trying again.")
    return (f"{engine} delivered no usable records for '{query}'. "
            "Search coverage is unknown. Try a different query or source.")


def service_get(url, *, service, interval, get=None, sleep=time.sleep, **kwargs):
    """Use LDR's protected client with shared pacing and bounded retries."""
    if get is None:
        from local_deep_research.security.safe_requests import safe_get
        get = safe_get
    timeout = kwargs.pop("timeout", 30)
    for attempt in range(3):
        _search_time_left()
        pace(service, interval)
        remaining = _search_time_left()
        request_timeout = min(timeout, remaining) if remaining != float("inf") else timeout
        try:
            response = get(url, timeout=request_timeout, **kwargs)
        except OSError as exc:
            if attempt == 2:
                _record_failure(service, type(exc).__name__)
                raise
            sleep(min(2 ** attempt, _search_time_left()))
            continue
        if response.status_code not in {429, 500, 502, 503, 504} or attempt == 2:
            if response.status_code >= 400:
                _record_failure(service, f"HTTP {response.status_code}")
            response.raise_for_status()
            return response
        delay = _retry_delay(response, attempt)
        response.close()
        sleep(min(delay, _search_time_left()))
    raise AssertionError("unreachable")
