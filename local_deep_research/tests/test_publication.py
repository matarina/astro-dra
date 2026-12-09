"""Report preservation and actual storage/display boundaries after rule removal."""
import ast
from copy import deepcopy
import json
from pathlib import Path
import re
from types import SimpleNamespace
import pytest
from loguru import logger
from research_verify.publication import KEY, publish_report, publication_for_report, validate_publication
from research_verify.config import VerifyConfig

ROOT = Path(__file__).parents[2]
QUOTE = "In cultured cells, M regulates proliferation."
BODY = "# Findings\n\nIn cultured cells, M regulates proliferation [7].\n\nUncited clinical benefit."

def source(index=7):
    return {"index":index, "doi":"10.1234/test", "abstract":QUOTE,
            "title":"Fixture source", "link":"https://doi.org/10.1234/test"}

class Judge:
    def __init__(self, verdict="supported", quote=QUOTE):
        self.calls = 0
        self.verdict, self.quote = verdict, quote
    def invoke(self, prompt):
        self.calls += 1
        return SimpleNamespace(content=json.dumps({"verdict":self.verdict,
            "supporting_fragment":self.quote, "reason":"fixture"}))

def published(model=None):
    return publish_report(BODY, [source()], model)


def test_publication_retains_accepted_copy_for_a_single_bibliographic_source():
    from local_deep_research.text_optimization import CitationFormatter, CitationMode
    from local_deep_research.web.services.research_service import _compact_citations

    registered = "https://doi.org/10.1234/test"
    manuscript = "https://repository.example.edu/item/paper.pdf"
    records = [{**source(7), "_body_url": manuscript, "_body_version": "acceptedVersion",
                "fetched_content": "Accepted manuscript methods."}]
    draft = "The published study used the reported method [7].\n\n## Sources\n"
    result = publish_report(draft, records, cfg=VerifyConfig(enable_citation_qc=False))
    assert len(result.sources) == 1 and result.sources[0].url == registered
    assert f"[[1]]({manuscript})" in result.content
    assert f"Cited copy: {manuscript}" in result.content
    assert validate_publication(result.content, result.metadata()) == result

    formatted, saved = _compact_citations(
        draft.partition("\n\n")[0], records, CitationFormatter(mode=CitationMode.NUMBER_HYPERLINKS)
    )
    assert formatted == f"The published study used the reported method [[1]]({manuscript})."
    assert saved[0]["link"] == registered and saved[0]["original_urls"] == {"7": manuscript}


@pytest.mark.parametrize("first", [7, 9])
def test_publication_groups_accepted_manuscript_without_replacing_cited_copy(first):
    registered = "https://doi.org/10.1234/test"
    manuscript = "https://repository.example.edu/item/paper.pdf"
    sources = [source(7), {
        **source(9), "link": manuscript, "_body_url": manuscript,
        "_body_version": "acceptedVersion", "fetched_content": "Accepted manuscript methods.",
    }]
    second = 9 if first == 7 else 7
    draft = f"First finding [{first}]. Second finding [{second}].\n\n## Sources\n"
    result = publish_report(draft, sources, cfg=VerifyConfig(enable_citation_qc=False))
    assert len(result.sources) == 1
    assert result.sources[0].original_indices == [first, second]
    url_by_index = {7: registered, 9: manuscript}
    assert f"First finding [[1]]({url_by_index[first]})." in result.content
    assert f"Second finding [[1]]({url_by_index[second]})." in result.content
    assert f"Cited copy: {url_by_index[second]}" in result.content
    assert validate_publication(result.content, result.metadata()) == result

    metadata = result.metadata()
    metadata[KEY]["sources"][0]["original_urls"]["42"] = manuscript
    with pytest.raises(ValueError, match="publication_source_version_url_invalid"):
        validate_publication(result.content, metadata)

    from local_deep_research.text_optimization import CitationFormatter, CitationMode
    from local_deep_research.web.services.report_assembly_service import _build_sources_markdown
    from local_deep_research.web.services.research_service import _compact_citations

    compacted, saved = _compact_citations(
        draft.partition("\n\n")[0], sources, CitationFormatter(mode=CitationMode.NUMBER_HYPERLINKS)
    )
    assert compacted == (
        f"First finding [[1]]({url_by_index[first]}). Second finding [[1]]({url_by_index[second]})."
    )
    assert len(saved) == 1 and saved[0]["original_urls"] == {str(second): url_by_index[second]}
    row = SimpleNamespace(url=saved[0]["link"], title=saved[0]["title"],
                          resource_metadata={"original_data": saved[0]})
    query = SimpleNamespace(all=lambda: [row])
    query.order_by = query.filter_by = lambda *args, **kwargs: query
    database = SimpleNamespace(query=lambda _: query)
    assert f"Cited copy for [1]: <{url_by_index[second]}>" in _build_sources_markdown(
        SimpleNamespace(id="report"), database
    )



