"""Offline adapter and draft contracts; no report-quality success claim."""
import ast
import json
import os
from pathlib import Path
import re
from types import SimpleNamespace
from typing import Dict, List, Tuple
import xml.etree.ElementTree as ET

import pytest

from research_verify.evidence_flow import confirm_repairs
from research_verify.generation import format_source_documents, prepare_draft_for_writing
from research_verify.retrieval import xml_text
from research_verify.synthesis_trace import DISABLED
from research_verify.task_plan import DatabaseSearch


ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize("followup_setting, needs_evidence, expected_applied", [
    (None, [0], []),
    ("citation.confirmation_evidence_followup", [0], []),
    ("citation.confirmation_attribute_evidence_followup", [0], []),
    (None, [], [0]),
    (None, [0], [1]),
])
def test_repair_confirmations_defer_only_edits_that_need_evidence(
    followup_setting, needs_evidence, expected_applied,
):
    pairs = [
        ("The survey counted 82 trees [7].", "The survey counted 28 trees [7]."),
        ("The survey covered 19 parks [7].", "The survey covered 12 parks [7]."),
    ]
    if expected_applied != [1]:
        pairs = pairs[:1]
    quotes = [replacement.replace(" [7]", "") for _, replacement in pairs]
    material = format_source_documents([SimpleNamespace(
        page_content=" ".join(quotes),
        metadata={"index": 7, "title": "Tree survey", "source": "https://example.org/survey"},
    )])
    issues = [
        {"statement": original, "replacement": replacement, "status": "contradiction",
         "source_id": 7, "evidence_quote": quote}
        for (original, replacement), quote in zip(pairs, quotes)
    ]
    reply = json.dumps({
        "decisions": [
            {"candidate_index": i, "original_supported": False,
             "replacement_supported": True, "same_analysis": True}
            for i in range(len(issues))
        ],
        "needs_evidence": needs_evidence,
    })
    handler = SimpleNamespace(
        _invoke_text=lambda *args, **kwargs: reply,
        get_setting=lambda key, default: key == followup_setting or default,
    )
    answer = "\n\n".join(original for original, _ in pairs)

    revised, applied, pending = confirm_repairs(handler, answer, issues, material, "Question", DISABLED)

    assert revised == "\n\n".join(
        replacement if i in expected_applied else original
        for i, (original, replacement) in enumerate(pairs)
    )
    assert [edit["statement"] for edit in applied] == [pairs[i][0] for i in expected_applied]
    assert [finding["status"] for finding in pending] == ["insufficient_evidence"] * len(needs_evidence)
    for finding in pending:
        assert finding.get("request") == (
            {"kind": "article", "query": finding["statement"]} if followup_setting else None
        )


def test_repair_confirmation_defers_conflicting_verdict_without_losing_other_edits():
    quotes = (
        "The survey used cameras at 12 parks. It counted 28 trees at 19 parks.",
        "The trail survey recorded 45 signs.",
    )
    material = format_source_documents([
        SimpleNamespace(page_content=" ".join(quotes), metadata={"index": 7, "title": "Survey results"}),
    ])
    issues = [
        {"statement": "The survey counted 82 trees at 12 parks [7].",
         "replacement": "The survey counted 28 trees at 12 parks [7].",
         "status": "contradiction", "source_id": 7, "evidence_quote": quotes[0]},
        {"statement": "The trail survey recorded 54 signs [7].",
         "replacement": "The trail survey recorded 45 signs [7].",
         "status": "contradiction", "source_id": 7, "evidence_quote": quotes[1]},
    ]
    answer = "\n\n".join(issue["statement"] for issue in issues)
    approval = {"original_supported": False, "replacement_supported": True, "same_analysis": True}
    decisions = [
        {"candidate_index": 0, **approval, "replacement_attribute_checks": [
            {"attribute": "tree count", "evidence_quote": quotes[0], "source_id": 7, "result": "supported"},
            {"attribute": "parks in the tree count", "evidence_quote": quotes[0],
             "source_id": 7, "result": "contradiction"},
        ]},
        {"candidate_index": 1, **approval, "replacement_attribute_checks": [
            {"attribute": "sign count", "evidence_quote": quotes[1], "source_id": 7, "result": "supported"},
        ]},
    ]
    calls = []

    def reply(prompt, **kwargs):
        calls.append(prompt)
        return json.dumps({"decisions": decisions, "needs_evidence": []})

    revised, applied, pending = confirm_repairs(
        SimpleNamespace(_invoke_text=reply), answer, issues, material, "Question", DISABLED,
    )

    assert revised == "\n\n".join((issues[0]["statement"], issues[1]["replacement"]))
    assert [edit["statement"] for edit in applied] == [issues[1]["statement"]]
    assert [(row["statement"], row["status"]) for row in pending] == [
        (issues[0]["statement"], "repair_not_confirmed"),
    ]
    assert len(calls) == 1


def test_repair_confirmation_sees_only_literal_source_bound_contradicted_clauses():
    original = "The surveys used two methods jointly in the east and west regions [7]."
    replacement = "The surveys used different methods in the east and west regions [7]."
    quote = "Method A was used in the east region and method B in the west region."
    evidence = format_source_documents([
        SimpleNamespace(page_content=quote, metadata={"index": index, "title": f"Survey {index}"})
        for index in (7, 8)
    ])
    atom = {
        "assertion": "used two methods jointly", "claim_value": "methods combined",
        "result": "contradiction", "source_id": 7, "evidence_quote": quote,
    }
    issue = {"statement": original, "replacement": replacement, "status": "contradiction",
             "source_id": 7, "evidence_quote": quote,
             "atom_checks": [
                 atom, {**atom, "assertion": "in the east", "source_id": 8},
                 {**atom, "assertion": "west regions", "evidence_quote": "not in the source"},
                 {**atom, "assertion": "a paraphrase that is absent from the report"},
             ]}
    prompts = []

    def check(prompt, **kwargs):
        guidance, payload = prompt.split("\nCandidates:\n", 1)
        candidates = json.loads(payload)
        assert "Assess every assertion in the REPLACEMENT independently first" in guidance
        assert candidates[0]["original_clause_to_check"] == [
            {"wording": "used two methods jointly", "source_id": 7},
        ]
        [context] = candidates[0]["source_contexts"]
        assert context["source_id"] == 7 and quote in context["context"]
        assert "Survey 7" in context["metadata"]
        assert "source_context" not in candidates[0] and "source_metadata" not in candidates[0]
        prompts.append(prompt)
        return '{"decisions":[{"candidate_index":0,"original_supported":true,"replacement_supported":true,"same_analysis":true}]}'

    result, applied, pending = confirm_repairs(
        SimpleNamespace(_invoke_text=check), original, [issue], evidence, "Question", DISABLED,
    )
    assert result == original
    assert len(prompts) == 1 and not applied
    assert [row["status"] for row in pending] == ["repair_not_confirmed"]


