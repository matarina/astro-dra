"""General markup, source aliases, notice propagation, and private tool records."""
import json
from types import SimpleNamespace
import xml.etree.ElementTree as ET

import pytest

from research_verify.retrieval import html_text, xml_text, academic_snippet
from research_verify.source_identity import identity_fields, reconcile_identities
from research_verify.source_relations import epmc_relations, pubmed_relations, associated_notices
from research_verify.publication import publish_report
from research_verify.config import VerifyConfig
from research_verify.synthesis_trace import trace_context, record_tool_results
from test_source_collection import collector
from test_generation_grounding import handler
from test_synthesis_trace import read_stages
from research_verify.generation import format_source_documents


def test_jats_author_data_links_reach_the_bound_article_view():
    from research_verify.article_access import _store_body
    from research_verify.evidence_cards import additional_source_metadata
    from research_verify.pmc_identity import article_text

    doi = "10.1000/field-study"
    url = "https://example.org/datasets/field-study"
    xml = f'''<article xmlns:xlink="http://www.w3.org/1999/xlink">
      <front><article-meta><article-id pub-id-type="doi">{doi}</article-id>
      <article-id pub-id-type="pmid">123</article-id><title-group><article-title>Field study</article-title></title-group>
      </article-meta></front>
      <body><p>We measured site temperatures. <ext-link xlink:href="https://example.org/background">Background</ext-link></p></body>
      <back><notes notes-type="data-availability"><title>Data availability</title>
      <p>Measurements are available at <ext-link xlink:href="{url}">Temperature observations</ext-link>.
      <ext-link xlink:href="{url}">Duplicate download</ext-link></p></notes></back></article>'''
    source = {"doi": doi, "pmid": "123", "index": 7, "title": "Field study"}
    metadata = {}
    body = article_text(xml, source, pmid="123", require_body=True, metadata=metadata)
    _store_body(source, {**metadata, "body": body, "url": "https://example.org/article", "status": "retrieved_full_text"})
    doc = SimpleNamespace(page_content=source["fetched_content"], metadata={
        "index": 7, "title": source["title"], "additional_source_metadata": additional_source_metadata(source),
    })

    assert "Measurements are available at Temperature observations" in body
    assert source["author_data_links"] == [{"label": "Temperature observations", "url": url}]
    assert url in format_source_documents([doc]).views[7]["metadata"]


@pytest.mark.parametrize(("original_title", "already_verified"), [
    (None, False),
    ("An unrelated paper", False),
    ("An unrelated paper", True),
])
@pytest.mark.parametrize("title_from_archive", [False, True])
def test_registration_preserves_only_bound_index_metadata(
    monkeypatch, original_title, already_verified, title_from_archive,
):
    from research_verify import article_access
    from research_verify.record_identity import make_record_provenance
    from research_verify.registration_access import RegistrationAccess
    from research_verify.source_identity import identity_provenance

    doi = "10.1000/field-study"
    title = "A field study of summer temperatures"
    registered = {"link": f"https://doi.org/{doi}", "title": original_title}
    if already_verified:
        registered["_verify"] = {
            "verified": True,
            "record_provenance": make_record_provenance("pubmed", {
                "uid": "123", "doi": doi, "title": original_title,
                "articleids": [{"idtype": "pmc", "value": "PMC123"}] if title_from_archive else [],
            }),
        }

    def read(client, source):
        if title_from_archive:
            return {
                "body": "Measured summer temperatures.", "status": "retrieved_full_text",
                "url": f"https://doi.org/{doi}", "title": title,
                "identifiers": {"pmid": "123", "doi": doi, "pmcid": "PMC123"},
            }
        client.resolved_record = {
            "source": "MED", "id": "123", "pmid": "123", "doi": doi, "title": title,
        }
        client.archive_abstract = None
        return {"body": "Measured summer temperatures.", "status": "retrieved_full_text",
                "url": f"https://doi.org/{doi}"}

    monkeypatch.setattr(article_access.EvidenceFetcher, "source_article", read)
    c = collector()
    model = SimpleNamespace(invoke=lambda _: '{"selected_source_ids":[1]}')
    access = c.registration_access = RegistrationAccess(c, model, {}, "What was measured?")
    try:
        index = c.find_or_add_result(registered)
        access.wait_for(index)
        source = c.find_by_index(index)
    finally:
        access.finish()

    assert index == 1 and source["fetched_content"] == "Measured summer temperatures."
    if original_title is None:
        assert source["title"] == title
        if title_from_archive:
            assert source["pmcid"] == "PMC123"
        else:
            assert identity_provenance(source)["status"] == "confirmed"
    else:
        assert source["title"] == original_title
        assert "record_provenance" not in source
        if already_verified:
            assert identity_provenance(source)["provider"] == "pubmed"


@pytest.mark.parametrize(("url", "title", "rejected"), [
    ("https://pubmed.ncbi.nlm.nih.gov/?term=field", "[Invalid form] - Search Results - PubMed", True),
    ("https://pubmed.ncbi.nlm.nih.gov/?term=field", "Field - Search Results - PubMed", False),
    ("https://example.org/search?term=field", "[Invalid form] article", False),
])
def test_fetch_distinguishes_pubmed_error_pages_from_evidence(monkeypatch, url, title, rejected):
    from local_deep_research.advanced_search_system.tools.fetch import build_fetch_tool
    from local_deep_research.content_fetcher import ContentFetcher

    def fetch(self, requested_url, **kwargs):
        assert requested_url == url
        return {"status": "success", "url": requested_url, "title": title,
                "content": "The request returned this text."}

    monkeypatch.setattr(ContentFetcher, "fetch", fetch)
    sources = collector()
    message = build_fetch_tool("full", sources).invoke({"url": url})

    if rejected:
        assert "PubMed rejected" in message
        assert sources.find_by_url(url) is None
    else:
        assert "[1]" in message
        assert sources.find_by_url(url) == 1


@pytest.mark.parametrize("heading,registered", [
    ("# Checking your browser - reCAPTCHA", False),
    ("# Monitoring browser verification systems", True),
])
def test_fetch_distinguishes_pmc_verification_screen_from_article(monkeypatch, heading, registered):
    from local_deep_research.advanced_search_system.tools.fetch import build_fetch_tool
    from local_deep_research.content_fetcher import ContentFetcher

    def fetch(self, url, **kwargs):
        return {"status": "success", "url": url, "title": "",
                "content": heading + "\n\nDiscussion of reCAPTCHA behavior."}

    monkeypatch.setattr(ContentFetcher, "fetch", fetch)
    sources = collector()
    url = "https://pmc.ncbi.nlm.nih.gov/articles/pmid/12345/"
    message = build_fetch_tool("full", sources).invoke({"url": url})

    if registered:
        assert "[1]" in message
        assert sources.find_by_url(url) == 1
    else:
        assert "PMC returned a browser verification page" in message
        assert sources.find_by_url(url) is None


