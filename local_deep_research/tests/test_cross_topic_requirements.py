import json
from types import SimpleNamespace

import pytest

from research_verify.generation import format_source_documents
from research_verify.record_identity import make_record_provenance
from research_verify.task_eligibility import assess_eligibility
from research_verify.task_plan import compile_search, validate_task_plan
from research_verify.synthesis_trace import source_snapshot
from test_generation_grounding import Capture, collector, handler


def test_iop_article_and_pdf_routes_reuse_the_doi_without_merging_preprints():
    from research_verify.config import VerifyConfig
    from research_verify.publication import publish_report
    from research_verify.source_identity import identity_provenance, url_identifiers

    doi = "10.1088/2634-4505/abc123"
    publisher = f"https://iopscience.iop.org/article/{doi}"
    pdf = publisher + "/pdf"
    assert url_identifiers(pdf) == {"doi": doi}
    assert not url_identifiers(publisher + "/unrelated")
    assert not url_identifiers(publisher.replace("iopscience.iop.org", "example.org"))
    title = "Measured summer temperatures"
    proof = make_record_provenance("crossref", {"DOI": doi, "title": [title], "type": "journal-article"})
    records = [
        {"index": 1, "link": f"https://doi.org/{doi}", "doi": doi, "title": title, "record_provenance": proof},
        {"index": 2, "link": publisher, "title": title + " - IOPscience", "record_provenance": proof},
        {"index": 3, "link": "https://doi.org/10.1000/author-preprint", "publication_types": ["Preprint"]},
    ]
    report = publish_report("Journal [1]. Methods [2]. Preprint [3].", records,
                            cfg=VerifyConfig(enable_citation_qc=False))

    assert len(report.sources) == 2
    assert report.sources[0].original_indices == [1, 2]
    assert report.sources[1].paper_id == "doi:10.1000/author-preprint"
    assert f"Methods [[1]](https://doi.org/{doi})." in report.content
    conflicting = {**records[1], "title": "Study of another place - IOPscience"}
    assert identity_provenance(conflicting)["status"] == "conflict"


def test_indexed_abstract_type_reaches_writer_and_bibliography():
    from research_verify.publication import publish_report

    sources = []
    for index, indexed_type in enumerate(("Abstract", "Journal Article"), 1):
        title = f"Field measurements {index}"
        pmid = str(100 + index)
        sources.append({"index": index, "title": title, "pmid": pmid,
                        "link": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                        "abstract": "Field measurements were collected.", "content_type": "abstract",
                        "record_provenance": make_record_provenance("pubmed", {
                            "uid": pmid, "title": title, "pubtype": [indexed_type],
                        })})
    material = format_source_documents(handler(None)._create_documents(sources), "Find field measurements")
    assert "Document type: abstract\n" in material.views[1]["block"]
    assert "Document type: journal_article\n" in material.views[2]["block"]
    report = publish_report("Two records report field measurements [1][2].", sources)
    assert [ref.document_type for ref in report.sources] == ["abstract", "journal_article"]


def test_pubmed_compiles_explicit_identifiers_without_reinterpreting_numbers():
    concepts = [["foreshore erosion", "2024"],
                ["PMID 38114474", "https://pubmed.ncbi.nlm.nih.gov/39674147/"]]
    plan = {"publication_languages": {"codes": ["eng"]}}
    assert compile_search("pubmed", "find these records", concepts, plan) == (
        '("foreshore erosion"[Title/Abstract] OR "2024"[Title/Abstract]) '
        'AND (38114474[pmid] OR 39674147[pmid]) AND eng[la]'
    )
    native = "foreshore erosion[tiab] OR 38114474[pmid]"
    assert compile_search("pubmed", native, concepts, {}, True) == native


def test_pubmed_compiles_standalone_publication_links_as_exact_searches():
    url = "https://pubmed.ncbi.nlm.nih.gov/38114474/"
    plan = {"publication_years": {"start": 2023, "end": 2024},
            "publication_languages": {"codes": ["eng"]}}
    assert compile_search("pubmed", url, None, plan) == "38114474[pmid] AND 2023[dp]:2024[dp] AND eng[la]"
    assert compile_search("pubmed", "PMID: 39674147", [], {}) == "39674147[pmid]"
    assert compile_search("pubmed", "2024", None, {}) == "2024"
    assert compile_search("pubmed", "PMID 38114474 and foreshore erosion", None, {}) == "PMID 38114474 and foreshore erosion"


