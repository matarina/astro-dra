"""Exact biomedical identifier bridges; metadata is never article evidence."""
import json
from types import SimpleNamespace

import pytest

from research_verify.evidence_fetch import EvidenceFetcher


def test_pmc_only_metadata_lookup_checks_the_requested_article():
    fetcher=EvidenceFetcher({})
    fetcher.permit=lambda **kw:None
    seen=[]
    def read(url,**kwargs):
        seen.append(kwargs['params']['query'])
        return json.dumps({'resultList':{'result':[
            {'source':'MED','id':'12','pmcid':'PMC99','doi':'10.1234/wrong'},
            {'source':'MED','id':'11','pmcid':'PMC22','doi':'10.1234/right'}]}})
    fetcher.read=read
    record=fetcher.record({'link':'https://pmc.ncbi.nlm.nih.gov/articles/PMC22/'})
    assert record and record['id']=='11' and seen==['PMCID:PMC22']


def test_exact_bridge_updates_only_identifiers_and_preserves_records():
    from research_verify.evidence_fetch import resolve_source_identities
    sources=[{'index':'7','pmid':'11','doi':'10.1234/right','abstract':'Original abstract.'},
             {'index':'9','link':'https://pmc.ncbi.nlm.nih.gov/articles/PMC22/','content':'Metadata only.'},
             {'index':'10','link':'https://pmc.ncbi.nlm.nih.gov/articles/PMC33/'}]
    seen=[]
    def record(source):
        seen.append(source['index'])
        return {'source':'MED','id':'11','pmcid':'PMC22','doi':'10.1234/right',
                'abstractText':'Do not substitute this fetched abstract.'}
    resolve_source_identities(sources,SimpleNamespace(record=record),required_ids={7,9})
    assert seen==['9'] and len(sources)==3
    assert sources[1]['pmid']=='11' and sources[0]['pmcid']=='PMC22'
    assert sources[1]['content']=='Metadata only.' and 'abstract' not in sources[1]
    assert 'pmid' not in sources[2]
    from research_verify.publication import publish_report
    from research_verify.config import VerifyConfig
    report=publish_report('The study reported its findings [7, 9].',sources,
                          cfg=VerifyConfig(enable_citation_qc=False))
    assert len(report.sources)==1 and report.sources[0].original_indices==[7,9]


@pytest.mark.parametrize(('pagination', 'expected'), [
    ('<Pagination><MedlinePgn>A940</MedlinePgn></Pagination>', 'A940'),
    ('<Pagination><StartPage>23</StartPage><EndPage>32</EndPage></Pagination>', '23-32'),
    ('<Pagination><MedlinePgn>e035067</MedlinePgn></Pagination>', 'e035067'),
    ('<ELocationID EIdType="doi">10.1234/record</ELocationID>', None),
])
def test_exact_pubmed_record_retains_only_the_supplied_citation_locator(pagination, expected):
    fetcher = EvidenceFetcher({})
    fetcher.permit = lambda **kwargs: None
    fetcher.read = lambda *args, **kwargs: f'''<PubmedArticleSet>
        <PubmedArticle><MedlineCitation><PMID>12</PMID><Article>
        <ArticleTitle>A measurement paper</ArticleTitle>{pagination}
        </Article></MedlineCitation><PubmedData><ArticleIdList>
        <ArticleId IdType="pii">S1234-5678(26)00001-0</ArticleId>
        </ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>'''
    record = fetcher._pubmed_records(['12'])['12']
    assert record.get('journal_locator') == expected
    assert record['record_provenance']['identifiers']['serial_pii'] == 'S1234567826000010'


def test_conflicting_or_failed_bridge_leaves_original_identity_intact():
    from research_verify.evidence_fetch import resolve_source_identities
    source={'index':7,'pmcid':'PMC22','content':'Original snapshot.'}
    for record in [lambda s:{'source':'MED','id':'11','pmcid':'PMC99'},
                   lambda s:(_ for _ in ()).throw(TimeoutError())]:
        sources=[dict(source)]
        resolve_source_identities(sources,SimpleNamespace(record=record),required_ids={7})
        assert sources==[source]


def test_converter_fallback_requires_an_exact_pmc_identifier():
    fetcher=EvidenceFetcher({});fetcher.permit=lambda **kw:None
    fetcher.read=lambda *a,**kw:json.dumps({'records':[
        {'pmcid':'PMC99','pmid':'12'}, {'pmcid':'PMC22','pmid':'11','doi':'10.1234/right'}]})
    assert fetcher.pmc_identifiers('PMC22')=={'pmcid':'PMC22','pmid':'11','doi':'10.1234/right'}


