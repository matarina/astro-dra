import hashlib
import json
from types import SimpleNamespace

import pytest

from research_verify.evidence_flow import parse_review
from research_verify.evidence_fetch import EvidenceFetcher
from research_verify.generation import format_source_documents
from research_verify.semantic_evidence import located_focus_sentences, semantic_passages
from research_verify.task_evidence import plan_evidence_gaps, task_coverage
from research_verify.task_eligibility import (
    assess_eligibility, carry_eligibility_quotes, eligibility_lists, missing_supporting_quotes,
)
from research_verify.task_plan import compile_search, validate_task_plan


def test_nominated_window_can_contribute_an_intact_paragraph_within_budget():
    from research_verify.evidence_selection import select_context_windows

    methods = "The authors studied tidal currents. " * 4
    background = "Earlier work tested stream conditions in several locations. " * 2
    result = "The instrument recorded salinity at 18 stations."
    body = "\n\n".join((methods.rstrip(), background.rstrip(), result))
    budget = len(methods.rstrip()) + len(result)
    windows = select_context_windows(
        body, "How many salinity stations?", window_chars=180, max_windows=2, overlap_chars=16,
        context_chars=budget, semantic_ranker=lambda query, parts: [2, 1],
        compact_paragraphs=True,
    )

    assert [w.text for w in windows] == [methods.rstrip(), result]
    assert all(w.text == body[w.start:w.end] for w in windows)
    assert sum(len(w.text) for w in windows) == budget


def test_semantic_passages_keep_original_locations_for_writer_and_review():
    specific = "Methods: molecular imaging distinguished 8 exposed and 6 control samples."
    secondary = "Appendix 2. The response cohort had 4 positive and 1 negative sample."
    noise = "\n\n".join("Introduction and prior work in the field. " * 40 for _ in range(14))
    body = noise + "\n\n" + specific + "\n\n" + secondary + "\n\nReferences\n\n" + noise

    def invoke(prompt):
        windows = json.loads(prompt.split("Source windows:\n", 1)[1])
        assert "References" not in windows.values()
        return json.dumps({"selected_source_ids": [int(i) for i, chunk in windows.items()
                                                   if specific in chunk or secondary in chunk]})

    passages, status = semantic_passages(body, "Group sizes by assay?", invoke)
    assert status == "screened"
    for item in passages:
        assert body[item["start"]:item["end"]] == item["text"]
        assert hashlib.sha256(item["text"].encode()).hexdigest() == item["sha256"]
    records = [dict(item, url="https://example.org/article") for item in passages]
    doc = SimpleNamespace(page_content=body, metadata={"index": 1, "abstract": "The abstract.",
                                                        "_evidence_passages": records})
    writer = format_source_documents([doc], "Broad topic")
    reviewer = format_source_documents([doc], "Different formulation")
    for rendered in (writer, reviewer):
        assert specific in rendered and secondary in rendered
        assert rendered.views[1]["evidence_passages"] == records


def test_focused_reader_keeps_original_notation_when_copying_a_rendered_sentence():
    original = "The measured T [subscript:a] was lower by 0.8 °C under the canopy."
    copied = "The measured T a was lower by 0.8 °C under the canopy."
    body = f"Study results\n\n{original}\n\nFurther measurements followed."
    window = {"start": 0, "end": len(body)}
    selected, = located_focus_sentences(body, copied, "temperature", [window])
    assert body[selected["start"]:selected["end"]] == selected["text"] == original
    assert selected["sha256"] == hashlib.sha256(original.encode()).hexdigest()
    assert not located_focus_sentences(body, copied.replace("0.8", "0.9"), "temperature", [window])
    assert not located_focus_sentences(body, copied, "temperature", [dict(window, end=15)])

    # Identical plain rendering can be an exponent or an index.
    ambiguous = body + "\n\n" + original.replace("subscript", "superscript")
    assert not located_focus_sentences(ambiguous, copied, "temperature", [{"start": 0, "end": len(ambiguous)}])


def test_worksheet_preserves_only_explicit_vertical_group_labels():
    from io import BytesIO

    from openpyxl import Workbook
    from research_verify.supplement_tables import _workbook_text, _worksheet_counts

    book = Workbook()
    sheet = book.active
    sheet.title = "Enrollment"
    sheet.append(["Subject", "Group"])
    sheet.append(["A", "Control"])
    sheet.append(["B", None])
    sheet.append(["C", "Exposure"])
    sheet.append(["D", None])
    sheet.append(["E", None])
    sheet.merge_cells("B2:B3")
    sheet.merge_cells("B4:B5")

    sparse = book.create_sheet("Sparse")
    sparse.append(["Measurements"])
    sparse.merge_cells("A1:B1")
    sparse.append(["A", "Control"])
    sparse.append([None, None])
    sparse.append(["B", None])
    sparse.merge_cells("B2:B4")
    raw = BytesIO()
    book.save(raw)
    book.close()

    text = _workbook_text(raw.getvalue())
    enrollment, sparse_range = (text[start:end] for start, end in text.sheet_ranges)
    assert '"Group": {"Control": 2, "Exposure": 2, "": 1}' in _worksheet_counts(enrollment)
    assert sparse_range == "Worksheet: Sparse\nRow 1\tMeasurements\nRow 2\tA\tControl\nRow 4\tB\tControl"


def test_worksheet_row_counts_exclude_a_title_above_the_headers():
    from research_verify.supplement_tables import _worksheet_counts

    sheet = ("Worksheet: Screening\n"
             "Row 1\tSupplementary Table 1. Screening record\n"
             "Row 2\tSpecimen\tRetained\n"
             "Row 3\tA\tTrue\nRow 4\tB\tFalse\nRow 5\tC\tTrue")
    counts = _worksheet_counts(sheet)
    assert "(3 rows below the header)" in counts
    assert '"Retained": {"True": 2, "False": 1}' in counts
    assert not _worksheet_counts(sheet.replace("Row 4", "Row 6"))
    assert not _worksheet_counts(sheet.replace("Specimen\tRetained", "Specimen\t\tRetained"))