def test_registered_proceedings_type_survives_a_generic_web_article_label():
    from research_verify.publication import publish_report

    doi = "10.1234/meeting"
    title = "Benchmark results"
    record = {"DOI": doi, "title": [title], "type": "proceedings-article"}
    source = {"index": 1, "doi": doi, "title": title, "link": f"https://doi.org/{doi}",
              "publication_types": ["Journal Article"], "record_provenance": make_record_provenance("crossref", record)}
    material = format_source_documents(handler(None)._create_documents([source]), "Find the publication type")
    assert "Document type: proceedings_article\n" in material.views[1]["block"]
    assert publish_report("The benchmark was reported at a meeting [1].", [source]).sources[0].document_type == "proceedings_article"


def test_event_name_requires_a_matching_registry_record():
    from research_verify.publication import publish_report

    doi = "10.1234/field-results"
    title = "Field measurement results"
    event = "Annual Meeting Abstracts"
    receipt = make_record_provenance("crossref", {
        "DOI": doi, "title": [title], "type": "proceedings-article", "event": {"name": event},
    })
    source = {"index": 1, "doi": doi, "title": title, "link": f"https://doi.org/{doi}",
              "_verify": {"verified": True, "record_provenance": receipt}}
    conflicting = {**source, "index": 2, "title": "Different field study"}
    documents = handler(None)._create_documents([source, conflicting])
    material = format_source_documents(documents, "Find field measurements")
    assert f"Event name (Crossref): {event}\n" in material.views[1]["block"]
    assert "Event name (Crossref):" not in material.views[2]["block"]
    result = publish_report("These results appeared in the proceedings [1].", [source])
    assert result.sources[0].identity_provenance["event_name"] == event


def test_publication_language_is_independent_of_answer_language():
    quote = "articles in French or Spanish"
    plan = validate_task_plan(f"Find {quote}. Answer in Japanese.", {
        "publication_languages": {"mode": "required", "codes": ["fra", "spa"], "user_quote": quote},
    })
    assert compile_search("pubmed", "field trials", None, plan) == (
        "(field trials) AND (fre[la] OR spa[la])"
    )
    assert compile_search("europepmc", "field trials", None, plan) == (
        "(field trials) AND (LANG:fre OR LANG:spa)"
    )

    preference = "Prefer French articles when available"
    optional = validate_task_plan(preference, {
        "publication_languages": {"mode": "preferred", "codes": ["fra"], "user_quote": preference},
    })
    assert compile_search("pubmed", "field trials", None, optional) == "field trials"


def test_publication_language_does_not_use_an_unverified_source_as_proof():
    def record(index, language):
        pmid = str(100 + index)
        title = f"Field study {index}"
        return {"index": index, "pmid": pmid, "title": title, "language": language,
                "link": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                "record_provenance": make_record_provenance("pubmed", {"uid": pmid, "title": title})}

    sources = [record(1, "jpn"), record(2, ["eng"]), {"index": 3, "language": "eng"}]
    ledger = assess_eligibility(None, {"publication_languages": {"codes": ["jpn"]}},
                                [], sources, SimpleNamespace(record=lambda *args: None), {1, 2, 3})
    assert ledger[1]["status"] == "confirmed"
    assert ledger[2]["status"] == "excluded"
    assert ledger[2]["reasons"] == ["outside_requested_publication_languages"]
    assert ledger[3]["status"] == "pending"
    assert ledger[3]["reasons"] == ["publication_language_unverified"]


def test_shared_quote_keeps_design_check_independent_of_date():
    quote = "Randomized trials published from 2020 through 2024"
    plan = {"publication_years": {"start": 2020, "end": 2024, "user_quote": quote},
            "eligibility": [{"criterion": "randomized trial", "user_quote": quote}]}
    text = "This was an observational study."
    source = {"index": 1, "year": 2022, "abstract": text}
    docs = handler(Capture())._create_documents([source])

    def invoke(prompt, **kwargs):
        assert "randomized trial" in prompt
        return json.dumps({"checks": [{"source_id": 1, "criterion_id": 1,
                                        "status": "contradicted", "quotes": [text]}]})

    ledger = assess_eligibility(SimpleNamespace(_invoke_text=invoke), plan, docs, [source],
                                SimpleNamespace(record=lambda *args: None), {1})
    assert ledger[1]["status"] == "excluded"
    assert ledger[1]["criteria"][1]["quote"] == text


def test_later_search_can_extend_a_plan_and_retry_without_duplicates():
    c = collector()
    c.task_question = "Find trials with one year of follow-up. Report accuracy and cost."
    first = {"eligibility": [{"criterion": "trial", "user_quote": "trials"}],
             "questions": [{"question": "Accuracy?", "user_quote": "accuracy"}]}
    more = {"eligibility": [{"criterion": "one year of follow-up", "user_quote": "one year of follow-up"}],
            "questions": [{"question": "Cost?", "user_quote": "cost"}]}
    for update in [first, more, more]:
        c.record_task_requirements(update)
    assert c.task_plan["eligibility"] == first["eligibility"] + more["eligibility"]
    assert c.task_plan["questions"] == first["questions"] + more["questions"]


