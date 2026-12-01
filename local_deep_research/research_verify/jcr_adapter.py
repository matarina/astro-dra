"""Structured adapter over the vendored ``jcr_mcp`` database.

The upstream project is an MCP server whose public search tool returns
formatted text. DRA needs a source-bound, machine-readable result, so this
adapter keeps the upstream database/parser and adds conservative identity,
year, and threshold handling around it.
"""
from __future__ import annotations

from functools import lru_cache
import math
import os
from pathlib import Path
import re
import sqlite3
from typing import Any

from .jcr_mcp import JCRDatabase
from .jcr_mcp.jcr_database import DATABASE_PATH


@lru_cache(maxsize=1)
def get_database() -> JCRDatabase:
    configured = os.environ.get("LDR_JCR_CATALOG_PATH")
    volume_path = Path(os.environ.get("LDR_DATA_DIR", "/data")) / "journal_data" / "jcr.db"
    path = Path(configured) if configured else volume_path if volume_path.is_file() else Path(DATABASE_PATH)
    if not path.is_file():
        raise FileNotFoundError("JCR catalog is missing")
    return JCRDatabase(str(path), read_only=True)


@lru_cache(maxsize=1)
def _catalog_metrics(database: JCRDatabase, revision: tuple[int, int, int]) -> dict:
    """Share verified values for one catalog revision across research tasks."""
    return {}


@lru_cache(maxsize=1)
def _publisher_metrics(path, revision):
    """Read publisher evidence once per immutable catalog revision."""
    with sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True) as conn:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='publisher_jif'").fetchone():
            return {}
        rows = conn.execute("SELECT year, journal_key, value, source_url FROM publisher_jif ORDER BY source_url")
        result = {}
        for year, journal, value, url in rows:
            result.setdefault((year, journal), []).append((value, url))
    return result


@lru_cache(maxsize=1)
def _catalog_sources(path, revision):
    with sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True) as conn:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE name='jif_source_rows' AND type='table'").fetchone():
            return {}
        return {(year, journal, ids, value): (url, digest) for year, journal, ids, value, url, digest in
                conn.execute("SELECT year, journal, identifiers, value, url, sha256 FROM jif_source_rows ORDER BY url")}


