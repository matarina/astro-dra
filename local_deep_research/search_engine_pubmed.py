import os
import re
from typing import Any, Dict, List, Optional, Tuple

from defusedxml import ElementTree as ET

from langchain_core.language_models import BaseLLM

from ...constants import SNIPPET_LENGTH_LONG
from ...security.safe_requests import safe_get
from ...security.secure_logging import logger
from ..rate_limiting import RateLimitError
from ..search_engine_base import BaseSearchEngine, Exposure, Sensitivity
from research_verify.retrieval import database_search, service_get, xml_text
from research_verify.source_relations import pubmed_relations


# PubMed may discard the topical terms and still return hits for filters.
_PUBMED_DATE = r'"?\d{4}(?:/\d{1,2}){0,2}"?'
_PUBMED_DATE_FIELD = r'\[(?:dp|pdat|edat|crdt|mhda|lr|Date - (?:Publication|Create|Entry|MeSH|Modification))\]'
_PUBMED_FILTER_TERM = re.compile(
    r'(?:"[^"]+"|[a-z]+)\s*\[(?:la|language)\]'
    rf'|(?:{_PUBMED_DATE}\s*(?:{_PUBMED_DATE_FIELD})?\s*:\s*)?'
    rf'{_PUBMED_DATE}\s*{_PUBMED_DATE_FIELD}', re.I,
)
_PUBMED_BARE_YEAR = re.compile(r'(?<![\w/.])(?:"\d{4}"|\d{4})\s*\[All Fields\]', re.I)
_PUBMED_QUERY_TOKEN = re.compile(r'"[^"]*"|\[[^\]]*\]|[()]|[^\s()"\[\]]+')


def _pubmed_interpretation(query, result):
    translated = str(result.get("querytranslation") or "").strip()
    messages = [str(item) for name in ("errorlist", "warninglist")
                for values in (result.get(name) or {}).values() for item in values if item]
    residual, filters = _PUBMED_FILTER_TERM.subn(" ", translated)
    residual = _PUBMED_BARE_YEAR.sub(" ", residual)
    metadata_only = filters and re.fullmatch(r"(?:[\s()]|\b(?:AND|OR|NOT)\b)*", residual, re.I)
    lost_topic = False
    if metadata_only:
        submitted = _PUBMED_FILTER_TERM.sub(" @ ", query)
        submitted = _PUBMED_BARE_YEAR.sub(" @ ", submitted)
        # Evaluate whether the submitted expression has a branch that can
        # match on filters alone. PubMed evaluates operators left to right.
        groups = []
        can_match_filters = None
        operator = "AND"
        tokens = _PUBMED_QUERY_TOKEN.findall(submitted)
        for index, token in enumerate(tokens):
            if token in {"AND", "OR", "NOT"}:
                operator = token
                continue
            if token == "(":
                groups.append((can_match_filters, operator))
                can_match_filters, operator = None, "AND"
                continue
            if token == ")":
                if not groups:
                    break
                value = can_match_filters
                can_match_filters, operator = groups.pop()
            elif token.startswith("["):
                continue
            else:
                literal = token.strip('"')
                untagged = index + 1 == len(tokens) or not tokens[index + 1].startswith("[")
                value = token == "@" or (untagged and len(literal) == 4 and literal.isdecimal())
            if can_match_filters is None:
                can_match_filters = value
            elif operator == "AND":
                can_match_filters = can_match_filters and value
            elif operator == "OR":
                can_match_filters = can_match_filters or value
            # NOT already has a left-hand query and adds no positive term.
            operator = "AND"
        else:
            lost_topic = not groups and can_match_filters is False
    if not lost_topic and not messages:
        return "", False
    feedback = ""
    if translated:
        count = result.get("count", "unknown")
        feedback = f"PubMed executed: {translated[:1200]} (NCBI reported {count} records)."
    if messages:
        feedback += " PubMed messages: " + " | ".join(messages)[:600]
    if lost_topic:
        feedback += (" PubMed's executed query lost the required topic and kept only filters "
                     "or a bare year. These records were withheld. Retry with an indexed topic "
                     "or MeSH term and preserve the intended date and language filters.")
    return feedback.strip(), lost_topic


def _search_proxy_kwargs() -> dict:
    """Route PubMed traffic through the search proxy when configured."""
    proxy = (os.environ.get("LDR_SEARCH_PROXY_URL") or
             os.environ.get("LDR_SEARCH_HTTP_PROXY") or "").strip()
    return {"proxies": {"http": proxy, "https": proxy}} if proxy else {}


