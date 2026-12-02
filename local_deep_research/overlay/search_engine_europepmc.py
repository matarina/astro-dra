"""Europe PMC search: one core response for identity and abstract text."""
from typing import Any, Dict, List
import os

from research_verify.retrieval import (
    database_search,
    service_get,
)
from ..search_engine_base import BaseSearchEngine, Exposure, Sensitivity


def _search_proxy_kwargs() -> dict:
    """Use the operator-provided search proxy without changing LLM routing."""
    proxy = (os.environ.get("LDR_SEARCH_PROXY_URL") or
             os.environ.get("LDR_SEARCH_HTTP_PROXY") or "").strip()
    return {"proxies": {"http": proxy, "https": proxy}} if proxy else {}


class EuropePMCSearchEngine(BaseSearchEngine):
    is_public = True
    is_scientific = True
    is_lexical = True
    needs_llm_relevance_filter = True
    egress_sensitivity = Sensitivity.NON_SENSITIVE
    egress_exposure = Exposure.EXPOSING

    def __init__(self, max_results=12, llm=None, max_filtered_results=6,
                 settings_snapshot=None, programmatic_mode=False,
                 search_snippets_only=False):
        super().__init__(llm=llm, max_results=max_results,
                         max_filtered_results=max_filtered_results,
                         settings_snapshot=settings_snapshot,
                         programmatic_mode=programmatic_mode,
                         search_snippets_only=search_snippets_only)

    def _get_previews(self, query: str) -> List[Dict[str, Any]]:
        from research_verify.evidence_fetch import from_epmc

        endpoint = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
        params = {"query": query, "format": "json", "resultType": "core",
                  "pageSize": max(1, min(1000, int(self.max_results)))}
        with database_search("europepmc", endpoint, params) as (cached, confirm_zero):
            if cached:
                return []
            response = service_get(endpoint, service="europepmc", interval=0.35,
                                   params=params, **_search_proxy_kwargs())
            data = response.json()
            records = data.get("resultList", {}).get("result")
            if (200 <= response.status_code < 300 and data.get("hitCount") == 0
                    and records in (None, []) and not data.get("error")):
                confirm_zero()
                return []
        if not isinstance(records, list):
            raise ValueError("Europe PMC returned no valid result list")
        results = []
        for record in records:
            identifier, source = str(record.get("id") or ""), str(record.get("source") or "")
            if not identifier or not source:
                continue
            item = from_epmc(record)
            item.update(id=identifier, source="Europe PMC",
                        link=f"https://europepmc.org/article/{source}/{identifier}",
                        journal_ref=item["journal"] or None)
            if not item["abstract"]:
                item.pop("full_content")
                item.pop("content")
            results.append({**item, "_full_result": item})
        return results