def _norm(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").casefold()).strip()


def _float_metric(value: Any) -> float | None:
    if isinstance(value, bool) or value in (None, ""):
        return None
    text = str(value).strip().replace(",", "")
    if text.startswith("<") or text.startswith(">"):
        return None
    try:
        number = float(text)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number >= 0 else None


def passes_threshold(metric: Any, minimum: float | None, operator: str) -> bool | None:
    value = _float_metric(metric)
    if value is None or minimum is None:
        return None
    if operator == ">":
        return value > minimum
    if operator == "=":
        return value == minimum
    if operator == ">=":
        return value >= minimum
    return None


def lookup_source(
    source: dict[str, Any],
    *,
    minimum: float | None = None,
    operator: str = ">=",
    year: int | str | None = "latest",
    cache: dict | None = None,
) -> dict[str, Any]:
    """Resolve a collected journal by ISSN, or by an exact normalized title."""
    if minimum is not None:
        if isinstance(minimum, bool) or not isinstance(minimum, (int, float)):
            return {"status": "invalid_input", "missing_reason": "minimum_if_invalid"}
        minimum = float(minimum)
        if not math.isfinite(minimum) or minimum < 0:
            return {"status": "invalid_input", "missing_reason": "threshold_invalid"}
    if operator not in {">", ">=", "="}:
        return {"status": "invalid_input", "missing_reason": "threshold_invalid"}
    requested_year = str(year) if year not in (None, "") else "latest"
    journal = str(
        source.get("journal")
        or source.get("journal_ref")
        or source.get("container_title")
        or ""
    ).strip()
    issns = tuple(dict.fromkeys(
        identifier for field in ("issn", "eissn", "essn")
        if re.fullmatch(r"[0-9]{7}[0-9X]",
                        identifier := str(source.get(field) or "").strip().replace("-", "").upper())
    ))
    if not journal and not issns:
        return {
            "status": "metric_unavailable",
            "missing_reason": "journal_identity_missing",
            "impact_factor": None,
            "passes_threshold": None,
            "requested_metric_year": requested_year,
        }
    # Reuse only an unambiguous resolved identity. A different supplied ISSN
    # or year must be verified independently by the catalog.
    key = (requested_year, tuple(sorted(issns)), "" if issns else _norm(journal))
    try:
        database = get_database()
        if cache is None:
            stat = os.stat(database.db_path)
            cache = _catalog_metrics(database, (stat.st_ino, stat.st_mtime_ns, stat.st_size))
        if confirmed := cache.get(key):
            return _with_threshold(dict(confirmed, requested_metric_year=requested_year), minimum, operator)
        exact = database.search_journal(journal, issns=issns) if issns else []
        match_method = "issn" if exact else "journal_title"
        if not exact and journal:
            exact = [row for row in database.search_journal(journal)
                     if _norm(row.journal_name) == _norm(journal) and (not issns or not row.issns)]
    except Exception as exc:
        return {
            "status": "metric_unavailable",
            "missing_reason": ("jcr_catalog_missing" if isinstance(exc, FileNotFoundError)
                               else "jcr_mcp_initialization_failed"),
            "error_type": type(exc).__name__,
            "impact_factor": None,
            "passes_threshold": None,
            "requested_metric_year": requested_year,
        }
    if not exact:
        return {
            "status": "metric_unavailable",
            "missing_reason": "journal_not_found",
            "query": journal,
            "impact_factor": None,
            "passes_threshold": None,
            "requested_metric_year": requested_year,
        }
    metric_rows = [row for row in exact if _float_metric(row.impact_factor) is not None]
    if match_method == "issn" and len({_norm(row.journal_name) for row in metric_rows}) > 1:
        return {"status": "ambiguous", "missing_reason": "conflicting_journal_identifiers",
                "query": journal, "impact_factor": None, "passes_threshold": None,
                "requested_metric_year": requested_year}
    if requested_year != "latest":
        try:
            exact = [row for row in metric_rows if str(row.year) == str(int(requested_year))]
        except (TypeError, ValueError):
            exact = []
    else:
        years = [int(row.year) for row in metric_rows if row.year and row.year.isdigit()]
        if years:
            latest = max(years)
            exact = [row for row in metric_rows if str(row.year) == str(latest)]
    if not exact:
        return {
            "status": "metric_unavailable",
            "missing_reason": "metric_year_unavailable",
            "query": journal,
            "impact_factor": None,
            "passes_threshold": None,
            "requested_metric_year": requested_year,
        }
    if len(exact) != 1:
        return {
            "status": "ambiguous",
            "missing_reason": "multiple_exact_jcr_records",
            "query": journal,
            "available_metric_years": sorted({row.year for row in exact}),
            "impact_factor": None,
            "passes_threshold": None,
            "requested_metric_year": requested_year,
        }
    row = exact[0]
    value = _float_metric(row.impact_factor)
    metric_year = int(row.year) if row.year and row.year.isdigit() else row.year
    result = {
        "status": "found" if value is not None else "metric_unavailable",
        "missing_reason": None if value is not None else "metric_not_numeric",
        "query": journal,
        "journal": row.journal_name,
        "journal_match": match_method,
        "impact_factor": value,
        "metric_year": metric_year,
        "requested_metric_year": requested_year,
        "partition": row.partition,
        "category": row.category,
        "warning_status": row.warning_status,
        "metric_source": "jcr_mcp ShowJCR JCR table",
        "source_url": "https://github.com/hitfyd/ShowJCR",
    }
    path = getattr(database, "db_path", None)
    if path and Path(path).is_file():
        stat = os.stat(path)
        revision = (stat.st_ino, stat.st_mtime_ns, stat.st_size)
        catalog_source = _catalog_sources(path, revision).get((metric_year, row.journal_name, ",".join(sorted(set(row.issns))), value))
        if catalog_source:
            result.update(source_url=catalog_source[0], catalog_source_sha256=catalog_source[1])
        receipts = _publisher_metrics(path, revision).get(
            (metric_year, " ".join(row.journal_name.split()).casefold()), [])
        if receipts:
            values = {_float_metric(item[0]) for item in receipts}
            if len(values) != 1 or None in values:
                return {**result, "status": "ambiguous", "missing_reason": "conflicting_publisher_metrics",
                        "impact_factor": None, "passes_threshold": None, "publisher_receipts": receipts}
            value = values.pop()
            result.update(impact_factor=value, metric_source="Publisher Journal Impact Factor table",
                          source_url=receipts[0][1], catalog_impact_factor=result["impact_factor"],
                          catalog_source_url=result["source_url"])
    if value is not None:
        cache[key] = result
        if match_method == "journal_title":
            cache[(str(metric_year), (), _norm(row.journal_name))] = result
        row_ids = tuple(sorted(set(row.issns)))
        # All identifiers are on the same verified journal row.
        for ids in [(item,) for item in row_ids] + ([row_ids] if row_ids else []):
            cache[(requested_year, ids, "")] = result
            cache[(str(metric_year), ids, "")] = result
    return _with_threshold(result, minimum, operator)


def _with_threshold(result, minimum, operator):
    return {
        **result,
        "passes_threshold": passes_threshold(result["impact_factor"], minimum, operator),
        "minimum_if": minimum,
        "threshold_operator": operator if minimum is not None else None,
    }


def _set_source_metric(source, result):
    source["_jcr_check"] = result
    source["jcr_check_status"] = result["status"]
    source["jcr_provenance"] = {
        "source": "jcr_mcp",
        **{key: result.get(key) for key in ("metric_year", "metric_source", "source_url",
                                           "status", "missing_reason", "threshold_operator")},
        "requested_minimum_if": result.get("minimum_if"),
    }
    for key in ("impact_factor", "metric_year", "passes_threshold"):
        if result["status"] == "found":
            source[key] = result[key]
        else:
            source.pop(key, None)


def attach_registration_metric(collector, source, request):
    year = request["year"]
    index = int(source["index"])
    checks = collector.journal_checks.setdefault(index, {})
    receipt = lookup_source(source, year=year, minimum=request.get("minimum"),
                            operator=request.get("operator", ">="))
    checks[year] = receipt
    _set_source_metric(source, receipt)
    return receipt


def sources_with_journal_receipts(sources, checks, selection):
    """Supply this task's receipts without exposing an earlier task's verdicts."""
    receipt_fields = ("_jcr_check", "_jcr_checks", "jcr_check_status", "jcr_provenance", "passes_threshold")
    requested_year = selection.get("year")
    for source in sources:
        receipts = checks.get(int(source["index"]), {})
        # A ranking or threshold applies to the candidate pool, including papers
        # collected after the agent's first lookup. Resolve the missing year
        # before passing the pool to the writer. Display-only requests retain
        # the agent's explicit subset.
        if requested_year and requested_year not in receipts:
            result = lookup_source(source, year=requested_year)
            receipts = {**receipts, requested_year: result}
        if not receipts and not any(key in source for key in receipt_fields):
            yield source
            continue
        scoped = dict(source)
        for key in (*receipt_fields, "impact_factor", "metric_year"):
            scoped.pop(key, None)
        receipt = receipts.get(requested_year) if requested_year else next(reversed(receipts.values()), None)
        if receipt:
            _set_source_metric(scoped, _with_threshold(receipt, selection.get("minimum"),
                                                       selection.get("operator", ">=")))
        other_years = [_with_threshold(item, None, ">=") for item in receipts.values() if item is not receipt]
        if other_years:
            scoped["_jcr_checks"] = other_years
        yield scoped