def test_indexed_issue_date_keeps_available_precision_across_providers():
    from research_verify.evidence_fetch import from_epmc
    from research_verify.record_identity import make_record_provenance
    from test_source_collection import collector

    title = "A reproducible benchmark for robot navigation"
    indexed = {
        "id": "123", "source": "MED", "title": title, "firstPublicationDate": "2025-02-01",
        "journalInfo": {"printPublicationDate": "2025-02-01", "dateOfPublication": "2025 Feb"},
    }
    epmc = from_epmc(indexed)
    assert epmc["pubdate"] == "2025 Feb"
    assert from_epmc({**indexed, "electronicPublicationDate": "2025-02-01"})["pubdate"] == "2025-02-01"
    pubmed = {
        "title": title, "pmid": "123", "link": "https://pubmed.ncbi.nlm.nih.gov/123/",
        "record_provenance": make_record_provenance("pubmed", {"uid": "123", "title": title}),
        "pubdate": "2025 Feb 1",
    }
    collected = collector()
    collected.add_results([epmc], "europepmc")
    collected.add_results([{**pubmed, "pubdate": "2025 Mar 1"}], "pubmed")
    assert collected.results[0]["pubdate"] == "2025 Feb"
    collected.add_results([pubmed], "pubmed")
    collected.add_results([epmc], "europepmc")
    assert len(collected.results) == 1
    assert collected.results[0]["pubdate"] == "2025 Feb 1"
    assert "Date: 2025 Feb 1\n" in collected.results[0]["snippet"]


@pytest.mark.parametrize("fourth_quote", ["The trial used two sites.", "A fabricated quotation."])
def test_eligibility_checker_receives_the_requested_study_relationship(fourth_quote):
    from research_verify.task_eligibility import assess_eligibility

    question = "Which field trials compared both interventions in the same study?"
    quote = "The field trial compared treatment A with treatment B."
    source = {"index": 7, "title": "Field trial", "link": "https://example.org/trial"}
    evidence = [quote, "Participants were allocated at random.", "The outcome was measured at one year.",
                "The trial used two sites."]
    text = " ".join(evidence)
    document = SimpleNamespace(page_content=text, metadata={**source, "abstract": text})
    prompts = []
    recorded = {}

    def reply(prompt, **kwargs):
        assert recorded["task_eligibility_request"] == {"source_ids": [7], "prompt": prompt}
        prompts.append(prompt)
        return json.dumps({"checks": [
            {"source_id": 7, "criterion_id": 1, "status": "supported", "quotes": [*evidence[:3], fourth_quote]},
        ]})

    handler = SimpleNamespace(_invoke_text=reply, task_question=question)
    plan = {"eligibility": [{"criterion": "Field study using interventions A and B"}]}
    ledger = assess_eligibility(handler, plan, [document], [source], SimpleNamespace(record=recorded.__setitem__), {7})
    assert len(prompts) == 1
    assert f"Original user request: {question}" in prompts[0]
    assert "establish the requested relationship" in prompts[0]
    if fourth_quote == evidence[3]:
        assert ledger[7]["status"] == "confirmed"
        assessment = ledger[7]["criteria"][1]
        assert [assessment["quote"], *(row["quote"] for row in assessment["additional_evidence"])] == evidence[:3]
    else:
        assert ledger[7]["status"] == "pending"


@pytest.mark.parametrize("inject_heading", [True, False])
def test_local_repair_preserves_section_boundary(inject_heading):
    original = "The work was published in 2021 [7]."
    report = "## Study of river fish\n\n" + original
    quote = "The study of freshwater algae was published in 2023."
    material = format_source_documents([SimpleNamespace(
        page_content=quote,
        metadata={"index": 7, "title": "Study of freshwater algae", "source": "https://example.org/algae"},
    )])
    replacement = "The work was published in 2023 [7]."
    if inject_heading:
        replacement = "## Study of freshwater algae\n" + replacement
    issue = {"statement": original, "replacement": replacement, "status": "contradiction",
             "source_id": 7, "evidence_quote": quote}
    calls = []

    def reply(prompt, **kwargs):
        calls.append(prompt)
        return json.dumps({"decisions": [
            {"candidate_index": 0, "original_supported": False, "replacement_supported": True,
             "same_analysis": True, "placement_supported": False},
        ]})

    result, applied, pending = confirm_repairs(
        SimpleNamespace(_invoke_text=reply), report, [issue], material, "Question", DISABLED,
    )
    assert result == report
    assert not applied and len(pending) == 1
    if inject_heading:
        assert not calls
        assert pending[0]["format_issue"] == "heading_count_changed"
    else:
        assert len(calls) == 1
        assert pending[0]["status"] == "repair_not_confirmed"


def test_compaction_keeps_an_already_read_source_when_its_formatted_block_overflows():
    url = "https://example.org/temperature"
    observation = "Mean summer temperature at Site A was 21.4 °C."
    passages = []
    for index in range(10):
        text = (observation + " "
                + "Measurements and replicate comparisons at the paired study locations. " * 15
                + str(index))
        start = index * 1200
        passages.append({"url": url, "start": start, "end": start + len(text),
                         "text": text, "method": "located_focus_sentence"})
    document = SimpleNamespace(
        page_content="\n\n".join(p["text"] for p in passages),
        metadata={
            "index": 7, "source": url, "title": "A paired field study of summer temperatures",
            "abstract": "This field study compared shade and open temperatures across sites. " * 14,
            "authors": ["Author name with a full supplied identifier"] * 23,
            "evidence_type": "retrieved full text", "_focused_reread": True,
            "_evidence_passages": passages,
        },
    )

    material = format_source_documents(
        [document], "Question", selector=lambda _: '{"selected_source_ids":[]}', max_chars=8900,
    )
    assert list(material.views) == [7]
    assert observation in material.views[7]["text"]
    assert len(material) <= 8900