def test_search_criteria_cannot_add_a_numerical_condition_to_a_user_quote():
    c = collector()
    c.task_question = ("Find 20 studies of river restoration with at least １２ months of follow-up. "
                       "Search the past three years. Prefer higher impact factors.")
    user_topic = "studies of river restoration"
    c.record_task_requirements({"eligibility": [
        {"criterion": "river restoration with JIF > 20", "user_quote": user_topic},
        {"criterion": "river restoration with JIF above 20", "user_quote": user_topic},
        {"criterion": "at least 12 months of follow-up", "user_quote": "at least １２ months of follow-up"},
        {"criterion": "published during 2023–2026", "user_quote": "the past three years"},
    ]})

    assert c.task_plan["eligibility"] == [
        {"criterion": user_topic, "user_quote": user_topic},
        {"criterion": "at least 12 months of follow-up", "user_quote": "at least １２ months of follow-up"},
        {"criterion": "published during 2023–2026", "user_quote": "the past three years"},
    ]


@pytest.mark.parametrize(("selection", "user_request", "keeps_cutoff"), [
    ({"year": "latest", "order": "descending"}, "Rank river restoration papers by JIF.", False),
    ({"year": "latest"}, "Display the JIF of river restoration papers.", False),
    ({"year": "latest", "minimum": 20, "operator": ">="}, "Find river restoration papers with JIF ≥ 20.", True),
])
def test_writer_draft_uses_only_the_requested_journal_cutoff(monkeypatch, selection, user_request, keeps_cutoff):
    from research_verify import evidence_flow

    monkeypatch.setattr(evidence_flow, "resolve_source_identities", lambda *args, **kwargs: None)
    monkeypatch.setattr(evidence_flow, "resolve_versions", lambda *args, **kwargs: None)
    monkeypatch.delenv("DRA_REVISION_MODE", raising=False)
    capture = Capture()
    writer = handler(capture)
    writer.task_question = user_request
    writer.journal_selection = selection
    lead = "1. **JIF ≥ 20 yields one eligible paper** [17]."
    author_text = "The authors used JIF ≥ 20 to select journals for their survey."
    source = {"index": 17, "title": "River restoration survey", "abstract": author_text}

    writer.analyze_followup(user_request, [source], lead + "\n2. The survey followed 18 sites [17].", 0)
    prompt = next(p for p in capture.prompts if "Previous Knowledge:\n" in p)
    draft = prompt.split("Previous Knowledge:\n", 1)[1].split("Original user request:", 1)[0]
    assert (lead in draft) is keeps_cutoff
    assert "The survey followed 18 sites [17]." in draft
    assert author_text in prompt.split("New Sources:\n", 1)[1]
    if not keeps_cutoff:
        assert "Sources for evaluating relevance: [17]" in draft


def test_source_block_preserves_cross_topic_fields_and_their_own_source():
    sources = [
        {"index": 1, "title": "Diagnostic accuracy", "sensitivity": "91.7%",
         "specificity": "83.4%", "follow_up_duration": "14 months",
         "confidence_interval": {"lower": 0.81, "upper": 0.97}, "adverse_events": 0,
         "abstract": "The paper compared diagnostic tests.", "_internal": "private marker",
         "headers": {"Authorization": "private marker"}, "settings_snapshot": {"key": "private marker"}},
        {"index": 2, "title": "Economic evaluation", "cost_per_qaly": "26000 EUR",
         "abstract": "The study evaluated costs."},
    ]
    docs = handler(Capture())._create_documents(sources)
    material = format_source_documents(docs, "Summarize both reports", max_chars=20000)
    first = material.views[1]["metadata"]
    second = material.views[2]["metadata"]
    for k in ("sensitivity", "specificity", "follow_up_duration", "confidence_interval", "adverse_events"):
        assert json.dumps({k: sources[0][k]})[1:-1] in first
        assert k not in second
    assert "26000 EUR" in second and "26000 EUR" not in first
    assert "private marker" not in str(material)
    snapshot = source_snapshot(sources)
    replay_docs = handler(Capture())._create_documents(snapshot)
    replay = format_source_documents(replay_docs, "Summarize both reports", max_chars=20000)
    assert replay.views[1]["metadata"] == first
    assert replay.views[2]["metadata"] == second
    assert "private marker" not in json.dumps(snapshot)