@pytest.mark.parametrize("requests", (2, 4))
def test_europe_pmc_bulk_archive_preserves_workbook_locations(monkeypatch, requests):
    from io import BytesIO
    from zipfile import ZipFile

    from openpyxl import Workbook
    from research_verify import supplement_tables

    book = Workbook()
    book.active.append(["Group", "Observation"])
    book.active.append(["Exposure", 3])
    raw = BytesIO()
    book.save(raw)
    workbook = supplement_tables._workbook_text(raw.getvalue())
    bulk = BytesIO()
    with ZipFile(bulk, "w") as package:
        package.writestr("damaged.xlsx", b"invalid workbook")
        package.writestr("data.xlsx", raw.getvalue())
        package.writestr("notes.txt", "The authors describe the groups here.")

    calls = []
    client = EvidenceFetcher(get=lambda **kwargs: None, requests=requests)
    monkeypatch.setattr(supplement_tables, "pmc_table_supplements",
                        lambda *args: iter([("https://example.org/data.xlsx", workbook)]))

    def read(url, **kwargs):
        calls.append(url)
        assert kwargs["limit"] == 5_000_000
        return bulk.getvalue()

    monkeypatch.setattr(client, "read_bytes", read)
    evidence = list(client.supplements("PMC1"))
    assert len(calls) == 1
    assert len(evidence) == 2
    destination, text = evidence[0]
    assert destination.endswith("#data.xlsx" if requests == 2 else "/data.xlsx")
    assert text == workbook and text.sheet_ranges == workbook.sheet_ranges
    assert evidence[1][1] == "The authors describe the groups here."


def test_large_single_worksheet_goes_directly_to_passage_selection(monkeypatch):
    from research_verify import semantic_evidence, supplement_tables

    original = "Worksheet: Measurements\n" + "Original content from one worksheet.\n" * 400
    workbook = supplement_tables.WorkbookText([original])

    def read(text, question, invoke):
        assert text == original
        return [semantic_evidence._passage(text, 0, 23, question, "partial")], "partial"

    def select_worksheet(prompt):
        pytest.fail("The only worksheet needs passage selection, not worksheet selection")

    monkeypatch.setattr(semantic_evidence, "semantic_passages", read)
    passages, status = supplement_tables.supplement_passages(workbook, "Find the measurements", select_worksheet)
    assert passages[0]["text"] == original[:23]
    assert status == "partial"


@pytest.mark.parametrize("stage", ("review_targeted_reread", "task_evidence_reread"))
@pytest.mark.parametrize("named_table", (False, True))
def test_targeted_article_read_retains_word_table_columns_and_attachment_location(stage, named_table):
    from io import BytesIO
    from zipfile import ZipFile

    from research_verify.task_evidence import gather_evidence

    document = '''<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
      <w:body><w:p><w:r><w:t>Supplement table. Exposure by visit</w:t></w:r></w:p>
        <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Visit</w:t></w:r></w:p></w:tc>
          <w:tc><w:tcPr><w:gridSpan w:val="2"/></w:tcPr><w:p><w:r><w:t>Exposure arms</w:t></w:r></w:p></w:tc>
        </w:tr><w:tr><w:tc><w:p><w:r><w:t>Follow-up</w:t></w:r></w:p></w:tc>
          <w:tc><w:p><w:r><w:t>12</w:t></w:r></w:p><w:p><w:r><w:t>(9–14)</w:t></w:r></w:p></w:tc>
          <w:tc><w:p><w:r><w:t>18</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
      </w:body></w:document>'''
    raw = BytesIO()
    with ZipFile(raw, "w") as archive:
        archive.writestr("word/document.xml", document)
    url = "https://pmc-oa-opendata.s3.amazonaws.com/PMC17.2/table.docx"
    requests = []
    other_url = url.replace("table.docx", "other.docx")

    def read(requested, **kwargs):
        requests.append(requested)
        return raw.getvalue() if requested in {url, other_url} else b"invalid Word archive"

    client = SimpleNamespace(remaining=5, permit=lambda **kwargs: None, read_bytes=read,
                             supplements=lambda pmcid: iter(()))
    source = {"index": 1, "link": "https://pubmed.ncbi.nlm.nih.gov/12/", "pmcid": "PMC17",
              "fetched_content": "The article reports a follow-up comparison in its supplement.",
              "_archive_supplements": {"version": "PMC17.2", "files": ["damaged.docx", "table.docx"]}}
    question = "Find the follow-up result"
    expected = [url.replace("table.docx", "damaged.docx"), url]
    if named_table:
        from xml.etree import ElementTree as ET

        from research_verify.pmc_identity import _archive_supplements

        article = ET.fromstring("""
            <article xmlns:xlink="http://www.w3.org/1999/xlink">
              <article-meta><article-id pub-id-type="pmcid-ver">PMC17.2</article-id></article-meta>
              <supplementary-material><caption>Table S10</caption>
                <media xlink:href="other.docx"/></supplementary-material>
              <supplementary-material><caption>Table S12</caption>
                <media xlink:href="alternate.docx"/></supplementary-material>
              <supplementary-material><label>S1 Table</label><caption>Exposure by visit</caption>
                <media xlink:href="table.docx"/></supplementary-material>
            </article>""")
        source["_archive_supplements"] = _archive_supplements(
            article, article.find("article-meta"), source["pmcid"]
        )
        question = "Find the result in Table S1."
        expected = [url, other_url]
    trace = SimpleNamespace(record=lambda *args: None)
    assert gather_evidence(None, [source], [(1, question)], trace,
                           stage, fetcher=client, model_passages=False)

    table, = [passage for passage in source["_evidence_passages"] if passage["url"] == url]
    assert requests == expected
    assert "Supplement table. Exposure by visit\n\n| Visit | Exposure arms |  |" in table["text"]
    assert "| Follow-up | 12<br>(9–14) | 18 |" in table["text"]
    assert table["sha256"] == hashlib.sha256(table["text"].encode()).hexdigest()


def test_gap_planner_can_read_an_attachment_for_one_direct_database_hit(monkeypatch):
    from research_verify import task_evidence

    plan = {"questions": [{"question": "Find the follow-up result in the supplement."}]}
    source = {"index": 1, "title": "Exposure study", "pmid": "12",
              "fetched_content": "The report outlines its groups.",
              "_archive_supplements": {"version": "PMC17.2", "files": ["table.docx"]}}
    def invoke(prompt, **kwargs):
        assert "[1] Exposure study" in prompt
        return json.dumps({"gaps": [{"source_id": 1, "question": plan["questions"][0]["question"]}]})

    def gather(handler, sources, targets, trace, stage, fetcher):
        assert targets == [(1, plan["questions"][0]["question"])]
        assert stage == "task_evidence_reread"
        return True

    monkeypatch.setattr(task_evidence, "gather_evidence", gather)
    handler = SimpleNamespace(_invoke_text=invoke)
    trace = SimpleNamespace(record=lambda *args: None)
    assert plan_evidence_gaps(handler, plan, [source], "", trace)
    assert not plan_evidence_gaps(handler, plan, [{**source, "_archive_supplements": {}}], "", trace)


