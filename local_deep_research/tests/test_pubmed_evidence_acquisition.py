"""Original PubMed evidence acquisition regressions."""
import ast
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Optional
import json
import pytest
from research_verify.citation_qc import CitationQc
from research_verify.publication import SourceCollector
from research_verify.semantics import DIMENSIONS

ROOT=Path(__file__).parents[2]
QUOTE="In cultured cells, M regulates proliferation."

def test_raw_abstract_preferred_over_enriched_metadata():
    class Judge:
        def invoke(self,prompt):
            return SimpleNamespace(content=json.dumps({"verdict":"supported","supporting_fragment":QUOTE,"reason":"fixture",
                "dimensions":{n:{"status":"matched","evidence_quote":QUOTE,"reason":"fixture"} for n in DIMENSIONS}}))
    record={"index":7,"doi":"10.1234/test","abstract":QUOTE,
            "full_content":QUOTE+" Engine-added journal rank: 100.","content_type":"abstract"}
    qc=CitationQc(Judge())
    check=qc.check(qc.extract_claims("In cultured cells, M regulates proliferation [7]."),
                   SourceCollector([record]))[0]
    assert check.verdict=="supported"
    assert check.citation_checks[0].source_field=="abstract"
    assert check.citation_checks[0].assessed_chars==len(QUOTE)

def test_pubmed_preview_always_keeps_locator_in_structured_metadata():
    from local_deep_research.web_search_engines.engines.search_engine_pubmed import PubMedSearchEngine

    summary = {'id': '12', 'title': 'A measurement article', 'link': 'https://pubmed.ncbi.nlm.nih.gov/12/',
               'pages': 'e035067', 'journal': 'Example Journal'}
    settings = SimpleNamespace(
        _optimize_query_for_pubmed=lambda query: query,
        _adaptive_search=lambda query: (['12'], 'fixture'),
        _get_article_summaries=lambda ids: [summary],
        _get_article_abstracts=lambda ids: {'12': QUOTE},
        include_authors_in_context=False, include_journal_in_context=False,
        include_full_date_in_context=False, include_year_in_context=False,
        include_citation_in_context=False, include_language_in_context=False,
        include_publication_type_in_context=False, include_pmid_in_context=False, include_doi_in_context=False,
    )
    preview, = PubMedSearchEngine._get_previews(settings, 'example journal')
    assert preview['journal_locator'] == 'e035067'
    assert preview['abstract'] == QUOTE and 'e035067' not in preview['snippet']


def test_pubmed_previews_keep_missing_summaries_from_the_same_efetch_batch():
    from defusedxml import ElementTree as ET
    from local_deep_research.web_search_engines.engines.search_engine_pubmed import PubMedSearchEngine

    original = {'id': '12', 'title': 'Existing record', 'link': 'https://pubmed.ncbi.nlm.nih.gov/12/'}
    article = '''<PubmedArticle><MedlineCitation><PMID>34</PMID><Article>
      <ArticleTitle>Survey of <i>Spartina</i> marshes</ArticleTitle>
      <Abstract><AbstractText>Observed sites included tidal creeks.</AbstractText></Abstract>
      <AuthorList><Author><LastName>Rivera</LastName><Initials>A</Initials></Author></AuthorList>
      <Journal><ISSN IssnType="Electronic">1234-5678</ISSN><Title>Coastal Studies</Title>
        <JournalIssue><PubDate><Year>2024</Year><Month>Oct</Month></PubDate></JournalIssue>
      </Journal></Article></MedlineCitation><PubmedData><ArticleIdList>
        <ArticleId IdType="pubmed">34</ArticleId><ArticleId IdType="doi">10.1234/estuary</ArticleId>
      </ArticleIdList></PubmedData></PubmedArticle>'''
    duplicate = article.replace('>34<', '>78<')
    unrequested = article.replace('>34<', '>56<')
    root = ET.fromstring(f'<PubmedArticleSet>{article}{duplicate * 2}{unrequested}</PubmedArticleSet>')
    requested = ['34', '12', '78']
    engine = SimpleNamespace(
        _optimize_query_for_pubmed=lambda query: query,
        _adaptive_search=lambda query: (requested, 'fixture'),
        _get_article_summaries=lambda ids: [original],
        _fetch_article_xml=lambda ids: root,
        _article_xml_cache=(tuple(requested), root),
        include_authors_in_context=False, include_journal_in_context=False,
        include_full_date_in_context=False, include_year_in_context=False,
        include_citation_in_context=False, include_language_in_context=False,
        include_publication_type_in_context=False, include_pmid_in_context=False, include_doi_in_context=False,
    )
    engine._get_article_abstracts = lambda ids: PubMedSearchEngine._get_article_abstracts(engine, ids)

    matches = PubMedSearchEngine._get_previews(engine, 'coastal marshes')

    assert [match['id'] for match in matches] == ['34', '12']
    assert matches[1]['title'] == original['title']
    restored = matches[0]
    assert restored['title'] == 'Survey of Spartina marshes'
    assert restored['abstract'] == 'Observed sites included tidal creeks.'
    assert restored['authors'] == ['Rivera A'] and restored['pubdate'] == '2024 Oct'
    assert restored['doi'] == '10.1234/estuary' and restored['eissn'] == '1234-5678'
    assert restored['record_provenance']['endpoint'].endswith('/efetch.fcgi')


@pytest.mark.parametrize("options,expected",[
    ({},False),({"get_abstracts":False},True),
    ({"search_snippets_only":True},True),
    ({"get_abstracts":False,"get_full_text":True},False)])
def test_pubmed_constructor_respects_original_content_request(options,expected):
    tree=ast.parse((ROOT/"local_deep_research/search_engine_pubmed.py").read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="PubMedSearchEngine")
    node=deepcopy(next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=="__init__"))
    start=next(i for i,n in enumerate(node.body) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
               and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=="__init__")
    node.body=ast.parse("preview_filters=[]").body+node.body[start:]
    cls=ast.ClassDef(name="Engine",bases=[ast.Name(id="Base",ctx=ast.Load())],
                    keywords=[],body=[node],decorator_list=[])
    class Base:
        def __init__(self,**kwargs):
            self.max_results=kwargs["max_results"]
            self.search_snippets_only=kwargs["search_snippets_only"]
    ns={"Base":Base,"Optional":Optional,"Dict":dict,"Any":Any,"BaseLLM":object}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[cls],type_ignores=[])),
                 "pubmed-initialization","exec"),ns)
    assert ns["Engine"](**options).search_snippets_only is expected