def test_acquired_supplement_follows_its_paper_in_saved_report():
    from local_deep_research.text_optimization import CitationFormatter, CitationMode
    from local_deep_research.web.services.report_assembly_service import assemble_full_report
    from local_deep_research.web.services.research_service import _compact_citations
    from research_verify.audit_io import publication_sources
    from research_verify.report_syntax import citation_spans

    paper = "https://doi.org/10.1234/test"
    appendix = "https://example.org/appendix.docx"
    archive = "https://example.org/europepmc/PMC1234#appendix.xlsx"
    uncited = "https://example.org/uncited.zip"
    records = [
        {**source(7), "_evidence_passages": [{"url": appendix, "supplementary": True},
                                             {"url": "https://example.org/article-body"},
                                             {"url": "javascript:alert(1)", "supplementary": True}]},
        {**source(9), "_evidence_passages": [{"url": appendix, "supplementary": True},
                                             {"url": archive, "supplementary": True}]},
        {**source(8), "doi": "10.1234/other", "link": "https://doi.org/10.1234/other",
         "_evidence_passages": [{"url": uncited, "supplementary": True}]},
    ]
    draft = "The two extracts record the method [7, 9]."
    sources_section = "\n\n## Sources\n\n[7] Primary study\n"
    label = f"- Acquired supplementary material for [1]: <{appendix}>"
    cfg = VerifyConfig(enable_citation_qc=False)
    sealed = publish_report(draft + sources_section, records, cfg=cfg)
    assert len(sealed.sources) == 1
    assert sealed.sources[0].supplement_urls == [appendix, archive]
    assert sealed.content.count(label) == 1
    assert [span.indices for span in citation_spans(sealed.content, require_entries=True)] == [(1,)]
    assert validate_publication(sealed.content, sealed.metadata()) == sealed
    invalid = sealed.metadata()
    invalid[KEY]["sources"][0]["supplement_urls"].append("javascript:alert(1)")
    with pytest.raises(ValueError, match="publication_supplement_url_invalid"):
        validate_publication(sealed.content, invalid)

    formatter = CitationFormatter(mode=CitationMode.NUMBER_HYPERLINKS)
    rendered, saved = _compact_citations(draft, publication_sources(records), formatter)
    assert rendered == f"The two extracts record the method [[1]]({paper})."
    assert len(saved) == 1 and saved[0]["supplement_urls"] == [appendix, archive]
    rows = [SimpleNamespace(url=paper, title=saved[0]["title"],
                            resource_metadata={"original_data": saved[0]})]
    query = SimpleNamespace(all=lambda: rows)
    query.order_by = query.filter_by = lambda *args, **kwargs: query
    database = SimpleNamespace(query=lambda _: query)
    for bibliography in ("", sources_section.replace("[7]", "[1]")):
        row = SimpleNamespace(id="report", report_content=rendered + bibliography, research_meta={}, completed_at=None)
        full = assemble_full_report(row, database)
        assert full.startswith(rendered)
        assert full.count(label) == 1
        assert archive in full and uncited not in full and "article-body" not in full
        assert [span.indices for span in citation_spans(full, require_entries=True)] == [(1,)]


@pytest.mark.parametrize("prose", [
    "Database (https://example.org/archive_(final))[7].",
    "数据表（https://example.org/archive）。[7]",
    "数据表（https://example.org/archive）；[7]",
])
def test_publication_links_citations_after_wrapped_bare_urls(prose):
    from research_verify.publication import _publish_report

    body = prose + "\n\nLiteral URL https://example.org/item[7]."
    publication = publish_report(body, [source()])
    assert publication.content == (
        prose.replace("[7]", "[[1]](https://doi.org/10.1234/test)")
        + "\n\nLiteral URL https://example.org/item[7]."
    )
    assert validate_publication(publication.content, publication.metadata()) == publication

    old = _publish_report(body, [source()], _schema_version="2.3")
    assert old.content == body
    assert validate_publication(old.content, old.metadata()) == old


