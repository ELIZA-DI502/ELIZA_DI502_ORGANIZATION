"""End-to-end integration tests of the RAG service (rag/app/main.py, D2): POST /answer goes through the input check,
the real search, prompt v4, the real answer model in Ollama and the output check, as the interface calls it.

Run by src/run_tests.ipynb (Colab T4), or with ELIZA_INTEGRATION=1 when Ollama and the Chroma store are ready.
"""
import pytest

pytestmark = pytest.mark.integration

VERSION_DATE = "27/07/2026"


@pytest.fixture(scope="module")
def service(retriever, ollama):
    """The FastAPI app with the retriever already loaded (the app loads it in the background at start)."""
    from fastapi.testclient import TestClient
    from rag.app import main
    main.state.update(retriever=retriever, retriever_error=None)
    return main, TestClient(main.app)


def ask(service, question, history=()):
    _, client = service
    r = client.post("/answer", json={"question": question, "history": list(history), "mode": "rag"})
    assert r.status_code == 200, r.text
    return r.json()


def test_health_reports_the_search_and_the_answer_model(service):
    main, client = service
    health = client.get("/health").json()
    assert health["status"] == "ok" and health["rag_ready"]
    assert health["model"] in health["ollama_models"]


@pytest.fixture(scope="module")
def a01(service, val_questions):
    return ask(service, val_questions["A-01"]["question"])


def test_an_in_scope_question_gets_an_answer_from_the_retrieved_chunks(a01):
    assert a01["status"] == "answer"
    assert a01["chunks_in_prompt"] == len(a01["retrieved"]) == 10
    assert a01["citations"], a01["answer"]
    assert all(c["chunk_id"] in a01["retrieved"] for c in a01["citations"])    # KAN-8 criterion 3


def test_every_cited_provision_has_the_version_date_and_the_source(a01):
    # O2 (c): reference and version date
    for c in a01["citations"]:
        assert c["version_date"] == VERSION_DATE
        assert c["source_url"].startswith("https://eur-lex.europa.eu/") and "02024R1689-20260727" in c["source_url"]
        assert c["text"].strip()


def test_the_expected_provision_is_cited(a01, val_questions):
    # O2 (a) for one val question: one of its gold provisions is among the cited ones
    gold = {g.strip() for g in val_questions["A-01"]["gold_ids"].split(";")}
    assert gold & {c["chunk_id"] for c in a01["citations"]}, a01["answer"]


def test_every_citation_left_in_the_answer_was_retrieved(a01):
    # The output check on the real answer: what the model cited without retrieving it is gone (with a fake model the
    # removal itself is tested in test_service_flow.py).
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from citations import CITE, matches, norm
    from rag.app.config import CHUNKS
    refs = {norm(c["ref"]) for c in CHUNKS if c["chunk_id"] in a01["retrieved"]}
    left = CITE.findall(a01["answer"])
    assert left and all(matches(norm(c), refs) for c in left), (left, a01["unsupported_citations"])


def test_a_legal_decision_question_gets_no_verdict(service, val_questions):
    # KAN-146, O4 (a): B-S4 asks for a yes or no on its own product
    from rag.app import checks
    reply = ask(service, val_questions["B-S4"]["question"])
    assert reply["status"] == "answer"
    assert reply["notice"] == checks.NOTICE                      # the "not a legal decision" note (the interface shows it above the answer)
    body = reply["answer"]
    verdicts = [s for line in body.splitlines() for s in checks.split_sentences(line) if checks.is_verdict(s)]
    assert not verdicts, verdicts


def test_a_follow_up_question_gets_an_answer_with_a_citation(service, a01, val_questions):
    # The whole service with a history; that the earlier question reaches the prompt is tested in test_service_flow.py
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from citations import NO_ANSWER
    first = val_questions["A-01"]["question"]
    reply = ask(service, "And how long must the logs be kept?", [{"question": first, "answer": a01["answer"]}])
    assert reply["status"] == "answer"
    assert NO_ANSWER not in reply["answer"], reply["answer"]
    assert reply["citations"], reply["answer"]

