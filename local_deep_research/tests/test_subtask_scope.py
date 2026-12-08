"""Preserve acquired context and keep reading limits distinct from study findings."""
from hashlib import sha256
import json
from types import SimpleNamespace

import pytest

from research_verify.subtask_handoff import build_handoff, render_handoff
from research_verify.generation import format_source_documents
from test_generation_grounding import handler, Capture


ABSTRACT = "The review introduces experimental methods and possible applications."
PARAGRAPH = ("Several experimental methods process distinct datasets under measured conditions. "
             "The compared methods preserve sample labels and timing information (Table 2). "
             "Their functions include data acquisition, transformation and error assessment (Fig. 3).")


def selected(quote, *, body=None, abstract=ABSTRACT):
    body = body or ("Unrelated introduction.\n\n" * 1000 +
                    "Experimental setting and controls.\n\n" + PARAGRAPH +
                    "\n\nThe second dataset was evaluated independently.\n\n" +
                    "Additional methods.\n\n" * 1000)
    source = {"index": 7, "title": "Methods comparison", "abstract": abstract,
              "fetched_content": body, "content_type": "abstract"}
    content = json.dumps({"summary": "Use the acquired methods section [7].",
                          "evidence": [{"source_id": 7, "quote": quote}]})
    return build_handoff(content, {7: source}.get), source


def test_edited_cross_references_recover_real_body_without_promoting_the_quote():
    quote = PARAGRAPH.replace(" (Table 2)", "").replace(" (Fig. 3)", "")
    handoff, source = selected(quote)
    card = handoff["materials"][0]
    assert card["field"] == "fetched_content"
    assert PARAGRAPH in card["text"] and "independently" in card["text"]
    assert card["quote_status"] == "not_located"
    assert card["selection_method"] == "verbatim_anchors"
    assert card["text"] == source[card["field"]][card["start"]:card["end"]]
    assert card["source_text_sha256"] == sha256(source[card["field"]].encode()).hexdigest()
    assert "not uniquely located" in render_handoff(handoff)


def test_recovered_context_preserves_negation_instead_of_copying_changed_claim():
    raw = PARAGRAPH + " Treatment did not improve the measured outcome under these conditions."
    quote = raw.replace(" (Table 2)", "").replace("did not improve", "improved")
    handoff, _ = selected(quote, body="Introduction.\n\n" * 800 + raw + "\n\nOther methods.\n\n" * 800)
    card = handoff["materials"][0]
    assert card["field"] == "fetched_content" and card["quote_status"] == "not_located"
    assert "did not improve" in card["text"] and quote not in card["text"]
    assert handoff["semantic_verification"] == "not_performed"


def test_recovery_does_not_choose_between_repeated_body_passages():
    quote = PARAGRAPH.replace(" (Table 2)", "")
    body = PARAGRAPH + "\n\nOther experiment.\n\n" * 700 + PARAGRAPH
    handoff, _ = selected(quote, body=body)
    card = handoff["materials"][0]
    assert card["field"] == "abstract" and card["text"] == ABSTRACT
    assert card["quote_status"] == "ambiguous"


def test_recovery_needs_long_original_anchors_and_keeps_source_boundaries():
    handoff, _ = selected("An invented statement claims a large improvement in unrelated systems.")
    card = handoff["materials"][0]
    assert card["field"] == "abstract" and card["quote_status"] == "not_located"
    assert card.get("selection_method") != "verbatim_anchors"


def test_follow_up_questions_are_scoped_navigation_with_source_references():
    handoff = build_handoff(json.dumps({"summary": {
        "directions": ["Interacting processes"],
        "follow_up_questions": [{"question": "How do the measured processes interact?", "source_ids": [7]}]},
        "evidence": []}), {7: {"abstract": ABSTRACT}}.get)
    text = render_handoff(handoff)
    assert "How do the measured processes interact?" in text and "[7]" in text
    assert "not evidence of absence" in text
    assert "this subtask" in text and ABSTRACT in text


def test_legacy_gap_is_preserved_as_an_unverified_note_not_an_absence_finding():
    gap = "No acquired material discusses interacting processes."
    handoff = build_handoff(json.dumps({"summary": {"gaps": [gap]}, "evidence": []}), {}.get)
    assert gap in handoff["summary"]  # Do not silently rewrite old generated claims.
    assert "Legacy unverified scope notes" in render_handoff(handoff)


def document(index, text, **metadata):
    return SimpleNamespace(page_content=text, metadata={"index": index, "title": f"Study {index}",
                           "source": f"https://example.org/{index}", **metadata})


