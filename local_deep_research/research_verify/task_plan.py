"""One user-grounded task contract shared by research stages."""

from calendar import monthrange
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import UTC, date, datetime
import json
import re
from typing import Literal
from unicodedata import normalize

from pydantic import BaseModel, Field, model_validator

from .textutil import extract_pmid


class JournalImpactRequest(BaseModel):
    """Look up journal impact factors for this search when the user asks for them."""

    user_quote: str = Field(description="Exact words requesting JIF from the original user question.")
    year: str = Field(default="latest", pattern=r"^(latest|[0-9]{4})$")
    minimum_if: float | None = Field(default=None, ge=0, allow_inf_nan=False,
        description="Only set for a required numerical cutoff. Omit for display or ranking.")
    operator: Literal[">", ">=", "="] | None = Field(default=None,
        description="Exact cutoff comparison, if requested. Strictly greater is >.")
    order: Literal["ascending", "descending"] | None = Field(default=None,
        description="The explicitly requested journal impact factor ordering, independent of a cutoff.")
    order_user_quote: str | None = Field(default=None,
        description="Exact words requesting the journal impact factor ordering in the original question.")


    @model_validator(mode="after")
    def check_cutoff(self):
        if (self.minimum_if is None) != (self.operator is None):
            raise ValueError("Supply both minimum_if and operator for a JIF cutoff")
        return self


ACTIVE_PLAN = ContextVar("dra_task_plan", default=None)


# PubMed and Europe PMC index the bibliographic form of ISO 639-2 codes.
BIBLIOGRAPHIC_LANGUAGE_CODES = {
    "bod": "tib", "ces": "cze", "cym": "wel", "deu": "ger", "ell": "gre",
    "eus": "baq", "fas": "per", "fra": "fre", "hye": "arm", "isl": "ice",
    "kat": "geo", "mkd": "mac", "mri": "mao", "msa": "may", "mya": "bur",
    "nld": "dut", "ron": "rum", "slk": "slo", "sqi": "alb", "zho": "chi",
}


TASK_REQUIREMENTS_GUIDANCE = """Include task_requirements in the first search call
when the user specifies inclusion criteria, deliverable instructions, or extraction
questions. Omit it for an open question. Put exploratory leads in the search
query or delegated subtopic. A search you proposed can stay unresolved. When
prior searches return near matches, pursue a lead further if new evidence or
the original user request warrants it. Use recovered records for titles,
authors and publication status. Before recording a task question, check that the
quoted words actually request that detail. Preserve independent requirements even when they
share the same user quote. Later calls can add grounded requirements omitted
from the first call. Use only keys applicable to this request.
Copy each user_quote as one contiguous excerpt from the user message.
- eligibility: [{criterion, user_quote}] for verifiable inclusion criteria,
  including the stated subject of a requested paper collection. Record what the
  papers must actually study separately from design or publication metadata.
  Keep dates and strict publication language in their dedicated fields. Handle journal
  impact factors with the first search tool's journal_impact argument when requested.
- publication_languages: {mode, codes, user_quote} for publication-language
  instructions. Set mode to "required" when papers in other languages are
  ineligible, or "preferred" when other languages are allowed. Return three-letter
  bibliographic codes such as eng or fre. Copy the user clause that establishes
  how the language applies, including words that make it optional. Omit this
  field if the language refers to the question, the answer, or author nationality.
  Keep separate study population, design, and subject requirements in eligibility.
- journal_metric_comparison: {user_quote, year} when the user asks to rank or
  filter papers by journal impact factor. Record this retrieval need even
  before the first candidate paper is found. Supply the requested JIF year
  or "latest". A paper publication year is separate from its JIF year.
  For an explicit IF order, also set order and order_user_quote in journal_impact,
  including when the user asks for a cutoff and a sort together.
  For display alone, omit the cutoff in journal_impact.
- questions: [{question, user_quote}] for facts or fields to extract.
- requirements: [{requirement, user_quote, status}] for deliverable instructions
  such as the number of papers, representative examples, or report format.
  Use status explicit or ambiguous.
- publication_years: For a rolling number of years, use {rolling_years, user_quote}.
  The tool calculates the dates. For calendar years use {start, end, user_quote}.
  For exact dates use {start_date, end_date, user_quote} with inclusive YYYY-MM-DD bounds.
  Put publication limits only here or in report_publication_years.
- report_publication_years: same fields if report dates differ from search dates.
Use the search tool's own concepts argument for synonyms. Keep report fields
out of the database query unless useful search terms."""