def test_source_reading_keeps_exact_quotes_when_the_model_copies_a_control_character():
    from research_verify.source_reading import build_reading_notes

    first = "The old PDF printed an unreadable \x00eld label."
    second = "The canopy reduced afternoon heat."
    text = first + " " + second
    reply = json.dumps({"readings": [{
        "source_id": 7, "observations": [{"subject_quote": "The canopy", "quote": second}],
        "reported_limits": [first, "An unlocated \x00eld."],
    }]}).replace("\\u0000", "\x00")

    notes = build_reading_notes(reply, {7: text}, include_roles=False)

    assert [entry["quote"] for entry in notes["observations"]] == [second]
    limit, = notes["reported_limits"]
    assert text[limit["start"]:limit["end"]] == first
    assert notes["rejections"] == [{"source_id": 7, "reason": "quote_not_in_supplied_text"}]


def test_abstract_passage_already_visible_keeps_its_location_without_copying_text():
    url = "https://example.org/field-study"
    abstract = "Field measurements compare two sites. The first site was cooler."
    observation = "The first site was cooler."
    other = "The instruments were installed at both sites."
    start = abstract.index(observation)
    passages = [
        {"url": url, "start": start, "end": start + len(observation), "text": observation},
        {"url": url, "start": 120, "end": 120 + len(other), "text": other},
    ]
    document = SimpleNamespace(page_content=abstract, metadata={
        "index": 7, "title": "Field study", "source": url, "abstract": abstract,
        "evidence_type": "abstract (not the full paper)", "_evidence_passages": passages,
    })

    view = format_source_documents([document]).views[7]

    assert view["text"].count(observation) == 1
    assert f"characters {start}–{start + len(observation)}" in view["text"]
    assert other in view["text"]
    assert view["evidence_passages"] == passages


def test_compact_review_keeps_online_and_record_dates_for_the_same_source():
    from research_verify.evidence_flow import _review_material

    text = ("Field measurements compare the two sites. " * 90 + "\n\n") * 6
    documents = [
        SimpleNamespace(page_content=text, metadata={
            "index": index, "title": f"Study {index}", "abstract": text,
            "publication_date": "2025 Jan 1",
            "additional_source_metadata": {"affiliations": "A" * 8000, **extra},
        })
        for index, extra in ((1, {"epubdate": "2024 Dec 13"}), (2, {}))
    ]
    claims = {0: {"text": "Comparison [1][2].", "source_ids": [1, 2]}}
    material, _ = _review_material(documents, "Compare observations", claims, {1, 2}, 8000)

    assert len(material) <= 8000 and set(material.views) == {1, 2}
    for view in material.views.values():
        assert "Date: 2025 Jan 1\n" in view["metadata"]
        assert "Additional source metadata omitted" in view["metadata"]
    assert "Online publication date: 2024 Dec 13\n" in material.views[1]["metadata"]
    assert "Online publication date:" not in material.views[2]["metadata"]


@pytest.mark.parametrize("other_basis, repeated, expected", [
    ("retrieved article text", False, {1, 2}),
    ("search snippet", False, {1}),
    ("retrieved article text", True, {1}),
])
def test_review_checks_unique_acquired_quotation_matches_without_assigning_citations(other_basis, repeated, expected):
    from research_verify.evidence_flow import _review_material

    quote = "The field station sampled atmospheric temperature ten metres above ground."
    sources = [
        (1, "Different work measured the water surface.", "abstract (not the full paper)"),
        (2, "Measurements.\n\n" + quote, other_basis),
    ]
    if repeated:
        sources.append((3, quote, "retrieved article text"))
    documents = [SimpleNamespace(page_content=text, metadata={"index": index, "title": f"Study {index}",
                                "evidence_type": basis}) for index, text, basis in sources]
    claims = {0: {"text": f'The paper states “{quote}” [1].', "source_ids": [1]}}
    material, review_claims = _review_material(documents, "Compare measurement methods", claims, {1}, 8000)

    assert set(material.views) == expected
    assert review_claims[0]["source_ids"] == [1]
    if 2 in expected:
        assert quote in material.views[2]["text"]
        assert review_claims[0]["exact_quotation_matches_in_other_sources"] == [{"source_id": 2, "quote": quote}]
        assert "exact_quotation_matches_in_other_sources" not in claims[0]
    else:
        assert review_claims == claims


@pytest.mark.parametrize("label, expected", [
    (7, "proposed"), (8, "unavailable"), (9, "unavailable"),
])
def test_local_repair_preserves_only_original_labels_bound_by_a_marker(label, expected):
    from research_verify.writer_revision import revise_finding

    quote = "The field station measured surface temperature."
    statement = "- **[7]** reports a wider study alongside the comparison [8]."
    issue = {"status": "scope_correction", "statement": statement, "source_id": 7, "evidence_quote": [quote]}
    claim = {"source_ids": [7, 8]}

    def invoke(*args, **kwargs):
        return json.dumps({"action": "rewrite", "replacement": f"- **[{label}]** measured surface temperature {{E1}}."})

    out = revise_finding(issue, claim, {7: quote, 8: quote}, "Compare studies.", invoke, DISABLED, 2)
    assert out["writer_revision"] == expected
    if expected == "proposed":
        assert out["replacement"] == "- **[7]** measured surface temperature [7]."
        assert out["evidence_sources"] == [{"source_id": 7, "quote": quote}]


@pytest.mark.parametrize("source_id, forwarded", [(7, True), (8, False), (9, False)])
def test_local_repair_forwards_suggestion_only_with_available_evidence(source_id, forwarded):
    from research_verify.writer_revision import revise_finding

    quote = "The field station measured surface temperature."
    suggestion = f"The station measured surface temperature [{source_id}]."
    statement = "The station measured air temperature [7][8]."
    issue = {"status": "contradiction", "statement": statement, "source_id": 7,
             "evidence_quote": [quote], "replacement": suggestion}

    def invoke(prompt, **options):
        packet = json.loads(prompt.rsplit("\n", 1)[1])
        assert packet["reader_suggestion"] == (suggestion if forwarded else None)
        assert packet["original"] == statement
        assert packet["evidence"] == {"E1": {"source_id": 7, "quote": quote}}
        return json.dumps({"action": "rewrite", "replacement": "The station measured surface temperature {E1}."})

    revised = revise_finding(issue, {"source_ids": [7, 8]}, {7: quote}, "What was measured?", invoke, DISABLED, 2)
    assert revised["replacement"] == "The station measured surface temperature [7]."


