"""Bounded publication-version and disputed-evidence retrieval, without LLMs.

Only explicit publisher version links are followed. New versions get separate
source IDs and text; no DOI replacement or silent mixing of text versions.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET

import os
import time
from urllib.parse import quote, unquote, urljoin, urlsplit

from .retrieval import html_text, xml_text, academic_snippet, epmc_contributors, pace
from .pmc_identity import article_abstract, article_text
from .source_identity import identity_fields, identity_provenance, reconcile_identities, source_kind, url_identifiers
from .publisher_identity import nature_article_slug, normalized_pii, publisher_url_pii, source_piis
from .textutil import extract_doi, normalize_title, publication_date_bounds
from .source_relations import epmc_relations
from .record_identity import bind_record_provenance, make_record_provenance

# A challenge page that clears on its own is already retried by the render
# loop; the click attempt is a second call, so it needs its own budget. The
# budget also has to absorb Cloudflare's per-session throttle, which parks the
# page on a reloading interstitial for about half a minute.
CLICK_TIMEOUT = 240.0


# Cell routes its own full-text action through linkinghub and answers 403 on
# the cell.com page; ScienceDirect publishes the same article under the bare
# PII, where at least the rendered abstract view is reachable.
def sciencedirect_view(url):
    pii = publisher_url_pii(url)
    return f"https://www.sciencedirect.com/science/article/abs/pii/{pii}" if pii else None


def _preprint_server(source):
    # NLM journal titles may append a subtitle to the preprint server name.
    name = str(source.get('preprint_server') or source.get('journal') or '')
    server = name.partition(':')[0].strip().casefold()
    return server if server in {'biorxiv', 'medrxiv'} else ''


class EvidenceFetcher:
    def __init__(self, settings=None, *, get=None, seconds=30, requests=6, allow_browser=True,
                 browser_interactions=True):
        self.settings = settings or {}
        self.get = get
        self.allow_browser = allow_browser
        self.browser_interactions = browser_interactions
        self.seconds_left = seconds
        self.deadline = time.monotonic() + seconds
        self.events = []
        self.article_cache = {}
        self.publisher_byline = None
        self.archive_abstract = None
        self.resolved_record = None
        self.pubmed_summary = None
        self.remaining = requests
        self._read_until = None
        self._reserve_requests = 0
        self._context = self.settings.get('_egress_context')

    def permit(self, engine=None, url=None):
        if self.get is not None:  # Explicit transport injection for offline tests.
            return
        from local_deep_research.security.egress.policy import (
            context_from_snapshot, resolve_run_primary_engine, evaluate_engine, evaluate_url)
        if self._context is None:
            primary = resolve_run_primary_engine(self.settings)
            self._context = context_from_snapshot(self.settings,primary,
                username=self.settings.get('_username'))
        decision = (evaluate_engine(engine,self._context,settings_snapshot=self.settings) if engine else
                    evaluate_url(url,self._context))
        if not decision.allowed:
            raise PermissionError('Evidence retrieval denied: '+decision.reason)

    def read(self, url, *, params=None, limit=2_000_000, service=None, internal=False,
             request_seconds=5, classify_forbidden=False):
        return self.read_bytes(url,params=params,limit=limit,service=service,
                               internal=internal, request_seconds=request_seconds,
                               classify_forbidden=classify_forbidden).decode('utf-8',errors='replace')

    def read_bytes(self, url, *, params=None, limit=2_000_000, service=None, internal=False,
                   request_seconds=5, headers=None, classify_forbidden=False):
        """Preserve binary primary documents under the same policy and budgets."""
        if self.remaining <= self._reserve_requests or self.seconds_left <= 0:
            raise TimeoutError("Evidence retrieval budget exhausted")
        started = time.monotonic()
        self.deadline = started + self.seconds_left
        if self._read_until is not None:
            self.deadline = min(self.deadline, self._read_until)
            if started >= self.deadline:
                raise TimeoutError("Evidence phase deadline reached")
        self.remaining -= 1
        response = None
        try:
            if not internal:self.permit(url=url)
            if service:pace(service, .35)
            if time.monotonic() >= self.deadline:
                raise TimeoutError("Evidence retrieval budget exhausted")
            if self.get is None:
                from local_deep_research.security.safe_requests import safe_get
                get = safe_get
            else:
                get = self.get
            timeout = max(.1, min(request_seconds, self.deadline - time.monotonic()))
            options = {'allow_private_ips':True} if internal else {}
            if headers:
                # Caller credentials are scoped to this endpoint, including on redirects.
                options.update(headers=headers, allow_redirects=False)
            if not internal:
                import os
                proxy = (os.environ.get('LDR_SEARCH_PROXY_URL') or
                         os.environ.get('LDR_SEARCH_HTTP_PROXY') or '').strip()
                if proxy:
                    options['proxies'] = {'http': proxy, 'https': proxy}
            response = get(url, params=params, timeout=(min(3, timeout), timeout), stream=True, **options)
            if service and getattr(response, "status_code", None) == 429 and self.remaining > self._reserve_requests:
                from .retrieval import _retry_delay
                delay = _retry_delay(response, 0, maximum=None)
                if delay < self.deadline - time.monotonic():
                    self.events.append({"host": urlsplit(url).hostname,
                                        "status": "rate_limited", "retry_after": delay})
                    response.close()
                    response = None
                    self.remaining -= 1
                    time.sleep(delay)
                    pace(service, .35)
                    timeout = min(request_seconds, self.deadline - time.monotonic())
                    if timeout <= 0:
                        raise TimeoutError("Evidence retrieval budget exhausted")
                    response = get(url, params=params, timeout=(min(3, timeout), timeout),
                                   stream=True, **options)
            if headers and 300 <= response.status_code < 400:
                raise ValueError("Credentialed endpoint redirected")
            forbidden = classify_forbidden and response.status_code == 403
            if not forbidden:
                response.raise_for_status()
                response_headers = getattr(response, "headers", {})
                declared_size = response_headers.get("Content-Length", "")
                encoding = response_headers.get("Content-Encoding", "identity").strip().lower()
                if (encoding in {"", "identity"} and declared_size.isdecimal()
                        and len(declared_size) <= 20 and int(declared_size) > limit):
                    raise TimeoutError("Evidence response exceeds retrieval budget")
            else:
                limit = min(limit, 65_536)
            self.final_url = getattr(response, 'url', None) or url
            chunks, size = [], 0
            for chunk in response.iter_content(16384):
                if time.monotonic() > self.deadline:
                    raise TimeoutError("Evidence response exceeds retrieval budget")
                if forbidden and size + len(chunk) > limit:
                    chunks.append(chunk[:limit - size])
                    break
                size += len(chunk)
                if size > limit:
                    raise TimeoutError("Evidence response exceeds retrieval budget")
                chunks.append(chunk)
            if forbidden:
                self.events.append({'host': urlsplit(url).hostname, 'status': 'access_denied',
                                    'http_status': 403, 'classification_sample': True})
            else:
                self.events.append({'host':urlsplit(url).hostname,'status':'retrieved','bytes':size})
            return b''.join(chunks)
        except Exception as exc:
            status = getattr(getattr(exc, 'response', None), 'status_code', None)
            event = {'host': urlsplit(url).hostname, 'error_type': type(exc).__name__, 'http_status': status}
            if status in (401, 403):
                event['status'] = 'authentication_required' if status == 401 else 'access_denied'
            self.events.append(event)
            raise
        finally:
            self.seconds_left = max(0,self.seconds_left-(time.monotonic()-started))
            if response is not None:response.close()

    def record(self, identifiers):
        import json
        self.permit(engine='europepmc')
        ids = identity_fields(identifiers)
        if ids.get('pmid'):
            query = f"EXT_ID:{ids['pmid']} AND SRC:MED"
        elif ids.get('doi'):
            query = f'DOI:"{ids["doi"]}"'
        elif ids.get('pmcid'):
            query = f"PMCID:{ids['pmcid']}"
        else:
            return None
        raw = json.loads(self.read('https://www.ebi.ac.uk/europepmc/webservices/rest/search',
            params={'query':query,'resultType':'core','format':'json','pageSize':1}, service='europepmc'))
        for record in raw.get('resultList', {}).get('result', []):
            found = {'pmid':str(record.get('pmid') or (record.get('id') if record.get('source')=='MED' else '') or ''),
                     'pmcid':record.get('pmcid'), 'doi':record.get('doi')}
            actual = identity_fields(found)
            if not any(actual.get(k) == v for k,v in ids.items()):
                continue
            if (rejected := identifiers.get('_disputed_doi')) and actual.get('doi') == rejected:
                continue
            if any(actual[k] != ids[k] for k in actual.keys() & ids.keys()):
                continue
            return record
        return None

    def preprint_publication(self, source):
        """Read the identified preprint's own publisher metadata within this budget."""
        import json
        server = _preprint_server(source)
        doi = identity_fields(source).get('doi')
        if not server or not doi:
            return None
        url = f'https://api.biorxiv.org/details/{server}/{quote(doi, safe="/")}'
        payload = json.loads(self.read(url))
        published = set()
        for item in payload.get('collection') or []:
            if (str(item.get('doi')).casefold() != doi or
                    str(item.get('server')).casefold() != server):
                continue
            target = identity_fields({'doi': item.get('published')}).get('doi')
            if target and target != doi:
                published.add(target)
        if len(published) == 1:
            return {'relation_type': 'published_in', 'doi': published.pop(), 'metadata_url': url}
        return None

    def pmc_identifiers(self, pmcid):
        """Official PMC metadata fallback; never download article text."""
        import json
        expected=identity_fields({'pmcid':pmcid}).get('pmcid')
        if not expected:return None
        self.permit(engine='pubmed')
        raw=json.loads(self.read('https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/',
            params={'ids':expected,'format':'json','tool':'astro-dra'},service='pubmed'))
        for record in raw.get('records',[]):
            if isinstance(record,dict) and str(record.get('pmcid','')).upper()==expected:
                return identity_fields(record)
        return None

    def article(self, source):
        identifiers = identity_fields(source)
        document_enabled = self.settings.get('citation.original_reference_document_followup') is True
        locator_enabled = document_enabled or self.settings.get('citation.original_reference_pdf_followup') is True
        anchors = []
        if not identifiers and locator_enabled:
            from .original_reference import original_reference_urls
            anchors = original_reference_urls(source)
        # Unknown records must not share the old empty-URL cache entry. A
        # literal original-reference digest is a locator key, never a paper ID.
        key = tuple(sorted(identifiers.items())) or (
            ('url', source.get('link', '')),
            ('original_reference', source.get('original_bibliography_sha256', '')),
            ('source_index', str(source.get('index', ''))),
            ('locators', tuple(a['url']for a in anchors)),
        )
        if key in self.article_cache:return self.article_cache[key]
        self.article_cache[key]=None
        if not identifiers and locator_enabled:
            if len(anchors) != 1:
                return None
            from .original_reference import extract_locator_pdf, extract_locator_document
            raw = self.read_bytes(anchors[0]['url'], limit=8_000_000)
            text = (extract_locator_document if document_enabled else extract_locator_pdf)(raw, anchors[0])
        else:
            text=self._article(source)
        self.article_cache[key]=text
        return text

    def _article(self, source):
        record = self.record(source)
        if not record or not record.get('pmcid') or record.get('isOpenAccess') != 'Y':
            return None
        result = self._archive_article(
            record, source.get("pmid"),
            include_graphic_refs=self.settings.get("citation.preserve_article_graphic_links") is True,
        )
        return result["body"] if result else None

    def _archive_article(self, record, pmid, *, include_graphic_refs=False):
        pmcid = record["pmcid"]
        routes = []
        number = str(pmcid).upper().removeprefix("PMC")
        if number.isascii() and number.isdecimal():
            routes.append(("pubmed", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
                           f"?db=pmc&id={number}&retmode=xml", 5))
        routes.append(("europepmc", f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML", 3))
        for engine, url, request_seconds in routes:
            if self.remaining <= 0 or self.seconds_left <= 0:
                break
            try:
                self.permit(engine=engine)
                xml = self.read(url, service=engine, request_seconds=request_seconds)
                references = {}
                spans = []
                metadata = {}
                text = article_text(xml, record, pmid=pmid, require_body=True, section_spans=spans,
                                    include_graphic_refs=include_graphic_refs, reference_lookup=references, metadata=metadata)
                if text:
                    receipt = make_record_provenance(
                        "pmc_efetch" if engine == "pubmed" else "pmc_fulltext",
                        {**metadata["identifiers"], "title": metadata.get("title"),
                         "journal": metadata.get("journal"), "article_type": metadata.get("article_type"),
                         **{key: metadata[key] for key in ("pubdate", "epubdate") if key in metadata}},
                    )
                    return {"url": url, "body": text[:500_000], "status": "retrieved_full_text",
                            "pmcid": pmcid, "version": "archive", **metadata, "record_provenance": receipt,
                            "references": references,
                            "sections": [dict(span, end=min(span["end"], 500_000))
                                         for span in spans if span["start"] < 500_000]}
                abstract_metadata = {}
                abstract = article_abstract(xml, record, pmid, metadata=abstract_metadata)
                if abstract:
                    self.archive_abstract = {"text": abstract, "url": url}
                    self.events.append({"url": url, "status": "abstract_only", **abstract_metadata})
                else:
                    self.events.append({"url": url, "status": "body_or_identity_unavailable"})
            except (OSError, ValueError, ET.ParseError):
                continue
        return None

    def _resolve_archive_ids(self, source, known):
        pmid = known.get("pmid")
        record = None
        summary_title = ""

        def available():
            return self.remaining > self._reserve_requests and time.monotonic() < self._read_until

        def lookup(provider, operation):
            if not available():
                self.events.append({"provider": provider, "status": "discovery_budget_exhausted"})
                return {}
            try:
                ids = operation()
            except (OSError, ValueError, TypeError, AttributeError, KeyError, ET.ParseError) as exc:
                self.events.append({"provider": provider, "status": "lookup_error",
                                    "error_type": type(exc).__name__})
                return {}
            if (rejected := source.get('_disputed_doi')) and ids.get('doi') == rejected:
                ids.pop('doi')
            if any(known[k] != ids[k] for k in known.keys() & ids.keys()):
                self.events.append({"provider": provider, "status": "identity_conflict"})
                return {}
            known.update(ids)
            self.events.append({"provider": provider, "status": "resolved" if ids.get("pmcid")
                                else "no_pmc_mapping", **ids})
            return ids

        def eutils(method, params):
            self.permit(engine="pubmed")
            return json.loads(self.read(
                f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/{method}.fcgi",
                params={**params, "retmode": "json"}, service="pubmed", request_seconds=3))

        def elink():
            data = eutils("elink", {"dbfrom": "pubmed", "db": "pmc", "linkname": "pubmed_pmc", "id": pmid})
            linked = {str(number) for row in data["linksets"]
                      if row.get("dbfrom") == "pubmed" and row.get("ids") == [pmid]
                      for group in row.get("linksetdbs", [])
                      if group.get("dbto") == "pmc" and group.get("linkname") == "pubmed_pmc"
                      for number in group.get("links", []) if str(number).isascii() and str(number).isdigit()}
            if len(linked) > 1:
                raise ValueError("Ambiguous PMC links")
            return {"pmcid": "PMC" + linked.pop()} if linked else {}

        def summary():
            nonlocal summary_title
            row = eutils("esummary", {"db": "pubmed", "id": pmid}).get("result", {}).get(pmid, {})
            if str(row.get("uid")) != pmid:
                return {}
            article_ids = {item.get("idtype"): item.get("value") for item in row.get("articleids", [])}
            ids = identity_fields({"doi": article_ids.get("doi"), "pmcid": article_ids.get("pmc")})
            title = row.get("title")
            if not row.get("error") and not any(known[k] != ids[k] for k in known.keys() & ids.keys()):
                self.pubmed_summary = row
                if isinstance(title, str):
                    summary_title = title.strip()
            return ids

        def europe():
            nonlocal record
            record = self.record(source)
            return identity_fields(record or {})

        def converter():
            key = known.get("pmid") or known.get("doi")
            self.permit(engine="pubmed")
            data = json.loads(self.read("https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/",
                              params={"ids": key, "format": "json", "tool": "astro-dra"}, service="pubmed"))
            for row in data.get("records", []):
                ids = identity_fields(row)
                if key in ids.values() and ids.get("pmcid"):
                    return ids
            return {}

        summary_attempted = False
        if pmid:
            if lookup("ncbi_elink", elink).get("pmcid"):
                return None, summary_title
            # A transport failure at E-utilities makes a different host preferable.
            summary_attempted = self.events[-1]["status"] == "no_pmc_mapping"
            if summary_attempted and lookup("pubmed_esummary", summary).get("pmcid"):
                return None, summary_title
        if lookup("europepmc", europe).get("pmcid"):
            return record, summary_title
        if pmid and not summary_attempted:
            if lookup("pubmed_esummary", summary).get("pmcid"):
                return record, summary_title
        if known.get("pmid") or known.get("doi"):
            lookup("pmc_id_converter", converter)
        return record, summary_title

    def _lookup_pubmed_record(self, identifier):
        """Read the article identified by a PMID or by its own publisher ID."""
        base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        doi = identifier.casefold() if identifier.startswith("10.") else None
        pii = None
        if identifier.isdecimal():
            pmid = identifier
        else:
            self.permit(engine="pubmed")
            if doi:
                formatted = doi
            else:
                pii = identifier
                formatted = f"{pii[:5]}-{pii[5:9]}({pii[9:11]}){pii[11:16]}-{pii[16]}"
            result = json.loads(self.read(base + "esearch.fcgi", service="pubmed", params={
                "db": "pubmed", "term": f'"{formatted}"[aid]', "retmode": "json", "retmax": 2,
            })).get("esearchresult", {})
            matches = result.get("idlist") or []
            if str(result.get("count")) == "0" and not matches:
                if pii:
                    self.events.append({"provider": "pubmed", "status": "pii_not_indexed", "pii": pii})
                return None
            if str(result.get("count")) != "1" or len(matches) != 1 or not str(matches[0]).isdigit():
                return None
            pmid = str(matches[0])
        return self._pubmed_records([pmid], doi=doi, pii=pii).get(pmid)

    def _pubmed_records(self, pmids, *, doi=None, pii=None):
        """Read PubMed records by exact ID in one request."""
        self.permit(engine="pubmed")
        xml = self.read("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi", service="pubmed", params={
            "db": "pubmed", "id": ",".join(pmids), "retmode": "xml",
        })
        matching = {}
        duplicates = set()
        for article in ET.fromstring(xml).findall("./PubmedArticle"):
            pmid = article.findtext("MedlineCitation/PMID")
            if pmid not in pmids:
                continue
            if pmid in matching:
                duplicates.add(pmid)
            matching[pmid] = article

        records = {}
        for pmid, article in matching.items():
            if pmid in duplicates:
                continue
            values = {}
            for item in article.findall("PubmedData/ArticleIdList/ArticleId"):
                kind = item.get("IdType")
                if kind in {"pii", "pubmed", "pmc", "doi"}:
                    value = (item.text or "").strip()
                    if kind == "pii":
                        value = normalized_pii(value)
                    elif kind == "doi":
                        value = value.casefold()
                    values.setdefault(kind, set()).add(value)
            if ((pii and values.get("pii") != {pii}) or (doi and values.get("doi") != {doi})
                    or values.get("pubmed", {pmid}) != {pmid}
                    or any(len(items) != 1 for items in values.values())):
                continue
            ids = identity_fields(dict(pmid=pmid, doi=next(iter(values.get("doi", ())), None),
                                       pmcid=next(iter(values.get("pmc", ())), None)))
            sections = article.findall("MedlineCitation/Article/Abstract/AbstractText")
            abstract = "\n".join((node.get("Label") + ": " if node.get("Label") else "")
                                 + (xml_text(node) if len(node) else node.text or "") for node in sections).strip()
            title = article.find("MedlineCitation/Article/ArticleTitle")
            languages = [node.text for node in article.findall("MedlineCitation/Article/Language") if node.text]
            record = {**ids, "title": xml_text(title) if title is not None else "",
                      "abstract": abstract, "abstract_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                      "journal": article.findtext("MedlineCitation/Article/Journal/Title"),
                      "_nlm_journal_id": article.findtext("MedlineCitation/MedlineJournalInfo/NlmUniqueID"),
                      "language": languages[0] if len(languages) == 1 else languages or None,
                      "publication_types": [node.text for node in article.findall(
                          "MedlineCitation/Article/PublicationTypeList/PublicationType") if node.text]}
            pagination = article.find("MedlineCitation/Article/Pagination")
            if pagination is not None:
                locator = pagination.findtext("MedlinePgn", "").strip()
                if not locator and (start_page := pagination.findtext("StartPage", "").strip()):
                    end_page = pagination.findtext("EndPage", "").strip()
                    locator = f"{start_page}-{end_page}" if end_page and end_page != start_page else start_page
                if locator:
                    record["journal_locator"] = locator
            dates = article.findall("MedlineCitation/Article/ArticleDate[@DateType='Electronic']")
            if len(dates) == 1:
                parts = [dates[0].findtext(field, "") for field in ("Year", "Month", "Day")]
                if all(part.isdecimal() for part in parts):
                    record["pubdate"] = f"{parts[0]}-{parts[1].zfill(2)}-{parts[2].zfill(2)}"
            record["publication_years"] = sorted({
                value for value in [article.findtext("MedlineCitation/Article/Journal/JournalIssue/PubDate/Year"),
                                    *(node.findtext("Year") for node in dates)]
                if value and re.fullmatch(r"[0-9]{4}", value)
            })
            if not record.get("pubdate") and len(record["publication_years"]) == 1:
                record["pubdate"] = record["publication_years"][0]
            record["record_provenance"] = make_record_provenance("pubmed_efetch", {
                "uid": pmid, "title": record["title"], "doi": record.get("doi"),
                "fulljournalname": record.get("journal"),
                "source": article.findtext("MedlineCitation/Article/Journal/ISOAbbreviation"),
                "lang": record["language"], "pubtype": record["publication_types"],
                "articleids": ([{"idtype": "pmc", "value": record["pmcid"]}]
                               if record.get("pmcid") else []),
            })
            records[pmid] = record
        return records

    def source_article(self, source):
        self._read_until = time.monotonic() + self.seconds_left
        try:
            return self._source_article(source)
        finally:
            self._read_until = None

    def _source_article(self, source):
        """Read a body from the paper's identifiers and authoritative links."""
        from urllib.parse import quote
        from .pmc_identity import nature_article_metadata, publisher_article_ids, publisher_byline, publisher_html_view, publisher_preview_text

        self.publisher_byline = None
        self.archive_abstract = None
        self._openalex_abstract = None
        self.resolved_record = None
        self.pubmed_summary = None
        self.open_article_urls = []
        known = identity_fields(source)
        url = source.get("link") or source.get("url") or ""
        slug = nature_article_slug(url) if not known else None
        nature_view = f"https://www.nature.com/articles/{slug}" if slug else None
        landing_view = sciencedirect_view(url)
        publisher_metadata = {}
        if landing_view:
            proof = identity_provenance(source)
            if proof["status"] == "conflict" or len(source_piis(source, proof)) > 1:
                self.events.append({"status": "pii_identity_conflict"})
                return None
            pii = publisher_url_pii(url)
            try:
                indexed = self._lookup_pubmed_record(pii)
            except (OSError, ValueError, KeyError, TypeError, ET.ParseError):
                indexed = None
            if indexed:
                if any(indexed.get(k) != v for k, v in known.items()):
                    self.events.append({"status": "pii_identity_conflict"})
                    return None
                known.update(identity_fields(indexed))
                publisher_metadata["title"] = indexed["title"]
                if indexed["abstract"]:
                    self.archive_abstract = {"text": indexed["abstract"], "url": indexed["abstract_url"]}
                self.events.append({"provider": "pubmed", "status": "pii_matched", "pii": pii, **known})
        if not known and landing_view:
            # A Cell PII addresses the article but is not an identifier, so a
            # PII-only link needs the landing view's own DOI before the usual
            # routes apply. The plain request only works when the publisher
            # serves it without a challenge; otherwise the page is rendered.
            try:
                raw = self.read_bytes(landing_view, request_seconds=9, classify_forbidden=True)
                known = identity_fields(publisher_article_ids(raw.decode("utf-8", "replace"))[0])
            except (OSError, ValueError):
                known = {}
        if not known and not (landing_view or nature_view):
            return None
        if not known.get("pmcid"):
            proof = identity_provenance(source)
            if proof.get("status") == "confirmed":
                pmcid = (proof.get("identifiers") or {}).get("pmcid")
                if pmcid:
                    known["pmcid"] = pmcid
        self.resolved_record = {**publisher_metadata, **known} or None
        record = None
        if known and not known.get("pmcid"):
            total_deadline = self._read_until
            self._read_until = min(total_deadline, time.monotonic() + min(6, self.seconds_left / 2))
            # A DOI lookup can need a repository page and its declared file.
            self._reserve_requests = (
                min(3, (self.remaining + 1) // 2) if known.get("doi")
                else min(2, self.remaining // 2)
            )
            try:
                record, summary_title = self._resolve_archive_ids({**source, **known}, known)
            finally:
                self._reserve_requests = 0
                self._read_until = total_deadline
            self.resolved_record = {**publisher_metadata, **(record or {}), **known}
            if summary_title and not self.resolved_record.get("title"):
                self.resolved_record["title"] = summary_title
        pmcid = known.get("pmcid")
        if pmcid:
            known.setdefault("pmcid", pmcid)
            bound_record = {**(record or {}), **known, "pmcid": pmcid}
            if article := self._archive_article(bound_record, known.get("pmid")):
                return article

        from .article_routes import (
            elsevier_body,
            open_locations,
            pdf_body,
        )
        from .source_identity import canonical_url, url_identifiers

        doi = known.get("doi")
        if doi and doi.startswith("10.1016/"):
            try:
                if article := elsevier_body(self, doi):
                    return article
            except (OSError, ValueError, ET.ParseError):
                pass

        preprint = source_kind(source) == "preprint" or (record or {}).get("source") == "PPR"
        registered_title = normalize_title(source.get("title") or (record or {}).get("title"))
        linked_views = []
        if nature_view:
            linked_views.append((nature_view, "publisher_link", False))
        if landing_view and identity_fields(source) == {}:
            linked_views.append((landing_view, "publisher_link", False))
        alternate_urls = set()

        def conflicts_with_article(url):
            linked = url_identifiers(url, declared_doi=doi)
            return any(known[k] != linked[k] for k in known.keys() & linked.keys())

        def matches_registered_pdf(first_page):
            return (identity_fields({"doi": extract_doi(first_page)}).get("doi") == doi
                    and registered_title in normalize_title(first_page[:3000]))

        def publisher_locations():

            # Views already known before the loop (a PII landing view) go first.
            yield from list(linked_views)
            if pmcid:
                yield (
                    f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/",
                    "archive",
                    False,
                )
            if doi and registered_title:
                for field in ("link", "url"):
                    registered_url = source.get(field)
                    if not isinstance(registered_url, str):
                        continue
                    parsed = urlsplit(registered_url)
                    if parsed.scheme == "https" and parsed.path.casefold().endswith(".pdf"):
                        yield registered_url, "registered_pdf", True
            if doi:
                locations = list(open_locations(self, doi))
                eligible = []
                for url, version, pdf in locations:
                    conflicting_id = conflicts_with_article(url)
                    if version == "submittedVersion" and preprint and not conflicting_id:
                        # The resolver indexed this DOI as a preprint. Prefer HTML
                        # whose own article metadata can be checked before use.
                        if not pdf:
                            eligible.append((url, version, False))
                        continue
                    if version == "submittedVersion" or conflicting_id:
                        alternate_urls.add(canonical_url(url))
                        self.events.append(
                            {
                                "status": "alternate_version",
                                "version": version,
                                "url": url,
                            }
                        )
                        continue
                    if version in {"acceptedVersion", "publishedVersion"}:
                        eligible.append((url, version, pdf))
                alternate_urls.difference_update(canonical_url(url) for url, _, _ in eligible)
                # A DOI resolver can fall back to the publisher after the
                # more specific published-version locations have been tried.
                resolver_key = canonical_url(doi_url)
                ordered = sorted(eligible, key=lambda loc: (
                    loc[1] != "publishedVersion", not loc[2],
                    canonical_url(loc[0]) == resolver_key,
                ))
                self.open_article_urls = [url for url, _, pdf in ordered if not pdf]
                for location in ordered:
                    previous_links = len(linked_views)
                    yield location
                    if location[1] == "publishedVersion":
                        yield from (item for item in linked_views[previous_links:] if item[1] == "linked_pdf")
            for item in (
                (record or {}).get("fullTextUrlList", {}).get("fullTextUrl", [])
            ):
                style = item.get("documentStyle")
                if style in {"pdf", "html"} and item.get("url"):
                    yield item["url"], "source_record", style == "pdf"
            if doi:
                yield (
                    f"https://doi.org/{quote(doi, safe='/')}",
                    "doi_landing",
                    False,
                )

            if known.get("pmid") and self.remaining and self.seconds_left > 0:
                try:
                    pubmed = self.read(
                        f"https://pubmed.ncbi.nlm.nih.gov/{known['pmid']}/",
                        service="pubmed",
                    )
                    _, links = publisher_article_ids(pubmed)
                    yield from ((url, "publisher_link", False) for url in links)
                except (OSError, ValueError):
                    pass

            yield from linked_views

        preview_result = None

        def read_publisher_view(page, final_url, version):
            nonlocal preview_result
            if not self.publisher_byline:
                self.publisher_byline = publisher_byline(page, final_url, known)
            location = urlsplit(final_url)
            article_path, marker, suffix = location.path.partition("/_article")
            if (location.hostname == "www.jstage.jst.go.jp" and article_path.startswith("/article/")
                    and marker and (not suffix or suffix.startswith("/"))):
                from bs4 import BeautifulSoup

                # This is the article overview, whose paragraphs can consist
                # entirely of author details and navigation.
                document = BeautifulSoup(page, "html.parser")
                if abstract := document.select_one("#article-overiew-abstract-wrap"):
                    if not self.archive_abstract and (summary := abstract.get_text(" ", strip=True)):
                        self.archive_abstract = {"text": summary, "url": final_url}
                pdf = document.select_one('meta[name="citation_pdf_url"][content]')
                expected = location._replace(path=article_path + "/_pdf", query="", fragment="").geturl()
                if pdf and location.scheme == "https" and urljoin(final_url, pdf["content"]) == expected:
                    linked_views.append((expected, "publisher_declared_pdf", True))
                return ""
            preview = publisher_preview_text(page)
            if preview is not None:
                if preview and preview_result is None:
                    preview_result = {"url": final_url, "body": preview[:500_000],
                                      "status": "retrieved_publisher_preview", "version": version, "pmcid": pmcid}
                self.events.append({"url": final_url, "status": "publisher_preview"})
                return ""
            text, abstract, links = publisher_html_view(page, final_url)
            from .headed_article import publisher_backmatter_only

            if publisher_backmatter_only(text):
                if preview_result is None:
                    preview_result = {"url": final_url, "body": text[:500_000],
                                      "status": "retrieved_publisher_preview", "version": version, "pmcid": pmcid}
                self.events.append({"url": final_url, "status": "publisher_backmatter_only"})
                text = ""
            if abstract and not self.archive_abstract:
                self.archive_abstract = {"text": abstract, "url": final_url}
            if not text and (abstract or links):
                sibling = sciencedirect_view(final_url)
                for link in [sibling, *links]:
                    if link:
                        path = urlsplit(link).path.lower()
                        is_pdf = path.endswith(".pdf") or (path.startswith("/bitstreams/") and path.endswith("/download"))
                        linked_views.append((link, "linked_pdf" if is_pdf else version, is_pdf))
                self.events.append({"url": final_url, "status": "abstract_view",
                                    "fulltext_links": len(links)})
            return text

        visited = set()
        browser_socket = os.environ.get("DRA_PUBLIC_BROWSER_SOCKET") if self.allow_browser else None
        doi_url = f"https://doi.org/{quote(doi, safe='/')}" if doi else None
        headed_attempts = {canonical_url(event.get("url")) for event in source.get("_body_attempts", [])
                           if event.get("status") == "render_headed_article"}

        if not known and landing_view and browser_socket and self.remaining and self.browser_interactions:
            # The PII view's own DOI is the only identity such a link has.
            from .public_browser import fetch_page

            self.remaining -= 1
            try:
                self.permit(url=landing_view)
                page, final_url, _ = fetch_page(
                    browser_socket, landing_view, CLICK_TIMEOUT, click=True,
                )
            except Exception:
                page = ""
            if page:
                html_metadata = {}
                known, _ = publisher_article_ids(page, article_metadata=html_metadata)
                if known:
                    # Do not render the same view a second time in the loop.
                    visited.add(canonical_url(final_url))
                    doi = known.get("doi")
                    text = read_publisher_view(page, final_url, "publisher_link")
                    if text:
                        return {"url": final_url, "body": text[:500_000],
                                "status": "retrieved_publisher_text",
                                "version": "publisher_link", "pmcid": pmcid, **html_metadata}
                    if preview_result:
                        return preview_result
        if not known and not nature_view:
            return None

        def matches_article(ids):
            matching = known.keys() & ids.keys()
            return bool(matching) and all(known[k] == ids[k] for k in matching)

        for url, version, pdf in publisher_locations():
            if canonical_url(url) in alternate_urls:
                continue
            if conflicts_with_article(url):
                self.events.append({"status": "alternate_version", "version": version, "url": url})
                continue
            if preprint and version != "publisher_declared_pdf":
                version = "preprint"
            key = canonical_url(url)
            if not key or key in visited:
                continue
            visited.add(key)
            # PubMed and Europe PMC MED landing pages supply metadata/abstracts.
            if urlsplit(url).hostname == "pubmed.ncbi.nlm.nih.gov" or (
                urlsplit(url).hostname in {"europepmc.org", "www.europepmc.org"}
                and urlsplit(url).path.upper().startswith("/ARTICLE/MED/")
            ):
                continue
            if not self.remaining or self.seconds_left <= 0:
                break
            self.final_url = url
            self.events.append({"url": url, "status": "candidate_requested"})
            event_start = len(self.events)
            try:
                if pdf:
                    raw = self.read_bytes(url, limit=16_000_000, request_seconds=9)
                    if conflicts_with_article(self.final_url) or canonical_url(self.final_url) in alternate_urls:
                        self.events.append({"status": "alternate_version", "url": self.final_url,
                                            "request_url": url})
                        continue
                    if version == "publisher_declared_pdf":
                        if canonical_url(self.final_url) != key:
                            self.events.append({"status": "identity_unverified", "url": self.final_url})
                            continue
                        if not raw.startswith(b"%PDF-"):
                            continue
                        # Some J-STAGE PDFs use Japanese CMaps that pypdf
                        # misdecodes, even though it returns nonempty text.
                        from io import BytesIO
                        import pdfplumber
                        from pdfminer.pdfexceptions import PDFException
                        from pdfplumber.utils.exceptions import PdfminerException

                        pages, size = [], 0
                        try:
                            with pdfplumber.open(BytesIO(raw)) as document:
                                for pdf_page in document.pages:
                                    part = pdf_page.extract_text() or ""
                                    pages.append(part)
                                    size += len(part)
                                    if size >= 500_000:
                                        break
                        except (PDFException, PdfminerException):
                            continue
                        text = "\n\n".join(pages).strip()[:500_000]
                        if not text:
                            continue
                    elif version in {"registered_pdf", "linked_pdf"}:
                        text = pdf_body(raw, first_page_matches=matches_registered_pdf)
                        if not text:
                            self.events.append({"status": "identity_unverified", "url": self.final_url})
                            continue
                    else:
                        text = pdf_body(raw)
                    if text:
                        return {
                            "url": self.final_url,
                            "body": text,
                            "status": "retrieved_repository_pdf",
                            "version": ("publisher_link" if version == "publisher_declared_pdf" else version),
                            "pmcid": pmcid,
                        }
                    page = raw.decode("utf-8", errors="replace")
                else:
                    page = self.read(url, request_seconds=9, classify_forbidden=True)
            except (OSError, ValueError):
                continue
            final_url = self.final_url
            if canonical_url(final_url) in alternate_urls:
                self.events.append({"url": final_url, "status": "alternate_version", "request_url": url})
                continue
            visited.add(canonical_url(final_url))
            from .headed_article import observed_access_barrier, public_article_body, public_page_kind
            from .public_browser import fetch_page

            if conflicts_with_article(final_url):
                self.events.append({"url": final_url, "status": "identity_mismatch"})
                continue
            forbidden = any(event.get("classification_sample") for event in self.events[event_start:])
            kind = public_page_kind(page)
            html_metadata = {}
            if not known and nature_view:
                if forbidden or kind not in {"html", "publisher_preview"}:
                    continue
                resolved = nature_article_metadata(page, nature_view, final_url)
                if not resolved:
                    self.events.append({"url": final_url, "status": "identity_unverified"})
                    continue
                actual = identity_fields(resolved)
                known.update(actual)
                doi = known["doi"]
                pmcid = known.get("pmcid")
                doi_url = f"https://doi.org/{quote(doi, safe='/')}"
                self.resolved_record = resolved
                html_metadata = {"title": resolved["title"], "identifiers": actual}
                self.events.append({"url": final_url, "status": "publisher_locator_matched"})
            else:
                actual, _ = publisher_article_ids(page, article_metadata=html_metadata)
            if known.keys() & actual.keys() and not matches_article(actual):
                self.events.append({"url": final_url, "status": "identity_mismatch"})
                continue
            matched_page = matches_article(actual)
            text = ""
            if kind == "publisher_preview":
                if not matched_page:
                    self.events.append({"url": final_url, "status": "identity_unverified"})
                    continue
                # A preview without the preview markers is a plain abstract
                # view; its readable text is still worth keeping.
                text = read_publisher_view(page, final_url, version)
                if not text:
                    continue
            if forbidden and kind == "html":
                kind = "http_403"
            if not self.browser_interactions and (forbidden or kind == "access_challenge"):
                self.events.append({"url": final_url, "status": "http_403" if forbidden else kind})
                if (url == doi_url or matches_article(url_identifiers(final_url, declared_doi=doi))) and (
                    observed_access_barrier(page) == "human_verification"
                ):
                    self.events.append({"url": final_url, "status": "publisher_browser_candidate"})
                continue
            if kind in {"paywall", "authentication_required", "rate_limited"}:
                self.events.append({"url": final_url, "status": kind})
                continue
            if kind == "html":
                text = read_publisher_view(page, final_url, version) if not forbidden and matched_page else ""
            if not text:
                # A denied or challenge page carries no metadata, so its own
                # identity cannot be read; the browser tries it anyway and
                # checks the identity of whatever it lands on. A conflicting
                # identity still excludes it.
                trusted = (matched_page or (forbidden and not actual)
                           or matches_article(url_identifiers(final_url, declared_doi=doi)) or url == doi_url)
                if not trusted:
                    self.events.append({"url": final_url, "status": "identity_unverified", "page_kind": kind})
                    continue
                if not browser_socket or not self.remaining or self.seconds_left < 1:
                    self.events.append({"url": final_url, "status": kind if kind != "html" else
                                        "browser_unavailable", "browser_configured": bool(browser_socket)})
                    continue
                browser_key = canonical_url(final_url)
                if browser_key in headed_attempts:
                    continue
                headed_attempts.add(browser_key)

                self.events.append({"url": final_url, "status": "render_headed_article", "page_kind": kind})
                self.remaining -= 1
                # A publisher challenge only clears after the widget is
                # clicked and Cloudflare re-checks, which outlives the
                # evidence budget, so the browser call asks for the click and
                # carries its own longer ceiling. The caller's clock keeps
                # running; the page is accepted or not on identity alone.
                if self.browser_interactions:
                    self.events.append({"url": final_url, "status": "challenge_click_requested"})
                started = time.monotonic()
                try:
                    self.permit(url=final_url)
                    from .public_browser import MAX_WAIT
                    timeout = CLICK_TIMEOUT if self.browser_interactions else min(MAX_WAIT, self.seconds_left)
                    page, final_url, kind = fetch_page(
                        browser_socket, final_url, timeout, click=self.browser_interactions,
                    )
                    self.permit(url=final_url)
                except Exception as exc:
                    kind = "render_timeout" if isinstance(exc, TimeoutError) else "render_failed"
                    self.events.append({"url": final_url, "status": kind, "type": type(exc).__name__})
                    continue
                finally:
                    self.seconds_left -= time.monotonic() - started
                if conflicts_with_article(final_url) or canonical_url(final_url) in alternate_urls:
                    self.events.append({"url": final_url, "status": "identity_mismatch"})
                    continue
                html_metadata = {}
                actual, _ = publisher_article_ids(page, article_metadata=html_metadata)
                if kind == "publisher_preview":
                    if not matches_article(actual):
                        self.events.append({"url": final_url, "status": "identity_unverified"})
                        continue
                    text = read_publisher_view(page, final_url, version)
                    if not text:
                        continue
                if kind == "html" and matches_article(actual) and publisher_preview_text(page) is None:
                    text = public_article_body(page, source.get("abstract"))
                if not text:
                    self.events.append({"url": final_url, "status": kind if kind != "html" else
                                        "body_or_identity_unavailable"})
                    continue
            if not self.publisher_byline:
                self.publisher_byline = publisher_byline(page, final_url, known)
            return {"url": final_url, "body": text[:500_000], "status": "retrieved_publisher_text",
                    "version": version, "pmcid": pmcid, **html_metadata}
        if (preview_result is None and not self.archive_abstract and known.get("pmid")
                and not (record or {}).get("abstractText") and self.remaining and self.seconds_left > 0
                and not any(source.get(key) for key in ("abstract", "fetched_content", "full_content", "content", "body"))):
            try:
                indexed = self._lookup_pubmed_record(known["pmid"])
            except (OSError, ValueError, ET.ParseError):
                indexed = None
            if indexed and indexed["abstract"] and matches_article(identity_fields(indexed)):
                self.archive_abstract = {
                    "text": indexed["abstract"], "url": indexed["abstract_url"],
                    "language": indexed["language"], "record_provenance": indexed["record_provenance"],
                }
                self.events.append({"provider": "pubmed", "status": "abstract_retrieved",
                                    "pmid": known["pmid"]})
        # Prefer the archive and publisher paths before falling back to the DOI index.
        if (not self.archive_abstract and self._openalex_abstract
                and not (record or {}).get("abstractText") and not source.get("abstract")
                and identity_provenance(source)["status"] != "conflict"):
            self.archive_abstract = self._openalex_abstract
            self.events.append({"provider": "openalex", "status": "abstract_retrieved", "doi": doi})
        return preview_result

    def supplements(self, pmcid):
        """Read bounded primary supplementary files provided by Europe PMC."""
        from io import BytesIO
        from pathlib import PurePosixPath
        from zipfile import BadZipFile, ZipFile
        from .retrieval import html_text

        from .supplement_tables import _workbook_text, pmc_table_supplements, pdf_supplement_text

        self.permit(engine="europepmc")
        workbooks = set()
        if self.remaining > 2:
            for attachment, text in pmc_table_supplements(self, pmcid):
                workbooks.add(text)
                yield attachment, text
        url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/supplementaryFiles"
        try:
            raw = self.read_bytes(url, limit=5_000_000, service="europepmc")
            with ZipFile(BytesIO(raw)) as archive:
                total = 0
                for info in archive.infolist():
                    suffix = PurePosixPath(info.filename).suffix.casefold()
                    if suffix not in {".txt", ".csv", ".tsv", ".xml", ".html", ".pdf", ".xlsx"}:
                        continue
                    if info.file_size > 3_000_000 or total + info.file_size > 8_000_000:
                        continue
                    total += info.file_size
                    body = archive.read(info)
                    if suffix == ".pdf":
                        text = pdf_supplement_text(body)
                    elif suffix == ".xlsx":
                        try:
                            text = _workbook_text(body)
                        except (OSError, BadZipFile, ValueError, KeyError, RuntimeError, ET.ParseError):
                            continue
                        if text in workbooks:
                            continue
                        workbooks.add(text)
                    else:
                        text = body.decode("utf-8", errors="replace")
                        if suffix in {".xml", ".html"}:
                            text = html_text(text)
                    if text.strip():
                        yield f"{url}#{PurePosixPath(info.filename).name}", text if suffix in {".pdf", ".xlsx"} else text[:150_000]
        except (OSError, ValueError, BadZipFile):
            return

    def web(self, query, domain='', url=''):
        """Search candidate primary documentation; origin is visible, not certified."""
        import json
        import os
        self.permit(engine='searxng')
        value = self.settings.get('search.engine.web.searxng.default_params.instance_url')
        if isinstance(value,dict):value = value.get('value')
        endpoint = value or os.environ.get('SEARXNG_URL', 'http://searxng:8080')
        has_search_terms = bool(query.strip())
        if domain:
            host = urlsplit('https://' + domain).hostname
            if not host or host != domain or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-' for c in domain):
                return []
            query = 'site:' + domain + ' ' + query
        from bs4 import BeautifulSoup, SoupStrainer

        from .article_routes import page_kind
        from .headed_article import observed_access_barrier
        from .pmc_identity import nature_article_metadata
        from .source_identity import canonical_url, url_identifiers

        from .original_reference import bounded_pdf_text

        requested_url = url
        requested = urlsplit(requested_url)
        host = (requested.hostname or '').lower()
        direct_allowed = requested.scheme in {'http', 'https'} and (
            not domain or host == domain or host.endswith('.' + domain)
        )
        for direct in (True, False):
            if direct:
                if not direct_allowed:
                    continue
                results = [{'link': requested_url}]
            else:
                if requested_url and not has_search_terms:
                    break
                search_url = str(endpoint).rstrip('/') + '/search'
                params = {'q':query,'format':'json','categories':'general','count':2}
                try:
                    raw = json.loads(self.read(search_url, params=params, internal=True))
                    results = [{'title':r.get('title',''),'link':r.get('url',''),'snippet':r.get('content','')}
                               for r in raw.get('results',[])[:2]]
                except Exception:
                    params['format'] = 'html'
                    soup = BeautifulSoup(self.read(search_url, params=params, internal=True), 'html.parser')
                    results = []
                    for item in soup.select('article.result, .result-item')[:2]:
                        link = item.select_one('h3 a, .result-title a')
                        if link:
                            results.append({'title':link.get_text(' ',strip=True),'link':link.get('href',''),
                                            'snippet':item.get_text(' ',strip=True)})
            output = []
            for item in results:
                link = item['link']
                item_host = (urlsplit(link).hostname or '').lower()
                if domain and not (item_host == domain.lower() or item_host.endswith('.' + domain.lower())):
                    continue
                try:
                    raw = self.read_bytes(link, limit=4_000_000)
                    metadata = {}
                    title = ''
                    title_from_article = False
                    if raw.lstrip().startswith(b'%PDF'):
                        text = bounded_pdf_text(raw)
                    else:
                        html = raw.decode('utf-8', errors='replace')
                        if observed_access_barrier(html) in {'human_verification', 'cookie_required'}:
                            raise ValueError('Access barrier')
                        text = html_text(html)
                        head = BeautifulSoup(html, 'html.parser', parse_only=SoupStrainer(['head', 'title', 'meta', 'link']))
                        # Publishers may follow the original title with a translated title.
                        titles = [html_text(node['content']).strip()
                                  for node in head.select('meta[name="citation_title"][content]')]
                        title = next((value for value in titles if value), '')
                        if title:
                            title_from_article = True
                            fields = (('citation_doi', 'doi'), ('citation_journal_title', 'journal'),
                                      ('citation_publication_date', 'pubdate'),
                                      ('citation_language', 'language'), ('citation_abstract', 'abstract'))
                            for name, field in fields:
                                values = {html_text(node['content']).strip()
                                          for node in head.select(f'meta[name="{name}"][content]')}
                                if len(values) == 1 and (value := next(iter(values))):
                                    metadata[field] = value
                        elif 'paperDetail_tt' in html:
                            detail = BeautifulSoup(html, 'html.parser',
                                                   parse_only=SoupStrainer('div', class_='paperDetail'))
                            titles = detail.select('.paperDetail_tt')
                            if len(titles) == 1:
                                title = titles[0].get_text(' ', strip=True)
                                title_from_article = bool(title)
                                issue_date = detail.select('.paperDetail_publicationTime')
                                if len(issue_date) == 1:
                                    label, _, value = issue_date[0].get_text(' ', strip=True).partition('：')
                                    bounds = publication_date_bounds({'pubdate': value})
                                    if label.strip() == '出版时间' and bounds and bounds[0] == bounds[1]:
                                        metadata['pubdate'] = bounds[0]
                                doi_row = [n.get_text(' ', strip=True).partition(':')[2].strip()
                                           for n in detail.select('.paperDetail_doi')
                                           if n.get_text(' ', strip=True).startswith('DOI:')]
                                if len(doi_row) == 1 and doi_row[0]:
                                    metadata['doi'] = doi_row[0]
                        elif head.head is not None and not head.head.select_one('meta[name="citation_doi"][content]'):
                            # Digital Commons uses its own citation namespace.
                            # Keep the explicit identifiers for the existing
                            # registry check, without turning repository dates
                            # or collection names into publication metadata.
                            titles = {html_text(node['content']).strip() for node in head.head.select(
                                'meta[name="bepress_citation_title"][content]')}
                            dois = {extract_doi(node['content']) for node in head.head.select(
                                'meta[name="bepress_citation_doi"][content]')}
                            if len(titles) == len(dois) == 1:
                                repository_title, = titles
                                repository_doi, = dois
                                if repository_title and repository_doi:
                                    title = repository_title
                                    title_from_article = True
                                    metadata['doi'] = repository_doi
                        if value := metadata.get('doi'):
                            doi = extract_doi(value)
                            requested_doi = url_identifiers(link, declared_doi=doi).get('doi')
                            if doi and requested_doi and requested_doi != doi:
                                raise ValueError('Publisher metadata DOI conflicts with the requested article')
                            if (doi and nature_article_slug(link)
                                    and not nature_article_metadata(html, link, getattr(self, 'final_url', link))):
                                raise ValueError('Publisher metadata does not identify the requested article')
                            if doi:
                                metadata['doi'] = doi
                            else:
                                metadata.pop('doi')
                        # Keep the declaration tied to the article page, not a
                        # search snippet, locale, or DOI mentioned in the prose.
                        if (metadata.get('language') and metadata.get('journal') and metadata.get('pubdate')
                                and len(set(filter(None, titles))) == 1 and metadata.get('doi')
                                and (page_url := canonical_url(link)).startswith('https://')
                                and page_url == canonical_url(getattr(self, 'final_url', None))
                                and metadata['doi'] == (url_identifiers(link, declared_doi=metadata['doi']).get('doi') or
                                                        extract_doi(unquote(urlsplit(link).path)))):
                            canonical_links = {canonical_url(urljoin(link, href)) if (href := node['href'].strip()) else ''
                                               for node in head.select('link[rel~="canonical"][href]')}
                            if canonical_links == {page_url}:
                                metadata['_publisher_language'] = {
                                    'code': metadata['language'], 'doi': metadata['doi'],
                                    'url': page_url, 'title': title,
                                }
                        if value := metadata.get('pubdate'):
                            metadata['pubdate'] = value.replace('/', '-')
                        if value := metadata.get('abstract'):
                            metadata['abstract'] = value.removeprefix('null ').strip()
                        document_title = head.title.get_text(" ", strip=True) if head.title else ''
                        if text == document_title and page_kind(html) == 'dynamic_page':
                            text = ''
                        if not title:
                            title = document_title
                    if text or metadata.get('abstract'):
                        authority = ('Requested primary-document candidate; origin and text supplied for verification.'
                                     if direct else
                                     'Candidate primary documentation; verify the visible publisher and content, not the search rank.')
                        record = {**item, **metadata, 'fetched_content': text[:100_000],
                                  'content_type': 'retrieved_web_document' if text else 'abstract',
                                  'authority_status': authority}
                        if direct or title_from_article:
                            record['title'] = title or link
                        output.append(record)
                except Exception:
                    continue
            if output or not direct:
                return output
            if not domain:
                identifiers = url_identifiers(requested_url)
                providers = ['europepmc'] if identifiers else []
                if identifiers.get('pmid') and host == 'pubmed.ncbi.nlm.nih.gov':
                    providers.insert(0, 'pubmed')
                elif identifiers.get('doi'):
                    providers.append('pubmed')
                for provider in providers:
                    try:
                        if provider == 'europepmc':
                            record = self.record(identifiers)
                            if record and record.get('abstractText'):
                                return [from_epmc(record)]
                        else:
                            record = self._lookup_pubmed_record(identifiers.get('doi') or identifiers['pmid'])
                            if record and record['abstract'] and record['title']:
                                source = {**record, 'link': record['abstract_url'], 'content_type': 'abstract'}
                                source['snippet'] = academic_snippet(source, record['abstract'])
                                return [source]
                    except (OSError, ValueError, ET.ParseError):
                        continue
        return []


def from_epmc(record):
    abstract = html_text(record.get('abstractText'))
    pmid = str(record.get('pmid') or (record.get('id') if record.get('source') == 'MED' else '') or '')
    issue = record.get('journalInfo') or {}
    journal = issue.get('journal') or {}
    pubdate = str(record.get('firstPublicationDate') or record.get('pubYear') or '')
    # Europe PMC can pad partial print dates when calculating FIRST_PDATE.
    # Keep the underlying issue precision when that field supplied the date.
    if (pubdate.endswith('-01') and pubdate == issue.get('printPublicationDate')
            and pubdate != record.get('electronicPublicationDate')):
        pubdate = issue.get('dateOfPublication') or pubdate
    pmcid = record.get('pmcid') or (record.get('id') if record.get('source') == 'PMC' else '') or ''
    source = {**epmc_contributors(record), 'pmid':pmid,'pmcid':pmcid,'doi':record.get('doi') or '',
        'title':html_text(record.get('title','')), 'link':('https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/' if pmid else
            'https://europepmc.org/article/'+str(record.get('source',''))+'/'+str(record.get('id',''))),
        'journal':journal.get('title') or '', 'issn':journal.get('issn'),
        'eissn':journal.get('essn') or journal.get('eissn'),
        'pubdate':pubdate,
        'language':record.get('language') or record.get('languageOfFullText') or '',
        'abstract':abstract,'content':abstract,'full_content':abstract,
        'content_type':'abstract' if abstract else 'metadata',
        'publication_types':(record.get('pubTypeList') or {}).get('pubType') or [],
        'related_articles':epmc_relations(record),
        'record_provenance':make_record_provenance('europepmc', record)}
    if issue.get('volume') and issue.get('issue'):
        source['journal_volume'] = str(issue['volume'])
        source['journal_issue'] = str(issue['issue'])
    if isinstance(locator := record.get('pageInfo'), str) and locator.strip():
        source['journal_locator'] = locator.strip()
    if record.get('source') == 'PPR':
        source['preprint_server'] = (record.get('bookOrReportDetails') or {}).get('publisher', '')
    source['snippet'] = academic_snippet(source, abstract)
    return source


def register_source(sources, source, register=None):
    ids = identity_fields(source)
    for existing in sources:
        old = identity_fields(existing)
        same_url = bool(source.get('link') and (existing.get('link') or '').rstrip('/') == source['link'].rstrip('/'))
        if (same_url or ids and any(old.get(k) == v for k,v in ids.items())) and not any(old[k] != ids[k] for k in old.keys() & ids.keys()):
            if same_url and (language := source.get('_publisher_language')):
                existing.setdefault('_publisher_language', language)
            return existing
    index = register(source, 'evidence_supplement') if register else max([int(s['index']) for s in sources] + [0]) + 1
    for existing in sources:
        if int(existing['index']) == int(index):
            return existing
    record = {**source, 'index':str(index)}
    sources.append(record)
    return record


def resolve_source_identities(sources, fetcher, *, required_ids, trace=None):
    """Bridge article locators using exact service metadata.

    Keep text snapshots and allocated source IDs. Lookup failure is non-fatal;
    the caller supplies an independent bounded network budget.
    """
    cache={}
    for source in sources:
        ids=identity_fields(source)
        if (int(source['index']) not in required_ids or not ids.get('pmcid')
            or ids.get('pmid') or ids.get('doi')):continue
        key=ids['pmcid']
        try:
            if key not in cache:
                cache[key]=None
                record=fetcher.record(source)
                found=identity_fields(from_epmc(record)) if record else {}
                if found and found.get('pmcid')!=key:
                    raise ValueError('Identifier bridge conflict')
                if not (found.get('pmid') or found.get('doi')) and hasattr(fetcher,'pmc_identifiers'):
                    mapped=fetcher.pmc_identifiers(key) or {}
                    if any(mapped[k]!=v for k,v in found.items() if k in mapped):
                        raise ValueError('Identifier bridge conflict')
                    found={**found,**mapped}
                cache[key]=found
            found=cache[key]
            if not found or not (found.get('pmid') or found.get('doi')):
                if trace:trace.record('source_identity_bridge',{'source_index':source['index'],'status':'no_alias'})
                continue
            if found.get('pmcid')!=key or any(found[k]!=v for k,v in ids.items() if k in found):
                raise ValueError('Identifier bridge conflict')
            source.update({k:v for k,v in found.items() if not source.get(k)})
            if trace:trace.record('source_identity_bridge',{'source_index':source['index'],
                'status':'resolved','identifiers':found})
        except Exception as exc:
            if trace:trace.record('source_identity_bridge',{'source_index':source['index'],
                'status':'unavailable','error_type':type(exc).__name__})
    resolved_sources = reconcile_identities(sources)
    doi_only = set()
    pmid_only = {}
    pmids_by_doi = {}
    for source in resolved_sources:
        if source['identity_status'] == 'conflict':
            continue
        ids = identity_fields(source)
        locator = url_identifiers(source.get('link') or source.get('url'), declared_doi=ids.get('doi'))
        if ids.get('doi') and ids.get('pmid'):
            pmids_by_doi.setdefault(ids['doi'], set()).add(ids['pmid'])
        if ids.get('doi') and not ids.get('pmid'):
            if locator.get('doi') == ids['doi'] or source['identity_status'] == 'confirmed':
                doi_only.add(ids['doi'])
        elif ids.get('pmid') and not ids.get('doi') and locator.get('pmid') == ids['pmid']:
            # A complete report can be written directly from the registry, with no agent draft.
            if not required_ids or int(source['index']) in required_ids:
                pmid_only.setdefault(ids['pmid'], []).append(source)
    collisions = {doi: pmids for doi, pmids in pmids_by_doi.items() if len(pmids) > 1}
    lookup_pmids = list(dict.fromkeys(pmid for pmids in collisions.values() for pmid in sorted(pmids)))
    if doi_only:
        lookup_pmids.extend(pmid for pmid in pmid_only if pmid not in lookup_pmids)
    if lookup_pmids and hasattr(fetcher, '_pubmed_records'):
        try:
            indexed = fetcher._pubmed_records(lookup_pmids[:24])
        except (OSError, ValueError, ET.ParseError) as exc:
            indexed = {}
            if trace:
                trace.record('source_identity_bridge', {'status': 'pubmed_unavailable', 'error_type': type(exc).__name__})
        matched = False
        for source, resolved in zip(sources, resolved_sources):
            doi, pmid = resolved.get('doi'), resolved.get('pmid')
            group = collisions.get(doi)
            if (not group or not group.issubset(indexed) or resolved['identity_status'] != 'confirmed'
                    or (source.get('record_provenance') or {}).get('provider') != 'europepmc'):
                continue
            record = indexed[pmid]
            if record.get('doi') == doi:
                continue
            owners = [indexed[key] for key in group if indexed[key].get('doi') == doi]
            journal_id = record.get('_nlm_journal_id')
            source_journal = normalize_title(source.get('journal'))
            if (len(owners) != 1 or not owners[0].get('_nlm_journal_id') or not journal_id
                    or owners[0]['_nlm_journal_id'] == journal_id
                    or not source_journal or source_journal != normalize_title(record.get('journal'))):
                continue
            if url_identifiers(source.get('link') or source.get('url')).get('pmid') != pmid:
                continue
            receipt = record['record_provenance']
            corrected = {**source, '_disputed_doi': doi, 'doi': record.get('doi', ''),
                         'record_provenance': receipt}
            corrected.pop('DOI', None)
            check = source.get('_verify')
            discard_check = isinstance(check, dict) and identity_fields(check).get('doi') == doi
            if discard_check:
                corrected.pop('_verify', None)
            if bind_record_provenance(corrected, identity_fields(corrected), receipt)['status'] != 'confirmed':
                continue
            if source.get('snippet') == academic_snippet(source, source.get('abstract')):
                corrected['snippet'] = academic_snippet(corrected, source.get('abstract'))
            for row in (source, resolved):
                row.pop('DOI', None)
                if discard_check:
                    row.pop('_verify', None)
                row.update(corrected)
            matched = True
            if trace:
                trace.record('source_identity_bridge', {'source_index': source['index'],
                             'status': 'doi_owned_by_other_pmid', 'doi': doi, 'pmid': pmid,
                             'owner_pmid': owners[0]['pmid'], 'provider': 'pubmed'})
        for pmid, record in indexed.items():
            found = identity_fields(record)
            if found.get('pmid') != pmid or found.get('doi') not in doi_only:
                continue
            for source in pmid_only.get(pmid, ()):
                ids = identity_fields(source)
                if any(found[k] != ids[k] for k in found.keys() & ids.keys()):
                    continue
                source.update({k: v for k, v in found.items() if not source.get(k)})
                source.setdefault('record_provenance', record['record_provenance'])
                matched = True
                if trace:
                    trace.record('source_identity_bridge', {'source_index': source['index'],
                                 'status': 'resolved', 'identifiers': found, 'provider': 'pubmed'})
        if matched:
            resolved_sources = reconcile_identities(resolved_sources)
    preprint_receipts = {
        row['doi']: row['record_provenance'] for row in resolved_sources
        if row.get('doi') and (row.get('record_provenance') or {}).get('record_state') == 'preprint'
        and row['identity_provenance'].get('record_state') == 'preprint'
    }
    for source,resolved in zip(sources,resolved_sources):
        source.update({k:v for k,v in identity_fields(resolved).items() if not source.get(k)})
        if resolved.get('record_provenance'):
            source.setdefault('record_provenance', resolved['record_provenance'])
        # Generic archive metadata can lack the version-specific IDs that the
        # reconciled source now carries. Reuse a preprint receipt only if all
        # of this locator's IDs and its supplied title bind to that receipt.
        receipt = preprint_receipts.get(source.get('doi'))
        if receipt and identity_provenance(source)['status'] == 'candidate':
            proof = identity_provenance({**source, 'record_provenance': receipt})
            if proof.get('record_state') == 'preprint':
                source['record_provenance'] = receipt
                if trace:
                    trace.record('source_identity_bridge', {'source_index': source['index'],
                                 'status': 'preprint_receipt_bound', 'identifiers': proof['identifiers']})


def resolve_versions(sources, fetcher, *, register=None, trace=None):
    # Title overlap orders bounded metadata lookups only. Only explicit relations
    # and matching identifiers below can establish a published version.
    journal_titles = [set(normalize_title(s.get('title')).split()) for s in sources
                      if s.get('journal') and not _preprint_server(s) and source_kind(s) != 'preprint']

    def lookup_priority(source):
        if any(rel.get('relation_type') in {'update_in', 'published_in'}
               for rel in source.get('related_articles') or []):
            return (0, 0)
        if not _preprint_server(source):
            return (2, 0)
        title = set(normalize_title(source.get('title')).split())
        overlap = max((len(title & other) / len(title | other) for other in journal_titles
                       if title and other), default=0)
        return (1, -overlap)

    ordered = sorted(sources, key=lookup_priority)
    for source in ordered:
        if source.get('version_resolution'):
            continue
        relations = [rel for rel in source.get('related_articles') or []
                     if rel.get('relation_type') in {'update_in', 'published_in'}]
        if not relations and hasattr(fetcher, 'preprint_publication'):
            try:
                relation = fetcher.preprint_publication(source)
            except Exception as exc:
                if trace:
                    trace.record('publication_version', {'source_index': source.get('index'),
                                 'status': 'publisher metadata unavailable', 'error_type': type(exc).__name__})
                continue
            if relation:
                source['related_articles'] = [*(source.get('related_articles') or []), relation]
                relations = [relation]
        for relation in relations:
            try:
                ids = identity_fields(relation)
                target = next((s for s in sources if s is not source
                    and any(identity_fields(s).get(k) == v for k,v in ids.items())
                    and not any(identity_fields(s)[k] != v for k,v in ids.items() if k in identity_fields(s))),None)
                if target is None:
                    record = fetcher.record(relation)
                    if record is None:
                        raise LookupError('Linked publication unavailable')
                    target = register_source(sources, from_epmc(record), register)
                if str(target['index']) == str(source['index']):
                    raise ValueError('Self-referencing publication update')
                source.setdefault('publication_versions', []).append({'relation_type':relation['relation_type'],
                    'index':target['index'],'doi':target.get('doi','')})
                source['version_resolution'] = 'Linked publication retrieved as a separate source; compare its text before citing it in place of this version.'
            except Exception as exc:
                source['version_resolution'] = 'Linked publication not retrieved (' + type(exc).__name__ + '); retain the original version and its evidence scope.'
            if trace:
                trace.record('publication_version', {'source_index':source.get('index'),
                    'relations':source.get('publication_versions', []),'status':source['version_resolution']})