@pytest.mark.parametrize(("source_index", "record_trial", "expected"), [
    (1, "NCT00000001", True),
    (1, "NCT00000002", False),
    (2, "NCT00000001", False),
])
def test_follow_trial_uses_author_reference_and_verified_registration(
        monkeypatch, source_index, record_trial, expected):
    question = "What were the results of the original trial?"
    sources = [{"index": "1", "title": "Secondary analysis", "pmid": "111",
                "fetched_content": "The parent trial was registered as NCT00000001. [article-ref:3]",
                "_body_references": {"3": "PMID 222"}, "_screened_task": True}]
    response = {"gaps": [{"source_id": source_index, "question": question, "trial_id": "NCT00000001"}]}
    handler = SimpleNamespace(_invoke_text=lambda *args, **kwargs: json.dumps(response))

    def search(url, *, params, service):
        assert service == "pubmed"
        assert params["term"] == "clinicaltrials.gov/NCT00000001[si] AND (222[uid])"
        return '{"esearchresult":{"count":"1","idlist":["222"]}}'

    def records(pmids):
        assert pmids == ["222"]
        return {"222": {"pmid": "222", "title": "Original trial",
                        "abstract": "The original randomized comparison reported outcomes.",
                        "abstract_url": "https://pubmed.ncbi.nlm.nih.gov/222/",
                        "_pubmed_trial_ids": [record_trial]}}

    client = SimpleNamespace(permit=lambda **kwargs: None, read=search, _pubmed_records=records)
    trace = SimpleNamespace(record=lambda *args: None)
    monkeypatch.setattr("research_verify.task_evidence.gather_evidence", lambda *args, **kwargs: False)

    assert plan_evidence_gaps(handler, {"questions": [{"question": question}]},
                              sources, "", trace, client) is expected
    if expected:
        assert sources[-1]["pmid"] == "222"
        assert sources[-1]["_trial_reference"] == {"source_id": 1, "trial_id": "NCT00000001"}
    else:
        assert len(sources) == 1


@pytest.mark.parametrize(("source_text", "quote", "matched"), [
    ("The sensors measured air temperature directly.", "the sensors measured air temperature directly.", True),
    ("The sensors measured air temperature directly.", "the sensors measured land temperature directly.", False),
    ("The sensors measured air temperature directly. The sensors measured air temperature directly.",
     "the sensors measured air temperature directly.", False),
    ("CD45 selects the relevant population.", "cD45 selects the relevant population.", False),
])
def test_eligibility_recovers_only_a_unique_sentence_capitalization(monkeypatch, source_text, quote, matched):
    source = {"index": "1", "title": "Measurement study"}
    plan = {"eligibility": [{"criterion": "Reports the requested measurement"}]}
    handler = SimpleNamespace(
        _invoke_text=lambda *args, **kwargs: json.dumps(
            {"checks": [{"source_id": 1, "criterion_id": 1, "status": "supported", "quotes": [quote]}]},
        ),
    )
    monkeypatch.setattr("research_verify.generation._source_blocks", lambda *args: iter([(1, source_text)]))
    result = assess_eligibility(handler, plan, [], [source], SimpleNamespace(record=lambda *args: None), {1})

    if matched:
        assert result[1]["status"] == "confirmed"
        assert result[1]["criteria"][1]["quote"] == source_text
    else:
        assert result[1]["status"] == "pending"


def test_large_prechecked_papers_leave_room_for_new_and_later_sources():
    from research_verify.jcr_adapter import sources_with_journal_receipts

    documents = []
    for index in range(1, 6):
        abstract = f"Original abstract for paper {index}."
        metadata = {"index": index, "title": f"Paper {index}", "abstract": abstract}
        if index < 5:
            metadata["_screened_task"] = True
            metadata["_evidence_passages"] = [
                {"url": "https://example.org/article", "start": n * 2400, "end": (n + 1) * 2400,
                 "text": f"Original passage {n} for paper {index}. ".ljust(2400, "x")}
                for n in range(5)
            ]
        documents.append(SimpleNamespace(page_content=abstract, metadata=metadata))

    material = format_source_documents(
        documents, "Study methods?", max_chars=14_000,
        selector=lambda _: '{"selected_source_ids":[5]}',
    )
    assert set(material.views) == {1, 2, 3, 4, 5}
    assert len(material) <= 14_000
    for doc in documents[:-1]:
        index = doc.metadata["index"]
        original = doc.metadata["_evidence_passages"][0]
        assert material.views[index]["evidence_passages"] == [original]
        assert original["text"] in material

    documents[0].metadata.update(impact_factor=7.9, metric_year=2025, passes_threshold=False)
    scoped = sources_with_journal_receipts([doc.metadata for doc in documents], {}, {})
    for doc, metadata in zip(documents, scoped):
        doc.metadata = metadata
    with_legacy_flag = format_source_documents(
        documents, "Study methods?", max_chars=14_000,
        selector=lambda _: '{"selected_source_ids":[5]}',
    )
    assert with_legacy_flag == material
    assert with_legacy_flag.views == material.views


@pytest.mark.parametrize("stage, registration_status, found, expected_calls", [
    ("review_targeted_reread", "not_requested", True, 1),
    ("review_targeted_reread", "not_requested", False, 1),
    ("review_targeted_reread", "unresolved", False, 0),
    ("task_evidence_reread", "not_requested", False, 0),
    ("subtask_reread", "not_requested", False, 0),
])
def test_targeted_body_read_after_registration(monkeypatch, stage, registration_status, found, expected_calls):
    from research_verify.task_evidence import gather_evidence

    monkeypatch.setenv("DRA_ARTICLE_ACCESS_AT_REGISTRATION", "1")
    url = "https://example.org/field"
    source = {"index": 1, "doi": "10.1000/field", "link": url, "_registration_access": registration_status}
    original = "Methods\n\nThe survey covered seventeen sites."
    calls = []

    def read_article(record):
        calls.append(record["index"])
        if found:
            return {"body": original, "url": url, "status": "retrieved_full_text"}

    fetcher = SimpleNamespace(events=[], source_article=read_article)
    handler = SimpleNamespace(settings_snapshot={})
    trace = SimpleNamespace(record=lambda *args: None)
    targets = [(1, "How many sites were surveyed?")]
    for _ in range(2):
        assert gather_evidence(handler, [source], targets, trace, stage, fetcher, model_passages=False) is found
    assert len(calls) == expected_calls
    if found:
        assert source["fetched_content"] == original
        assert any("seventeen sites" in row["text"] for row in source["_evidence_passages"])