@pytest.mark.parametrize("body", [
    "湿地样本（数据表，https://example.org/湿地（北））参见[7]。",
    "Trees (data at https://example.org/plots_(north))[7].",
])
def test_publication_links_references_after_described_urls(body):
    from research_verify.publication import _publish_report

    result = publish_report(body, [source()])
    assert result.content == body.replace("[7]", "[[1]](https://doi.org/10.1234/test)")
    assert validate_publication(result.content, result.metadata()) == result

    old = _publish_report(body, [source()], _schema_version="2.7")
    assert old.content == body
    assert validate_publication(old.content, old.metadata()) == old


@pytest.mark.parametrize("group", ["[7,9–10]", "【7，9–10】"])
def test_mixed_reference_lists_preserve_literals_and_legacy_reports(group):
    from research_verify.evidence_flow import review_units
    from research_verify.publication import _publish_report

    body = f"Field results {group}.\n\nIntervals [9–10]. Code `[7,9–10]`."
    sources = [dict(source(i), doi="", link=f"https://example.org/articles/{i}") for i in (7, 9, 10)]
    publication = publish_report(body, sources)
    expected = ", ".join(
        f"[[{index}]](https://example.org/articles/{source_id})"
        for index, source_id in enumerate((7, 9, 10), 1)
    )
    assert publication.content == body.replace(group, expected, 1)
    assert review_units(body)[0].citations == [7, 9, 10]
    assert validate_publication(publication.content, publication.metadata()) == publication

    old = _publish_report(body, sources, _schema_version="2.6")
    assert old.content == body
    assert validate_publication(old.content, old.metadata()) == old


def test_table_header_citations_share_publication_numbering_and_keep_old_reports_readable():
    from local_deep_research.text_optimization import CitationFormatter, CitationMode
    from local_deep_research.web.services.research_service import _compact_citations
    from research_verify.publication import _publish_report

    body = ("Summary from the field survey [9].\n\n"
            "| Estimate | Secondary dataset [7] | Unresolved [2] | Code `[31]` |\n"
            "| --- | --- | --- | --- |\n"
            "| Observed [9] | 18 | Unknown | bytes |")
    urls = {9: "https://example.org/articles/9", 7: "https://example.org/articles/7"}
    sources = [dict(source(i), doi="", link=url) for i, url in urls.items()]
    expected = ("Summary from the field survey [[1]](https://example.org/articles/9).\n\n"
                "| Estimate | Secondary dataset [[3]](https://example.org/articles/7) | Unresolved [2] | Code `[31]` |\n"
                "| --- | --- | --- | --- |\n"
                "| Observed [[1]](https://example.org/articles/9) | 18 | Unknown | bytes |")

    result = publish_report(body, sources)
    assert result.content == expected and result.report_body == body
    assert [(s.index, s.original_indices, s.url) for s in result.sources] == [(1, [9], urls[9]), (3, [7], urls[7])]
    assert result.warnings == ["unresolved_citation:2"]
    assert validate_publication(result.content, result.metadata()) == result

    quick_body, quick_sources = _compact_citations(
        body, sources, CitationFormatter(mode=CitationMode.NUMBER_HYPERLINKS),
    )
    assert quick_body == expected
    assert [s["index"] for s in quick_sources] == ["1", "3"]

    old = _publish_report(body, sources, _schema_version="2.9")
    assert "Secondary dataset [7]" in old.content
    assert validate_publication(old.content, old.metadata()) == old


def test_fullwidth_citations_retain_original_targets_after_numbering():
    from research_verify.evidence_flow import review_units
    from research_verify.publication import _publish_report

    body = "首篇 [9]。原文［７，９］。未知［４２］。 `［７］`"
    sources = [dict(source(i), doi="", link=f"https://example.org/articles/{i}") for i in (7, 9)]
    result = publish_report(body, sources)

    assert [(s.index, s.original_indices, s.url) for s in result.sources] == [
        (1, [9], "https://example.org/articles/9"),
        (2, [7], "https://example.org/articles/7"),
    ]
    assert "原文[[2]](https://example.org/articles/7), [[1]](https://example.org/articles/9)。" in result.content
    assert "未知［４２］。 `［７］`" in result.content
    assert review_units(body)[0].citations == [7, 9, 42]
    assert result.report_body == body
    assert validate_publication(result.content, result.metadata()) == result

    previous = _publish_report(body, sources, _schema_version="2.8")
    assert "原文［７，９］" in previous.content and len(previous.sources) == 1
    assert validate_publication(previous.content, previous.metadata()) == previous