@pytest.mark.parametrize("body_available", [True, False])
def test_explicit_fetch_attempts_a_skipped_metadata_only_paper_once(monkeypatch, body_available):
    from local_deep_research.advanced_search_system.tools.fetch import build_fetch_tool
    from research_verify.evidence_fetch import EvidenceFetcher
    from research_verify.registration_access import RegistrationAccess

    monkeypatch.setenv("DRA_ARTICLE_ACCESS_AT_REGISTRATION", "1")
    retrieved = []

    def read(self, source):
        retrieved.append(source["pmid"])
        self.resolved_record = {"source": "MED", "id": "12345", "title": "A study of public parks"}
        self.archive_abstract = None
        if body_available:
            return {
                "body": "Study measurements.", "url": source["link"], "status": "retrieved_full_text",
                "identifiers": {"pmid": "12345", "doi": "10.1000/field-study", "pmcid": "PMC12345"},
            }

    monkeypatch.setattr(EvidenceFetcher, "source_article", read)
    sources = collector()
    model = SimpleNamespace(invoke=lambda _: '{"selected_source_ids":[]}')
    access = sources.registration_access = RegistrationAccess(sources, model, {}, "Find field measurements.")
    try:
        url = "https://europepmc.org/article/MED/12345"
        tool = build_fetch_tool("full", sources)
        first = tool.invoke({"url": url})
        second = tool.invoke({"source_id": 1})
        assert retrieved == ["12345"]
        assert sources.find_by_url(url) == 1
        registered = sources.find_by_index(1)
        assert registered["_article_route_complete"]
        if body_available:
            assert registered["doi"] == "10.1000/field-study"
            assert registered["pmcid"] == "PMC12345"
        expected = "Study measurements." if body_available else "Full text was not retrieved in this run."
        assert expected in first
        assert expected in second
    finally:
        access.finish()


@pytest.mark.parametrize("article_matches", [True, False])
def test_publisher_html_preserves_only_the_matching_articles_title(monkeypatch, article_matches):
    from research_verify import article_routes
    from research_verify.evidence_fetch import EvidenceFetcher

    doi = "10.1000/field-study"
    link = "https://example.org/articles/field-study"
    advertised_doi = doi if article_matches else "10.1000/different-paper"
    title = "A study of temperatures in urban parks"
    page = (f'<html><head><meta name="citation_doi" content="{advertised_doi}">'
            f'<meta name="citation_title" content="{title}"></head><body><article>'
            '<section><h2>Methods</h2><p>' + ("We logged air temperatures under tree canopies. " * 30)
            + "</p></section></article></body></html>")
    client = EvidenceFetcher(get=lambda: None, allow_browser=False)

    def read(url, **kwargs):
        client.final_url = link
        return page

    monkeypatch.setattr(client, "_resolve_archive_ids", lambda *_: (None, ""))
    monkeypatch.setattr(client, "read", read)
    monkeypatch.setattr(article_routes, "open_locations", lambda *_: [])
    article = client.source_article({"doi": doi, "link": link})

    if article_matches:
        assert article["title"] == title
        assert "We logged air temperatures" in article["body"]
    else:
        assert article is None
        assert any(event.get("status") == "identity_mismatch" for event in client.events)


@pytest.mark.parametrize("matching_doi", [True, False])
def test_pubmed_summary_title_survives_unavailable_full_text(monkeypatch, matching_doi):
    from research_verify import article_routes
    from research_verify.evidence_fetch import EvidenceFetcher, from_epmc

    pmid = "12345"
    doi = "10.1000/field-study"
    title = "Air temperature measurements under tree canopies"
    client = EvidenceFetcher(get=lambda: None, allow_browser=False)

    def read(url, **kwargs):
        if url.endswith("elink.fcgi"):
            return json.dumps({"linksets": []})
        if url.endswith("esummary.fcgi"):
            return json.dumps({"result": {pmid: {
                "uid": pmid, "title": title,
                "articleids": [{"idtype": "doi", "value": doi if matching_doi else "10.1000/other"}],
            }}})
        raise TimeoutError("Source unavailable")

    monkeypatch.setattr(client, "read", read)
    monkeypatch.setattr(article_routes, "open_locations", lambda *_: [])
    assert client.source_article({"pmid": pmid, "doi": doi}) is None
    metadata = from_epmc(client.resolved_record)
    assert metadata["title"] == (title if matching_doi else "")
    assert metadata["abstract"] == ""
    assert metadata["record_provenance"] is None


def test_missing_publisher_text_uses_only_a_complete_doi_bound_index_abstract(monkeypatch):
    from research_verify.evidence_fetch import EvidenceFetcher

    monkeypatch.delenv("UNPAYWALL_EMAIL", raising=False)
    doi = "10.1000/field-study"
    other_doi = "10.1000/other-study"
    payload = {"doi": f"https://doi.org/{doi}", "abstract_inverted_index": {
        "temperature": [2], "measured": [1], "We": [0],
    }}
    client = EvidenceFetcher(get=lambda: None, allow_browser=False)
    monkeypatch.setattr(client, "_resolve_archive_ids", lambda *_: (None, ""))

    def read(url, **kwargs):
        if url.startswith("https://api.openalex.org/works/"):
            assert "abstract_inverted_index" in kwargs["params"]["select"]
            return json.dumps(payload)
        raise TimeoutError("Publisher unavailable")

    monkeypatch.setattr(client, "read", read)
    monkeypatch.setattr(client, "read_bytes", read)
    assert client.source_article({"doi": doi}) is None
    assert client.archive_abstract == {
        "text": "We measured temperature",
        "url": f"https://api.openalex.org/works/https://doi.org/{doi}",
    }
    assert client.source_article({"doi": other_doi}) is None
    assert client.archive_abstract is None

    payload["abstract_inverted_index"]["temperature"] = [1]
    assert client.source_article({"doi": doi}) is None
    assert client.archive_abstract is None


