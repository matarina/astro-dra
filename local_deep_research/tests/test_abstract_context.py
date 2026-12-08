"""Large candidate pools retain complete abstracts and source identity."""
import ast
import json
from pathlib import Path
import re
from types import SimpleNamespace

import pytest

from research_verify.generation import format_source_documents, page_excerpts
from research_verify.pmc_identity import academic_url_ids, article_text
from test_generation_grounding import handler
from test_runtime_repairs import downloader

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize(("host", "has_methods", "reports_body"), [
    ("pmc.ncbi.nlm.nih.gov", False, False),
    ("pmc.ncbi.nlm.nih.gov", True, True),
    ("example.com", False, True),
])
def test_pmc_preprint_license_record_supplies_only_its_abstract(host, has_methods, reports_body):
    from research_verify.pmc_identity import publisher_html_view

    abstract = "The authors summarized a survey of shoreline temperatures."
    paper = "The investigators recorded hourly water temperatures at ten sites."
    author = "<p>Dr. Catherine Researcher, Coastal Measurement Institute.</p>"
    notice = ("<section><h2>Full Text Availability</h2>"
              "<p>The license terms do not permit archiving in PMC.</p></section>")
    methods = f"<section><h2>Methods</h2><p>{paper}</p></section>" if has_methods else ""
    html = ("<article><h1>Coastal survey</h1>" + author * 16
            + '<section class="main-article-body"><section class="abstract">'
            + f"<h2>Abstract</h2><p>{abstract}</p></section>{methods}{notice}</section></article>")
    body, summary, _ = publisher_html_view(html, f"https://{host}/articles/PMC1234/")

    assert abstract in summary
    assert bool(body) is reports_body
    if has_methods:
        assert paper in body


def documents(count=500, length=1800):
    return [SimpleNamespace(page_content=(f'Original evidence {i}. ' + 'x' * length),
             metadata={'index': i, 'title': f'Paper {i}', 'source': f'https://example.org/{i}',
                       'evidence_type': 'abstract (not the full paper)',
                       'abstract': f'Original evidence {i}. ' + 'x' * length})
            for i in range(1, count + 1)]


def test_203_papers_keep_full_abstracts_instead_of_394_character_slices():
    docs = documents(203, 700)
    calls = []
    rendered = format_source_documents(docs, 'Evidence?', selector=lambda p: calls.append(p))
    assert calls == []
    assert all(doc.metadata['abstract'] in rendered for doc in docs)
    assert 'complete supplied abstract' in rendered


def test_large_pool_is_batched_then_writer_gets_original_abstracts_with_sparse_ids():
    docs = documents()
    original = [doc.page_content for doc in docs]
    prompts = []
    def select(prompt):
        prompts.append(prompt)
        ids = list(map(int, re.findall(r'^\[(\d+)\]$', prompt, re.M)))
        assert all(docs[i - 1].metadata['abstract'] in prompt for i in ids)
        return json.dumps({"selected_source_ids": ids[-4:][::-1]})
    rendered = format_source_documents(docs, 'Question', selector=select)
    ids = list(map(int, re.findall(r'^\[(\d+)\]$', rendered, re.M)))
    assert len(prompts) > 1 and 0 < len(ids) < 500
    assert len(rendered) <= 200000
    assert all(docs[i - 1].metadata['abstract'] in rendered for i in ids)
    assert max(ids) == 500  # late candidates participate, original IDs survive
    assert original == [doc.page_content for doc in docs]
    assert all(len(p) < 52000 for p in prompts)


@pytest.mark.parametrize('reply', ['I select 999.', '{"selected_source_ids": [999]}',
                                   '{"selected_source_ids": [true]}', '{"selected_source_ids": []}'])
def test_selection_outage_cannot_invent_sources_or_shorten_abstracts(reply):
    docs = documents(12, 1200)
    rendered = format_source_documents(docs, 'Question', selector=lambda p: reply, max_chars=6000)
    ids = list(map(int, re.findall(r'^\[(\d+)\]$', rendered, re.M)))
    assert not ids
    assert len(rendered) <= 6000
    assert all(docs[i - 1].metadata['abstract'] in rendered for i in ids)