@pytest.mark.parametrize("verdict", ["supported", "partial", "unsupported", "unverifiable"])
def test_every_advisory_verdict_preserves_all_report_content(verdict):
    model = Judge(verdict)
    p = published(model)
    assert p.status == "unverified" and p.report_body == BODY
    assert "Uncited clinical benefit." in p.content
    assert "# Findings" in p.content
    assert "[[1]](https://doi.org/10.1234/test)" in p.content
    assert model.calls == 1  # No rewrite, final recheck, or audit of uncited prose.
    assert len(p.citation_audit) == 1 and p.audit_status == "completed"
    assert all(word not in p.content for word in ["核验", "待核验", "缺少支撑"])
    assert validate_publication(p.content, p.metadata()) == p

def test_missing_source_text_or_unresolved_reference_never_drops_a_sentence():
    p = publish_report("A [7]. B [99]. Uncited C.", [source() | {"abstract":""}], Judge())
    assert p.report_body == "A [7]. B [99]. Uncited C."
    assert "B [99]. Uncited C." in p.content
    assert p.warnings == ["unresolved_citation:99"]
    assert p.citation_audit[0].verdict == "unverifiable"
    validate_publication(p.content,p.metadata())

@pytest.mark.parametrize("model", [None, Judge(quote="Fabricated quote.")])
def test_no_judge_or_fabricated_evidence_does_not_block_the_report(model):
    p = published(model)
    assert p.report_body == BODY and "Uncited clinical benefit." in p.content
    assert p.status == "unverified"
    if model:
        assert p.citation_audit[0].verdict == "unverifiable"

def test_disabled_or_throwing_audit_preserves_text_without_certifying_it():
    class Offline:
        def invoke(self, prompt): raise RuntimeError("offline")
    p = published(Offline())
    assert p.audit_status == "unavailable" and p.report_body == BODY
    p = publish_report(BODY, [source()], Judge(), VerifyConfig(enable_verify=False))
    assert p.audit_status == "disabled" and p.report_body == BODY
    assert not p.citation_audit and p.status == "unverified"

def test_no_citations_retains_the_entire_report():
    p = publish_report("# Answer\n\nUseful contextual discussion.", [], Judge())
    assert p.content == p.report_body
    assert p.audit_status == "no_cited_claims"

def test_ambiguous_source_index_stays_unlinked_instead_of_guessing():
    p = publish_report("A [7].", [source(), source() | {"doi":"10.1234/other"}], Judge())
    assert p.content == "A [7]." and not p.sources
    assert p.warnings == ["unresolved_citation:7"]

def test_same_paper_has_one_number_in_first_appearance_order():
    p = publish_report("A [9]. B [7].", [source(), source(9)], None)
    assert [s.index for s in p.sources] == [1]
    assert p.sources[0].original_indices == [9,7]
    validate_publication(p.content,p.metadata())

@pytest.mark.parametrize("mutation", ["content", "body", "status", "url", "indices"])
def test_serialization_checks_do_not_turn_into_semantic_gates(mutation):
    p = published(); m = deepcopy(p.metadata()); d = m[KEY]
    if mutation == "content": d["content"] += " changed"
    elif mutation == "body": d["report_body"] += " changed"
    elif mutation == "status": d["status"] = "traceability_checked"
    elif mutation == "url": d["sources"][0]["url"] = "javascript:alert(1)"
    elif mutation == "indices": d["sources"].append(d["sources"][0])
    with pytest.raises(ValueError): validate_publication(p.content,m)

def test_detailed_publication_reuse_does_not_repeat_the_audit():
    model=Judge(); p=published(model)
    assert publication_for_report(p.content,p.metadata(),[source()],model)==p
    assert model.calls==1
    changed=publication_for_report(p.content+" New discussion.",p.metadata(),[source()],None)
    assert "New discussion." in changed.content and changed.status=="unverified"

def load_boundary(relative,class_name,method):
    tree=ast.parse((ROOT/"local_deep_research"/relative).read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==class_name)
    node=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==method)
    ns={"Dict":dict,"Any":object,"Optional":__import__("typing").Optional,"logger":logger,
        "ResearchHistory":object}
    exec(compile(ast.Module(body=[node],type_ignores=[]),relative,"exec"),ns)
    return ns[method]

@pytest.mark.parametrize("metadata", [{}, None, {"legacy":True}])
def test_database_accepts_ordinary_reports_without_a_verification_certificate(metadata):
    save=load_boundary("overlay/database_storage.py","DatabaseReportStorage","save_report")
    row=SimpleNamespace(report_content=None,research_meta={})
    query=SimpleNamespace(filter_by=lambda **kw:SimpleNamespace(first=lambda:row))
    session=SimpleNamespace(query=lambda *args:query,commit=lambda:None,rollback=lambda:None)
    assert save(SimpleNamespace(session=session),"id",BODY,metadata,None)
    assert row.report_content==BODY

