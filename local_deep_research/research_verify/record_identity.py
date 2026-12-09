"""API-record provenance and literal metadata binding, without network requests.

These receipts document adapter processing, not cryptographic authentication,
peer review, relevance, source truth or claim entailment.
"""
from __future__ import annotations
import hashlib
import json
import re
from urllib.parse import urlsplit

from .publisher_identity import normalized_pii
from .textutil import extract_doi, normalize_title, publication_date_bounds


ENDPOINTS = {
    "europepmc": "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
    "pubmed": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
    "pubmed_efetch": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
    "pmc_efetch": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
    "pmc_fulltext": "https://www.ebi.ac.uk/europepmc/webservices/rest/",
    "crossref": "https://api.crossref.org/works/",
}


def _title(value):
    from .retrieval import html_text
    if isinstance(value, list):
        value = " ".join(x for x in value if isinstance(x, str))
    return " ".join(html_text(value if isinstance(value, str) else "").split())


def _pmid(value):
    value = str(value or "")
    return value if re.fullmatch(r"[1-9][0-9]*", value) else None


def make_record_provenance(provider, record):
    """Describe a returned record, deriving identifiers from that record only."""
    if provider not in ENDPOINTS or not isinstance(record, dict):
        return None
    ids, record_source, record_type = {}, "", []
    event_name, primary_url = "", ""
    journal, journal_abbreviation = "", ""
    related_articles, dates = [], {}
    if provider == "europepmc":
        record_id, record_source = str(record.get("id") or ""), str(record.get("source") or "")
        if not record_id or not record_source:
            return None
        if record_source == "MED" and not _pmid(record_id):
            return None
        if record_source in {"PMC", "PPR"} and not re.fullmatch(record_source+r"[1-9][0-9]*", record_id):
            return None
        pmid = _pmid(record.get("pmid") or (record_id if record_source == "MED" else None))
        pmcid = str(record.get("pmcid") or (record_id if record_source == "PMC" else "")).upper()
        doi = extract_doi(record.get("doi"))
        title = _title(record.get("title"))
        record_type = (record.get("pubTypeList") or {}).get("pubType") or []
        state = "preprint" if record_source == "PPR" else "indexed_record"
        if record_source in {"MED", "PMC"}:
            issue = record.get("journalInfo")
            venue = issue.get("journal") if isinstance(issue, dict) else None
            venue = venue if isinstance(venue, dict) else {}
            journal = _title(venue.get("title") or record.get("journalTitle"))
            journal_abbreviation = _title(venue.get("medlineAbbreviation") or venue.get("isoabbreviation"))
    elif provider in {"pubmed", "pubmed_efetch"}:
        record_id = _pmid(record.get("uid"))
        if not record_id or record.get("error"):
            return None
        pmid, pmcid, doi = record_id, "", extract_doi(record.get("doi"))
        serial_piis = set()
        for item in record.get("articleids") or []:
            if not isinstance(item, dict):
                continue
            if item.get("idtype") == "doi" and not doi:
                doi = extract_doi(item.get("value"))
            if item.get("idtype") == "pii":
                serial_piis.add(normalized_pii(item.get("value")))
            if item.get("idtype") == "pmc":
                pmcid = str(item.get("value") or "").upper()
        if len(serial_piis) == 1 and None not in serial_piis:
            ids["serial_pii"] = serial_piis.pop()
        title, record_type, state = _title(record.get("title")), record.get("pubtype") or [], "indexed_record"
        journal, journal_abbreviation = _title(record.get("fulljournalname")), _title(record.get("source"))
        for key in ("pubdate", "epubdate"):
            value = record.get(key)
            if isinstance(value, str) and publication_date_bounds({"pubdate": value}):
                dates[key] = value.strip()
    elif provider in {"pmc_efetch", "pmc_fulltext"}:
        pmcid = str(record.get("pmcid") or "").upper()
        if not re.fullmatch(r"PMC[1-9][0-9]*", pmcid):
            return None
        record_id, pmid, doi = pmcid, _pmid(record.get("pmid")), extract_doi(record.get("doi"))
        title, state = _title(record.get("title")), "indexed_record"
        journal = _title(record.get("journal"))
        if isinstance(record.get("article_type"), str):
            record_type = [record["article_type"]]
    else:
        doi = extract_doi(record.get("DOI"))
        if not doi:
            return None
        record_id, pmid, pmcid = doi.casefold(), None, ""
        title = _title(record.get("title"))
        record_type = [record["type"]] if isinstance(record.get("type"), str) else []
        if record_type == ["journal-article"]:
            containers = record.get("container-title")
            abbreviated = record.get("short-container-title")
            if isinstance(containers, list) and len(containers) == 1:
                journal = _title(containers[0])
            if isinstance(abbreviated, list) and len(abbreviated) == 1:
                journal_abbreviation = _title(abbreviated[0])
        if isinstance(record.get("event"), dict):
            event_name = _title(record["event"].get("name"))
        resource = record.get("resource")
        primary = resource.get("primary") if isinstance(resource, dict) else None
        if isinstance(primary, dict) and isinstance(primary.get("URL"), str):
            primary_url = primary["URL"]
        from .source_relations import crossref_relations
        related_articles = crossref_relations(record)
        state = "preprint" if record.get("subtype") == "preprint" else "registered_record"
    if pmid:
        ids["pmid"] = pmid
    if re.fullmatch(r"PMC\d+", pmcid):
        ids["pmcid"] = pmcid
    if doi:
        ids["doi"] = doi.casefold()
    if provider == "europepmc" and record_source == "PPR":
        ids["ppr"] = record_id
    if provider == "europepmc":
        # Other indexed collections can have opaque IDs. Preserve the API's
        # source/ID namespace without a biomedical-only source-code gate.
        ids["epmc_record"] = record_source+":"+record_id
    if not ids:
        return None
    if isinstance(record_type, str):
        record_type = [record_type]
    if any(str(t).casefold() in {"preprint", "prepublication"} for t in record_type):
        state = "preprint"
    venue = {"journal": journal} if journal and state != "preprint" else {}
    if venue and journal_abbreviation:
        venue["journal_abbreviation"] = journal_abbreviation
    return {"schema_version": "api-record-1",
            "provider": "pubmed" if provider == "pubmed_efetch" else provider,
            "endpoint": ENDPOINTS[provider], "record_id": record_id,
            "record_source": record_source, "identifiers": ids, "title": title,
            "record_types": record_type, "record_state": state,
            **venue, **dates,
            **({"event_name": event_name} if event_name else {}),
            **({"primary_url": primary_url} if primary_url else {}),
            **({"related_articles": related_articles} if related_articles else {}),
            "record_sha256": hashlib.sha256(json.dumps(record, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
            "scope": "bibliographic_metadata_only"}


def pubmed_xml_records(root, pmids, *, doi=None, pii=None):
    """Parse only explicitly requested and unambiguous records from EFetch."""
    from .retrieval import xml_text
    from .source_identity import identity_fields

    matching = {}
    duplicates = set()
    for article in root.findall("./PubmedArticle"):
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
        trials = article.findall(
            "MedlineCitation/Article/DataBankList/DataBank[DataBankName='ClinicalTrials.gov']"
            "/AccessionNumberList/AccessionNumber"
        )
        if trial_ids := sorted({item.text for item in trials if item.text and re.fullmatch(r"NCT[0-9]{8}", item.text)}):
            record["_pubmed_trial_ids"] = trial_ids
        authors = [node.findtext("CollectiveName") or " ".join(filter(None, (
            node.findtext("LastName"), node.findtext("Initials") or node.findtext("ForeName")
        ))) for node in article.findall("MedlineCitation/Article/AuthorList/Author")]
        if any(authors):
            record["authors"] = list(filter(None, authors))
        journal = article.find("MedlineCitation/Article/Journal")
        if journal is not None:
            issue_date = journal.find("JournalIssue/PubDate")
            if issue_date is not None:
                record["journal_pubdate"] = issue_date.findtext("MedlineDate") or " ".join(
                    value for field in ("Year", "Month", "Day") if (value := issue_date.findtext(field))
                )
            record.update({key: value for key, path in (
                ("issn", "ISSN[@IssnType='Print']"), ("eissn", "ISSN[@IssnType='Electronic']"),
                ("volume", "JournalIssue/Volume"), ("issue", "JournalIssue/Issue"),
            ) if (value := journal.findtext(path))})
        if not record.get("issn"):
            if linking_issn := article.findtext("MedlineCitation/MedlineJournalInfo/ISSNLinking"):
                record["issn"] = linking_issn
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
                record["epubdate"] = record["pubdate"]
        record["publication_years"] = sorted({
            value for value in [article.findtext("MedlineCitation/Article/Journal/JournalIssue/PubDate/Year"),
                                *(node.findtext("Year") for node in dates)]
            if value and re.fullmatch(r"[0-9]{4}", value)
        })
        if not record.get("pubdate") and len(record["publication_years"]) == 1:
            record["pubdate"] = record["publication_years"][0]
        article_ids = [{"idtype": "pmc", "value": record["pmcid"]}] if record.get("pmcid") else []
        if article_pii := next(iter(values.get("pii", ())), None):
            article_ids.append({"idtype": "pii", "value": article_pii})
        record["record_provenance"] = make_record_provenance("pubmed_efetch", {
            "uid": pmid, "title": record["title"], "doi": record.get("doi"),
            "fulljournalname": record.get("journal"),
            "source": article.findtext("MedlineCitation/Article/Journal/ISOAbbreviation"),
            "lang": record["language"], "pubtype": record["publication_types"],
            "articleids": article_ids,
        })
        records[pmid] = record
    return records

def bind_record_provenance(source, source_ids, receipt):
    """Check explicit identifiers/title against a receipt; never fuzzy match."""
    unknown = {"status": "candidate", "reason": "no_matching_api_record", "scope": "bibliographic_metadata_only"}
    if not isinstance(receipt, dict) or receipt.get("schema_version") != "api-record-1":
        return unknown
    provider = receipt.get("provider")
    endpoint = receipt.get("endpoint")
    if not (provider in {"pubmed", "europepmc", "crossref", "pmc_efetch", "pmc_fulltext"} and endpoint == ENDPOINTS[provider]
            or provider == "pubmed" and endpoint == ENDPOINTS["pubmed_efetch"]):
        return unknown
    if not re.fullmatch(r"[a-f0-9]{64}", str(receipt.get("record_sha256") or "")):
        return unknown
    ids = receipt.get("identifiers")
    if not isinstance(ids, dict) or not ids:
        return unknown
    local = dict(source_ids)
    # A provider index record is stable even when no DOI/PMID is supplied.
    url = str(source.get("link") or source.get("url") or "")
    host = None
    try:
        parsed = urlsplit(url)
        host = parsed.hostname
        if provider == "europepmc" and host in {"europepmc.org", "www.europepmc.org"}:
            match = re.fullmatch(r"/article/([^/]+)/([^/]+)/?", parsed.path)
            if match:
                local["epmc_record"] = match[1]+":"+match[2]
    except ValueError:
        pass
    evidence = {"provider": provider, "record_id": receipt.get("record_id"),
                "record_sha256": receipt["record_sha256"], "scope": "bibliographic_metadata_only"}
    def key_value(key, value):
        # DOI syntax is case-insensitive; opaque provider IDs need not be.
        return str(value).casefold() if key == "doi" else str(value)
    if any(key in ids and key_value(key, ids[key]) != key_value(key, value) for key, value in local.items()):
        return {**evidence, "status": "conflict", "reason": "record_identifier_mismatch"}
    if not local or any(key not in ids for key in local):
        return {**evidence, "status": "candidate", "reason": "identifiers_not_all_in_record"}
    local_title, remote_title = _title(source.get("title") or source.get("name")), receipt.get("title")
    if provider == "crossref" and local.get("doi") and host == "iopscience.iop.org":
        local_title = local_title.removesuffix(" - IOPscience")
    if local_title and not remote_title:
        return {**evidence, "status": "candidate", "reason": "record_title_unavailable"}
    # Same-ID bibliographic comparison uses the validator's existing cosmetic
    # normalization. This is not a title-only merge or scientific inference.
    if (local_title and normalize_title(local_title) != normalize_title(remote_title)
            and normalize_title(local_title) != normalize_title(_title(remote_title))):
        return {**evidence, "status": "conflict", "reason": "record_title_metadata_difference"}
    event_name = _title(receipt.get("event_name")) if provider == "crossref" else ""
    related_articles = receipt.get("related_articles") if provider == "crossref" else None
    venue = {key: value for key in ("journal", "journal_abbreviation")
             if receipt.get("record_state") != "preprint" and (value := _title(receipt.get(key)))}
    metadata = {key: receipt[key] for key in ("title", "pubdate", "epubdate") if receipt.get(key)}
    return {**evidence, "status": "confirmed", "reason": "api_record_metadata_bound",
            "record_state": receipt.get("record_state", "unknown"), "identifiers": ids,
            **venue, **metadata,
            **({"event_name": event_name} if event_name else {}),
            **({"related_articles": related_articles} if isinstance(related_articles, list) else {}),
            "record_types": receipt.get("record_types") or []}