@pytest.mark.parametrize("formatting, expected", [
    ("continuous", "proposed"),
    ("unicode", "proposed"),
    ("separate_passages", "no_located_excerpt"),
    ("repeated", "no_located_excerpt"),
    ("another_source", "no_located_excerpt"),
])
def test_revision_restores_a_unique_contiguous_quotation_in_its_own_source(formatting, expected):
    from research_verify.writer_revision import revise_finding

    head = "Temperature probes were placed beneath the ice"
    tail = "and the measurements were repeated at ten outdoor stations."
    complete = head + " at a fixed depth recorded for each lake " + tail
    text = complete
    if formatting == "separate_passages":
        text = head + "\n\n" + tail
    elif formatting == "repeated":
        text = complete + "\n\n" + complete
    source = 2 if formatting == "another_source" else 1
    shortened = head + (" … " if formatting == "unicode" else " ... ") + tail
    issue = {"status": "contradiction", "statement": "Temperature was measured above the ice [1].",
             "source_id": 1, "evidence_quote": [shortened]}

    def invoke(prompt, **options):
        assert complete in prompt
        return json.dumps({"action": "rewrite", "replacement": "Temperature was measured beneath the ice {E1}."})

    result = revise_finding(issue, {"source_ids": [1]}, {source: text}, "How was it measured?",
                            invoke, DISABLED, 2)
    assert result["writer_revision"] == expected
    if expected == "proposed":
        assert result["evidence_sources"] == [{"source_id": 1, "quote": complete}]


@pytest.mark.parametrize(("visible", "expected"), [
    ("One station recorded 4.2-5.1 degrees.", "proposed"),
    ("One station recorded 4.2-6.1 degrees.", "no_located_excerpt"),
    ("One station recorded 4.2-5.1 degrees.\nOne station recorded 4.2-5.1 degrees.", "no_located_excerpt"),
    ("One station recorded 4.2−5.1 degrees.", "no_located_excerpt"),
])
def test_revision_restores_numeric_range_typography_from_a_unique_excerpt(visible, expected):
    from research_verify.writer_revision import revise_finding

    quote = "One station recorded 4.2–5.1 degrees."
    issue = {"status": "contradiction", "statement": "The station recorded 8 degrees [1].",
             "source_id": 1, "evidence_quote": [quote]}

    def invoke(prompt, **options):
        payload = json.loads(prompt.rsplit("\n", 1)[1])
        assert payload["evidence"]["E1"]["quote"] == visible
        return json.dumps({"action": "rewrite", "replacement": "The station recorded 4.2–5.1 degrees {E1}."})

    result = revise_finding(issue, {"source_ids": [1]}, {1: visible}, "What was recorded?",
                            invoke, DISABLED, 2)
    assert result["writer_revision"] == expected
    if expected == "proposed":
        assert result["evidence_sources"] == [{"source_id": 1, "quote": visible}]


def test_revision_keeps_separate_passages_overlapping_a_bound_excerpt():
    from research_verify.writer_revision import revise_finding

    prior = "The coastal stations measured temperature."
    first = prior + " The inland stations measured humidity."
    second = "The measurements from the two station networks were analyzed separately."
    body = first + "\n\n" + second
    issue = {
        "status": "contradiction", "statement": "Both networks measured both outcomes together [1].",
        "source_id": 1, "evidence_quote": [prior, first + " … " + second],
    }

    def invoke(prompt, **options):
        packet = json.loads(prompt.rsplit("\n", 1)[1])
        assert packet["independently_located_additional_passages"] == ["E2", "E3"]
        assert packet["evidence"] == {
            "E1": {"source_id": 1, "quote": prior},
            "E2": {"source_id": 1, "quote": first},
            "E3": {"source_id": 1, "quote": second},
        }
        return json.dumps({
            "action": "rewrite",
            "replacement": "The coastal stations measured temperature and the inland stations measured humidity {E2}.",
        })

    result = revise_finding(issue, {"source_ids": [1]}, {1: body}, "Which outcomes were measured?",
                            invoke, DISABLED, 2)
    assert result["evidence_sources"] == [{"source_id": 1, "quote": first}]


@pytest.mark.parametrize("layout", ["same_passage", "different_passage", "wrong_source"])
def test_revision_locates_multiple_ellipses_from_a_previously_bound_passage(layout):
    from research_verify.writer_revision import revise_finding

    prior = "The coastal network used fixed instruments."
    first = "The stations recorded a total of 114 daily air temperature readings."
    second = "A separate mobile survey used observations at ten locations."
    third = "The mobile survey contributed 230 additional observations."
    visible = prior + (" " if layout != "different_passage" else "\n\n") + first + "\n\n" + second
    texts = {1: visible + " " + third} if layout != "wrong_source" else {1: visible, 2: third}
    issue = {"status": "contradiction", "statement": "The fixed instruments recorded 230 readings [1].",
             "source_id": 1, "evidence_quote": [prior, first + " … " + second + " ... " + third]}

    def invoke(prompt, **options):
        packet = json.loads(prompt.rsplit("\n", 1)[1])
        expected = [prior, first, second, third] if layout == "same_passage" else [prior]
        assert list(packet["evidence"].values()) == [{"source_id": 1, "quote": quote} for quote in expected]
        assert packet.get("independently_located_additional_passages") == (
            ["E2", "E3", "E4"] if layout == "same_passage" else None)
        return '{"action":"keep"}'

    assert revise_finding(issue, {"source_ids": [1]}, texts, "How many readings?",
                          invoke, DISABLED, 2)["writer_revision"] == "keep"


def test_revision_recovers_separate_pdf_passages_only_from_the_visible_cited_source():
    from research_verify.writer_revision import revise_finding

    first = "The weather stations measured tem-\nperature at separate sites."
    second = "A third station recorded humidity at a different site."
    raw = first + "\n\n" + second
    issue = {
        "status": "scope_correction", "statement": "All stations measured the same outcomes [1].",
        "source_id": 1, "evidence_quote": first.replace("tem-\nperature", "temperature") + " … " + second,
    }

    def invoke(prompt, **options):
        packet = json.loads(prompt.rsplit("\n", 1)[1])
        assert packet["evidence"] == {
            "E1": {"source_id": 1, "quote": first}, "E2": {"source_id": 1, "quote": second},
        }
        assert packet["independently_located_additional_passages"] == ["E1", "E2"]
        return '{"action":"rewrite","replacement":"Temperature {E1} and humidity {E2} were recorded at separate sites."}'

    def evaluate(visible):
        return revise_finding(issue, {"source_ids": [1]}, visible, "Which outcomes were measured?",
                              invoke, DISABLED, 2, pdf_texts={1: raw})

    assert evaluate({1: raw})["writer_revision"] == "proposed"
    assert evaluate({1: first, 2: second})["writer_revision"] == "no_located_excerpt"