def test_reread_planner_sees_later_candidates_within_its_budget(monkeypatch):
    from research_verify import task_evidence

    sources = [{"index": i, "title": f"Teaching study {i}", "doi": f"10.1234/lesson{i}",
                "abstract": "Beginning of abstract. " + "Details. " * 200 + "Independent cohort data.",
                "_screened_task": True} for i in range(1, 101)]
    sources[-1]["_jcr_check"] = {"passes_threshold": False}
    plan = {"questions": [{"question": "How large were the groups?"}]}

    def invoke(prompt, **kwargs):
        previews = prompt.rsplit("Sources:\n", 1)[-1]
        assert len(previews) <= 42_000
        assert "[1] Teaching study 1" in previews and "[100] Teaching study 100" in previews
        assert "Independent cohort data." in previews
        return '{"gaps":[{"source_id":100,"question":"Methods group sizes"}]}'

    targets = []
    monkeypatch.setattr(task_evidence, "gather_evidence",
                        lambda handler, sources, requested, *args: targets.extend(requested) or True)
    trace = SimpleNamespace(record=lambda *args: None)
    assert plan_evidence_gaps(SimpleNamespace(_invoke_text=invoke), plan, sources, "", trace)
    assert targets == [(100, "Methods group sizes")]


def test_draft_bibliography_verifies_leads_before_handing_their_evidence_to_the_writer(monkeypatch):
    from research_verify.evidence_fetch import from_epmc
    from research_verify.evidence_flow import required_sources
    from research_verify.task_evidence import recover_draft_references

    named = "River Temperatures (Water Studies, 2024) reports measurements [1]."
    exact = "Lake turbidity (Water Studies, 2024, PMID 101) examined seasonal variation."
    sources = [dict(from_epmc({"source": "MED", "id": "900", "title": "Soil survey"}), index=1)]
    titles = {"101": "Lake turbidity over a growing season", "102": "River Temperatures: A survey",
              "103": "River Temperatures are important"}
    requests = []

    def read(self, url, *, params, service):
        assert service == "pubmed"
        requests.append(params)
        if url.endswith("esearch.fcgi"):
            assert params["term"] == 'river[ti] AND temperatures[ti] AND "water studies"[ta] AND 2024[dp]'
            return '{"esearchresult":{"count":"2","idlist":["102","103"]}}'
        assert url.endswith("efetch.fcgi")
        articles = [f"""<PubmedArticle><MedlineCitation><PMID>{pmid}</PMID><Article>
          <ArticleTitle>{titles[pmid]}</ArticleTitle><Abstract><AbstractText>Article evidence.</AbstractText></Abstract>
          <Journal><Title>Water Studies</Title><JournalIssue><PubDate><Year>2024</Year></PubDate></JournalIssue></Journal>
          </Article></MedlineCitation></PubmedArticle>""" for pmid in params["id"].split(",")]
        return "<PubmedArticleSet>" + "".join(articles) + "</PubmedArticleSet>"

    def invoke(prompt, *, trace, stage):
        assert stage == "draft_bibliography" and "Soil survey" in prompt
        return json.dumps({"reference_lookups": [
            {"title": "Invented title", "journal": "Water Studies", "year": 2024, "pmid": "777",
             "draft_quote": "Invented title (Water Studies, 2024, PMID 777) [1]."},
            {"title": "River Temperatures", "journal": "Water Studies", "year": 2024, "draft_quote": named},
            {"title": "Lake turbidity", "journal": "Water Studies", "year": 2024, "pmid": "101", "draft_quote": exact},
        ]})

    monkeypatch.setattr(EvidenceFetcher, "permit", lambda *args, **kwargs: None)
    monkeypatch.setattr(EvidenceFetcher, "read", read)
    handler = SimpleNamespace(settings_snapshot={}, _invoke_text=invoke)
    trace = SimpleNamespace(record=lambda *args: None)
    assert recover_draft_references(handler, sources, named + "\n\n" + exact, trace, None)
    assert [request.get("id") for request in requests] == ["101", None, "102,103"]
    assert [source["pmid"] for source in sources] == ["900", "102", "101"]
    assert required_sources(named, sources) == {1, 2}
    assert required_sources(exact, sources) == {3}
    assert required_sources("An unrelated account [1].", sources) == {1}


@pytest.mark.parametrize("report", [
    "The reading intervention enrolled 26 pupils. The comparison group enrolled 20 pupils [7].",
    "- Reading intervention: 26 pupils.\n- Comparison group: 20 pupils [7].",
    "| Reading intervention | Comparison group |\n|---|---|\n| 26 pupils | 20 pupils [7] |",
])
@pytest.mark.parametrize("verdict", ["supported", "contradiction"])
def test_independent_education_study_checks_work_across_report_formats(report, verdict):
    quote = "The reading intervention enrolled 26 pupils."
    claim = {"text": report, "source_ids": [7]}
    response = {"issues": [{"claim_id": 1, "status": verdict, "source_id": 7,
                            "evidence_quote": quote, "atom_checks": [
        {"assertion": "26 pupils", "attribute": "quantity", "claim_value": 26,
         "source_id": 7, "result": "supported", "evidence_quote": quote},
        {"assertion": "20 pupils", "attribute": "quantity", "claim_value": 20,
         "source_id": 7, "result": "not_reported"},
    ]}]}
    issues, checked = parse_review(json.dumps(response), {1: claim}, include_checked=True, material={7: quote})
    assert issues[0]["status"] == "insufficient_evidence" and not checked
    assert issues[0]["reviewer_status"] == verdict
    assert [atom["result"] for atom in issues[0]["atom_checks"]] == ["supported", "not_reported"]

    plan = {"questions": [{"question": "How many pupils enrolled in each group?"},
                          {"question": "Which reading assessment was used?"}]}
    def invoke(prompt, *, trace, stage):
        if stage == "task_coverage":
            return json.dumps({"questions": [
                {"question": plan["questions"][0]["question"], "status": "answered", "report_quotes": quotes},
                {"question": plan["questions"][1]["question"], "status": "missing", "report_quotes": []},
            ]})
        return json.dumps({"questions": [
            {"id": 1, "status": "answered", "reviewed_scope": "Enrollment in both groups", "quote_ids": [1, 2]},
            {"id": 2, "status": "missing", "reviewed_scope": "No reading assessment in the report",
             "open_scope": "Identify the reading assessment"},
        ]})

    quotes = ["26 pupils", "20 pupils"]
    handler = SimpleNamespace(_invoke_text=invoke)
    trace = SimpleNamespace(record=lambda *args: None)
    status = task_coverage(handler, plan, report, trace)
    assert [item["status"] for item in status.values()] == ["answered", "missing"]
    assert status[1]["report_quotes"] == quotes
    quotes = ["26 pupils. 20 pupils"]
    assert task_coverage(handler, plan, report, trace)[1]["status"] == "unchecked"