def test_database_persists_failed_advice_and_full_body():
    save=load_boundary("overlay/database_storage.py","DatabaseReportStorage","save_report")
    row=SimpleNamespace(report_content=None,research_meta={})
    query=SimpleNamespace(filter_by=lambda **kw:SimpleNamespace(first=lambda:row))
    session=SimpleNamespace(query=lambda *args:query,commit=lambda:None,rollback=lambda:None)
    p=published(Judge("unsupported"))
    assert save(SimpleNamespace(session=session),"id",p.content,p.metadata(),None)
    assert row.report_content==p.content
    assert row.research_meta[KEY]["citation_audit"][0]["verdict"]=="unsupported"

def test_assembler_displays_answer_and_sources_without_audit_tables():
    tree=ast.parse((ROOT/"local_deep_research/overlay/report_assembly_service.py").read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="assemble_full_report")
    ns={"Optional":__import__("typing").Optional,"ResearchHistory":object,"Session":object,
        "_build_metrics_markdown":lambda r:"", "_LEGACY_SOURCES_RE":re.compile(r"^## Sources",re.M)}
    exec(compile(ast.Module(body=[node],type_ignores=[]),"assemble","exec"),ns)
    p=published(Judge("unsupported")); row=SimpleNamespace(report_content=p.content,research_meta=p.metadata())
    result=ns["assemble_full_report"](row,None)
    assert result.startswith(p.content) and "[1] Fixture source" in result
    assert "核验" not in result and "Uncited clinical benefit." in result
    row.report_content+=" More discussion."
    assert ns["assemble_full_report"](row,None)==row.report_content

def test_actual_detailed_generator_preserves_unverified_content():
    tree=ast.parse((ROOT/"local_deep_research/overlay/report_generator.py").read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="IntegratedReportGenerator")
    node=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=="generate_report")
    ns={"Dict":dict}; exec(compile(ast.Module(body=[node],type_ignores=[]),"generator","exec"),ns)
    obj=SimpleNamespace(_determine_report_structure=lambda *a:[],
        _research_and_generate_sections=lambda *a,**k:[],
        _format_final_report=lambda *a:{"content":BODY,"metadata":{}},model=Judge("unsupported"),
        search_system=SimpleNamespace(all_links_of_system=[source()]))
    result=ns["generate_report"](obj,{},"query")
    p=validate_publication(result["content"],result["metadata"])
    assert p.report_body==BODY and p.status=="unverified"

@pytest.mark.parametrize("citation", ["[7](https://example.com/paper)", "[[7]](https://example.com/paper)"])
def test_quarto_wrapper_normalizes_numeric_hyperlinks_only(citation):
    import io,zipfile
    from local_deep_research.exporters.quarto_exporter import QuartoExporter
    body = f"Fact {citation}. See [website](https://example.com).\n\n## Sources\n\n[7] Paper\n   URL: https://example.com/paper"
    result = QuartoExporter().export(body)
    with zipfile.ZipFile(io.BytesIO(result.content)) as bundle:
        text = bundle.read(next(n for n in bundle.namelist() if n.endswith(".qmd"))).decode()
        bib = bundle.read("references.bib").decode()
    assert "Fact [@ref7]." in text and "[website](https://example.com)" in text
    assert "https://example.com/paper" in bib



def test_bibliography_uses_display_numbers_and_code_is_unchanged():
    bibliography="## Sources\n\n[7, 9] Shared article\n   URL: https://doi.org/10.1234/test"
    body="A [7, 9].\n\n```\nExample [7].\n```\n\n"+bibliography
    p=publish_report(body,[source(),source(9)],None)
    assert "A [[1]](https://doi.org/10.1234/test)." in p.content
    assert "Example [7]." in p.content
    assert "[1] Shared article" in p.content and "[7, 9] Shared article" not in p.content
    assert p.sources[0].title=="Fixture source" and p.sources[0].original_indices==[7,9]
    validate_publication(p.content,p.metadata())


def test_distinct_papers_are_numbered_by_first_use_and_repeated_consistently():
    a=source(9)
    b=source(7) | {"doi":"10.1234/b", "link":"https://doi.org/10.1234/b", "title":"Article B"}
    p=publish_report("First [9]. Second [7]. Again [9, 7].",[b,a],None)
    assert [s.index for s in p.sources]==[1,2]
    assert [s.original_indices for s in p.sources]==[[9],[7]]
    assert p.content==("First [[1]](https://doi.org/10.1234/test). "
        "Second [[2]](https://doi.org/10.1234/b). "
        "Again [[1]](https://doi.org/10.1234/test), [[2]](https://doi.org/10.1234/b).")
    validate_publication(p.content,p.metadata())