def test_rolling_years_use_exact_publication_bounds_in_search_and_eligibility(monkeypatch):
    from datetime import UTC, datetime

    from research_verify import task_plan
    from research_verify.task_eligibility import assess_eligibility, eligibility_lists
    from research_verify.task_plan import compile_search, validate_task_plan

    today = datetime(2024, 2, 29, tzinfo=UTC)
    monkeypatch.setattr(task_plan, "datetime", SimpleNamespace(now=lambda tz: today))
    request = "Find evaluated interventions published in the past two years."
    plan = validate_task_plan(request, {
        "publication_years": {"rolling_years": 2, "user_quote": "the past two years"},
    })
    assert plan["publication_years"] == {
        "start": 2022, "end": 2024, "user_quote": "the past two years",
        "start_date": "2022-02-28", "end_date": "2024-02-29",
    }
    assert "2022/02/28[dp]:2024/02/29[dp]" in compile_search("pubmed", "intervention", None, plan)
    assert "FIRST_PDATE:[2022-02-28 TO 2024-02-29]" in compile_search(
        "europepmc", "intervention", None, plan
    )

    records = [
        {"index": 1, "pubdate": "2022-02-27"},
        {"index": 2, "pubdate": "2022-02-28"},
        {"index": 3, "pubdate": "2022-02"},
    ]
    ledger = assess_eligibility(None, plan, [], records, SimpleNamespace(record=lambda *args: None), {1, 2, 3})
    assert eligibility_lists(ledger, records) == ([2], [3])


def test_exact_dates_do_not_require_duplicate_calendar_years():
    from research_verify.task_plan import compile_search, validate_task_plan

    date_quote = "published from 1 June 2018 through 1 March 2020"
    plan = validate_task_plan("Find meta-analyses " + date_quote, {"publication_years": {
        "start_date": "2018-06-01", "end_date": "2020-03-01", "user_quote": date_quote,
    }})
    assert plan["publication_years"]["start"] == 2018
    assert plan["publication_years"]["end"] == 2020
    assert plan["publication_years"]["end_date"] == "2020-03-01"
    assert "2020/03/01[dp]" in compile_search("pubmed", "meta-analysis", None, plan)


def test_synthesis_replans_a_batch_after_review_grows_reused_evidence(monkeypatch, native_review_only):
    from research_verify import evidence_flow
    from test_generation_grounding import handler

    writer = handler(None)
    writer.settings_snapshot = {
        "general.enable_fact_checking": True, "citation.enable_source_reading": False,
        "citation.source_context_chars": 4500,
    }
    answers = iter(("First methods [1].", "Second methods [2].", "Third methods [3]."))
    calls = []

    def invoke(prompt, *, stage, **kwargs):
        if stage == "source_selection":
            return '{"selected_source_ids":[]}'
        assert stage == "writer"
        calls.append(prompt)
        return next(answers)

    def review(writer, question, answer, documents, sources, *args, **kwargs):
        if len(calls) == 1:
            sources[1]["abstract"] += " New original text." * 55
            documents = writer._create_documents(sources)
        return answer, documents, [], [], set()

    writer._invoke_text = invoke
    monkeypatch.setenv("DRA_REVISION_MODE", "on_finding")
    monkeypatch.setattr(evidence_flow, "review_answer", review)
    sources = [
        {"index": 1, "abstract": "A paired sampling method. " * 80},
        {"index": 2, "abstract": "A separate sampling method. " * 46},
        {"index": 3, "abstract": "A validation method. " * 60},
    ]
    draft = "## First methods\nEvidence [1].\n\n## Second methods\nEvidence [2].\n\n## Third methods\nEvidence [3]."
    evidence = writer._create_documents(sources)
    initial = evidence_flow.writing_batches(draft, evidence, sources, "How were the sites sampled?", 4500)
    assert [evidence_flow.required_sources(batch, sources) for batch in initial] == [{1}, {2, 3}]

    result = evidence_flow.synthesize(writer, "How were the sites sampled?", sources, draft, DISABLED)

    assert result["synthesis_error"] is None
    assert result["content"] == "First methods [1].\n\nSecond methods [2].\n\nThird methods [3]."
    assert [receipt["source_ids"] for receipt in result["evidence_review"]["writer_context_receipts"]] == [[1], [2], [3]]


def adapter_methods(*names, response=None):
    # Execute the actual overlay methods with a frozen transport. This isolates
    # XML/query behavior from optional upstream app imports, without model calls.
    tree = ast.parse((ROOT / "search_engine_pubmed.py").read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "PubMedSearchEngine")
    nodes = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in names]
    nodes.extend(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_search_proxy_kwargs")
    ns = dict(os=os, List=List, Dict=Dict, Tuple=Tuple, ET=ET, re=re, xml_text=xml_text,
              logger=SimpleNamespace(**{k: lambda *a, **kw: None for k in ("debug", "info", "warning")}),
              safe_get=lambda *a, **kw: response,
              service_get=lambda *a, **kw: response)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "pubmed_overlay", "exec"), ns)
    return ns


@pytest.mark.parametrize("annotation", [
    "Interpretation: A measured decrease was reported [17].",
    "**Interpretation:** Could a follow-up distinguish the explanations [17]?",
    "解读：原文记录了关联，但不能推出因果关系 [17]。",
    "**解读（Interpretation）：** 这一观察是否可用于下一步实验 [17]？",
])
def test_original_annotation_and_useful_table_are_preserved(annotation):
    draft = "## Notes\n\n" + annotation + "\n\n| Patient | Value |\n| --- | --- |\n| ID-9 | 12 [17] |"
    prepared, notes = prepare_draft_for_writing(draft)
    assert prepared == draft
    assert notes == [dict(original=annotation, source_ids=[17], kind="draft_annotation", scientific_status="unknown")]