@pytest.mark.parametrize(("quote_ids", "source_ids", "expected"), [
    ([1], [4], "partial"), ([1, 2], [4], "unchecked"), ([1], [4, 8], "unchecked"),
])
def test_mixed_report_quotes_preserve_usable_evidence_and_scope(quote_ids, source_ids, expected):
    first = "The Meridian archive used a six-month review cycle [4]."
    second = "The Oak archive gave no confirmed review interval [8]."
    invalid = "The Oak archive used a twelve-month review cycle [8]."
    report = f"{first}\n\n{second}"
    request = "Compare the review intervals across the archives."
    plan = {"questions": [{"question": "Compare review intervals."}]}

    def invoke(prompt, *, trace, stage):
        assert request in prompt
        if stage == "task_coverage":
            return json.dumps({"questions": [
                {"question": "What interval did Meridian use?", "status": "answered", "report_quotes": [first]},
                {"question": "What intervals did the archives use?", "status": "answered",
                 "report_quotes": [first, invalid]},
            ]})
        assert stage == "task_coverage_scope"
        evidence, context = prompt.split("Located passages and questions: ", 1)[1].split("\nOriginal user request:", 1)
        assert first in evidence and invalid not in evidence and second in context
        return json.dumps({"questions": [
            {"id": 1, "status": "answered", "reviewed_scope": "Meridian's schedule", "quote_ids": [1]},
            {"id": 2, "status": "partial", "reviewed_scope": "Meridian's schedule",
             "open_scope": "Determine Oak's interval", "quote_ids": quote_ids, "source_ids": source_ids},
        ]})

    trace = SimpleNamespace(record=lambda *args: None)
    result = task_coverage(SimpleNamespace(_invoke_text=invoke), plan, report, trace, user_request=request)
    assert [item["status"] for item in result.values()] == ["answered", expected]
    assert result[2]["reported_status"] == "answered" and result[2]["source_ids"] == [4]
    assert result[2]["quote_ids"] == [1] and result[2]["report_quotes"] == [first]
    assert result[2]["quote_checks"] == [
        {"quote": first, "status": "matched", "start": 0, "end": len(first), "source_ids": [4]},
        {"quote": invalid, "status": "not_found"},
    ]
    if expected == "partial":
        assert result[2]["reviewed_scope"] == "Meridian's schedule"
        assert result[2]["open_scope"] == "Determine Oak's interval"


@pytest.mark.parametrize(("report", "status", "open_scope"), [
    ("Both the Delta and Valley standards require annual inspection filed with the local authority [1, 2].",
     "answered", ""),
    ("Both the Delta and Valley standards require annual inspection [1, 2].",
     "partial", "Who receives the inspection results"),
])
def test_model_decides_coverage_using_request_scope_instead_of_number_of_sources(report, status, open_scope):
    request = "Summarize the standards' inspection interval and where the results go."
    plan = {"questions": [{"question": "What is the interval?"}, {"question": "Where do the results go?"}]}
    replies = iter([
        {"questions": [{"question": "Summarize inspection requirements", "status": "answered",
                        "report_quotes": [report]}]},
        {"questions": [{"id": 1, "status": status, "reviewed_scope": "Requirements stated for both standards",
                        "open_scope": open_scope, "quote_ids": [1], "source_ids": [1, 2]}]},
    ])

    def invoke(prompt, *, trace, stage):
        assert request in prompt and report in prompt
        return json.dumps(next(replies))

    result = task_coverage(SimpleNamespace(_invoke_text=invoke), plan, report,
                           SimpleNamespace(record=lambda *a: None), user_request=request)
    assert len(result) == 1 and result[1]["status"] == status
    assert result[1]["source_ids"] == [1, 2]
    assert result[1].get("open_scope", "") == open_scope


def test_task_plan_separates_report_year_and_compiles_each_database():
    query = "Search 2020–2026 for imaging [pilot cohort]. Report only 2026 studies."
    plan = validate_task_plan(query, {
        "concepts": [["imaging", "image analysis"]],
        "publication_years": {"start": 2020, "end": 2026, "user_quote": "2020–2026"},
        "report_publication_years": {"start": 2026, "end": 2026, "user_quote": "only 2026 studies"},
        "native_search": {"engine": "pubmed", "query": "invented[Title]"},
    })
    assert plan["report_publication_years"]["start"] == 2026
    assert "native_search" not in plan
    pm = compile_search("pubmed", "", None, plan)
    epmc = compile_search("europepmc", "", None, plan)
    assert '"imaging"[Title/Abstract]' in pm and "2020[dp]:2026[dp]" in pm
    assert '"imaging"' in epmc and "FIRST_PDATE:[2020-01-01 TO 2026-12-31]" in epmc
    assert "pilot cohort" not in pm + epmc


def test_europepmc_pmid_resolves_to_ncbis_pmc_xml_route():
    client = EvidenceFetcher(get=lambda *args, **kw: None)
    urls = []
    client.record = lambda source: {"pmid": "123", "pmcid": "PMC456", "doi": "10.1000/xyz"}

    def read(url, **kwargs):
        urls.append(url)
        if "elink.fcgi" in url:
            raise TimeoutError("ELink offline")
        return """<article><front><article-meta>
        <article-id pub-id-type="pmid">123</article-id>
        <article-id pub-id-type="pmc">456</article-id>
        <article-id pub-id-type="doi">10.1000/xyz</article-id>
        </article-meta></front><body><sec><title>Methods</title>
        <p>Both workflows used 12 samples.</p></sec></body></article>"""

    client.read = read
    result = client.source_article({"pmid": "123"})
    assert "Both workflows used 12 samples." in result["body"]
    assert len(urls) == 2 and "elink.fcgi" in urls[0] and "efetch.fcgi?db=pmc&id=456" in urls[1]


def test_wrong_publisher_identity_never_attaches_body():
    client = EvidenceFetcher(get=lambda *args, **kw: None)
    client.record = lambda source: {}
    client.read = lambda url, **kwargs: '<meta name="citation_doi" content="10.1000/wrong"><p>Different paper.</p>'
    assert client.source_article({"doi": "10.1000/right"}) is None
    assert client.events[-1]["status"] == "identity_mismatch"