class PubMedSearchEngine(BaseSearchEngine):
    """
    PubMed search engine implementation with two-phase approach and adaptive search.
    Provides efficient access to biomedical literature while minimizing API usage.
    """

    # Mark as public search engine
    is_public = True
    egress_sensitivity = Sensitivity.NON_SENSITIVE
    egress_exposure = Exposure.EXPOSING
    # Scientific/medical search engine
    is_scientific = True
    is_lexical = True
    needs_llm_relevance_filter = True

    def __init__(
        self,
        max_results: int = 10,
        api_key: Optional[str] = None,
        days_limit: Optional[int] = None,
        get_abstracts: bool = True,
        get_full_text: bool = False,
        full_text_limit: int = 3,
        llm: Optional[BaseLLM] = None,
        max_filtered_results: Optional[int] = None,
        optimize_queries: bool = True,
        include_publication_type_in_context: bool = True,
        include_journal_in_context: bool = True,
        include_year_in_context: bool = True,
        include_authors_in_context: bool = False,
        include_full_date_in_context: bool = False,
        include_mesh_terms_in_context: bool = True,
        include_keywords_in_context: bool = True,
        include_doi_in_context: bool = False,
        include_pmid_in_context: bool = False,
        include_pmc_availability_in_context: bool = False,
        max_mesh_terms: int = 3,
        max_keywords: int = 3,
        include_citation_in_context: bool = False,
        include_language_in_context: bool = False,
        settings_snapshot: Optional[Dict[str, Any]] = None,
        programmatic_mode: bool = False,
        search_snippets_only: Optional[bool] = None,
    ):
        """
        Initialize the PubMed search engine.

        Args:
            max_results: Maximum number of search results
            api_key: NCBI API key for higher rate limits (optional)
            days_limit: Limit results to N days (optional)
            get_abstracts: Whether to fetch abstracts for all results
            get_full_text: Whether to fetch full text content (when available in PMC)
            full_text_limit: Max number of full-text articles to retrieve
            llm: Language model for relevance filtering
            max_filtered_results: Maximum number of results to keep after filtering
            optimize_queries: Whether to optimize natural language queries for PubMed
        """
        # Wire up the journal reputation filter as a preview filter so
        # results are scored against bundled OpenAlex/DOAJ/predatory data
        # before the (more expensive) LLM relevance pass.
        preview_filters = []
        journal_filter = self._create_journal_filter(
            "pubmed", llm, settings_snapshot
        )
        if journal_filter is not None:
            preview_filters.append(journal_filter)

        # Initialize the BaseSearchEngine with LLM, max_filtered_results, and max_results
        super().__init__(
            llm=llm,
            max_filtered_results=max_filtered_results,
            max_results=max_results,
            preview_filters=preview_filters,  # type: ignore[arg-type]
            settings_snapshot=settings_snapshot,
            programmatic_mode=programmatic_mode,
            search_snippets_only=(
                not (get_abstracts or get_full_text)
                if search_snippets_only is None else search_snippets_only
            ),
        )
        self.api_key = api_key
        self._article_xml_cache = None
        self.days_limit = days_limit
        self.get_abstracts = get_abstracts
        self.get_full_text = get_full_text
        self.full_text_limit = full_text_limit
        self.optimize_queries = optimize_queries
        self.include_publication_type_in_context = (
            include_publication_type_in_context
        )
        self.include_journal_in_context = include_journal_in_context
        self.include_year_in_context = include_year_in_context
        self.include_authors_in_context = include_authors_in_context
        self.include_full_date_in_context = include_full_date_in_context
        self.include_mesh_terms_in_context = include_mesh_terms_in_context
        self.include_keywords_in_context = include_keywords_in_context
        self.include_doi_in_context = include_doi_in_context
        self.include_pmid_in_context = include_pmid_in_context
        self.include_pmc_availability_in_context = (
            include_pmc_availability_in_context
        )
        self.max_mesh_terms = max_mesh_terms
        self.max_keywords = max_keywords
        self.include_citation_in_context = include_citation_in_context
        self.include_language_in_context = include_language_in_context

        # Base API URLs
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
        self.search_url = f"{self.base_url}/esearch.fcgi"
        self.summary_url = f"{self.base_url}/esummary.fcgi"
        self.fetch_url = f"{self.base_url}/efetch.fcgi"
        self.link_url = f"{self.base_url}/elink.fcgi"

        # PMC base URL for full text
        self.pmc_url = "https://www.ncbi.nlm.nih.gov/pmc/articles/"

    def _optimize_query_for_pubmed(self, query: str) -> str:
        """Rewrite a natural-language lookup using only PubMed query fields."""
        from research_verify.structured_output import object_reply
        from research_verify.task_plan import ACTIVE_PLAN, DatabaseSearch, compile_search, validate_task_plan

        if not self.llm or not self.optimize_queries or (
            isinstance(query, DatabaseSearch) and query.engine == "pubmed"
        ):
            return query
        prompt = """Rewrite the topic for PubMed. Return only a JSON object
with concepts as groups of synonymous search terms. Include publication_years
with integer start, end, and exact user_quote only if the topic specifies
publication dates.

Topic:
""" + query
        try:
            plan = validate_task_plan(query, object_reply(self.llm.invoke(prompt)))
        except Exception:
            plan = {}
        collector = ACTIVE_PLAN.get()
        if collector is not None and collector.task_plan.get("publication_years"):
            plan.setdefault("publication_years", collector.task_plan["publication_years"])
        lookup = compile_search("pubmed", "", plan.get("concepts"), plan)
        return lookup or query

    def _adaptive_search(self, query: str) -> Tuple[List[str], str]:
        """Search within caller scope; an operator's days_limit still applies.

        Topic volume does not authorize an implicit recency constraint.
        """
        return self._search_pubmed(query), "requested_scope"

    def _search_pubmed(self, query: str) -> List[str]:
        """
        Search PubMed and return a list of article IDs.

        Args:
            query: The search query

        Returns:
            List of PubMed IDs matching the query
        """
        try:
            # Prepare search parameters
            params = {
                "db": "pubmed",
                "term": query,
                "retmode": "json",
                # Cap PMIDs fetched per query so a large user-supplied
                # max_results can't trigger an unbounded esearch/efetch load.
                "retmax": min(self.max_results, 100),
                "usehistory": "y",
            }

            # Add API key if available
            if self.api_key:
                params["api_key"] = self.api_key
                logger.debug("Using PubMed API key for higher rate limits")
            else:
                logger.debug("No PubMed API key - using default rate limits")

            # Add date restriction if specified
            if self.days_limit:
                params["reldate"] = self.days_limit
                params["datetype"] = "pdat"  # Publication date
                logger.debug(f"Limiting results to last {self.days_limit} days")

            logger.debug(
                f"PubMed search query: '{query}' with max_results={self.max_results}"
            )

            with database_search("pubmed", self.search_url, params) as (cached, confirm_zero):
                if cached:
                    return []
                self._last_wait_time = self.rate_tracker.apply_rate_limit(self.engine_type)
                response = service_get(self.search_url, service="ncbi_eutils",
                                       interval=0.11 if self.api_key else 0.35, get=safe_get,
                                       params=params, **_search_proxy_kwargs())
                data = response.json()
                result = data["esearchresult"]
                self.pubmed_query_feedback, withhold = _pubmed_interpretation(query, result)
                if withhold:
                    logger.warning(self.pubmed_query_feedback)
                    return []
                id_list: list[str] = result["idlist"]
                total_count = result.get("count", "unknown")
                if (200 <= response.status_code < 300 and id_list == [] and str(total_count) == "0"
                        and not data.get("error") and not result.get("errorlist")):
                    confirm_zero()

            logger.info(
                f"PubMed search for '{query}' found {len(id_list)} results (total available: {total_count})"
            )
            if len(id_list) > 0:
                logger.debug(f"First 5 PMIDs: {id_list[:5]}")
            return id_list

        except Exception as e:
            safe_msg = self._scrub_error(e)
            logger.warning(
                f"Error searching PubMed for query '{query}' ({type(e).__name__}): {safe_msg}"
            )
            return []

    def _get_article_summaries(
        self, id_list: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Get summaries for a list of PubMed article IDs.

        Args:
            id_list: List of PubMed IDs

        Returns:
            List of article summary dictionaries
        """
        from research_verify.record_identity import make_record_provenance
        if not id_list:
            logger.debug("Empty ID list provided to _get_article_summaries")
            return []

        logger.debug(f"Fetching summaries for {len(id_list)} PubMed articles")

        try:
            # Prepare parameters
            params = {
                "db": "pubmed",
                "id": ",".join(id_list),
                "retmode": "json",
                "rettype": "summary",
            }

            # Add API key if available
            if self.api_key:
                params["api_key"] = self.api_key

            self._last_wait_time = self.rate_tracker.apply_rate_limit(
                self.engine_type
            )
            logger.debug(
                f"Applied rate limit wait: {self._last_wait_time:.2f}s"
            )

            # Execute request
            logger.debug(f"Requesting summaries from: {self.summary_url}")
            response = safe_get(self.summary_url, params=params, **_search_proxy_kwargs())
            response.raise_for_status()
            logger.debug(f"Summary API response status: {response.status_code}")

            # Parse response
            data = response.json()
            logger.debug(
                f"PubMed API returned data for {len(id_list)} requested IDs"
            )
            summaries = []

            for pmid in id_list:
                if pmid in data["result"]:
                    article = data["result"][pmid]
                    logger.debug(
                        f"Processing article {pmid}: {article.get('title', 'NO TITLE')[:50]}"
                    )

                    # Extract authors (if available)
                    authors = []
                    if "authors" in article:
                        authors = [
                            author["name"] for author in article["authors"]
                        ]

                    # Extract DOI from articleids if not in main field
                    doi = article.get("doi", "")
                    if not doi and "articleids" in article:
                        for aid in article["articleids"]:
                            if aid.get("idtype") == "doi":
                                doi = aid.get("value", "")
                                break

                    # Create summary dictionary with all available fields
                    summary = {
                        "id": pmid,
                        "title": article.get("title", ""),
                        "pubdate": article.get("pubdate", ""),
                        "epubdate": article.get("epubdate", ""),
                        "source": article.get("source", ""),
                        "authors": authors,
                        "lastauthor": article.get("lastauthor", ""),
                        "journal": article.get("fulljournalname", ""),
                        "volume": article.get("volume", ""),
                        "issue": article.get("issue", ""),
                        "pages": article.get("pages", ""),
                        "doi": doi,
                        "issn": article.get("issn", ""),
                        "essn": article.get("essn", ""),
                        "pubtype": article.get(
                            "pubtype", []
                        ),  # Publication types from esummary
                        "recordstatus": article.get("recordstatus", ""),
                        "lang": article.get("lang", []),
                        "pmcrefcount": article.get("pmcrefcount", None),
                        "link": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                        "record_provenance": make_record_provenance("pubmed", article),
                    }

                    summaries.append(summary)
                else:
                    logger.warning(
                        f"PMID {pmid} not found in PubMed API response"
                    )

            return summaries

        except Exception as e:
            error_msg = str(e)
            safe_msg = self._scrub_error(error_msg)
            logger.warning(
                f"Error getting article summaries for {len(id_list)} articles ({type(e).__name__}): {safe_msg}"
            )

            # Check for rate limiting patterns
            if (
                "429" in error_msg
                or "too many requests" in error_msg.lower()
                or "rate limit" in error_msg.lower()
                or "service unavailable" in error_msg.lower()
                or "503" in error_msg
                or "403" in error_msg
            ):
                # `from None` suppresses the implicit __context__ chain:
                # the original exception still carries the raw message, so
                # a full traceback render (chain=True) would re-leak the
                # secret that safe_msg just scrubbed.
                raise RateLimitError(
                    f"PubMed rate limit hit: {safe_msg}"
                ) from None

            return []

    def _fetch_article_xml(self, id_list: List[str]):
        """Share the most recent successful XML batch across record readers."""
        ids = tuple(id_list)
        cached = getattr(self, "_article_xml_cache", None)
        if cached is not None and cached[0] == ids:
            return cached[1]

        params = {"db": "pubmed", "id": ",".join(ids), "retmode": "xml"}
        if self.api_key:
            params["api_key"] = self.api_key
        self._last_wait_time = self.rate_tracker.apply_rate_limit(self.engine_type)
        response = safe_get(self.fetch_url, params=params, **_search_proxy_kwargs())
        response.raise_for_status()
        root = ET.fromstring(response.text)
        self._article_xml_cache = (ids, root)
        return root

    def _get_article_abstracts(self, id_list: List[str]) -> Dict[str, str]:
        """
        Get abstracts for a list of PubMed article IDs.

        Args:
            id_list: List of PubMed IDs

        Returns:
            Dictionary mapping PubMed IDs to their abstracts
        """
        if not id_list:
            logger.debug("Empty ID list provided to _get_article_abstracts")
            return {}

        logger.debug(f"Fetching abstracts for {len(id_list)} PubMed articles")

        try:
            root = self._fetch_article_xml(id_list)
            logger.debug(
                f"Parsing abstracts from XML for {len(id_list)} articles"
            )

            # Extract abstracts
            abstracts = {}

            for article in root.findall(".//PubmedArticle"):
                pmid_elem = article.find("./MedlineCitation/PMID")
                pmid = pmid_elem.text if pmid_elem is not None else None

                if pmid is None:
                    continue

                # Read the primary abstract once, preserving inline text and
                # tails. Element.text alone stops at the first nested tag;
                # pre-seeding it also duplicated the first section below.
                # OtherAbstract translations remain distinct from this text.
                abstract_parts = []
                abstract_sections = article.findall(
                    "./MedlineCitation/Article/Abstract/AbstractText"
                )
                if len(abstract_sections) > 1:
                    logger.debug(
                        f"Article {pmid} has {len(abstract_sections)} abstract sections"
                    )

                for section in abstract_sections:
                    # Get section label if it exists
                    label = section.get("Label")
                    section_text = xml_text(section).strip()
                    if section_text:
                        abstract_parts.append(
                            f"{label}: {section_text}" if label else section_text
                        )
                abstract_text = "\n\n".join(abstract_parts)

                # Store in dictionary
                if pmid and abstract_text:
                    abstracts[pmid] = abstract_text
                    logger.debug(
                        f"Abstract for {pmid}: {len(abstract_text)} chars"
                    )
                elif pmid:
                    logger.warning(f"No abstract found for PMID {pmid}")

            logger.info(
                f"Successfully retrieved {len(abstracts)} abstracts out of {len(id_list)} requested"
            )
            return abstracts

        except Exception as e:
            safe_msg = self._scrub_error(e)
            logger.warning(
                f"Error getting article abstracts for {len(id_list)} articles ({type(e).__name__}): {safe_msg}"
            )
            return {}

    def _get_article_detailed_metadata(
        self, id_list: List[str]
    ) -> Dict[str, Dict[str, Any]]:
        """
        Get detailed metadata for PubMed articles including publication types,
        MeSH terms, keywords, and affiliations.

        Args:
            id_list: List of PubMed IDs

        Returns:
            Dictionary mapping PubMed IDs to their detailed metadata
        """
        if not id_list:
            return {}

        try:
            root = self._fetch_article_xml(id_list)

            metadata = {}

            for article in root.findall(".//PubmedArticle"):
                pmid_elem = article.find("./MedlineCitation/PMID")
                pmid = pmid_elem.text if pmid_elem is not None else None

                if pmid is None:
                    continue

                article_metadata: Dict[str, Any] = {}
                if relations := pubmed_relations(article):
                    article_metadata["related_articles"] = relations

                # Extract publication types
                pub_types = []
                for pub_type in article.findall(".//PublicationType"):
                    if pub_type.text:
                        pub_types.append(pub_type.text)
                if pub_types:
                    article_metadata["publication_types"] = pub_types

                # Extract MeSH terms
                mesh_terms = []
                for mesh in article.findall(".//MeshHeading"):
                    descriptor = mesh.find(".//DescriptorName")
                    if descriptor is not None and descriptor.text:
                        mesh_terms.append(descriptor.text)
                if mesh_terms:
                    article_metadata["mesh_terms"] = mesh_terms

                # Extract keywords
                keywords = []
                for keyword in article.findall(".//Keyword"):
                    if keyword.text:
                        keywords.append(keyword.text)
                if keywords:
                    article_metadata["keywords"] = keywords

                # Use this article's author list, retaining associations as supplied.
                affiliations = []
                authors_by_affiliation = {}
                for author in article.findall("./MedlineCitation/Article/AuthorList/Author"):
                    name = author.findtext("CollectiveName") or " ".join(filter(None, (
                        author.findtext("LastName"), author.findtext("Initials") or author.findtext("ForeName"))))
                    for node in author.findall("AffiliationInfo/Affiliation"):
                        affiliation = "".join(node.itertext()).strip()
                        if affiliation:
                            if affiliation not in affiliations:
                                affiliations.append(affiliation)
                            if name:
                                group = authors_by_affiliation.setdefault(affiliation, [])
                                if name not in group:
                                    group.append(name)
                if affiliations:
                    article_metadata["affiliations"] = affiliations
                if authors_by_affiliation:
                    article_metadata["authors_by_affiliation"] = authors_by_affiliation

                # Extract grant information
                grants = []
                for grant in article.findall(".//Grant"):
                    grant_info = {}
                    grant_id = grant.find(".//GrantID")
                    if grant_id is not None and grant_id.text:
                        grant_info["id"] = grant_id.text
                    agency = grant.find(".//Agency")
                    if agency is not None and agency.text:
                        grant_info["agency"] = agency.text
                    if grant_info:
                        grants.append(grant_info)
                if grants:
                    article_metadata["grants"] = grants

                # Check for free full text in PMC
                pmc_elem = article.find("./PubmedData/ArticleIdList/ArticleId[@IdType='pmc']")
                if pmc_elem is not None:
                    article_metadata["has_free_full_text"] = True
                    article_metadata["pmc_id"] = pmc_elem.text

                # Extract conflict of interest statement
                coi_elem = article.find(".//CoiStatement")
                if coi_elem is not None and coi_elem.text:
                    article_metadata["conflict_of_interest"] = coi_elem.text

                metadata[pmid] = article_metadata

            return metadata

        except Exception as e:
            safe_msg = self._scrub_error(e)
            logger.warning(
                f"Error getting detailed article metadata ({type(e).__name__}): {safe_msg}"
            )
            return {}

    def _create_enriched_content(
        self, result: Dict[str, Any], base_content: str
    ) -> str:
        """
        Create enriched content by adding relevant metadata context to help the LLM.

        Args:
            result: The result dictionary with metadata
            base_content: The base content (abstract or full text)

        Returns:
            Enriched content string with metadata context
        """
        enriched_parts = []

        # Add study type information
        if "publication_types" in result:
            pub_types = result["publication_types"]
            # Filter for significant types
            significant_types = [
                pt
                for pt in pub_types
                if any(
                    key in pt.lower()
                    for key in [
                        "clinical trial",
                        "randomized",
                        "meta-analysis",
                        "systematic review",
                        "case report",
                        "guideline",
                        "comparative study",
                        "multicenter",
                    ]
                )
            ]
            if significant_types:
                enriched_parts.append(
                    f"[Study Type: {', '.join(significant_types)}]"
                )

        # Add the main content
        enriched_parts.append(base_content)

        # Add metadata footer
        metadata_footer = []

        # Add ALL MeSH terms
        if "mesh_terms" in result and len(result["mesh_terms"]) > 0:
            metadata_footer.append(
                f"Medical Topics (MeSH): {', '.join(result['mesh_terms'])}"
            )

        # Add ALL keywords
        if "keywords" in result and len(result["keywords"]) > 0:
            metadata_footer.append(f"Keywords: {', '.join(result['keywords'])}")

        # Add ALL affiliations
        if "affiliations" in result and len(result["affiliations"]) > 0:
            if len(result["affiliations"]) == 1:
                metadata_footer.append(
                    f"Institution: {result['affiliations'][0]}"
                )
            else:
                affiliations_text = "\n  - " + "\n  - ".join(
                    result["affiliations"]
                )
                metadata_footer.append(f"Institutions:{affiliations_text}")

        # Add ALL funding information with full details
        if "grants" in result and len(result["grants"]) > 0:
            grant_details = []
            for grant in result["grants"]:
                grant_text = []
                if "agency" in grant:
                    grant_text.append(grant["agency"])
                if "id" in grant:
                    grant_text.append(f"(Grant ID: {grant['id']})")
                if grant_text:
                    grant_details.append(" ".join(grant_text))
            if grant_details:
                if len(grant_details) == 1:
                    metadata_footer.append(f"Funded by: {grant_details[0]}")
                else:
                    funding_text = "\n  - " + "\n  - ".join(grant_details)
                    metadata_footer.append(f"Funding Sources:{funding_text}")

        # Add FULL conflict of interest statement
        if "conflict_of_interest" in result:
            coi_text = result["conflict_of_interest"]
            if coi_text:
                # Still skip trivial "no conflict" statements to reduce noise
                if not any(
                    phrase in coi_text.lower()
                    for phrase in [
                        "no conflict",
                        "no competing",
                        "nothing to disclose",
                        "none declared",
                        "authors declare no",
                    ]
                ):
                    metadata_footer.append(f"Conflict of Interest: {coi_text}")
                elif (
                    "but" in coi_text.lower()
                    or "except" in coi_text.lower()
                    or "however" in coi_text.lower()
                ):
                    # Include if there's a "no conflict BUT..." type statement
                    metadata_footer.append(f"Conflict of Interest: {coi_text}")

        # Combine everything
        if metadata_footer:
            enriched_parts.append("\n---\nStudy Metadata:")
            enriched_parts.extend(metadata_footer)

        return "\n".join(enriched_parts)

    def _find_pmc_ids(self, pmid_list: List[str]) -> Dict[str, str]:
        """
        Find PMC IDs for the given PubMed IDs (for full-text access).

        Args:
            pmid_list: List of PubMed IDs

        Returns:
            Dictionary mapping PubMed IDs to their PMC IDs (if available)
        """
        if not pmid_list or not self.get_full_text:
            return {}

        try:
            # Prepare parameters
            params = {
                "dbfrom": "pubmed",
                "db": "pmc",
                "linkname": "pubmed_pmc",
                # Repeated id parameters request a separate linkset per PMID.
                "id": pmid_list,
                "retmode": "json",
            }

            # Add API key if available
            if self.api_key:
                params["api_key"] = self.api_key

            self._last_wait_time = self.rate_tracker.apply_rate_limit(
                self.engine_type
            )

            # Execute request
            response = safe_get(self.link_url, params=params, **_search_proxy_kwargs())
            response.raise_for_status()

            # Parse response
            data = response.json()

            # Map PubMed IDs to PMC IDs
            pmid_to_pmcid = {}

            for linkset in data.get("linksets", []):
                linked_from = linkset.get("ids") or []
                if len(linked_from) != 1 or str(linked_from[0]) not in pmid_list:
                    continue
                pmid = str(linked_from[0])

                for link in linkset.get("linksetdbs", []):
                    if link.get("linkname") == "pubmed_pmc":
                        pmcids = link.get("links", [])
                        if len(pmcids) == 1 and str(pmcids[0]).isdigit():
                            pmid_to_pmcid[pmid] = f"PMC{pmcids[0]}"

            logger.info(
                f"Found {len(pmid_to_pmcid)} PMC IDs for full-text access"
            )
            return pmid_to_pmcid

        except Exception as e:
            safe_msg = self._scrub_error(e)
            logger.warning(
                f"Error finding PMC IDs ({type(e).__name__}): {safe_msg}"
            )
            return {}

    def _get_pmc_full_text(self, pmcid: str, *, pmid=None, doi=None) -> str:
        """
        Get full text for a PMC article.

        Args:
            pmcid: PMC ID of the article

        Returns:
            Full text content or empty string if not available
        """
        try:
            # Prepare parameters
            params = {
                "db": "pmc",
                "id": pmcid,
                "retmode": "xml",
                "rettype": "full",
            }

            # Add API key if available
            if self.api_key:
                params["api_key"] = self.api_key

            self._last_wait_time = self.rate_tracker.apply_rate_limit(
                self.engine_type
            )

            # Execute request
            response = safe_get(self.fetch_url, params=params, **_search_proxy_kwargs())
            response.raise_for_status()

            from research_verify.pmc_identity import article_text
            return article_text(response.text, {"pmcid": pmcid, "doi": doi},
                                pmid, require_body=True) or ""

        except Exception as e:
            safe_msg = self._scrub_error(e)
            logger.warning(
                f"Error getting PMC full text ({type(e).__name__}): {safe_msg}"
            )
            return ""

    def _get_previews(self, query: str) -> List[Dict[str, Any]]:
        """
        Get preview information for PubMed articles.

        Args:
            query: The search query

        Returns:
            List of preview dictionaries
        """
        logger.info(f"Getting PubMed previews for query: {query}")

        # Optimize the query for PubMed if LLM is available
        self.pubmed_query_feedback = ""
        optimized_query = self._optimize_query_for_pubmed(query)

        # Perform adaptive search
        pmid_list, strategy = self._adaptive_search(optimized_query)

        if not pmid_list:
            return []

        # Get article summaries
        logger.debug(f"Fetching article summaries for {len(pmid_list)} PMIDs")
        summaries = self._get_article_summaries(pmid_list)
        logger.debug(f"Retrieved {len(summaries)} summaries")

        # ALWAYS fetch abstracts for snippet-only mode to provide context for LLM
        logger.debug(
            f"Fetching abstracts for {len(pmid_list)} articles for snippet enrichment"
        )
        abstracts = self._get_article_abstracts(pmid_list)
        logger.debug(f"Retrieved {len(abstracts)} abstracts")

        # Format as previews
        previews = []
        for summary in summaries:
            # Build snippet from individual metadata preferences
            snippet_parts = []

            # Check for publication type from esummary (earlier than detailed metadata)
            pub_type_prefix = ""
            if self.include_publication_type_in_context and summary.get(
                "pubtype"
            ):
                # Use first publication type from esummary
                pub_type_prefix = f"[{summary['pubtype'][0]}] "

            # Add authors if enabled
            if self.include_authors_in_context and summary.get("authors"):
                authors_text = ", ".join(summary.get("authors", []))
                if len(authors_text) > 100:
                    # Truncate long author lists
                    authors_text = authors_text[:97] + "..."
                snippet_parts.append(authors_text)

            # Add journal if enabled
            if self.include_journal_in_context and summary.get("journal"):
                snippet_parts.append(summary["journal"])

            # Add date (full or year only)
            if summary.get("pubdate"):
                if self.include_full_date_in_context:
                    snippet_parts.append(summary["pubdate"])
                elif (
                    self.include_year_in_context
                    and len(summary["pubdate"]) >= 4
                ):
                    snippet_parts.append(summary["pubdate"][:4])

            # Add citation details if enabled
            if self.include_citation_in_context:
                citation_parts = []
                if summary.get("volume"):
                    citation_parts.append(f"Vol {summary['volume']}")
                if summary.get("issue"):
                    citation_parts.append(f"Issue {summary['issue']}")
                if summary.get("pages"):
                    citation_parts.append(f"pp {summary['pages']}")
                if citation_parts:
                    snippet_parts.append(f"({', '.join(citation_parts)})")

            # Join snippet parts or provide default
            if snippet_parts:
                # Use different separators based on what's included
                if self.include_authors_in_context:
                    snippet = ". ".join(
                        snippet_parts
                    )  # Authors need period separator
                else:
                    snippet = " - ".join(
                        snippet_parts
                    )  # Journal and year use dash
            else:
                snippet = "PubMed record"

            # Add publication type prefix
            snippet = pub_type_prefix + snippet

            # Add language indicator if not English
            if self.include_language_in_context and summary.get("lang"):
                langs = summary["lang"]
                if langs and langs[0] != "eng" and langs[0]:
                    snippet = f"{snippet} [{langs[0].upper()}]"

            # Add identifiers if enabled
            identifier_parts = []
            if self.include_pmid_in_context and summary.get("id"):
                identifier_parts.append(f"PMID: {summary['id']}")
            if self.include_doi_in_context and summary.get("doi"):
                identifier_parts.append(f"DOI: {summary['doi']}")

            if identifier_parts:
                snippet = f"{snippet} | {' | '.join(identifier_parts)}"

            # ALWAYS include title and abstract in snippet for LLM analysis
            pmid = summary["id"]
            title = summary["title"]
            abstract_text = abstracts.get(pmid, "")

            # Truncate abstract if too long
            if len(abstract_text) > 500:
                abstract_text = abstract_text[:497] + "..."

            # Build the enriched snippet with title and abstract
            if abstract_text:
                enriched_snippet = f"Title: {title}\n\nAbstract: {abstract_text}\n\nMetadata: {snippet}"
            else:
                enriched_snippet = f"Title: {title}\n\nMetadata: {snippet}"

            # Log the complete snippet for debugging
            logger.debug(f"Complete snippet for PMID {pmid}:")
            logger.debug(f"  Title: {title[:100]}...")
            logger.debug(f"  Abstract length: {len(abstract_text)} chars")
            logger.debug(f"  Metadata: {snippet}")
            logger.debug(
                f"  Full enriched snippet ({len(enriched_snippet)} chars): {enriched_snippet[:500]}..."
            )

            # Create preview with basic information
            preview = {
                "id": summary["id"],
                "title": summary["title"],
                "link": summary["link"],
                "snippet": enriched_snippet,  # Use enriched snippet with title and abstract
                # Keep the complete abstract separate from the truncated preview.
                "abstract": abstracts.get(pmid, ""),
                "authors": summary.get("authors", []),
                "journal": summary.get("journal", ""),
                # Alias for the journal reputation filter, which reads
                # `journal_ref` (the field name used by arXiv).
                # Use None (not empty string) to match other engines so the
                # filter treats missing journals consistently.
                "journal_ref": summary.get("journal") or None,
                # Forward the print / linking ISSN so the reputation
                # filter's Tier 2/3 lookups can key on it (faster and
                # more reliable than fuzzy name matching). essn is the
                # electronic ISSN; retain both for a local JCR lookup.
                "issn": summary.get("issn") or summary.get("essn") or None,
                "eissn": summary.get("essn") or None,
                "pubdate": summary.get("pubdate", ""),
                "epubdate": summary.get("epubdate", ""),
                "doi": summary.get("doi", ""),
                "source": "PubMed",
                "_pmid": summary["id"],  # Store PMID for later use
                "_search_strategy": strategy,  # Store search strategy for analytics
                "publication_types": summary.get("pubtype") or [],
                "language": summary.get("lang") or [],
                "record_provenance": summary.get("record_provenance"),
            }

            previews.append(preview)

        logger.info(
            f"Found {len(previews)} PubMed previews using strategy: {strategy}"
        )
        if previews:
            logger.debug(
                f"Sample preview title: '{previews[0].get('title', 'NO TITLE')[:80]}...'"
            )
        return previews

    def _get_full_content(
        self, relevant_items: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Get full content for the relevant PubMed articles.
        Efficiently manages which content to retrieve (abstracts and/or full text).

        Args:
            relevant_items: List of relevant preview dictionaries

        Returns:
            List of result dictionaries with full content
        """
        logger.info(
            f"Getting content for {len(relevant_items)} PubMed articles"
        )

        # Collect all PMIDs for relevant items
        pmids = []
        for item in relevant_items:
            if "_pmid" in item:
                pmids.append(item["_pmid"])

        # Get abstracts if requested and PMIDs exist
        # In snippet-only mode, always get abstracts as they serve as snippets
        abstracts = {}
        if self.get_abstracts and pmids:
            abstracts = self._get_article_abstracts(pmids)

        # Get detailed metadata for all articles (publication types, MeSH terms, etc.)
        detailed_metadata = {}
        if pmids:
            detailed_metadata = self._get_article_detailed_metadata(pmids)

        # Find PMC IDs for full-text retrieval (if enabled and not in snippet-only mode)
        pmid_to_pmcid = {}
        if self.get_full_text and pmids:
            pmid_to_pmcid = {pmid: meta["pmc_id"] for pmid, meta in detailed_metadata.items()
                             if meta.get("pmc_id")}
            missing = [pmid for pmid in pmids if pmid not in pmid_to_pmcid]
            if missing:
                pmid_to_pmcid.update(self._find_pmc_ids(missing))

        # Add content to results
        results: List[Dict[str, Any]] = []
        for item in relevant_items:
            result = item.copy()
            pmid = item.get("_pmid", "")

            # Add detailed metadata if available
            if pmid in detailed_metadata:
                metadata = detailed_metadata[pmid]
                if relations := metadata.get("related_articles"):
                    result["related_articles"] = relations

                # Add publication types (e.g., "Clinical Trial", "Meta-Analysis")
                if "publication_types" in metadata:
                    result["publication_types"] = metadata["publication_types"]

                    # Add first publication type to snippet if enabled
                    if (
                        self.include_publication_type_in_context
                        and metadata["publication_types"]
                    ):
                        # Just take the first publication type as is
                        pub_type = metadata["publication_types"][0]
                        if "snippet" in result:
                            result["snippet"] = (
                                f"[{pub_type}] {result['snippet']}"
                            )

                # Add MeSH terms for medical categorization
                if "mesh_terms" in metadata:
                    result["mesh_terms"] = metadata["mesh_terms"]

                    # Add MeSH terms to snippet if enabled
                    if (
                        self.include_mesh_terms_in_context
                        and metadata["mesh_terms"]
                    ):
                        mesh_to_show = (
                            metadata["mesh_terms"][: self.max_mesh_terms]
                            if self.max_mesh_terms > 0
                            else metadata["mesh_terms"]
                        )
                        if mesh_to_show and "snippet" in result:
                            mesh_text = "MeSH: " + ", ".join(mesh_to_show)
                            result["snippet"] = (
                                f"{result['snippet']} | {mesh_text}"
                            )

                # Add keywords
                if "keywords" in metadata:
                    result["keywords"] = metadata["keywords"]

                    # Add keywords to snippet if enabled
                    if (
                        self.include_keywords_in_context
                        and metadata["keywords"]
                    ):
                        keywords_to_show = (
                            metadata["keywords"][: self.max_keywords]
                            if self.max_keywords > 0
                            else metadata["keywords"]
                        )
                        if keywords_to_show and "snippet" in result:
                            keywords_text = "Keywords: " + ", ".join(
                                keywords_to_show
                            )
                            result["snippet"] = (
                                f"{result['snippet']} | {keywords_text}"
                            )

                # Add affiliations
                if "affiliations" in metadata:
                    result["affiliations"] = metadata["affiliations"]
                if metadata.get("authors_by_affiliation"):
                    result["authors_by_affiliation"] = metadata["authors_by_affiliation"]

                # Add funding/grant information
                if "grants" in metadata:
                    result["grants"] = metadata["grants"]

                # Add conflict of interest statement
                if "conflict_of_interest" in metadata:
                    result["conflict_of_interest"] = metadata[
                        "conflict_of_interest"
                    ]

                # Add free full text availability
                if "has_free_full_text" in metadata:
                    result["has_free_full_text"] = metadata[
                        "has_free_full_text"
                    ]
                    if "pmc_id" in metadata:
                        result["pmc_id"] = metadata["pmc_id"]

                    # Add PMC availability to snippet if enabled
                    if (
                        self.include_pmc_availability_in_context
                        and metadata["has_free_full_text"]
                        and "snippet" in result
                    ):
                        result["snippet"] = (
                            f"{result['snippet']} | [Free Full Text]"
                        )

            # Add abstract if available
            if pmid in abstracts:
                result["abstract"] = abstracts[pmid]

                # Create enriched content with metadata context
                enriched_content = self._create_enriched_content(
                    result, abstracts[pmid]
                )

                # ALWAYS include title and abstract in snippet for LLM analysis
                # Build comprehensive snippet with title and abstract
                title = result.get("title", "")
                abstract_text = (
                    abstracts[pmid][:SNIPPET_LENGTH_LONG]
                    if len(abstracts[pmid]) > SNIPPET_LENGTH_LONG
                    else abstracts[pmid]
                )

                # Prepend title and abstract to the existing metadata snippet
                if "snippet" in result:
                    # Keep metadata snippet and add content
                    result["snippet"] = (
                        f"Title: {title}\n\nAbstract: {abstract_text}\n\nMetadata: {result['snippet']}"
                    )
                else:
                    # No metadata snippet, just title and abstract
                    result["snippet"] = (
                        f"Title: {title}\n\nAbstract: {abstract_text}"
                    )

                # Start with the acquired abstract even when a full-text link
                # exists. The body may be unavailable or exceed this call's limit.
                result["full_content"] = enriched_content
                result["content"] = enriched_content
                result["content_type"] = "abstract"

            # Add full text for a limited number of top articles
            if (
                pmid in pmid_to_pmcid
                and self.get_full_text
                and len(
                    [r for r in results if r.get("content_type") == "full_text"]
                )
                < self.full_text_limit
            ):
                # Get full text content
                pmcid = pmid_to_pmcid[pmid]
                full_text = self._get_pmc_full_text(pmcid, pmid=pmid, doi=result.get("doi"))

                if full_text:
                    enriched_full_text = self._create_enriched_content(
                        result, full_text
                    )
                    result["full_content"] = enriched_full_text
                    result["content"] = enriched_full_text
                    result["content_type"] = "full_text"
                    result["pmcid"] = pmcid

            # Remove temporary fields
            if "_pmid" in result:
                del result["_pmid"]
            if "_search_strategy" in result:
                del result["_search_strategy"]

            results.append(result)

        return results

    def search_by_author(
        self, author_name: str, max_results: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for articles by a specific author.

        Args:
            author_name: Name of the author
            max_results: Maximum number of results (defaults to self.max_results)

        Returns:
            List of articles by the author
        """
        original_max_results = self.max_results

        try:
            if max_results:
                self.max_results = max_results

            query = f"{author_name}[Author]"
            return self.run(query)

        finally:
            # Restore original value
            self.max_results = original_max_results

    def search_by_journal(
        self, journal_name: str, max_results: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for articles in a specific journal.

        Args:
            journal_name: Name of the journal
            max_results: Maximum number of results (defaults to self.max_results)

        Returns:
            List of articles from the journal
        """
        original_max_results = self.max_results

        try:
            if max_results:
                self.max_results = max_results

            query = f"{journal_name}[Journal]"
            return self.run(query)

        finally:
            # Restore original value
            self.max_results = original_max_results

    def search_recent(
        self, query: str, days: int = 30, max_results: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for recent articles matching the query.

        Args:
            query: The search query
            days: Number of days to look back
            max_results: Maximum number of results (defaults to self.max_results)

        Returns:
            List of recent articles matching the query
        """
        original_max_results = self.max_results
        original_days_limit = self.days_limit

        try:
            if max_results:
                self.max_results = max_results

            # Set days limit for this search
            self.days_limit = days

            return self.run(query)

        finally:
            # Restore original values
            self.max_results = original_max_results
            self.days_limit = original_days_limit

    def advanced_search(
        self, terms: Dict[str, str], max_results: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform an advanced search with field-specific terms.

        Args:
            terms: Dictionary mapping fields to search terms
                  Valid fields: Author, Journal, Title, MeSH, Affiliation, etc.
            max_results: Maximum number of results (defaults to self.max_results)

        Returns:
            List of articles matching the advanced query
        """
        original_max_results = self.max_results

        try:
            if max_results:
                self.max_results = max_results

            # Build advanced query string
            query_parts = []
            for field, term in terms.items():
                query_parts.append(f"{term}[{field}]")

            query = " AND ".join(query_parts)
            return self.run(query)

        finally:
            # Restore original value
            self.max_results = original_max_results