def validate_task_plan(query, value):
    """Keep structured tool arguments backed by the user's wording."""
    result = {}
    for key, field in (("requirements", "requirement"), ("questions", "question"),
                       ("eligibility", "criterion")):
        records = value.get(key)
        if isinstance(records, list):
            grounded = [entry for item in records if (entry := _grounded(item, query))
                        and isinstance(entry.get(field), str) and entry[field].strip()]
            if key == "eligibility":
                # The journal metric tool owns the cutoff. A scientific
                # criterion may still arrive with a proposed metric limit;
                # retain the user's literal requirement if the value is new.
                for i, entry in enumerate(grounded):
                    criterion = normalize("NFKC", entry[field])
                    if not re.search(r"(?<![A-Za-z0-9])(?:JIF|IF)(?![A-Za-z0-9])"
                                     r"|(?i:impact\s+factor)|影响因子", criterion):
                        continue
                    quote = entry["user_quote"]
                    claimed = set(re.findall(r"\d+(?:\.\d+)?", criterion))
                    stated = set(re.findall(r"\d+(?:\.\d+)?", normalize("NFKC", quote)))
                    if claimed - stated:
                        grounded[i] = {**entry, field: quote}
            if grounded:
                result[key] = grounded
    for key in ("publication_years", "report_publication_years"):
        if years := _grounded(value.get(key), query):
            start, end = years.get("start"), years.get("end")
            lower = upper = None
            rolling = years.get("rolling_years")
            if type(rolling) is int and rolling > 0:
                today = datetime.now(UTC).date()
                first_year = today.year - rolling
                if first_year >= 1000:
                    day = min(today.day, monthrange(first_year, today.month)[1])
                    start, end = first_year, today.year
                    lower, upper = today.replace(year=start, day=day), today
            if lower is None:
                try:
                    lower = date.fromisoformat(years.get("start_date", ""))
                    upper = date.fromisoformat(years.get("end_date", ""))
                except (TypeError, ValueError):
                    pass
            if lower and upper and lower <= upper:
                start = lower.year if start is None else start
                end = upper.year if end is None else end
            if type(start) is int and type(end) is int and 1000 <= start <= end <= 9999:
                result[key] = {"start": start, "end": end, "user_quote": years["user_quote"]}
                if lower and upper and lower <= upper and (lower.year, upper.year) == (start, end):
                    result[key].update(start_date=lower.isoformat(), end_date=upper.isoformat())
    language = _grounded(value.get("publication_languages"), query)
    if language and language.get("mode") == "required":
        codes = language.get("codes")
        if isinstance(codes, list) and codes and all(
            isinstance(code, str) and len(code) == 3 and code.isascii() and code.isalpha() for code in codes
        ):
            codes = [code.lower() for code in codes]
            result["publication_languages"] = {
                "codes": list(dict.fromkeys(BIBLIOGRAPHIC_LANGUAGE_CODES.get(code, code) for code in codes)),
                "user_quote": language["user_quote"],
            }
    comparison = _grounded(value.get("journal_metric_comparison"), query)
    if comparison:
        year = str(comparison.get("year", "latest"))
        if year == "latest" or (year.isascii() and year.isdecimal() and len(year) == 4):
            result["journal_metric_comparison"] = {"user_quote": comparison["user_quote"], "year": year}
    native = value.get("native_search")
    if isinstance(native, dict) and native.get("engine") in {"pubmed", "europepmc"}:
        if isinstance(native.get("query"), str) and native["query"].strip() and native["query"] in query:
            result["native_search"] = native
    if any(concepts := clean_concepts(value.get("concepts"))):
        result["concepts"] = concepts
    return result


def _grounded(item, query):
    if not isinstance(item, dict):
        return None
    quote = item.get("user_quote")
    if not isinstance(quote, str) or not quote.strip():
        return None
    if quote in query:
        return item
    # Models sometimes omit PDF copy/paste spaces. Recover the literal span
    # from the input instead of losing the requirement along with those spaces.
    positions = [i for i, char in enumerate(query) if not char.isspace()]
    compact = "".join(query[i] for i in positions)
    needle = "".join(char for char in quote if not char.isspace())
    start = compact.find(needle)
    if start < 0 or compact.find(needle, start + 1) != -1:
        return None
    return {**item, "user_quote": query[positions[start]:positions[start + len(needle) - 1] + 1]}