def test_eligibility_does_not_count_pending_or_confirmed_below_threshold():
    sources = [{"index": 1, "pubdate": "2026", "_jcr_check": {"status": "found", "impact_factor": 18.1,
                                                             "requested_metric_year": "latest"}},
               {"index": 2, "pubdate": "2026", "_jcr_check": {"status": "found", "impact_factor": 7.9,
                                                             "passes_threshold": True,
                                                             "requested_metric_year": "latest"}},
               {"index": 3, "pubdate": "2026"}]
    docs = [SimpleNamespace(metadata={"index": i}, page_content="Primary study reports a new experiment.")
            for i in range(1, 4)]
    criteria = {"publication_years": {"start": 2026, "end": 2026},
                "eligibility": [{"criterion": "Original research"}]}
    selection = {"year": "latest", "minimum": 10, "operator": ">"}

    def invoke(prompt, **kwargs):
        assert "IF at least 10" not in prompt
        return json.dumps({"checks": [{"source_id": i, "criterion_id": 1, "status": "supported",
                                       "quote": "Primary study reports a new experiment."} for i in (1, 2, 3)]})

    trace = SimpleNamespace(record=lambda *args: None)
    ledger = assess_eligibility(SimpleNamespace(_invoke_text=invoke), criteria, docs, sources, trace,
                                {1, 2, 3}, journal_selection=selection)
    assert eligibility_lists(ledger, sources) == ([1], [3])
    assert ledger[2]["status"] == "excluded"


def test_joint_eligibility_accepts_separate_original_spans_from_the_same_source():
    source = {"index": 7, "pubdate": "2026"}
    first = "We recorded interviews from both schools."
    second = "The same study compared test scores."
    document = SimpleNamespace(metadata={"index": 7}, page_content=f"{first}\n\nMethods appendix.\n\n{second}")
    plan = {"eligibility": [{"criterion": "Uses interviews and test scores"}]}
    trace = SimpleNamespace(record=lambda *args: None)

    def evaluate(quotes):
        handler = SimpleNamespace(_invoke_text=lambda *args, **kw: json.dumps({
            "checks": [{"source_id": 7, "criterion_id": 1, "status": "supported", "quotes": quotes}]
        }))
        return assess_eligibility(handler, plan, [document], [source], trace, {7})

    verified = evaluate([first, second])
    assert verified[7]["status"] == "confirmed"
    assert [row["quote"] for row in missing_supporting_quotes(verified, [7], {7: {"block": ""}})] == [first, second]
    assert evaluate([first + " " + second])[7]["status"] == "pending"
    assert evaluate([first, "A quote from a different study."])[7]["status"] == "pending"


@pytest.mark.parametrize("case", ["wrapped_pdf", "ambiguous", "separate_paragraphs", "different_value", "html"])
def test_eligibility_uses_only_unique_original_pdf_line_wraps(case):
    first = "The study monitored two sites."
    original = "It measured air temperature at two\nseparate locations."
    quote = original.replace("\n", " ")
    if case == "separate_paragraphs":
        original = original.replace("\n", "\n\n")
    if case == "different_value":
        quote = quote.replace("two", "three")
    body = first + "\n\n" + original
    if case == "ambiguous":
        body += "\n\n" + original
    acquisition = "retrieved_publisher_text" if case == "html" else "retrieved_repository_pdf"
    source = {"index": 7, "fetched_content": body, "_body_acquisition": acquisition}
    document = SimpleNamespace(metadata={"index": 7}, page_content=body)
    plan = {"eligibility": [{"criterion": "Includes measured air temperatures at two sites"}]}
    prompts = []

    def respond(prompt, **kwargs):
        prompts.append(prompt)
        return json.dumps({"checks": [
            {"source_id": 7, "criterion_id": 1, "status": "supported", "quotes": [first, quote]},
        ]})

    ledger = assess_eligibility(SimpleNamespace(_invoke_text=respond), plan, [document], [source],
                                SimpleNamespace(record=lambda *args: None), {7})
    assert len(prompts) == 1
    record = ledger[7]
    if case != "wrapped_pdf":
        assert record["status"] == "pending"
        assert not record["criteria"]
        return
    assert record["status"] == "confirmed"
    recovered, = record["criteria"][1]["additional_evidence"]
    block = prompts[0].split("\nSources:\n", 1)[1]
    start = recovered["source_block_start"]
    assert recovered["quote"] == original
    assert block[start:start + len(original)] == original


def test_write_notes_retain_only_the_missing_verified_eligibility_quotes():
    quote = "Spatial transcriptomics was performed using a Xenium panel."
    record = {"status": "supported", "quote": quote, "source_block_start": 4835}
    ledger = {4: {"criteria": {1: {"status": "unsupported"}, 2: record, 3: record}},
              5: {"criteria": {2: record}}, 6: {"criteria": {2: record}}}
    views = {4: {"block": "The abstract describes the study."}, 5: {"block": quote}}
    assert missing_supporting_quotes(ledger, [4, 5, 6], views) == [
        {"source_id": 4, "quote": quote, "source_block_start": 4835}
    ]
    material = format_source_documents([
        SimpleNamespace(page_content=views[4]["block"], metadata={"index": 4, "title": "Study"}),
    ])
    with_evidence = carry_eligibility_quotes(material, missing_supporting_quotes(ledger, [4, 6], material.views))
    assert quote in with_evidence and quote in with_evidence.views[4]["text"]
    assert with_evidence.views[4]["block"] in with_evidence
    assert 6 not in with_evidence.views



def test_journal_fields_are_not_required_or_interpreted_as_task_plan_fields():
    prompt = "影响因 子10分以上，只要2 026年的文章"
    plan = validate_task_plan(prompt, {
        "impact_factor": {"minimum": 10, "user_quote": "影响因子10分以上"},
        "publication_years": {"start": 2026, "end": 2026, "user_quote": "2026年的文章"},
    })
    assert plan == {"publication_years": {"start": 2026, "end": 2026, "user_quote": "2 026年的文章"}}


def test_year_only_eligibility_ignores_old_if_marks():
    trace = SimpleNamespace(record=lambda *args: None)
    records = [{"index": 9, "pubdate": "2026", "_jcr_check": {"passes_threshold": False}},
               {"index": 3, "pubdate": "2026"}]
    years_only = {"publication_years": {"start": 2026, "end": 2026}}
    ledger = assess_eligibility(None, years_only, [], records, trace, {3, 9})
    assert eligibility_lists(ledger, records) == ([9, 3], [])