def test_reading_inventory_describes_the_actual_view_and_does_not_claim_full_paper_absence():
    scope = []
    a = "The abstract describes an association."
    docs = [document(7, a, abstract=a, evidence_type="abstract"),
            document(8, "Unrelated introduction.\n\n" * 500 + "Endpoint Q improved.",
                     evidence_type="retrieved full text")]
    material = format_source_documents(docs, "Endpoint Q", reading_scope=scope)
    assert a in material and "Endpoint Q improved" in material
    assert {v["index"] for v in scope} == {7, 8}
    assert scope[0]["view_kind"] == "abstract_only"
    assert scope[1]["view_kind"] == "complete_acquired_text"
    assert docs[1].page_content in material
    assert all(v["exhaustive_assessment"] is False for v in scope)


def test_reading_inventory_excludes_sources_not_selected_for_the_writer():
    scope = []
    docs = [document(i, "Original abstract. " * 65, abstract="Original abstract. " * 65)
            for i in range(1, 5)]
    material = format_source_documents(docs, "Question", selector=lambda _: '{"selected_source_ids": [3]}',
                                       max_chars=4200, required_ids={2}, reading_scope=scope)
    assert {v["index"] for v in scope} == {2, 3}
    assert "[1]\nTitle:" not in material and "[4]\nTitle:" not in material


def test_real_writer_receives_reading_scope_separately_from_the_unverified_draft():
    model = Capture()
    writer = handler(model)
    writer.settings_snapshot = {"general.enable_fact_checking": False}
    writer.analyze_followup("What remains unknown?", [{"index": 17, "title": "Study",
        "abstract": "The treatment sometimes restores function.", "content_type": "abstract"}],
        "**Interpretation:** Most studies did not report durability outcomes [17].", 0)
    prompt = model.prompts[0]
    assert "EVIDENCE READING LIMITS" in prompt
    assert "abstract_only" in prompt and "[17]" in prompt
    assert "not establish what full studies did or did not report" in prompt
    assert "**Interpretation:** Most studies did not report durability outcomes [17]." in prompt
    assert "Previous Knowledge only" in prompt
    assert len(model.prompts) == 1  # No added audit, correction call or report gate.


def test_tagged_annotation_and_all_other_draft_content_reach_writer_unchanged():
    from research_verify.generation import prepare_draft_for_writing
    factual = "A measured result was reported [7]."
    note = "**解读（Interpretation）：** Most studies omitted durability measurements [9]."
    table = "| Model | Measurement | Source |\n| --- | --- | --- |\n| Population A | Observed change | [11] |"
    draft = "## Mechanisms\n\n" + factual + "\n\n" + note + "\n\n" + table
    prepared, notes = prepare_draft_for_writing(draft)
    assert "## Mechanisms" in prepared and factual in prepared and table in prepared
    assert prepared == draft
    assert notes == [{"original": note, "source_ids": [9], "kind": "draft_annotation",
                      "scientific_status": "unknown"}]


def test_ordinary_prose_is_not_filtered_by_factual_or_absence_keywords():
    from research_verify.generation import prepare_draft_for_writing
    draft = "Most studies reported outcomes [17]. The authors explicitly did not measure X [17]."
    assert prepare_draft_for_writing(draft) == (draft, [])


def test_draft_reference_conflict_is_local_to_identified_article():
    from research_verify.evidence_fetch import from_epmc
    from research_verify.generation import prepare_draft_for_writing

    registered = dict(from_epmc({"title": "A field study", "source": "MED", "id": "456"}), index=7)
    correct = dict(from_epmc({"title": "A laboratory study", "source": "MED", "id": "123"}), index=9)
    draft = (
        "## Experimental approach\n\n"
        "**A laboratory study**（PMID: 123）[7]\n\n"
        "A laboratory calculation was described [7].\n\n"
        "**A field study** (PMID 456) [7]\n\n"
        "The registered field study measured rainfall [7].\n\n"
        "## Related literature\n\n"
        "The field article also cites an earlier report (PMID 123) [7]."
    )
    prepared, notes = prepare_draft_for_writing(draft, [registered, correct])
    assert "A laboratory calculation was described [9]." in prepared
    assert prepared[prepared.index("**A field study**"):] == draft[draft.index("**A field study**"):]
    assert notes == [{"kind": "draft_reference_rebound", "source_ids": [7, 9],
                      "draft_pmid": "123", "previous_pmid": "456"}]
    unchanged, unresolved = prepare_draft_for_writing(draft, [registered])
    assert unchanged == draft and unresolved[0]["kind"] == "draft_reference_conflict"
    assert prepare_draft_for_writing(draft, [{"index": 7, "pmid": "456"}]) == (draft, [])
    typo = draft.replace("**A laboratory study**", "**A field study**")
    assert prepare_draft_for_writing(typo, [registered, correct]) == (typo, [])
    unrelated = {**correct, "title": "An unrelated paper"}
    assert prepare_draft_for_writing(draft, [registered, unrelated])[0] == draft