def test_primary_abstract_preserves_sections_nested_text_and_translation_boundary():
    xml = """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID><Article>
    <Abstract><AbstractText Label="METHODS">CD<sup>4</sup> cells &lt; 5.</AbstractText>
    <AbstractText Label="RESULTS">No improvement in <i>either</i> group.</AbstractText></Abstract>
    </Article><OtherAbstract><AbstractText>Separate translation.</AbstractText></OtherAbstract>
    </MedlineCitation></PubmedArticle><PubmedArticle><MedlineCitation><PMID>456</PMID><Article/>
    <OtherAbstract><AbstractText>Only a translation.</AbstractText></OtherAbstract>
    </MedlineCitation></PubmedArticle></PubmedArticleSet>"""
    response = SimpleNamespace(text=xml, status_code=200, raise_for_status=lambda: None)
    methods = adapter_methods("_get_article_abstracts", "_fetch_article_xml", "_request", response=response)
    obj = SimpleNamespace(api_key=None, rate_tracker=SimpleNamespace(apply_rate_limit=lambda *a: 0),
                          engine_type="pubmed", fetch_url="frozen-xml", _scrub_error=str)
    obj._fetch_article_xml = lambda ids: methods["_fetch_article_xml"](obj, ids)
    obj._request = lambda url, params: methods["_request"](obj, url, params)
    result = methods["_get_article_abstracts"](obj, ["123", "456"])
    assert result == {"123": "METHODS: CD [superscript:4] cells < 5.\n\nRESULTS: No improvement in either group."}


@pytest.mark.parametrize("query", [
    'cells NOT cancer', 'cells OR cancer', 'cells[Title]', '"exact phrase"',
    '(cells OR cancer) AND human', 'cells AND "last 365 days"[pdat]',
    'cells AND ("2025/01/01"[dp] : "2026/11/11"[dp])',
    'specific tumor assay without prior treatment',
])
def test_pubmed_queries_are_not_broadened_on_zero_hits(query):
    names = ("_optimize_query_for_pubmed", "_adaptive_search", "_get_previews")
    methods = adapter_methods(*names)
    obj = SimpleNamespace(llm=SimpleNamespace(invoke=lambda *a: pytest.fail("unexpected model call")),
                          optimize_queries=True)
    calls = []
    obj._search_pubmed = lambda q: calls.append(q) or []
    for name in names:
        setattr(obj, name, lambda *a, _name=name: methods[_name](obj, *a))
    assert obj._get_previews(DatabaseSearch(query, "pubmed")) == []
    assert calls == [query]


def test_unscoped_search_does_not_infer_a_recency_requirement():
    calls = []
    obj = SimpleNamespace(_search_pubmed=lambda q: calls.append(q) or ["123"])
    method = adapter_methods("_adaptive_search")["_adaptive_search"]
    assert method(obj, "cell signaling") == (["123"], "requested_scope")
    assert calls == ["cell signaling"]


@pytest.mark.parametrize("direct", [True, False])
def test_web_article_retains_publisher_metadata_on_both_routes(direct):
    from research_verify.evidence_fetch import EvidenceFetcher
    from research_verify.source_identity import identity_provenance

    url = "https://example.org/journal/article"
    html = """<html lang="en"><head>
      <title>Journal website</title>
      <meta name="citation_title" content="湿地调查">
      <meta name="citation_title" content="Wetland survey">
      <meta name="citation_journal_title" content="湿地学报">
      <meta name="citation_publication_date" content="2025/11/20">
      <meta name="citation_doi" content="10.1234/field-survey">
      <meta name="citation_language" content="zh">
      <meta name="citation_abstract" content="记录了样点的水位。">
      </head><body><p>作者记录了样点的水位。</p></body></html>"""

    class Replay(EvidenceFetcher):
        def permit(self, engine=None, url=None):
            assert engine == "searxng"

        def read(self, endpoint, **options):
            assert not direct and endpoint.endswith("/search")
            return json.dumps({"results": [{"title": "Search listing", "url": url}]})

        def read_bytes(self, requested_url, **options):
            assert requested_url == url
            return html.encode()

    source, = Replay(get=True, allow_browser=False).web("wetland survey", url=url if direct else "")
    assert source["title"] == "湿地调查"
    assert source["journal"] == "湿地学报"
    assert source["pubdate"] == "2025-11-20"
    assert source["doi"] == "10.1234/field-survey"
    assert source["language"] == "zh"
    assert source["abstract"] == "记录了样点的水位。"
    assert "作者记录了样点的水位。" in source["fetched_content"]
    assert identity_provenance(source)["status"] != "confirmed"


@pytest.mark.parametrize("variant", ["article", "conflicting_doi", "other_namespace", "body_only"])
def test_web_retains_unambiguous_repository_citation_metadata(monkeypatch, variant):
    from research_verify.evidence_fetch import EvidenceFetcher
    from research_verify.source_identity import identity_provenance

    doi = "10.1234/field-survey"
    title = "Wetland survey"
    tags = (f'<meta name="bepress_citation_title" content="{title}">'
            f'<meta name="bepress_citation_doi" content="https://doi.org/{doi}">'
            '<meta name="bepress_citation_date" content="2025">')
    if variant == "conflicting_doi":
        tags += '<meta name="bepress_citation_doi" content="10.1234/other">'
    if variant == "other_namespace":
        tags += '<meta name="citation_doi" content="10.1234/other">'
    header, body = ("", tags) if variant == "body_only" else (tags, "")
    html = f"<html><head><title>Repository</title>{header}</head><body>{body}<p>Article record.</p></body></html>"
    fetcher = EvidenceFetcher(get=True, allow_browser=False)
    monkeypatch.setattr(fetcher, "read_bytes", lambda *args, **kwargs: html.encode())

    source, = fetcher.web("", url="https://example.org/repository/item")
    if variant == "article":
        assert source["title"] == title
        assert source["doi"] == doi
    else:
        assert source["title"] == "Repository"
        assert "doi" not in source
    assert "pubdate" not in source
    assert identity_provenance(source)["status"] != "confirmed"