def test_source_bound_publisher_link_uses_pubmed_locator_after_doi_timeout():
    client = EvidenceFetcher(get=lambda *args, **kw: None)
    correct = "https://www.sciencedirect.com/science/article/pii/S0092867426010810"
    wrong = "https://www.sciencedirect.com/science/article/pii/S0092867426009120"
    source = {"pmid": "42810340", "doi": "10.1016/j.cell.2026.09.012", "link": wrong}
    calls = []
    client.record = lambda _: {"pmid": "42810340", "doi": source["doi"]}

    def read(url, **kwargs):
        if "esearch.fcgi" in url:
            return '{"esearchresult":{"idlist":[]}}'
        if "elink.fcgi" in url:
            return '{"linksets":[]}'
        if "esummary.fcgi" in url:
            return '{"result":{}}'
        calls.append(url)
        if "pubmed.ncbi" in url:
            return f'<a class="link-item dialog-focus" href="{correct}">Publisher</a>'
        if "doi.org" in url:
            raise TimeoutError("temporary")
        if "idconv" in url or "api.openalex.org" in url:
            return "{}"
        assert url == correct
        return f'<meta name="citation_doi" content="{source["doi"]}"><p>Study methods.</p>'

    client.read = read
    article = client.source_article(source)
    assert article["url"] == correct and article["body"] == "Study methods."
    assert wrong not in calls and calls.count(correct) == 1


def test_rate_limit_retry_uses_remaining_evidence_budget(monkeypatch):
    from research_verify import evidence_fetch

    class Response:
        def __init__(self, code, retry_after):
            self.status_code = code
            self.headers = {"Retry-After": str(retry_after)}
            self.closed = False

        def raise_for_status(self):
            if self.status_code == 429:
                raise OSError("rate limited")

        def close(self):
            self.closed = True

        def iter_content(self, _):
            yield b"publication evidence"

    limited = Response(429, 0)
    success = Response(200, 0)
    calls = iter((limited, success))
    monkeypatch.setattr(evidence_fetch, "pace", lambda *args: None)
    client = EvidenceFetcher(get=lambda *args, **kwargs: next(calls), seconds=3, requests=2)
    assert client.read("https://example.org/evidence", service="europepmc") == "publication evidence"
    assert limited.closed and success.closed and client.remaining == 0
    assert [event["status"] for event in client.events] == ["rate_limited", "retrieved"]


def test_confirmed_pmc_page_is_used_when_both_archive_xml_routes_fail():
    client = EvidenceFetcher(get=lambda *args, **kw: None)
    calls = []

    def read(url, **kwargs):
        calls.append(url)
        if "fullTextXML" in url or "efetch.fcgi" in url:
            raise TimeoutError("request timed out")
        return ('<link rel="canonical" href="https://pmc.ncbi.nlm.nih.gov/articles/PMC456/">'
                '<meta name="citation_doi" content="10.1000/xyz">'
                '<p>Original spatial experiment.</p>')

    client.read = read
    article = client.source_article({"doi": "10.1000/xyz", "pmcid": "PMC456"})
    assert "efetch.fcgi?db=pmc&id=456" in calls[0]
    assert calls[1].endswith("/PMC456/fullTextXML")
    assert calls[2] == "https://pmc.ncbi.nlm.nih.gov/articles/PMC456/"
    assert article["body"] == "Original spatial experiment."


def test_relevance_cap_prioritizes_fresh_results_over_already_screened_rows():
    from threading import Lock
    from local_deep_research.web_search_engines.relevance_filter import filter_previews_for_relevance
    from research_verify.task_plan import search_scope

    calls = []
    model = SimpleNamespace(invoke=lambda prompt: calls.append(prompt) or '{"selected_source_ids": [0]}')
    state = SimpleNamespace(task_question="Study", task_plan={"concepts": [["study"]]},
                            _lock=Lock(), screening_cache={})
    original = {"title": "Known", "doi": "10.1000/old", "abstract": "Previous finding"}
    fresh = {"title": "New", "doi": "10.1000/new", "abstract": "A new qualifying paper"}
    with search_scope(state):
        assert filter_previews_for_relevance(model, [original], "first")[0]["title"] == "Known"
        result = filter_previews_for_relevance(model, [original, fresh], "second", max_filtered_results=1)
    assert result[0]["title"] == "New"
    assert "Previous finding" not in calls[-1]


def test_publisher_html_keeps_headings_tables_and_captions_without_navigation():
    from research_verify.pmc_identity import publisher_article_text

    body = publisher_article_text("""
    <nav>Unrelated links</nav><article><h1>Study title</h1><h2>Methods</h2>
    <p>Tissues were assigned <i>before</i> sampling.</p><figure>
    <figcaption><p>Spatial transcriptomics cohort</p></figcaption></figure>
    <table><tr><th>Groups</th><th>Samples</th></tr><tr><td>Control</td><td>4</td></tr></table>
    </article>""")
    assert "Methods\n\nTissues were assigned before sampling." in body
    assert "Spatial transcriptomics cohort\n\n| Groups | Samples |" in body
    assert "| Control | 4 |" in body and "Unrelated links" not in body


def test_live_milestones_name_direct_source_and_pending_delegation():
    from local_deep_research.advanced_search_system.strategies.langgraph_agent_strategy import LangGraphAgentStrategy

    format_progress = LangGraphAgentStrategy._format_tool_call_progress
    assert "[56]" in format_progress(None, {"name": "fetch_content", "args": {"source_id": 56}}, "the page")
    assert "pending" in format_progress(None, {"name": "research_subtopic", "args": {}}, "subtopic")
    journal_call = {"name": "search_journal", "args": {"source_index": 56, "journal_name": "Nature Communications"}}
    assert "[56] Nature Communications" in format_progress(None, journal_call, "Journal")



def test_publisher_challenge_page_is_unverified_without_inventing_a_mismatch(monkeypatch):
    from research_verify import public_browser

    monkeypatch.setenv("DRA_PUBLIC_BROWSER_SOCKET", "/tmp/browser-test.sock")
    monkeypatch.setattr(public_browser, "fetch_page", lambda *args, **kwargs: pytest.fail("Challenge was sent to the browser"))
    client = EvidenceFetcher(get=lambda *args, **kw: None, browser_interactions=False)
    client.record = lambda _: None
    client.read = lambda *args, **kwargs: "<title>Checking your browser</title>"
    assert client.source_article({"doi": "10.1000/xyz"}) is None
    assert [event["status"] for event in client.events][-2:] == [
        "access_challenge", "publisher_browser_candidate",
    ]