@pytest.mark.parametrize("marker", ["[7]", "[7](https://old.example)", "[[7]](https://old.example)", "【7】"])
def test_numeric_citation_input_styles_share_one_display_format(marker):
    p=publish_report(f"Statement {marker}.",[source()],None)
    assert p.content=="Statement [[1]](https://doi.org/10.1234/test)."
    validate_publication(p.content,p.metadata())


def test_unresolved_citation_number_is_never_reused_for_a_different_source():
    p=publish_report("Known [9]. Missing [1].",[source(9)],None)
    assert p.content=="Known [[2]](https://doi.org/10.1234/test). Missing [1]."
    assert p.sources[0].index==2
    validate_publication(p.content,p.metadata())


def test_reference_order_does_not_determine_the_body_numbering():
    a=source(9)
    b=source(7) | {"doi":"10.1234/b", "link":"https://doi.org/10.1234/b", "title":"Article B"}
    body="First [9]. Second [7].\n\n## Sources\n\n[7] Article B\n[9] Article A\n\n## Discussion\nOther discussion."
    p=publish_report(body,[b,a],None)
    assert "First [[1]]" in p.content and "Second [[2]]" in p.content
    assert "[2] Article B" in p.content and "[1] Article A" in p.content
    assert [s.original_indices for s in p.sources]==[[9],[7]]
    assert "## Discussion\nOther discussion." in p.content
    assert p.report_body==body
    validate_publication(p.content,p.metadata())


def test_original_audit_positions_and_reference_numbers_survive_display_compaction():
    model=Judge()
    p=publish_report("In cultured cells, M regulates proliferation [9].",[source(9)],model)
    assert p.citation_audit[0].citations==[9]
    assert p.sources[0].original_indices==[9] and p.sources[0].index==1
    assert p.report_body[p.citation_audit[0].report_start:p.citation_audit[0].report_end]==p.citation_audit[0].claim
    assert "[[1]]" in p.content and model.calls==1


def test_old_advisory_report_can_be_formatted_for_view_without_database_changes():
    from research_verify.publication import Publication, PublishedSource, _render_report_v2, digest, presentation_for_publication
    body="Statement [9]. Again [9]."
    sources=[PublishedSource(index=9,original_indices=[9],paper_id="doi:10.1234/test",artifact_id="",title="Fixture source",url="https://doi.org/10.1234/test")]
    content=_render_report_v2(body,sources)
    old=Publication(schema_version="2.0",status="unverified",content=content,
                    content_sha256=digest(content),report_body=body,sources=sources)
    saved=old.model_dump_json()
    validate_publication(content,old.metadata())
    view=presentation_for_publication(old)
    assert view.schema_version=="2.1" and "[[1]]" in view.content
    assert view.sources[0].paper_id=="doi:10.1234/test"
    assert old.model_dump_json()==saved
    validate_publication(view.content,view.metadata())


@pytest.mark.parametrize("heading", ["## Sources:", "## 参考文献：", "## 引用文献"])
def test_reference_heading_variants_are_rebuilt_without_counting_unused_entries(heading):
    body="A [9].\n\n"+heading+"\n\n[3] Unused entry\n[9] Fixture A\n\n### Discussion\nKeep this explanation."
    p=publish_report(body,[source(9),source(3)|{"doi":"10.1234/b"}],None)
    assert len(p.sources)==1 and p.sources[0].original_indices==[9]
    assert "[1] Fixture A" in p.content and "[3] Unused entry" in p.content
    assert p.sources[0].title=="Fixture source" and p.report_body==body
    assert "### Discussion\nKeep this explanation." in p.content
    validate_publication(p.content,p.metadata())


def test_reference_headings_inside_code_are_preserved():
    code="```markdown\n## Sources\n[7] Example reference\n```"
    body="Fact [9].\n\n"+code
    p=publish_report(body,[source(9)],None)
    assert p.content.endswith(code) and len(p.sources)==1


