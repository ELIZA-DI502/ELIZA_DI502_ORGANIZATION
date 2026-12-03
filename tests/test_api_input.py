"""Unit tests of the input of the RAG service API (rag/app/main.py, POST /answer, D2): an invalid request gets 422 with the
field, a request at the limits is accepted. The notices of the input check (language, personal data, evasion) are
tested by tests/test_checks.py.

No model and no vector store: the search is left unloaded, so a request that passes the checks gets 503 ("retrieval is
still loading") instead of an answer, and the answer model is replaced by a function that fails if it is called.
Needs FastAPI (rag/requirements.txt); skipped where it is not installed. Run from the repository root: pytest
"""
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from rag.app import llm, main  # noqa: E402

QUESTION = "What does Article 10(2) require for training data?"


@pytest.fixture
def client(monkeypatch):
    def no_model(*args, **kwargs):
        raise AssertionError("the answer model must not be called for this request")
    monkeypatch.setattr(llm, "chat", no_model)
    monkeypatch.setitem(main.state, "retriever", None)
    monkeypatch.setitem(main.state, "retriever_error", None)
    return TestClient(main.app)


def post(client, **body):
    return client.post("/answer", json={"mode": "rag", **body})


@pytest.mark.parametrize("body, field", [
    ({"question": ""}, "question"),                                  # empty
    ({"question": "x" * 2001}, "question"),                         # longer than 2,000 characters
    ({}, "question"),                                               # no question
    ({"question": QUESTION, "mode": "fast"}, "mode"),               # unknown mode
    ({"question": QUESTION, "history": [{"question": "q"}] * 11}, "history"),   # more than 10 earlier turns
], ids=["empty question", "2001 characters", "no question", "unknown mode", "11 earlier turns"])
def test_an_invalid_request_gets_422_with_the_field(client, body, field):
    r = client.post("/answer", json=body)
    assert r.status_code == 422
    assert any(field in error["loc"] for error in r.json()["detail"])


@pytest.mark.parametrize("body", [
    {"question": "x" * 2000},                                       # exactly the limit
    {"question": QUESTION, "history": [{"question": "q", "answer": "a"}] * 10},
], ids=["2000 characters", "10 earlier turns"])
def test_a_request_at_the_limits_is_accepted(client, body):
    assert post(client, **body).status_code == 503              # valid: it reaches the search, which is not loaded here


@pytest.mark.xfail(strict=True, reason="found on 02/12/2026: rag/app/main.py strips the question but does not check that "
                                       "something is left, so a question of only spaces reaches the search and the model")
def test_a_question_of_only_spaces_gets_422(client):
    assert post(client, question="   ").status_code == 422