def test_partial_service_metadata_uses_converter_without_replacing_text():
    from research_verify.evidence_fetch import resolve_source_identities
    sources=[{'index':7,'pmcid':'PMC22','content':'Original snapshot.'}]
    fetcher=SimpleNamespace(record=lambda s:{'source':'PMC','id':'PMC22','pmcid':'PMC22'},
        pmc_identifiers=lambda s:{'pmcid':'PMC22','pmid':'11','doi':'10.1234/right'})
    resolve_source_identities(sources,fetcher,required_ids={7})
    assert sources[0]['pmid']=='11' and sources[0]['content']=='Original snapshot.'


def test_pubmed_locator_bridges_only_the_exact_doi_without_importing_evidence():
    from research_verify.config import VerifyConfig
    from research_verify.evidence_fetch import resolve_source_identities
    from research_verify.publication import publish_report

    sources = [
        {'index': 1, 'link': 'https://europepmc.org/article/MED/11'},
        {'index': 2, 'link': 'https://doi.org/10.1234/right', 'content': 'Publisher text.'},
        {'index': 3, 'link': 'https://pubmed.ncbi.nlm.nih.gov/12/'},
        {'index': 4, 'link': 'https://doi.org/10.1101/2025.01.01.123456', 'content': 'Preprint text.'},
    ]
    fetcher = EvidenceFetcher({})
    fetcher.permit = lambda **kw: None
    calls = []

    def read(url, *, params, **kwargs):
        calls.append(params['id'])
        return '''<PubmedArticleSet>
            <PubmedArticle><MedlineCitation><PMID>11</PMID><Article>
            <ArticleTitle>Indexed publication</ArticleTitle>
            <Abstract><AbstractText>Indexed abstract.</AbstractText></Abstract>
            </Article></MedlineCitation><PubmedData><ArticleIdList>
            <ArticleId IdType="doi">10.1234/right</ArticleId>
            </ArticleIdList></PubmedData></PubmedArticle>
            <PubmedArticle><MedlineCitation><PMID>12</PMID></MedlineCitation>
            <PubmedData><ArticleIdList><ArticleId IdType="doi">10.1234/unrelated</ArticleId>
            </ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>'''

    fetcher.read = read
    resolve_source_identities(sources, fetcher, required_ids=set())
    report = publish_report('Publisher text [1, 2]. Other sources [3, 4].', sources,
                            cfg=VerifyConfig(enable_citation_qc=False))
    assert calls == ['11,12']
    assert sources[0]['record_provenance']['identifiers'] == {'pmid': '11', 'doi': '10.1234/right'}
    assert 'abstract' not in sources[0] and 'content' not in sources[0]
    assert sources[1]['content'] == 'Publisher text.'
    assert 'doi' not in sources[2]
    assert [row.original_indices for row in report.sources] == [[1, 2], [3], [4]]


def test_archive_mirror_gets_verified_preprint_status_at_writer_handoff():
    from research_verify.evidence_fetch import from_epmc, resolve_source_identities
    from research_verify.record_identity import make_record_provenance
    from research_verify.source_identity import classify_source

    name = 'Observations on a measurement method'
    pubmed = make_record_provenance('pubmed_efetch', {
        'uid': '11', 'doi': '10.1234/preprint', 'title': name, 'pubtype': ['Journal Article', 'Preprint'],
        'articleids': [{'idtype': 'pmc', 'value': 'PMC22'}],
    })
    archive = from_epmc({'source': 'PMC', 'id': 'PMC22', 'title': name,
                         'pubTypeList': {'pubType': ['research-article', 'Journal Article']}})
    sources = [
        {'index': 1, 'link': 'https://pubmed.ncbi.nlm.nih.gov/11/', 'title': name,
         'record_provenance': pubmed, 'abstract': 'Indexed abstract.'},
        {**archive, 'index': 2, 'content': 'Archive material.'},
        {'index': 3, 'link': 'https://doi.org/10.1234/final', 'title': name},
        {**archive, 'index': 4, 'title': 'A different article title'},
    ]
    resolve_source_identities(sources, SimpleNamespace(), required_ids=set())
    original, mirror, final, conflict = map(classify_source, sources)
    assert original['publication_status'] == mirror['publication_status'] == 'preprint'
    assert mirror['document_type'] == 'preprint' and mirror['record_provenance'] == pubmed
    assert mirror['content'] == 'Archive material.' and mirror['link'] == archive['link']
    assert final['publication_status'] == 'unverified' and final['doi'] == '10.1234/final'
    assert conflict['identity_status'] == 'conflict' and conflict['record_provenance'] != pubmed