@pytest.mark.parametrize("difference", [None, "abstract", "issue", "language", "comment", "other_doi", "article_text", "ambiguous"])
def test_bibliography_groups_matching_index_records_without_altering_evidence(difference):
    from research_verify.evidence_fetch import from_epmc
    from research_verify.synthesis_trace import source_snapshot

    article = {
        "title": "Duration of a seasonal field observation",
        "abstractText": "The difference was −1 hour across six comparable sites.",
        "authorList": {"author": [{"fullName": "Smith AJ"}, {"fullName": "Baker L"}]},
        "journalInfo": {
            "journal": {"title": "Field Research"}, "volume": "15", "issue": "3",
        },
        "pubYear": "2024",
        "language": "eng",
        "pubTypeList": {"pubType": ["Journal Article"]},
    }
    catalog = {"source": "AGR", "id": "IND1", **article}
    indexed = {
        "source": "MED", "id": "1234", **article,
        "doi": "10.1234/observation", "title": article["title"] + ".",
        "abstractText": article["abstractText"].replace("−", "-"),
    }
    if difference == "abstract":
        catalog["abstractText"] = article["abstractText"].replace("−", "+")
    elif difference == "issue":
        catalog["journalInfo"] = {**article["journalInfo"], "issue": "4"}
    elif difference == "language":
        catalog["language"] = "deu"
    elif difference == "comment":
        catalog["pubTypeList"] = {"pubType": ["Comment"]}
    elif difference == "other_doi":
        catalog["doi"] = "10.1234/another-observation"
    sources = [dict(from_epmc(catalog), index=12), dict(from_epmc(indexed), index=4)]
    if difference == "article_text":
        sources[0]["fetched_content"] = "An independently acquired article."
    elif difference == "ambiguous":
        sources.append(dict(from_epmc(dict(indexed, id="5678", doi="10.1234/other")), index=16))
    original_sources = deepcopy(sources)
    body = "The catalog entry [12] and indexed article [4] report the difference."

    result = publish_report(body, sources, cfg=VerifyConfig(enable_verify=False))

    validate_publication(result.content, result.metadata())
    assert sources == original_sources
    assert result.report_body == body
    assert [row.original_indices for row in result.sources] == ([[12, 4]] if difference is None else [[12], [4]])
    frozen = json.loads(json.dumps(source_snapshot(sources)))
    replay = publish_report(body, frozen, cfg=VerifyConfig(enable_verify=False))
    assert replay.content == result.content and replay.sources == result.sources
    if difference is None:
        assert result.sources[0].paper_id == "doi:10.1234/observation"
        assert result.sources[0].url == sources[1]["link"]

    from local_deep_research.web.services.research_service import _compact_citations

    _, displayed = _compact_citations(body, frozen)
    assert [entry["original_indices"] for entry in displayed] == [
        [str(index) for index in row.original_indices] for row in result.sources
    ]
    if difference is None:
        assert displayed[0]["doi"] == "10.1234/observation"
        assert displayed[0]["link"] == sources[1]["link"]


@pytest.mark.parametrize("verified", [True, False])
def test_web_compaction_uses_identifiers_from_bound_registry_receipts(verified):
    from local_deep_research.web.services.research_service import _compact_citations
    from research_verify.record_identity import make_record_provenance

    doi = "10.1234/observation"
    receipt = make_record_provenance("pubmed", {
        "uid": "12345", "title": "A field observation", "doi": doi,
    })
    sources = [
        {"index": 5, "link": "https://pubmed.ncbi.nlm.nih.gov/12345/",
         "_verify": {"verified": verified, "record_provenance": receipt}},
        {"index": 9, "link": f"https://doi.org/{doi}", "title": "A field observation"},
    ]
    before = deepcopy(sources)
    rendered, displayed = _compact_citations("Found [5]. Confirmed [9].", sources)

    assert sources == before
    assert [row["original_indices"] for row in displayed] == ([["5", "9"]] if verified else [["5"], ["9"]])
    assert rendered == ("Found [1]. Confirmed [1]." if verified else "Found [1]. Confirmed [2].")
    if verified:
        assert displayed[0]["doi"] == doi