def test_pmc_bibliographic_title_stays_on_one_line_without_changing_body():
    from research_verify.pmc_identity import article_text

    xml = """<article><front><article-meta>
        <article-id pub-id-type="pmid">123</article-id>
        <title-group><article-title>
        <sans-serif>Temperatures beneath</sans-serif>
        <italic>street trees</italic>
        </article-title></title-group>
        </article-meta></front><body><p>Observed values.</p></body></article>"""
    metadata = {}
    body = article_text(xml, {}, pmid="123", require_body=True, metadata=metadata)
    assert metadata["title"] == "Temperatures beneath street trees"
    assert body == article_text(xml, {}, pmid="123", require_body=True)
    assert "Temperatures beneath\nstreet trees" in body


@pytest.mark.parametrize("declared, binding", [(True, "confirmed"), (True, "other_page"),
                                                (True, "other_title"), (True, "unavailable"),
                                                (False, "no_field")])
def test_fetched_web_doi_binds_to_the_declared_page(monkeypatch, declared, binding):
    from local_deep_research.advanced_search_system.tools.fetch import build_fetch_tool
    from local_deep_research.content_fetcher import ContentFetcher
    from research_verify.evidence_fetch import EvidenceFetcher
    from research_verify.source_identity import identity_provenance

    url = "https://repository.example.org/field-study/"
    doi = "10.1000/preprint"
    title = "Temperatures beneath street trees"
    body = "Published version is https://doi.org/10.1000/journal.\n"
    if declared:
        body += f"\n## DOI\n\nhttps://doi.org/{doi}\n"
    record = {
        "DOI": doi, "type": "posted-content", "subtype": "preprint",
        "title": [title if binding != "other_title" else "An unrelated article"],
        "resource": {"primary": {"URL": url if binding != "other_page" else url + "elsewhere/"}},
    }
    calls = []

    def read(self, url, **kwargs):
        calls.append(url)
        if binding == "unavailable":
            raise TimeoutError("Registration service unavailable")
        return json.dumps({"message": record})

    monkeypatch.setattr(EvidenceFetcher, "read", read)
    monkeypatch.setattr(ContentFetcher, "fetch", lambda self, url, **kwargs: {
        "status": "success", "url": url, "source_type": "Web Page", "title": title, "content": body,
    })
    sources = collector()
    build_fetch_tool("full", sources).invoke({"url": url})
    fetched = sources.find_by_index(sources.find_by_url(url))
    assert fetched["fetched_content"] == body
    assert calls == ([f"https://api.crossref.org/works/{doi}"] if declared else [])
    if binding == "confirmed":
        assert fetched["doi"] == doi
        assert identity_provenance(fetched)["record_state"] == "preprint"
        report = publish_report("Observations [1].", [fetched], cfg=VerifyConfig(enable_citation_qc=False))
        assert report.sources[0].paper_id == f"doi:{doi}"
        assert report.sources[0].url == url
    else:
        assert not fetched.get("doi")


@pytest.mark.parametrize("accepted_path", ["paper.pdf", "different.pdf"])
@pytest.mark.parametrize("mode", ["full", "summary_focus_query"])
def test_repository_pdf_uses_its_own_record_and_keeps_its_source_index(monkeypatch, accepted_path, mode):
    from local_deep_research.advanced_search_system.tools.fetch import build_fetch_tool
    from local_deep_research.content_fetcher import ContentFetcher
    from research_verify.evidence_fetch import EvidenceFetcher

    record_url = "https://eprints.example.edu/123/"
    pdf_url = record_url + "2/paper.pdf"
    doi = "10.1000/field-study"
    title = "Temperatures beneath street trees"
    page = f"""<html><head>
      <meta name="eprints.doi" content="{doi}">
      <meta name="eprints.eprintid" content="123">
      <meta name="eprints.title" content="{title}">
      </head><body><div><a href="2/{accepted_path}">Download</a>
      <div class="ep_document_citation"><strong>Paper - Accepted Manuscript</strong></div>
      </div></body></html>"""

    def read(self, url, **kwargs):
        assert url == record_url
        self.final_url = url
        return page

    monkeypatch.setattr(EvidenceFetcher, "read", read)
    monkeypatch.setattr(ContentFetcher, "fetch", lambda self, url, **kwargs: {
        "status": "success", "url": url, "source_type": "PDF", "content": title + "\nObserved values.",
    })
    sources = collector()
    original = sources.find_or_add_result({"link": f"https://doi.org/{doi}", "doi": doi, "title": title})
    if mode == "full":
        build_fetch_tool(mode, sources).invoke({"url": pdf_url})
    else:
        model = SimpleNamespace(invoke=lambda _: "Observed values.")
        build_fetch_tool(mode, sources, model=model).invoke({"url": pdf_url, "focus": "Measurements"})
    index = sources.find_by_url(pdf_url)
    assert index and index != original
    fetched = sources.find_by_index(index)
    assert "Observed values." in fetched["fetched_content"]
    if accepted_path == "paper.pdf":
        assert fetched["doi"] == doi and fetched["_body_version"] == "acceptedVersion"
        assert fetched["_repository_record"] == record_url
        report = publish_report(f"Metadata [{original}]. Methods [{index}].",
                                [sources.find_by_index(original), fetched],
                                cfg=VerifyConfig(enable_citation_qc=False))
        assert len(report.sources) == 1
        assert f"Methods [[1]]({pdf_url})." in report.content
    else:
        assert not fetched.get("doi") and not fetched.get("_body_version")