@pytest.mark.parametrize("mode", ["valid_ranges", "small_ranges", "range_changed", "wrong_article"])
def test_targeted_reread_can_use_bound_word_supplement_without_body(monkeypatch, mode):
    from io import BytesIO
    from zipfile import ZipFile

    from requests import Response

    from research_verify.record_identity import make_record_provenance
    from research_verify.task_evidence import gather_evidence

    monkeypatch.setenv("DRA_ARTICLE_ACCESS_AT_REGISTRATION", "1")
    pii = "S1234567826000010"
    doi = "10.1016/j.example.2026.100001"
    article = {
        "index": 1, "title": "Measured exposure methods", "doi": doi,
        "link": f"https://doi.org/{doi}",
        "_body_attempts": [{"status": "full_text_unavailable"}],
        "record_provenance": make_record_provenance("crossref", {
            "DOI": "10.1016/j.example.2026.100002" if mode == "wrong_article" else doi,
            "title": ["Measured exposure methods"], "type": "journal-article",
            "resource": {"primary": {"URL": f"https://linkinghub.elsevier.com/retrieve/pii/{pii}"}},
        }),
    }
    body = BytesIO()
    with ZipFile(body, "w") as archive:
        archive.writestr("word/document.xml", """<w:document
            xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
            <w:body>
                <w:p><w:r><w:t>Table S1. Exposure by visit</w:t></w:r></w:p>
                <w:tbl>
                    <w:tr><w:tc><w:p><w:r><w:t>Visit</w:t></w:r></w:p></w:tc>
                          <w:tc><w:p><w:r><w:t>Observed count</w:t></w:r></w:p></w:tc></w:tr>
                    <w:tr><w:tc><w:p><w:r><w:t>Follow-up</w:t></w:r></w:p></w:tc>
                          <w:tc><w:p><w:r><w:t>12</w:t></w:r></w:p></w:tc></w:tr>
                </w:tbl>
            </w:body></w:document>""")
        archive.writestr("word/media/image.dat", bytes(90_000 if mode == "small_ranges" else 150_000))
    data = body.getvalue()
    url = f"https://ars.els-cdn.com/content/image/1-s2.0-{pii}-mmc1.docx"
    sent = []

    def get(target, *, headers, **kwargs):
        assert target == url and kwargs["allow_redirects"] is False
        assert headers["Accept-Encoding"] == "identity"
        sent.append(headers["Range"])
        first, last = headers["Range"].removeprefix("bytes=").split("-")
        start, end = (int(first), int(last)) if first else (len(data) - int(last), len(data) - 1)
        response = Response()
        response.status_code = 206
        response.url = target
        response.raw = BytesIO(data[start:end + 1])
        size = len(data) + (mode == "range_changed" and len(sent) > 1)
        response.headers["Content-Range"] = f"bytes {start}-{end}/{size}"
        return response

    records = []
    trace = SimpleNamespace(record=lambda stage, record: records.append((stage, record)))
    handler = SimpleNamespace(_invoke_text=lambda *a, **k: pytest.fail("Short Word table needs no model"))
    fetcher = EvidenceFetcher(get=get, requests=5)
    returned = gather_evidence(handler, [article], [(1, "How many at follow-up?")], trace,
                               "review_targeted_reread", fetcher=fetcher)

    assert returned is (mode in {"valid_ranges", "small_ranges"})
    assert article["_body_acquisition"] == "full_text_unavailable"
    assert "fetched_content" not in article
    if mode == "wrong_article":
        assert not sent
    else:
        assert len(sent) == 2
        transferred = sum(event["bytes"] for event in fetcher.events)
        assert transferred == len(data) if mode == "small_ranges" else transferred < len(data)
    if returned:
        passage, = article["_evidence_passages"]
        assert passage["url"] == url
        assert "| Follow-up | 12 |" in passage["text"]
        assert passage["sha256"] == hashlib.sha256(passage["text"].encode()).hexdigest()
        assert records[-1][1]["status"] == "supplement_acquired"


@pytest.mark.parametrize("ambiguous", [False, True])
def test_named_draft_references_share_one_title_query_after_quote_validation(monkeypatch, ambiguous):
    from research_verify.evidence_fetch import from_epmc
    from research_verify.evidence_flow import required_sources
    from research_verify.task_evidence import recover_draft_references

    river = "River temperatures (Water Studies, 2024) examines seasonal patterns [1]."
    forest = "Forest canopy (Field Ecology, 2025) examines root temperature [1]."
    draft = f"{river}\n\n{forest}"
    sources = [dict(from_epmc({"source": "MED", "id": "900", "title": "Soil survey"}), index=1)]
    calls = []

    def read(self, url, *, params, service):
        calls.append(params)
        if url.endswith("esearch.fcgi"):
            assert params["term"] == (
                '(river[ti] AND temperatures[ti] AND "water studies"[ta] AND 2024[dp]) OR '
                '(forest[ti] AND canopy[ti] AND "field ecology"[ta] AND 2025[dp])'
            )
            return '{"esearchresult":{"count":"3","idlist":["101","102","103"]}}'
        rows = [
            ("101", "River temperatures: a commentary" if ambiguous else "River temperatures are important",
             "Water Studies", 2024),
            ("102", "River temperatures: a study", "Water Studies", 2024),
            ("103", "Forest canopy: a study", "Field Ecology", 2025),
        ]
        return "<PubmedArticleSet>" + "".join(
            f"<PubmedArticle><MedlineCitation><PMID>{pmid}</PMID><Article>"
            f"<ArticleTitle>{title}</ArticleTitle><Abstract><AbstractText>Original observations.</AbstractText></Abstract>"
            f"<Journal><Title>{journal}</Title><JournalIssue><PubDate><Year>{year}</Year></PubDate></JournalIssue>"
            "</Journal></Article></MedlineCitation></PubmedArticle>"
            for pmid, title, journal, year in rows
        ) + "</PubmedArticleSet>"

    def invoke(prompt, *, trace, stage):
        return json.dumps({"reference_lookups": [
            *([{"title": "Unknown", "journal": "Unknown", "year": 2024, "draft_quote": "fabricated"}] * 12),
            {"title": "River temperatures", "journal": "Water Studies", "year": 2024, "draft_quote": river},
            {"title": "Forest canopy", "journal": "Field Ecology", "year": 2025, "draft_quote": forest},
        ]})

    monkeypatch.setattr(EvidenceFetcher, "permit", lambda *args, **kwargs: None)
    monkeypatch.setattr(EvidenceFetcher, "read", read)
    handler = SimpleNamespace(settings_snapshot={}, _invoke_text=invoke)
    trace = SimpleNamespace(record=lambda *args: None)
    assert recover_draft_references(handler, sources, draft, trace, None)
    assert len(calls) == 2
    assert [source["pmid"] for source in sources] == (["900", "103"] if ambiguous else ["900", "102", "103"])
    assert required_sources(river, sources) == ({1} if ambiguous else {1, 2})
    assert required_sources(forest, sources) == ({1, 2} if ambiguous else {1, 3})