@pytest.mark.parametrize("stale", [False, True])
def test_quick_report_preserves_native_review_receipt_with_its_body(stale, monkeypatch):
    from hashlib import sha256
    from local_deep_research.advanced_search_system.strategies.langgraph_agent_strategy import (
        LangGraphAgentStrategy, SearchResultsCollector,
    )
    from local_deep_research.web.services import research_service

    document = source(7)
    sources = [document]
    collector = SearchResultsCollector(all_links=sources)
    collector._results.append(document)
    checked = {"claim_id": 3, "batch": 2, "status": "supported", "text": BODY,
               "snapshot_sha256": sha256((BODY + "\nPrevious wording.").encode()).hexdigest()}
    native = {"parts": [
        {"applied": [], "unresolved": [{"status": "review_budget_exhausted", "batch": 1, "group": 2,
            "claim_ids": [8, 9], "unreviewed_groups": 1, "snapshot_sha256": sha256(BODY.encode()).hexdigest()}]},
        {"applied": [{"statement": "A prior wording"}], "checked_units": [checked], "unresolved": [
            {"status": "insufficient_evidence", "claim_id": 4, "reason": "No scoped passage"},
        ]},
    ], "status": "review_incomplete"}
    writer = SimpleNamespace(analyze_followup=lambda *_, **__: {
        "content": BODY, "evidence_review": native,
        "evidence_grounding": {"review": {"failure_reasons": ["review_budget_exhausted", "insufficient_evidence"]}},
    })
    state = SimpleNamespace(
        collector=collector, all_links_of_system=sources, citation_handler=writer,
        get_setting=lambda key, default=None: default, _attach_doi_verification=lambda _: None,
        _attach_constraint_match=lambda *_: None, _format_citations=lambda text, _: text,
        _update_progress=lambda *_: None, _attach_citation_qc=lambda text, _: (text, []),
    )
    monkeypatch.setattr(research_service, "_ground_report_content", lambda content, *_: (
        content, {"status": "disabled"},
    ))
    result = LangGraphAgentStrategy._finalize(state, "Question", BODY, 1, 0, [])
    content = BODY + "\nA new section." if stale else BODY
    returned, audit, _ = research_service._prepare_quick_publication(result, content, sources, None)

    assert returned == content
    assert audit["status"] == "disabled"
    if stale:
        assert "native_review" not in audit
    else:
        assert audit["native_review"] == {
            "synthesis_body_sha256": sha256(BODY.encode()).hexdigest(),
            "claim_id_scope": "synthesis_review_batch",
            "status": "review_incomplete",
            "failure_reasons": ["review_budget_exhausted", "insufficient_evidence"],
            "parts": [
                {"applied_count": 0, "checked_units": [], "unresolved": native["parts"][0]["unresolved"]},
                {"applied_count": 1, "checked_units": [checked], "unresolved": native["parts"][1]["unresolved"]},
            ],
            "matches_body_before_formatting": True,
        }


@pytest.mark.parametrize(
    "header, details, confirmed, linked",
    [
        ("ID | 文献信息", "PMID 12345678; DOI 10.1234/test [7]", True, True),
        ("Source ID | Bibliographic information", "A \\| B. PMID: 12345678 [7]", True, True),
        ("No. | Bibliographic information", "PMID 12345678 [7]", True, False),
        ("ID | Specimen", "PMID 12345678 [7]", True, False),
        ("ID | Reference", "PMID 12345678 [3]", True, False),
        ("ID | Reference", "PMID 12345678 [7, 3]", True, False),
        ("ID | Reference", "PMID 12345678; DOI 10.9999/other [7]", True, False),
        ("ID | Reference", "PMID 12345678 [7]", True, False),
        ("Source ID | Reference", "Paper title [7]", True, False),
        ("ID | Reference", "PMID 12345678 [7]", False, False),
    ],
)
def test_table_reference_id_requires_a_bound_same_cell_citation(header, details, confirmed, linked):
    from local_deep_research.text_optimization import CitationFormatter, CitationMode
    from local_deep_research.web.services.research_service import _compact_citations
    from research_verify.publication import _publish_report
    from research_verify.record_identity import make_record_provenance

    paper = {**source(), "pmid": "12345678"}
    if confirmed:
        paper["record_provenance"] = make_record_provenance("pubmed", {
            "uid": paper["pmid"], "doi": paper["doi"], "title": paper["title"],
        })
    records = [{"index": 3, "title": "Earlier study", "link": "https://example.org/study"}, paper]
    body = f"Earlier study [3].\n\n| {header} | Samples |\n| --- | --- | --- |\n| 7 | {details} | 7 |"
    cfg = VerifyConfig(enable_citation_qc=False)
    previous = _publish_report(body, records, cfg=cfg, _schema_version="2.10")
    result = publish_report(body, records, cfg=cfg)
    compacted, saved = _compact_citations(body, records, CitationFormatter(mode=CitationMode.NUMBER_HYPERLINKS))

    expected = previous.content.replace("| 7 |", f"| [[2]]({paper['link']}) |", 1) if linked else previous.content
    assert result.content == expected
    row_id = next(line for line in compacted.splitlines() if line.startswith("|") and line.endswith("| 7 |"))
    assert row_id.split("|", 2)[1].strip() == (f"[[2]]({paper['link']})" if linked else "7")
    assert result.report_body == previous.report_body == body
    assert result.sources == previous.sources
    assert [item["link"] for item in saved] == [item.url for item in result.sources]
    assert validate_publication(previous.content, previous.metadata()) == previous
    assert validate_publication(result.content, result.metadata()) == result