@pytest.mark.parametrize(("variant", "expected"), [
    ("exact", "confirmed"), ("missing_tag", "pending"), ("conflicting_tags", "pending"),
    ("different_canonical", "pending"), ("different_doi", "pending"), ("redirected", "pending"),
    ("empty_canonical", "pending"), ("wrong_language", "pending"), ("wrong_source_title", "pending"),
    ("indexed_conflict", "excluded"),
])
def test_language_eligibility_uses_a_bound_publisher_declaration(variant, expected):
    from research_verify.evidence_fetch import EvidenceFetcher, register_source
    from research_verify.record_identity import make_record_provenance
    from research_verify.synthesis_trace import source_snapshot
    from research_verify.task_eligibility import assess_eligibility

    title = "Observations des sols de montagne"
    doi = "10.1234/soil-observations"
    url = f"https://example.org/article/{doi}"
    declared_doi = "10.1234/other" if variant == "different_doi" else doi
    canonical = url + "-other" if variant == "different_canonical" else url
    if variant == "empty_canonical":
        canonical = ""
    html = f"""<html lang="fr"><head>
      <meta name="citation_title" content="{title}">
      <meta name="citation_journal_title" content="Revue des sols">
      <meta name="citation_publication_date" content="2025/11/20">
      <meta name="citation_doi" content="{declared_doi}">
      <link rel="canonical" href="{canonical}">
      {{language_tags}}
      </head><body><p>L'étude examine des échantillons de sols.</p></body></html>"""
    tags = '' if variant == "missing_tag" else '<meta name="citation_language" content="fr-CA">'
    if variant == "conflicting_tags":
        tags += '<meta name="citation_language" content="en">'
    elif variant == "wrong_language":
        tags = '<meta name="citation_language" content="en">'

    class Replay(EvidenceFetcher):
        def permit(self, **options):
            pass

        def read_bytes(self, requested_url, **options):
            assert requested_url == url
            self.final_url = url + "-other" if variant == "redirected" else url
            return html.format(language_tags=tags).encode()

    fetched, = Replay(get=True, allow_browser=False).web(title, url=url)
    sources = [{"index": 1, "link": url, "doi": doi,
                "title": "Different paper" if variant == "wrong_source_title" else title}]
    source = register_source(sources, fetched)
    if variant == "different_doi":
        assert source is not sources[0] and "_publisher_language" not in source
    else:
        assert source is sources[0] and len(sources) == 1
    if variant == "indexed_conflict":
        source.update(pmid="100", language="eng", record_provenance=make_record_provenance(
            "pubmed", {"uid": "100", "doi": doi, "title": title}))
    if expected == "confirmed":
        assert source["_publisher_language"] == {"url": url, "title": title, "doi": doi, "code": "fr-CA"}
        assert source_snapshot(sources)[0]["_publisher_language"] == source["_publisher_language"]
    ledger = assess_eligibility(None, {"publication_languages": {"codes": ["fre"]}}, [], sources,
                                SimpleNamespace(record=lambda *args: None), {1})
    assert ledger[1]["status"] == expected
    assert ledger[1]["reasons"] == {
        "confirmed": [], "pending": ["publication_language_unverified"],
        "excluded": ["outside_requested_publication_languages"],
    }[expected]


@pytest.mark.parametrize("with_abstract", [False, True])
def test_web_loading_shell_keeps_only_authored_evidence(with_abstract):
    from research_verify.evidence_fetch import EvidenceFetcher

    doi = "10.1234/field-survey"
    url = f"https://doi.org/{doi}"
    metadata = (
        '<meta name="citation_title" content="Field survey">'
        '<meta name="citation_abstract" content="Water levels were measured.">'
        if with_abstract else ""
    )
    page = (
        f"<html><head><title>loading</title>{metadata}<script src='/app.js'></script></head>"
        "<body><div id='app'></div></body></html>"
    )
    lookups = []

    class Replay(EvidenceFetcher):
        def read_bytes(self, requested_url, **options):
            assert requested_url == url
            return page.encode()

        def record(self, identifiers):
            lookups.append(identifiers)
            return {
                "source": "MED", "id": "123", "doi": doi,
                "title": "Field survey", "abstractText": "Water levels were measured.",
            }

    source, = Replay(get=True, allow_browser=False).web("water levels", url=url)
    assert source["title"] == "Field survey"
    assert source["abstract"] == "Water levels were measured."
    assert source["content_type"] == "abstract"
    assert not source.get("fetched_content")
    assert lookups == ([] if with_abstract else [{"doi": doi}])


@pytest.mark.parametrize("domain", ["", "publisher.example"])
def test_web_loading_shell_with_no_index_match_does_not_run_a_blank_search(domain):
    from research_verify.evidence_fetch import EvidenceFetcher

    url = f"https://{domain or 'doi.org'}/10.1234/field-survey"

    class Replay(EvidenceFetcher):
        def read_bytes(self, requested_url, **options):
            assert requested_url == url
            return b"<title>loading</title><div id='app'></div><script src='/app.js'></script>"

        def record(self, identifiers):
            return None

        def _lookup_pubmed_record(self, reference):
            return None

        def read(self, endpoint, **options):
            pytest.fail("A URL-only request has no query for the web search.")

    assert Replay(get=True, allow_browser=False).web("", domain=domain, url=url) == []


@pytest.mark.parametrize("suffix_matches", [True, False])
def test_web_reads_declared_doi_on_prefixless_article_route(suffix_matches):
    from research_verify.evidence_fetch import EvidenceFetcher

    article_suffix = "s41599-024-03983-6"
    doi = "10.1057/" + (article_suffix if suffix_matches else "s41599-024-03984-5")
    url = "https://www.nature.com/articles/" + article_suffix

    class Replay(EvidenceFetcher):
        def read_bytes(self, requested_url, **options):
            assert requested_url == url
            return (
                f'<html><head><meta name="citation_doi" content="{doi}">'
                '<meta name="citation_title" content="Field survey"></head>'
                '<body><p>Water levels were measured.</p></body></html>'
            ).encode()

        def record(self, identifiers):
            return None

        def _lookup_pubmed_record(self, reference):
            return None

    records = Replay(get=True, allow_browser=False).web("", url=url)
    if suffix_matches:
        source, = records
        assert source["doi"] == doi
        assert "Water levels were measured." in source["fetched_content"]
    else:
        assert records == []


def test_web_article_keeps_static_article_body_with_javascript_notice():
    from research_verify.evidence_fetch import EvidenceFetcher

    class Replay(EvidenceFetcher):
        def read_bytes(self, requested_url, **options):
            return b"""<html><head><title>Field survey</title><script src='/site.js'></script></head>
            <body><div>Please enable JavaScript for full site functionality.</div>
            <article><p>Water levels were measured at 12 sites.</p></article></body></html>"""

    source, = Replay(get=True, allow_browser=False).web("", url="https://publisher.example/field-survey")
    assert source["content_type"] == "retrieved_web_document"
    assert "Water levels were measured at 12 sites." in source["fetched_content"]