def test_writer_gets_the_exact_pubmed_record_for_a_conflicting_draft_reference(monkeypatch):
    from research_verify.evidence_fetch import EvidenceFetcher, from_epmc
    from research_verify.evidence_flow import synthesize

    class PubMedReplay(EvidenceFetcher):
        def read(self, url, *, params, service):
            assert url.endswith("/efetch.fcgi") and params["id"] == "123" and service == "pubmed"
            return """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID>
            <Article><ArticleTitle>A laboratory study</ArticleTitle>
            <Journal><Title>Lab Journal</Title></Journal>
            <Abstract><AbstractText>The result was measured in a laboratory.</AbstractText></Abstract>
            <ArticleDate DateType="Electronic"><Year>2024</Year><Month>05</Month><Day>06</Day></ArticleDate>
            </Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""

    monkeypatch.setattr("research_verify.evidence_flow.resolve_source_identities", lambda *args, **kwargs: None)
    monkeypatch.setattr("research_verify.evidence_flow.resolve_versions", lambda *args, **kwargs: None)
    writer = handler(Capture())
    writer.evidence_fetcher = PubMedReplay({"search.tool": "pubmed"}, allow_browser=False)
    old = dict(from_epmc({"title": "A field study", "source": "MED", "id": "456"}), index=7)
    draft = ("## Research\n\n**A laboratory study** (PMID 123) [7]\n\nA measured result [7].\n\n"
             "## Earlier work\n\nAn unconfirmed finding [8]. A comparison [7, 8]. "
             "A direct link [17][original].\n\n[original]: https://example.org/paper")
    events = {}
    synthesize(writer, "What was measured?", [old], draft, SimpleNamespace(record=events.__setitem__))
    prompt, = writer.llm.prompts
    assert "A measured result [8]." in prompt and "A measured result [7]." not in prompt
    assert "An unconfirmed finding. A comparison [7]." in prompt
    assert "A direct link [17][original]." in prompt
    assert "[8]\nTitle: A laboratory study" in prompt
    assert "The result was measured in a laboratory." in prompt
    assert events["draft_reference_lookup"]["acquired"] == [{"pmid": "123", "source_id": "8"}]
    assert events["draft_unregistered_labels"] == {"source_ids": [8]}


@pytest.mark.parametrize("annotation", [
    "Interpretation: A measured decrease was reported [17].",
    "**Interpretation:** Could a follow-up experiment distinguish the explanations [17]?",
    "解读：原文记录了关联，但不能推出因果关系 [17]。",
    "**解读（Interpretation）：** 这一观察是否可用于设计下一步实验 [17]？",
])
def test_native_writer_keeps_scientific_and_proposal_content_under_draft_labels(annotation):
    model = Capture()
    writer = handler(model)
    writer.settings_snapshot = {"general.enable_fact_checking": False}
    draft = "## Working notes\n\n" + annotation + "\n\nOrdinary paragraph [17]."
    writer.analyze_followup("What is supported?", [{"index": 17, "title": "Study",
        "abstract": "An association was observed; causality could not be determined.",
        "content_type": "abstract"}], draft, 0)
    assert draft in model.prompts[0]
    assert "An association was observed; causality could not be determined." in model.prompts[0]
    assert len(model.prompts) == 1


def test_authors_explicit_negative_statement_is_preserved_in_original_source_text():
    original = "Interpretation: No participants in this cohort reported outcome X."
    draft = "**Interpretation:** No study in the literature reported outcome X [17]."
    model = Capture()
    writer = handler(model)
    writer.settings_snapshot = {"general.enable_fact_checking": False}
    writer.analyze_followup("What was reported?", [{"index": 17, "title": "Cohort A",
                            "abstract": original, "content_type": "abstract"}], draft, 0)
    prompt = model.prompts[0]
    assert original in prompt  # Source text is not processed as a draft annotation.
    assert draft in prompt  # Draft remains unverified; the label cannot decide its scientific meaning.
    assert "[17]" in prompt and len(model.prompts) == 1


@pytest.mark.parametrize("annotation", [
    "Interpretation: A measured decrease was reported [17].",
    "**Interpretation:** Could a follow-up experiment distinguish the explanations [17]?",
    "解读：原文记录了关联，但不能推出因果关系 [17]。",
    "**解读（Interpretation）：** 这一观察是否可用于设计下一步实验 [17]？",
])
def test_native_writer_keeps_scientific_and_proposal_content_under_draft_labels(annotation):
    model = Capture()
    writer = handler(model)
    writer.settings_snapshot = {"general.enable_fact_checking": False}
    draft = "## Working notes\n\n" + annotation + "\n\nOrdinary paragraph [17]."
    writer.analyze_followup("What is supported?", [{"index": 17, "title": "Study",
        "abstract": "An association was observed; causality could not be determined.",
        "content_type": "abstract"}], draft, 0)
    assert draft in model.prompts[0]
    assert "An association was observed; causality could not be determined." in model.prompts[0]
    assert len(model.prompts) == 1