def clean_concepts(groups):
    if not isinstance(groups, list):
        return []
    return [[term.strip() for term in group[:8] if isinstance(term, str)
             and 0 < len(term.strip()) <= 160] for group in groups[:8] if isinstance(group, list)]


def describe_plan(plan, *, include_questions=True):
    constraints = {key: value for key, value in plan.items() if key != "questions"}
    parts = []
    if constraints:
        parts.append("Research plan interpreted from the user request:\n" +
                     json.dumps(constraints, ensure_ascii=False))
    if include_questions and plan.get("questions"):
        parts.append("Questions proposed during research. Check their scope against the original request:\n" +
                     json.dumps(plan["questions"], ensure_ascii=False))
    return "\n".join(parts)


class DatabaseSearch(str):
    """A compiled query explicitly associated with its target syntax."""

    def __new__(cls, value, engine):
        self = super().__new__(cls, value)
        self.engine = engine
        return self


def compile_search(engine, query, concepts, plan, native_query=False):
    if engine not in {"pubmed", "europepmc"}:
        return query
    plan = plan or {}
    native = plan.get("native_search")
    if native and native["engine"] == engine and (not query or query == native["query"]):
        return DatabaseSearch(native["query"], engine)
    years = plan.get("publication_years")
    date_clause = ""
    if years:
        start, end = years["start"], years["end"]
        lower = years.get("start_date", f"{start}-01-01")
        upper = years.get("end_date", f"{end}-12-31")
        if engine == "europepmc":
            date_clause = f"FIRST_PDATE:[{lower} TO {upper}]"
        elif years.get("start_date"):
            date_clause = f'{lower.replace("-", "/")}[dp]:{upper.replace("-", "/")}[dp]'
        else:
            date_clause = f"{start}[dp]:{end}[dp]"
    if codes := plan.get("publication_languages", {}).get("codes"):
        languages = [f"{code}[la]" if engine == "pubmed" else f"LANG:{code}" for code in codes]
        language_clause = languages[0] if len(languages) == 1 else "(" + " OR ".join(languages) + ")"
    else:
        language_clause = ""
    if native_query:
        # Keep the model's Boolean expression intact when applying independent
        # user-grounded conditions to the whole expression.
        clauses = [clause for clause in (date_clause, language_clause) if clause]
        return DatabaseSearch(" AND ".join([f"({query})", *clauses]) if clauses and query else query, engine)
    groups = clean_concepts(concepts) or (list(plan.get("concepts", [])) if not query else [])
    if not any(groups):
        if engine == "pubmed" and query and not query.strip().isdecimal() and (pmid := extract_pmid(query)):
            clauses = [clause for clause in (date_clause, language_clause) if clause]
            return DatabaseSearch(" AND ".join([f"{pmid}[pmid]", *clauses]), engine)
        raw_date_clause = date_clause if date_clause and (
            engine == "europepmc" or years.get("start_date") or language_clause
        ) else ""
        clauses = [clause for clause in (raw_date_clause, language_clause) if clause]
        return DatabaseSearch(" AND ".join([f"({query})", *clauses]), engine) if clauses and query else query
    tag = "[Title/Abstract]" if engine == "pubmed" else ""
    clauses = []
    for group in groups:
        terms = []
        for term in group:
            term = term.replace('"', " ").strip()
            if not term:
                continue
            pmid = extract_pmid(term) if engine == "pubmed" and not term.isdecimal() else None
            terms.append(f"{pmid}[pmid]" if pmid else f'"{term}"{tag}')
        if terms:
            clauses.append("(" + " OR ".join(terms) + ")")
    if clauses and date_clause:
        clauses.append(date_clause)
    if clauses and language_clause:
        clauses.append(language_clause)
    return DatabaseSearch(" AND ".join(clauses), engine) if clauses else query


@contextmanager
def search_scope(collector):
    token = ACTIVE_PLAN.set(collector)
    try:
        yield
    finally:
        ACTIVE_PLAN.reset(token)