def test_web_article_does_not_use_website_language_as_publication_language():
    from research_verify.evidence_fetch import EvidenceFetcher

    url = "https://example.org/journal/paper"

    class Replay(EvidenceFetcher):
        def permit(self, **options):
            pass

        def read_bytes(self, requested_url, **options):
            assert requested_url == url
            return """<html lang="en"><div class="paperDetail">
            <div class="paperDetail_tt">样地调查</div>
            <div class="paperDetail_publicationTime">出版时间：2025-11-28</div>
            <p>这项研究比较了两组观测。</p></div></html>""".encode()

    source, = Replay(get=True, allow_browser=False).web("wetland survey", url=url)
    assert source["title"] == "样地调查"
    assert source["pubdate"] == "2025-11-28"
    assert "language" not in source
    assert "doi" not in source


@pytest.mark.parametrize(("requested", "order", "quote", "expected"), [
    ("highest to lowest", "descending", "highest to lowest", [2, 1, 3]),
    ("lowest to highest", "ascending", "lowest to highest", [1, 2, 3]),
    ("without sorting", "descending", None, [1, 2, 3]),
    ("without sorting", "descending", "highest first", [1, 2, 3]),
])
def test_registration_passes_only_quoted_metric_order_to_eligibility(requested, order, quote, expected):
    from research_verify.task_eligibility import eligibility_lists
    from research_verify.task_plan import JournalImpactRequest
    from test_source_collection import collector

    c = collector()
    c.task_question = f"Find navigation papers and report JIF, {requested}."
    c.request_journal_metrics(JournalImpactRequest(user_quote="report JIF", year="2024",
                                                   order=order, order_user_quote=quote))
    sources = [{"index": index} for index in (1, 2, 3)]
    ledger = {index: {"status": "confirmed", "impact_factor": value}
              for index, value in enumerate((11.7, 18.1, None), 1)}

    assert eligibility_lists(ledger, sources, metric_order=c.journal_selection.get("order"))[0] == expected
    assert c.task_plan["registration_jif"] == {"year": "2024"}
    assert "minimum" not in c.journal_selection
    if quote and quote in c.task_question:
        assert c.journal_selection == {"year": "2024", "order": order}
    else:
        assert not c.journal_selection


def test_late_metric_order_keeps_existing_cutoff_and_does_not_repeat_lookup(monkeypatch):
    from research_verify import jcr_adapter
    from research_verify.task_plan import JournalImpactRequest
    from test_source_collection import collector, record

    calls = []
    monkeypatch.setattr(jcr_adapter, "attach_registration_metric",
                        lambda _collector, source, selection: calls.append((source["index"], selection)))
    c = collector()
    c.task_question = "Find papers with 2024 JIF greater than 10 and rank them highest to lowest."
    c.add_results([record()])
    c.request_journal_metrics(JournalImpactRequest(user_quote="2024 JIF greater than 10",
                                                   year="2024", minimum_if=10, operator=">"))
    c.request_journal_metrics(JournalImpactRequest(user_quote="rank them highest to lowest",
                                                   order="descending", order_user_quote="highest to lowest"))
    cutoff = {"year": "2024", "minimum": 10, "operator": ">"}

    assert c.journal_selection == {**cutoff, "order": "descending"}
    assert calls == [("1", cutoff)]


def test_late_writer_source_keeps_the_registration_receipt():
    from research_verify.evidence_fetch import register_source
    from research_verify.task_eligibility import assess_eligibility

    title = "River temperature observations"
    fetched = {"title": title, "pmid": "101", "journal": "Water Studies"}
    selection = {"year": "2024", "minimum": 10, "operator": ">"}
    receipt = {"status": "found", "requested_metric_year": "2024",
               "metric_year": 2024, "impact_factor": 12.1, "passes_threshold": True}
    registered = {**fetched, "index": "8", "_jcr_check": receipt}

    def register(source, engine):
        assert (source, engine) == (fetched, "evidence_supplement")
        return registered

    sources = []
    source = register_source(sources, fetched, register)
    assert source is not registered
    assert source["_jcr_check"] == receipt
    assert register_source(sources, fetched, register) is source
    assert sources == [source]
    ledger = assess_eligibility(None, {}, [], sources, SimpleNamespace(record=lambda *args: None),
                                {8}, journal_selection=selection)
    assert ledger[8]["status"] == "confirmed"
    assert ledger[8]["impact_factor"] == 12.1


@pytest.mark.parametrize(("fragment", "expected"), [
    ("**Participants:** The study recruited 50 residents [1].", "Participants"),
    ("受试者：研究纳入了 50 名居民[1]。", "受试者"),
    ("The data show this: recruitment slowed in March [1].", None),
    ("https://example.org:8080/example", None),
    ("08:30 The study started [1].", None),
    ("**Participants [1]:** The study recruited 50 residents.", None),
    ("| **Participants:** The study recruited 50 residents [1]. |", None),
])
def test_local_revision_recognizes_explicit_inline_labels(fragment, expected):
    from research_verify.writer_revision import split_inline_label

    match = split_inline_label(fragment)
    assert (match[2] if match else None) == expected


@pytest.mark.parametrize("label_verdict", [True, False, None])
def test_repair_confirmation_requires_support_for_an_inline_label(label_verdict):
    quote = "The median tree height was 12 metres."
    original = "**Mean height:** The mean tree height was 12 metres [7]."
    replacement = "**Median height:** The median tree height was 12 metres [7]."
    material = format_source_documents([SimpleNamespace(
        page_content=quote,
        metadata={"index": 7, "title": "Tree survey", "source": "https://example.org/survey"},
    )])
    issue = {"statement": original, "replacement": replacement, "status": "contradiction",
             "source_id": 7, "evidence_quote": quote, "inline_label_revision": True}

    def invoke(prompt, **options):
        candidate, = json.loads(prompt.rsplit("\nCandidates:\n", 1)[1])
        assert candidate["original_inline_label"] == "Mean height"
        assert candidate["replacement_inline_label"] == "Median height"
        decision = {"candidate_index": 0, "original_supported": False,
                    "replacement_supported": True, "same_analysis": True}
        if label_verdict is not None:
            decision["replacement_inline_label_supported"] = label_verdict
        return json.dumps({"decisions": [decision], "needs_evidence": []})

    result, applied, pending = confirm_repairs(
        SimpleNamespace(_invoke_text=invoke), original, [issue], material, "What was reported?", DISABLED,
    )
    assert result == (replacement if label_verdict is True else original)
    assert bool(applied) is (label_verdict is True)
    assert bool(pending) is (label_verdict is not True)