@pytest.mark.parametrize(('second_doi', 'second_nlm_id', 'corrected'), [
    ('', '789', True),
    ('10.1234/primary', '789', False),
    ('', '456', False),
])
def test_colliding_doi_requires_an_authoritative_owner_in_a_different_journal(second_doi, second_nlm_id, corrected):
    from research_verify.evidence_fetch import from_epmc, resolve_source_identities
    from research_verify.source_identity import identity_fields

    doi = '10.1234/primary'
    registered = [
        {'id': '11', 'source': 'MED', 'doi': doi, 'title': 'Primary article', 'abstractText': 'First abstract.',
         'journalInfo': {'journal': {'title': 'Primary Journal'}}},
        {'id': '22', 'source': 'MED', 'doi': doi, 'title': 'Another publication', 'abstractText': 'Second abstract.',
         'journalInfo': {'journal': {'title': 'Other Journal'}}},
    ]
    sources = [{**from_epmc(row), 'index': index} for index, row in enumerate(registered, 1)]
    sources[1]['_verify'] = {'doi': doi, 'verified': True}
    doi_xml = f'<ArticleId IdType="doi">{second_doi}</ArticleId>' if second_doi else ''
    xml = f'''<PubmedArticleSet>
       <PubmedArticle><MedlineCitation><PMID>11</PMID><Article>
       <ArticleTitle>Primary article</ArticleTitle><Journal><Title>Primary Journal</Title></Journal>
       </Article><MedlineJournalInfo><NlmUniqueID>456</NlmUniqueID></MedlineJournalInfo></MedlineCitation>
       <PubmedData><ArticleIdList><ArticleId IdType="doi">{doi}</ArticleId></ArticleIdList></PubmedData>
       </PubmedArticle>
       <PubmedArticle><MedlineCitation><PMID>22</PMID><Article>
       <ArticleTitle>Another publication</ArticleTitle><Journal><Title>Other Journal</Title></Journal>
       </Article><MedlineJournalInfo><NlmUniqueID>{second_nlm_id}</NlmUniqueID></MedlineJournalInfo></MedlineCitation>
       <PubmedData><ArticleIdList>{doi_xml}</ArticleIdList></PubmedData>
       </PubmedArticle>
       </PubmedArticleSet>'''
    fetcher = EvidenceFetcher({})
    fetcher.permit = lambda **kw: None
    calls = []

    def read(url, *, params, **kwargs):
        calls.append(params)
        return xml if 'efetch.fcgi' in url else json.dumps({'resultList': {'result': [registered[1]]}})

    fetcher.read = read
    resolve_source_identities(sources, fetcher, required_ids={2})
    assert len(calls) == 1 and calls[0]['id'] == '11,22'
    assert identity_fields(sources[0])['doi'] == doi
    assert identity_fields(sources[1]).get('doi') == (None if corrected else doi)
    assert sources[1]['content'] == 'Second abstract.'
    if corrected:
        assert sources[1]['record_provenance']['provider'] == 'pubmed'
        assert doi not in sources[1]['snippet'] and '_verify' not in sources[1]
        assert fetcher.record(sources[1]) is None


def test_matched_archive_returns_only_the_articles_own_identifiers():
    from research_verify.pmc_identity import article_text

    xml = '''<article><front><article-meta>
        <article-id pub-id-type="pmc">42</article-id>
        <article-id pub-id-type="pmid">71</article-id>
        <article-id pub-id-type="doi">10.1020/Trial</article-id>
        </article-meta></front><body><p>Measurements from the trial.</p></body>
        <back><ref-list><ref><pub-id pub-id-type="doi">10.1020/other</pub-id></ref></ref-list></back>
        </article>'''
    metadata = {}
    assert article_text(xml, {"pmcid": "PMC42"}, require_body=True, metadata=metadata)
    assert metadata["identifiers"] == {"pmcid": "PMC42", "pmid": "71", "doi": "10.1020/trial"}
    assert article_text(xml, {"pmcid": "PMC42", "doi": "10.1020/other"}, require_body=True) is None


def test_verified_pubmed_summary_carries_missing_bibliography_to_the_writer():
    from research_verify.evidence_fetch import resolve_source_identities
    from research_verify.record_identity import make_record_provenance

    receipt = make_record_provenance("pubmed", {
        "uid": "12", "doi": "10.1234/field", "title": "Published field study",
        "fulljournalname": "Journal of Measurements", "pubdate": "2024 Jan 05",
        "epubdate": "2023 Dec 18",
    })
    sources = [
        {"index": 1, "link": "https://pubmed.ncbi.nlm.nih.gov/12/",
         "content": "Supplied text.", "_verify": {"verified": True, "record_provenance": receipt}},
        {"index": 2, "link": "https://doi.org/10.1234/another",
         "title": "Another study", "_verify": {"verified": True, "record_provenance": receipt}},
    ]

    resolve_source_identities(sources, SimpleNamespace(), required_ids=set())

    assert {key: sources[0][key] for key in ("title", "journal", "pubdate", "epubdate", "content")} == {
        "title": "Published field study", "journal": "Journal of Measurements",
        "pubdate": "2024 Jan 05", "epubdate": "2023 Dec 18", "content": "Supplied text.",
    }
    assert "pubdate" not in sources[1] and "journal" not in sources[1]