def test_writer_retains_abstract_when_fetched_body_is_added():
    abstract = 'The abstract reports no benefit. ' * 60
    raw = 'Introduction.\n\n' * 1000 + 'Endpoint analysis found no benefit.'
    seen = []
    writer = handler(SimpleNamespace(invoke=lambda p: seen.append(p) or SimpleNamespace(content='No benefit [17].')))
    writer.analyze_followup('Endpoint analysis?', [{'index': 17, 'abstract': abstract,
                            'fetched_content': raw}], '', 0)
    assert abstract in seen[-1] and 'Endpoint analysis found no benefit.' in seen[-1]


def test_writer_gets_visible_article_reference_locators_when_numbers_overlap():
    seen = []
    writer = handler(SimpleNamespace(invoke=lambda prompt: seen.append(prompt)
                                      or SimpleNamespace(content='Study methods [7].')))
    writer.analyze_followup('Which methodology did this study cite?', [
        {
            'index': 7,
            'link': 'https://example.org/owner',
            'fetched_content': 'The method cites [article-ref:11] and [article-ref:14].',
            '_body_references': {'11': 'PMID 12345678', '14': 'PMID 23456789',
                                 '17': 'PMID 34567890'},
        },
        {'index': 11, 'pmid': '45678901', 'link': 'https://example.org/other', 'abstract': 'Another study.'},
        {'index': 17, 'link': 'https://example.org/third', 'abstract': 'Another study.'},
    ], '', 0)

    assert "Source [7] own bibliography" in seen[-1]
    assert '11 → PMID 12345678' in seen[-1]
    assert 'Report source [11] has a different PMID (45678901)' in seen[-1]
    assert '14 → PMID 23456789' not in seen[-1]
    assert '17 → PMID 34567890' not in seen[-1]


def test_page_view_searches_beyond_old_10k_limit_and_retains_original_text():
    raw = 'Unrelated introduction.\n\n' * 1800 + 'Methods\n\nEndpoint regression analysis used a mixed-effects model.'
    assert raw.index('Endpoint regression') > 10000
    view = page_excerpts(raw, 'Endpoint regression mixed-effects', budget=18000)
    assert 'Endpoint regression analysis used a mixed-effects model.' in view
    assert len(view) < 18500
    assert raw.endswith('mixed-effects model.')


def test_claim_directed_query_reaches_distant_methods_passage_without_scientific_rules():
    abstract = 'The study analyzed a tumor cohort with transcriptomics.'
    body = ('Introduction.\n\n' * 900
            + 'Methods\n\nThe spatial assay used 10x Genomics Visium on seven samples.\n\n'
            + 'Results\n\nThe study found an association.')
    doc = SimpleNamespace(page_content=abstract + '\n\n' + body, metadata={
        'index': 13, 'title': 'Study', 'source': 'https://example.org/13',
        'abstract': abstract, 'evidence_type': 'retrieved text (completeness unconfirmed)'})
    query = 'Which spatial platform and sample count did the draft claim? Visium seven samples'
    rendered = format_source_documents([doc], query, max_chars=6000)
    assert '10x Genomics Visium' in rendered and 'seven samples' in rendered


@pytest.mark.parametrize('url, expected', [
    ('https://europepmc.org/article/MED/123', ('123', None)),
    ('https://www.europepmc.org/article/PMC/PMC456', (None, 'PMC456')),
    ('https://europepmc.org/articles/PMC456', (None, 'PMC456')),
    ('https://pmc.ncbi.nlm.nih.gov/articles/PMC456/', (None, 'PMC456')),
    ('https://example.org/?url=https://europepmc.org/article/MED/123', (None, None)),
    ('https://europepmc.org.evil.example/article/MED/123', (None, None)),
    ('https://europepmc.org/article/PPR/PPR123', (None, None)),
])
def test_academic_routing_uses_host_and_own_article_path(url, expected):
    assert academic_url_ids(url) == expected


def test_europepmc_med_download_reaches_text_api_without_html_or_pdf():
    d = downloader()
    calls = []
    d._fetch_text_from_europe_pmc = lambda pmid, pmcid: calls.append((pmid, pmcid)) or 'Verified original body.'
    d._download_pdf_content = lambda _: pytest.fail('Text API should succeed first')
    assert d._download_text('https://europepmc.org/article/MED/123') == b'Verified original body.'
    assert calls == [('123', None)]