@pytest.mark.parametrize("matching_title", [True, False])
@pytest.mark.parametrize("route", ["explicit", "registration"])
@pytest.mark.parametrize("registered_date", [None, "2025-02-08"])
@pytest.mark.parametrize("published_online", ["2024-12-19", "2024-12-19T23:58:00-0400"])
def test_pmc_bibliographic_metadata_survives_article_fetch(
    monkeypatch, matching_title, route, registered_date, published_online,
):
    from local_deep_research.advanced_search_system.tools.fetch import build_fetch_tool
    from research_verify.evidence_fetch import EvidenceFetcher
    from research_verify.registration_access import RegistrationAccess
    from research_verify.source_identity import classify_source

    url = "https://pubmed.ncbi.nlm.nih.gov/123/"
    title = "Temperatures beneath street trees"
    doi = "10.1000/field-study"
    xml = f"""<article article-type="research-article"><front>
        <journal-meta><journal-title-group><journal-title>Field Methods</journal-title>
        </journal-title-group></journal-meta><article-meta>
        <article-id pub-id-type="pmid">123</article-id><article-id pub-id-type="pmc">456</article-id>
        <article-id pub-id-type="doi">{doi}</article-id>
        <title-group><article-title>{title}</article-title></title-group>
        <pub-date date-type="pub" publication-format="print"><year>2025</year><month>2</month></pub-date>
        <pub-date pub-type="epub" iso-8601-date="{published_online}"><year>2024</year></pub-date>
        <pub-date date-type="accepted" iso-8601-date="2024-12-10"><year>2024</year></pub-date>
        <history><date date-type="received" iso-8601-date="2024-09-08"><year>2024</year></date></history>
        </article-meta></front><body><p>Observed values.</p></body></article>"""
    monkeypatch.setattr(EvidenceFetcher, "permit", lambda *args, **kwargs: None)
    monkeypatch.setattr(EvidenceFetcher, "read", lambda *args, **kwargs: xml)
    sources = collector()
    source = {"link": url, "pmcid": "PMC456", "doi": doi,
              "title": title if matching_title else "A different paper"}
    if registered_date:
        source["pubdate"] = registered_date
    if route == "explicit":
        index = sources.find_or_add_result(source)
        assert "Observed values." in build_fetch_tool("full", sources).invoke({"url": url})
    else:
        model = SimpleNamespace(invoke=lambda _: '{"selected_source_ids":[1]}')
        access = sources.registration_access = RegistrationAccess(sources, model, {}, "What was measured?")
        try:
            index = sources.find_or_add_result(source)
            access.wait_for(index)
        finally:
            access.finish()
    result = classify_source(sources.find_by_index(index))
    assert "Observed values." in result["fetched_content"]
    if matching_title:
        assert result["journal"] == "Field Methods"
        assert result["pubdate"] == (registered_date or "2025-02")
        assert result["epubdate"] == "2024-12-19"
        assert result["identity_status"] == "confirmed"
        assert result["document_type"] == "research_article"
    else:
        assert not result.get("journal") and not result.get("record_provenance")
        assert result.get("pubdate") == registered_date and not result.get("epubdate")


@pytest.mark.parametrize(("codes", "expected"), [
    ([], None),
    (["eng"], "eng"),
    (["eng", "fre"], ["eng", "fre"]),
])
def test_pubmed_record_preserves_all_publication_languages(monkeypatch, codes, expected):
    from research_verify.evidence_fetch import EvidenceFetcher

    tags = "".join(f"<Language>{code}</Language>" for code in codes)
    xml = f"""<PubmedArticleSet><PubmedArticle><MedlineCitation>
        <PMID>123</PMID><Article><ArticleTitle>Field study</ArticleTitle>
        {tags}</Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""
    client = EvidenceFetcher(get=lambda: None)
    monkeypatch.setattr(client, "read", lambda *_args, **_kwargs: xml)
    assert client._lookup_pubmed_record("123")["language"] == expected


@pytest.mark.parametrize(("supplied_abstract", "indexed_doi", "expected"), [
    ("", "10.1000/field-study", "Temperature was measured beneath tree canopies."),
    ("", "10.1000/different", None),
    ("Already supplied.", "10.1000/field-study", None),
])
def test_missing_article_uses_a_matching_pubmed_abstract(monkeypatch, supplied_abstract, indexed_doi, expected):
    from research_verify import article_routes
    from research_verify.evidence_fetch import EvidenceFetcher

    pmid, doi = "12345", "10.1000/field-study"
    requests = []
    client = EvidenceFetcher(get=lambda: None, allow_browser=False)

    def read(url, **kwargs):
        if url.endswith("efetch.fcgi"):
            requests.append(kwargs["params"]["id"])
            return f"""<PubmedArticleSet><PubmedArticle>
                <MedlineCitation><PMID>{pmid}</PMID><Article><Language>eng</Language><Abstract>
                  <AbstractText>Temperature was measured beneath tree canopies.</AbstractText>
                </Abstract></Article></MedlineCitation>
                <PubmedData><ArticleIdList><ArticleId IdType="doi">{indexed_doi}</ArticleId>
                </ArticleIdList></PubmedData>
            </PubmedArticle></PubmedArticleSet>"""
        raise TimeoutError("Source unavailable")

    monkeypatch.setattr(client, "read", read)
    monkeypatch.setattr(article_routes, "open_locations", lambda *_: [])
    assert client.source_article({"pmid": pmid, "doi": doi, "abstract": supplied_abstract}) is None
    assert requests == ([] if supplied_abstract else [pmid])
    if expected:
        assert client.archive_abstract["text"] == expected
        assert client.archive_abstract["url"] == f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        assert client.archive_abstract["language"] == "eng"
        receipt = client.archive_abstract["record_provenance"]
        assert receipt["provider"] == "pubmed"
        assert receipt["endpoint"].endswith("/efetch.fcgi")
        assert receipt["identifiers"] == {"pmid": pmid, "doi": doi}
    else:
        assert client.archive_abstract is None


@pytest.mark.parametrize(("registered_title", "previous_language", "expected"), [
    ("Field studies", None, "confirmed"),
    ("A different paper", None, "pending"),
    ("Field studies", "jpn", "excluded"),
])
def test_explicit_fetch_registers_pubmed_language_only_with_a_bound_record(
    monkeypatch, registered_title, previous_language, expected,
):
    from local_deep_research.advanced_search_system.tools.fetch import _fetch_paper
    from research_verify.evidence_fetch import EvidenceFetcher
    from research_verify.record_identity import make_record_provenance
    from research_verify.source_identity import identity_provenance
    from research_verify.task_eligibility import assess_eligibility

    pmid, title = "12345", "Field studies"
    receipt = make_record_provenance("pubmed_efetch", {
        "uid": pmid, "title": title, "lang": ["eng", "fra"],
    })

    def source_article(client, source):
        client.archive_abstract = {
            "text": "Shade was measured under the trees.",
            "url": source["link"],
            "language": ["eng", "fra"],
            "record_provenance": receipt,
        }

    monkeypatch.setattr(EvidenceFetcher, "source_article", source_article)
    sources = collector()
    source = {"pmid": pmid, "link": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
              "title": registered_title}
    if previous_language:
        source.update(language=previous_language, record_provenance=make_record_provenance("pubmed", {
            "uid": pmid, "title": title, "lang": [previous_language],
        }))
    sources.find_or_add_result(source, "fetch")
    _fetch_paper(sources.find_by_index(1), {"pmid": pmid}, sources, None, {})
    registered = sources.find_by_index(1)
    plan = {"publication_languages": {"codes": ["fre"]}}
    results = assess_eligibility(None, plan, [], [registered], SimpleNamespace(record=lambda *_: None), {1})
    assert results[1]["status"] == expected
    assert identity_provenance(registered).get("provider") == ("pubmed" if registered_title == title else None)


@pytest.mark.parametrize("matching_doi", [True, False])
@pytest.mark.parametrize("mode", ["full", "summary_focus_query"])
def test_explicit_pubmed_metadata_can_establish_language_without_an_abstract(monkeypatch, matching_doi, mode):
    from local_deep_research.advanced_search_system.tools.fetch import build_fetch_tool
    from research_verify import article_routes
    from research_verify.evidence_fetch import EvidenceFetcher
    from research_verify.source_identity import identity_provenance

    pmid, doi, title = "12345", "10.1000/field-study", "Field studies"
    row = {"uid": pmid, "title": title, "lang": ["jpn"], "pubtype": ["Journal Article"],
           "fulljournalname": "Field Research", "pubdate": "2023",
           "articleids": [{"idtype": "doi", "value": doi if matching_doi else "10.1000/other"}]}
    hits = []

    def read(client, url, **kwargs):
        if url.endswith("esummary.fcgi"):
            hits.append(url)
            return json.dumps({"result": {pmid: row}})
        raise TimeoutError("No additional source content")

    monkeypatch.setattr(EvidenceFetcher, "read", read)
    monkeypatch.setattr(EvidenceFetcher, "permit", lambda *args, **kwargs: None)
    monkeypatch.setattr(article_routes, "open_locations", lambda *_: [])
    sources = collector()
    ids = {"pmid": pmid, "doi": doi}
    link = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    sources.find_or_add_result({**ids, "link": link, "title": title}, "fetch")
    calls = []
    model = SimpleNamespace(invoke=lambda prompt: calls.append(prompt))
    fetch = build_fetch_tool(mode, sources, model=model, overall_query="Identify the document.")
    args = {"url": link}
    if mode != "full":
        args["focus"] = "What language is this article written in?"
    response = fetch.invoke(args)
    registered = sources.find_by_index(1)
    assert len(hits) == 1 and not registered.get("abstract") and not calls
    if matching_doi:
        assert identity_provenance(registered)["provider"] == "pubmed"
        assert registered["language"] == ["jpn"]
        assert "Bibliographic metadata only." in response
        assert "Publication language: jpn" in response
        assert "Publication types: Journal Article" in response
        assert registered["pubdate"] == "2023" and registered["journal"] == "Field Research"
    else:
        assert not registered.get("record_provenance") and not registered.get("language")
        assert "Publication language:" not in response


@pytest.mark.parametrize(("declared", "redirect", "expected"), [
    ("same_article", False, "retrieved_repository_pdf"),
    ("same_article", True, None),
    ("different_article", False, None),
])
def test_jstage_overview_reads_only_its_declared_article_pdf(monkeypatch, declared, redirect, expected):
    from contextlib import nullcontext
    from types import SimpleNamespace
    import pdfplumber
    from research_verify import article_routes
    from research_verify.evidence_fetch import EvidenceFetcher

    doi = "10.1000/example"
    article_root = "https://www.jstage.jst.go.jp/article/journal/20/2/20_101"
    pdf_url = article_root + "/_pdf"
    other_pdf = article_root.replace("20_101", "20_102") + "/_pdf"
    declared_pdf = pdf_url if declared == "same_article" else other_pdf
    page = (f'<meta name="citation_doi" content="{doi}">'
            f'<meta name="citation_pdf_url" content="{declared_pdf}">'
            '<div id="article-overiew-abstract-wrap">The author abstract.</div>'
            '<p>Download citation information.</p>')
    monkeypatch.setattr(article_routes, "open_locations", lambda *_: [])
    page_text = SimpleNamespace(extract_text=lambda: "The original study results.")
    monkeypatch.setattr(pdfplumber, "open", lambda _: nullcontext(SimpleNamespace(pages=[page_text])))
    client = EvidenceFetcher(get=lambda: None, allow_browser=False, browser_interactions=False)
    client.record = lambda _: None

    def read(url, **kwargs):
        if url == f"https://doi.org/{doi}":
            client.final_url = article_root + "/_article/-char/ja/"
            return page
        raise TimeoutError("Unavailable route")

    def read_bytes(url, **kwargs):
        requested.append(url)
        client.final_url = other_pdf if redirect else pdf_url
        return b"%PDF-"

    requested = []
    client.read = read
    client.read_bytes = read_bytes
    article = client.source_article({"doi": doi, "title": "Example article"})
    assert (article or {}).get("status") == expected
    assert requested == ([pdf_url] if declared == "same_article" else [])
    assert client.archive_abstract["text"] == "The author abstract."
    if expected:
        assert article["url"] == pdf_url
        assert article["body"] == "The original study results."


def test_supplement_screening_keeps_the_body_excerpt_beside_its_abstract():
    from research_verify.evidence_flow import supplement

    question = "How did the authors monitor park temperatures?"
    recorded = {}
    body = "The authors recorded park temperatures using two independent sensors at each location."
    abstract = "The paper studies urban cooling."
    fetched = {"link": "https://example.org/field-study", "title": "Urban field study",
               "abstract": abstract, "fetched_content": body}
    metadata_only = {"link": "https://example.org/another-study", "title": "Another study",
                     "abstract": "This paper studies the urban heat island.",
                     "snippet": "Search index description."}
    issue = {"status": "insufficient_evidence", "request": {"kind": "web", "query": question}}
    fetcher = SimpleNamespace(web=lambda *_: [fetched, metadata_only])
    trace = SimpleNamespace(record=lambda stage, value: recorded.update({stage: value}))

    def select(prompt, *, trace, stage):
        recorded["prompt"] = prompt
        return '{"selected_source_ids":[0]}'

    sources = []
    assert supplement([issue], sources, fetcher, register=None, trace=trace,
                      question=question, invoke=select) == [1]
    assert "Abstract: " + abstract in recorded["prompt"]
    assert "Retrieved page excerpt: " + body in recorded["prompt"]
    assert "Search index description." not in recorded["prompt"]
    assert "_screening_body_excerpt" not in sources[0]


def test_markup_roles_do_not_become_name_suffixes_or_disappear():
    text = html_text('Instrument<sup>3</sup>; 10<sup>−3</sup>; H<sub>2</sub>O; Ca<sup>2+</sup>.')
    assert 'Instrument3' not in text and '[superscript:3]' in text
    assert '[superscript:−3]' in text and '[subscript:2]' in text
    assert '[superscript:2+]' in text
    assert html_text('GENE<i>1</i> did <b>not</b> improve. Version 3′.') == 'GENE1 did not improve. Version 3′.'


def test_typed_article_reference_remains_distinct_from_math_superscript():
    node = ET.fromstring('<p>Method<sup><xref ref-type="bibr" rid="R3">3</xref></sup> with 10<sup>3</sup> features.</p>')
    text = xml_text(node)
    assert 'Method3' not in text and '[article-ref:3]' in text
    assert '[superscript:3]' in text
    assert 'superscript: [article-ref' not in text


@pytest.mark.parametrize('url,expected', [
    ('https://www.nature.com/articles/s41467-024-54715-y?utm_source=test', {}),
    ('https://doi.org/10.1000/Example', {'doi': '10.1000/example'}),
    ('https://pubmed.ncbi.nlm.nih.gov/12345/', {'pmid': '12345'}),
    ('https://pmc.ncbi.nlm.nih.gov/articles/PMC12345/', {'pmcid': 'PMC12345'}),
    ('https://europepmc.org/article/MED/12345', {'pmid': '12345'}),
    ('https://link.springer.com/article/10.1186/s13046-025-03479-4', {'doi': '10.1186/s13046-025-03479-4'}),
    ('https://www.nature.com.evil.example/articles/s41467-024-54715-y', {}),
    ('https://example.org/?doi=10.1000/example&pmid=12345', {}),
    ('https://www.nature.com/articles/s41467-024-54715-y/figures/1', {}),
])
def test_identity_uses_only_known_article_url_structure(url, expected):
    assert identity_fields({'link': url}) == expected


def test_doi_prefix_from_record_matches_nature_article_suffix():
    from research_verify.source_identity import identity_provenance, source_kind, url_identifiers

    article = {'link': 'https://www.nature.com/articles/s41599-024-03983-6',
               'doi': '10.1057/s41599-024-03983-6'}
    assert identity_provenance(article)['status'] == 'candidate'
    assert url_identifiers(article['link'], declared_doi=article['doi']) == {'doi': article['doi']}
    assert not url_identifiers(article['link'], declared_doi='10.1057/s41599-024-03984-5')
    assert source_kind({'link': article['link']}) == 'publisher_article'


@pytest.mark.parametrize("redirected", [False, True])
def test_url_only_nature_read_binds_the_landing_pages_own_doi(redirected):
    from research_verify.evidence_fetch import EvidenceFetcher

    url = "https://www.nature.com/articles/palcomms20146"
    final = "https://www.nature.com/articles/other-paper" if redirected else url
    doi = "10.1057/palcomms.2014.6"
    calls = []
    paragraph = (
        "The researchers recorded water levels at twelve survey sites. "
        "Each observation was paired with an independent soil sample."
    )

    class Replay(EvidenceFetcher):
        def read(self, requested_url, **options):
            calls.append(requested_url)
            assert requested_url == url
            self.final_url = final
            return f"""<html><head><link rel="canonical" href="{final}">
            <meta name="citation_title" content="Article record">
            <meta name="citation_doi" content="{doi}"></head>
            <body><article><h2>Methods</h2><p>{paragraph}</p></article></body></html>"""

    reader = Replay(get=True, allow_browser=False)
    article = reader.source_article({"link": url})
    assert calls == [url]
    if redirected:
        assert article is None
        assert not reader.resolved_record
    else:
        assert article["identifiers"] == {"doi": doi}
        assert paragraph in article["body"]


def test_acquired_publisher_body_preserves_its_marked_abstract(monkeypatch):
    from research_verify.article_access import prepare_article_access
    from research_verify.evidence_fetch import EvidenceFetcher

    url = "https://www.nature.com/articles/palcomms20146"
    doi = "10.1057/palcomms.2014.6"
    abstract = "The authors report overall results from twelve independently measured sites."
    methods = "The authors describe how the field measurements were obtained and recorded. " * 12

    class Replay(EvidenceFetcher):
        def read(self, requested_url, **options):
            assert requested_url == url
            self.final_url = url
            return f"""<html><head><link rel="canonical" href="{url}">
            <meta name="citation_title" content="Article record">
            <meta name="citation_doi" content="{doi}"></head>
            <body><article><section data-title="Abstract"><h2>Abstract</h2><p>{abstract}</p></section>
            <section data-title="Methods"><h2>Methods</h2><p>{methods}</p></section>
            </article></body></html>"""

    monkeypatch.setattr("research_verify.article_access.EvidenceFetcher", Replay)
    source = {"index": "1", "link": url}
    prepare_article_access([source], {}, SimpleNamespace(record=lambda *_: None))

    assert source["doi"] == doi
    assert methods.strip() in source["fetched_content"]
    assert abstract in source["abstract"]
    assert "field measurements" not in source["abstract"]
    assert source["_abstract_url"] == url


def test_fetch_reuses_existing_article_and_keeps_acquired_text():
    c = collector()
    hits = [{'title': 'Study', 'doi': '10.1038/s41467-024-54715-y', 'pmid': '12345',
             'link': 'https://pubmed.ncbi.nlm.nih.gov/12345/', 'abstract': 'Original abstract.'}]
    c.add_results(hits)
    n = c.find_or_add_result({'title': 'Study | Publisher',
          'link': 'https://www.nature.com/articles/s41467-024-54715-y',
          'doi': '10.1038/s41467-024-54715-y', 'fetched_content': 'Acquired original methods.'}, 'fetch')
    assert n == 1 and len(c.results) == 1
    assert c.results[0]['abstract'] == 'Original abstract.'
    assert c.results[0]['fetched_content'] == 'Acquired original methods.'


def test_publication_resolves_aliases_in_both_citation_orders_without_mutating_text():
    sources = [{'index': 8, 'link': 'https://pubmed.ncbi.nlm.nih.gov/12345/', 'abstract': 'Abstract.'},
               {'index': 9, 'pmid': '12345', 'doi': '10.1000/article', 'link': 'https://example.org/article', 'fetched_content': 'Methods.'}]
    original = [dict(s) for s in sources]
    for text in ['A [8]. B [9].', 'B [9]. A [8].']:
        p = publish_report(text, sources, cfg=VerifyConfig(enable_verify=False))
        assert len(p.sources) == 1 and set(p.sources[0].original_indices) == {8, 9}
        assert p.report_body == text and p.sources[0].paper_id == 'doi:10.1000/article'
    assert sources == original


@pytest.mark.parametrize("verified", [True, False])
def test_publication_uses_stable_ids_from_a_bound_verification_record(verified):
    from research_verify.record_identity import make_record_provenance

    doi = "10.1000/field-study"
    sources = [
        {"index": 8, "link": "https://pubmed.ncbi.nlm.nih.gov/12345/",
         "_verify": {"verified": verified, "record_provenance": make_record_provenance("pubmed", {
             "uid": "12345", "doi": doi, "title": "A field study",
         })}},
        {"index": 9, "link": f"https://doi.org/{doi}", "title": "A field study"},
    ]
    for body in ("A [8]. B [9].", "B [9]. A [8]."):
        publication = publish_report(body, sources, cfg=VerifyConfig(enable_verify=False))
        assert publication.report_body == body
        assert len(publication.sources) == (1 if verified else 2)
        if verified:
            assert set(publication.sources[0].original_indices) == {8, 9}
            assert publication.sources[0].paper_id == f"doi:{doi}"
    assert "doi" not in sources[0]


def test_conflicting_identifiers_and_same_titles_do_not_force_merge():
    records = [{'index': 1, 'pmid': '12', 'doi': '10.1000/a', 'title': 'Same title'},
               {'index': 2, 'pmid': '12', 'doi': '10.1000/b', 'title': 'Same title'}]
    normalized = reconcile_identities(records)
    assert normalized[0]['doi'] != normalized[1]['doi']
    p = publish_report('A [1]. B [2].', records, cfg=VerifyConfig(enable_verify=False))
    assert len(p.sources) == 2
    assert identity_fields({'doi': '10.1000/explicit', 'link': 'https://doi.org/10.1000/other'}) == {'doi': '10.1000/explicit'}


def test_notice_metadata_from_both_engines_is_explicit_not_title_guessed():
    raw = {'commentCorrectionList': {'commentCorrection': [{'type': 'Erratum in', 'source': 'MED', 'id': '200',
             'reference': 'Correction doi: 10.1000/notice.'}]}}
    relationships = epmc_relations(raw)
    assert relationships[0]['relation_type'] == 'erratum_in'
    xml = ET.fromstring('<PubmedArticle><CommentsCorrectionsList><CommentsCorrections RefType="ErratumIn"><PMID>200</PMID><RefSource>doi: 10.1000/notice.</RefSource></CommentsCorrections></CommentsCorrectionsList></PubmedArticle>')
    assert pubmed_relations(xml) == relationships
    assert 'https://pubmed.ncbi.nlm.nih.gov/200/' in academic_snippet({'related_articles': relationships}, 'Abstract')


def test_bare_identifier_verification_uses_one_record_that_can_bind_pmid_and_doi():
    import asyncio
    from research_verify.doi_validator import DoiValidator
    from research_verify.http_client import HttpResult
    from research_verify.source_identity import identity_provenance

    pmid, doi = "12345", "10.1000/field-study"
    calls = []

    async def get(url, *, params):
        calls.append(url)
        if "esummary" in url:
            return HttpResult(200, {"result": {pmid: {
                "uid": pmid, "title": "Field study",
                "articleids": [{"idtype": "doi", "value": doi}],
            }}}, "")
        return HttpResult(200, {"message": {"DOI": doi, "title": "Field study"}}, "")

    source = {"pmid": pmid, "doi": doi}
    result = asyncio.run(DoiValidator(SimpleNamespace(get=get)).verify(source))

    assert len(calls) == 1
    assert identity_provenance({**source, "_verify": result.model_dump()})["status"] == "confirmed"
    assert identity_provenance({**source, "doi": "10.1000/unbound",
                               "_verify": result.model_dump()})["status"] == "conflict"


def test_identifier_verification_carries_a_bound_missing_title(monkeypatch):
    import asyncio
    from local_deep_research.advanced_search_system.strategies.langgraph_agent_strategy import LangGraphAgentStrategy
    from research_verify.doi_validator import DoiValidator
    from research_verify.models import VerifyResult
    from research_verify.record_identity import make_record_provenance

    lookup = {
        1: ("10.1000/one", None, "A paper with a recovered title"),
        2: ("10.1000/two", "Retained title", "A conflicting title"),
        3: ("10.1000/three", None, "A paper at a different DOI"),
    }
    sources = collector()
    rows = [{"index": str(idx), "doi": doi, "link": f"https://doi.org/{doi}", "title": title}
            for idx, (doi, title, _) in lookup.items()]
    sources.add_results(rows)

    async def verify(self, sources, *, timeout):
        return {idx: VerifyResult(doi=doi, verified=True, record_provenance=make_record_provenance(
            "crossref", {"DOI": "10.1000/unbound" if idx == 3 else doi, "title": title}))
                for idx, (doi, _, title) in lookup.items()}

    monkeypatch.setattr(DoiValidator, "verify_many", verify)
    subject = SimpleNamespace(collector=sources, _run_async=asyncio.run)
    LangGraphAgentStrategy._attach_doi_verification(subject, rows)

    assert sources.find_by_index(1)["title"] == lookup[1][2]
    assert sources.find_by_index(2)["title"] == lookup[2][1]
    assert sources.find_by_index(3)["title"] is None


def test_verified_primary_landing_page_inherits_only_its_own_doi(monkeypatch):
    import asyncio
    from local_deep_research.advanced_search_system.strategies.langgraph_agent_strategy import (
        LangGraphAgentStrategy, SearchResultsCollector,
    )
    from research_verify.http_client import HttpClient, HttpResult
    from research_verify.source_identity import identity_provenance

    doi = "10.1000/field-experiment"
    title = "How tree shade changes urban temperatures"
    publisher = "https://publisher.example/abstracts/field-experiment"
    page = f"# Abstract 501\n\nCitation: {title}. https://doi.org/{doi}"
    rows = [
        {"index": 1, "link": f"https://doi.org/{doi}", "title": title},
        {"index": 2, "link": publisher, "title": "Abstract 501", "fetched_content": page},
        {"index": 3, "link": "https://repository.example/preprint/501", "fetched_content": page},
    ]
    calls = []

    async def get(self, url, **kwargs):
        calls.append(url)
        return HttpResult(200, {"message": {"DOI": doi, "title": [title], "resource": {
            "primary": {"URL": publisher}
        }}}, None)

    monkeypatch.setattr(HttpClient, "get", get)
    subject = SimpleNamespace(collector=SearchResultsCollector(all_links=rows), _run_async=asyncio.run)
    LangGraphAgentStrategy._attach_doi_verification(subject, rows)

    assert calls == [f"https://api.crossref.org/works/{doi}"]
    assert rows[1]["doi"] == doi and rows[1]["title"] == title
    assert identity_provenance(rows[1])["status"] == "confirmed"
    assert rows[1]["fetched_content"] == page
    assert rows[2].get("doi") is None


def test_writer_distinguishes_a_bare_identifier_from_confirmed_metadata():
    from research_verify.record_identity import make_record_provenance

    doi = "10.1000/confirmed-study"
    title = "A study of temperatures in urban parks"
    sources = [
        {"index": 1, "link": "https://doi.org/10.1000/unresolved-study"},
        {"index": 2, "link": f"https://doi.org/{doi}", "title": title,
         "record_provenance": make_record_provenance("crossref", {"DOI": doi, "title": title})},
    ]
    # The ordinary collector has populated the identifier from each DOI link.
    sources[0]["doi"] = "10.1000/unresolved-study"
    sources[1]["doi"] = doi
    documents = handler(SimpleNamespace())._create_documents(sources)
    rendered = format_source_documents(documents, "How were temperatures measured?")
    lead, confirmed = rendered.split("[2]\n", 1)
    assert "unverified bibliographic lead; no confirmed record or source text supplied" in lead
    assert "metadata only; no source text supplied" in confirmed


def test_notice_stays_with_selected_article_even_when_not_selected_itself():
    sources = [{'index': 9, 'title': 'Original', 'pmid': '100', 'link': 'https://pubmed.ncbi.nlm.nih.gov/100/',
                'abstract': 'Relevant original abstract. ' * 40,
                'related_articles': [{'relation_type': 'erratum_in', 'pmid': '200'}]},
               {'index': 10, 'title': 'Notice', 'pmid': '200', 'link': 'https://pubmed.ncbi.nlm.nih.gov/200/',
                'snippet': 'Correction published. No abstract available.', 'content_type': 'metadata'},
               {'index': 11, 'title': 'Other study', 'abstract': 'Other original material. ' * 220}]
    docs = handler(SimpleNamespace())._create_documents(sources)
    text = format_source_documents(docs, 'Question', selector=lambda _: '{"selected_source_ids": [9]}', max_chars=4000)
    assert '[9]\nTitle: Original' in text and '[10]\nTitle:' not in text
    assert 'RELATED PUBLICATION NOTICE' in text and 'Notice source index: 10' in text
    assert 'https://pubmed.ncbi.nlm.nih.gov/200/' in text and 'metadata only' in text
    assert len(text) <= 4000


@pytest.mark.parametrize("matching_title", [True, False])
def test_crossref_correction_reaches_writer_only_for_a_bound_record(matching_title):
    from research_verify.record_identity import make_record_provenance

    doi = "10.1000/field-study"
    notice_doi = "10.1000/field-study-correction"
    title = "Air temperatures beneath trees"
    receipt = make_record_provenance("crossref", {
        "DOI": doi, "title": [title],
        "updated-by": [{"DOI": notice_doi, "type": "correction"},
                       {"DOI": "10.1000/other-version", "type": "new_version"},
                       {"type": "correction"}],
    })
    source = {"index": 1, "link": f"https://doi.org/{doi}",
              "title": title if matching_title else "Another article",
              "abstract": "The study measured summer air temperatures.",
              "_verify": {"verified": True, "record_provenance": receipt}}
    docs = handler(SimpleNamespace())._create_documents([source])
    writer = str(format_source_documents(docs, "How was air temperature measured?"))
    assert ("RELATED PUBLICATION NOTICE" in writer) is matching_title
    assert (notice_doi in writer) is matching_title
    assert "other-version" not in writer
    if matching_title:
        assert "metadata only" in writer
        source["related_articles"] = [{"doi": notice_doi, "pmid": "456", "relation_type": "erratum_in"}]
        assert len(associated_notices([source])["1"]) == 1


def test_reverse_notice_relation_and_unretrieved_notice_are_carried():
    sources = [{'index': 1, 'pmid': '100', 'abstract': 'Original.',
                'related_articles': [{'relation_type': 'erratum_in', 'pmid': '300'}]},
               {'index': 2, 'pmid': '200', 'snippet': 'Published notice.',
                'related_articles': [{'relation_type': 'erratum_for', 'pmid': '100'}]}]
    docs = handler(SimpleNamespace())._create_documents(sources)
    first = format_source_documents(docs[:1], 'Question')
    assert '/300/' in first and '/200/' in first
    assert 'Notice text not retrieved' in first


def test_conflicting_notice_identifiers_do_not_attach_another_papers_text():
    sources = [{'index': 1, 'pmid': '100', 'abstract': 'Original.',
                'related_articles': [{'relation_type': 'erratum_in', 'pmid': '200', 'doi': '10.1000/notice'}]},
               {'index': 2, 'pmid': '200', 'doi': '10.1000/other', 'abstract': 'Unrelated notice text.'}]
    notice = associated_notices(sources)['1'][0]
    assert notice['source_index'] is None and notice['text'] == ''
    assert notice['doi'] == '10.1000/notice'


def test_nonrecord_entries_remain_ignored_by_document_adapter():
    docs = handler(SimpleNamespace())._create_documents([None, 'ignored', {'abstract': 'Original.'}])
    assert len(docs) == 1 and docs[0].page_content == 'Original.'


def test_tool_returns_are_private_and_keep_call_id(tmp_path, monkeypatch):
    monkeypatch.setenv('LDR_RESEARCH_TRACE_ENABLED', 'true')
    monkeypatch.setenv('LDR_RESEARCH_TRACE_DIR', str(tmp_path))
    with trace_context('tool-task'):
        record_tool_results([SimpleNamespace(type='tool', content='Actual tool return.', tool_call_id='call-123')])
    rows = read_stages(tmp_path)['tool_messages'][0]['messages']
    assert rows[0]['role'] == 'tool' and rows[0]['tool_call_id'] == 'call-123'
    assert rows[0]['content'] == 'Actual tool return.'