def test_xml_body_does_not_spend_excerpt_budget_on_authors_and_references():
    xml = ('<article><front><article-meta><article-id pub-id-type="pmid">123</article-id>'
           '<title-group><article-title>Original title</article-title></title-group>'
           '<contrib-group><name>Irrelevant author</name></contrib-group>'
           '<abstract><p>Abstract finding.</p></abstract></article-meta></front>'
           '<body><sec><title>Methods</title><p>Endpoint regression did <italic>not</italic> improve.</p></sec></body>'
           '<back><ref-list><ref>Unrelated referenced claim.</ref></ref-list></back></article>')
    text = article_text(xml, {}, pmid='123')
    assert 'Abstract finding.' in text and 'Methods\n\nEndpoint regression did not improve.' in text
    assert 'Irrelevant author' not in text and 'Unrelated referenced claim' not in text


def test_bibliographic_lookup_leads_use_only_unambiguous_visible_cross_references():
    from research_verify.pmc_identity import reference_navigation

    xml = """<article><front><article-meta><article-id pub-id-type="pmid">123</article-id>
    </article-meta></front><body><p>Original records
    <xref ref-type="bibr" rid="a">4</xref><xref ref-type="bibr" rid="b">7</xref>
    <xref ref-type="bibr" rid="a">X</xref><xref ref-type="bibr" rid="b">X</xref>.</p></body>
    <back><ref-list><ref id="a"><element-citation><pub-id pub-id-type="pmid">42</pub-id>
    </element-citation></ref><ref id="b"><mixed-citation>Other paper
    <pub-id pub-id-type="doi">10.1000/example</pub-id></mixed-citation></ref></ref-list></back></article>"""
    lookup = {}
    text = article_text(xml, {}, "123", require_body=True, reference_lookup=lookup)
    assert text == article_text(xml, {}, "123", require_body=True)
    assert lookup == {"4": "PMID 42", "7": "DOI 10.1000/example"}
    leads = reference_navigation("First [article-ref:4]. Again [article-ref:4]. See [7].", lookup)
    assert leads.count("PMID 42") == 1 and "10.1000/example" not in leads
    assert reference_navigation("See [article-ref:X].", lookup) == ""


def test_bibliographic_lookup_leads_exclude_ranges_and_prefer_single_pmid():
    from research_verify.pmc_identity import reference_locators

    references = {
        "5–7": "DOI 10.1000/correction, PMID 42",
        "5": "DOI 10.1000/correction, PMID 42",
        "Example et al.": "PMID 42",
        "7": "DOI 10.1000/other",
        "9": "PMID 91, PMID 92",
        "10": "DOI 10.1000/first, DOI 10.1000/second",
    }
    passage = "See [article-ref:5–7], [article-ref:5], [article-ref:Example et al.] and [article-ref:7]."
    assert reference_locators(passage, references, limit=2) == ["5 → PMID 42", "7 → DOI 10.1000/other"]
    assert reference_locators("See [article-ref:5–7], [article-ref:9] and [article-ref:10].", references) == []
    assert references["5"] == "DOI 10.1000/correction, PMID 42"


def test_lookup_leads_keep_the_label_when_superscript_is_inside_a_reference():
    from research_verify.pmc_identity import reference_locators

    xml = """<article><front><article-meta><article-id pub-id-type="pmid">123</article-id>
    </article-meta></front><body><p>Air temperature<sup>5</sup> and rainfall
    <xref ref-type="bibr" rid="r7"><sup>7</sup></xref>.</p></body>
    <back><ref-list><ref id="r7"><element-citation><pub-id pub-id-type="doi">10.1000/rain</pub-id>
    </element-citation></ref></ref-list></back></article>"""
    lookup = {}
    passage = article_text(xml, {}, "123", require_body=True, reference_lookup=lookup)
    assert reference_locators(passage, lookup) == ["7 → DOI 10.1000/rain"]
    archived = "[superscript:5] [article-ref: [superscript:7]] [article-ref: [superscript:5–7]]"
    assert reference_locators(archived, {**lookup, "5": "PMID 42", "5–7": "PMID 55"}) == [
        "7 → DOI 10.1000/rain",
    ]
