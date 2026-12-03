"""Unit tests of the LLM client of the RAG service (rag/app/llm.py, D9): what it sends to Ollama and how it reports
Ollama's failures. Ollama is replaced by a fake HTTP reply, so no model is needed. Needs requests; skipped without it.
Run from the repository root: pytest
"""
import pytest

requests = pytest.importorskip("requests")

from rag.app import llm  # noqa: E402
from rag.app.config import CONFIG  # noqa: E402

MESSAGES = [{"role": "user", "content": "test"}]


class Reply:
    """A fake reply of Ollama's /api/chat."""

    def __init__(self, status=200, body=None, text=None):
        self.status_code, self.ok = status, status < 400
        self._body, self._text = body, text

    def json(self):
        if self._text is not None:           # a body that is not JSON
            raise requests.exceptions.JSONDecodeError("Expecting value", self._text, 0)
        return self._body


def fake_post(monkeypatch, reply=None, error=None):
    """Replaces requests.post in the client; returns the dict where the sent JSON is stored."""
    sent = {}

    def post(*args, **kwargs):
        sent.update(kwargs.get("json", {}))
        if error:
            raise error
        return reply

    monkeypatch.setattr(llm.requests, "post", post)
    return sent


OK = {"message": {"content": " An answer. "}, "prompt_eval_count": 10, "eval_count": 3}


def test_the_llm_client_sends_the_fixed_settings_with_every_request(monkeypatch):
    sent = fake_post(monkeypatch, Reply(body=OK))
    llm.chat(MESSAGES)
    assert sent["options"] == {"temperature": 0, "num_predict": 300, "seed": 42}
    assert sent["model"] == CONFIG["answer"]["model"] and sent["stream"] is False
    assert sent["messages"] == MESSAGES


def test_the_answer_and_the_token_counts_are_returned(monkeypatch):
    fake_post(monkeypatch, Reply(body=OK))
    assert llm.chat(MESSAGES) == ("An answer.", {"prompt": 10, "answer": 3})


@pytest.mark.parametrize("error", [requests.ConnectionError("refused"), requests.Timeout("slow")], ids=["not reachable", "timeout"])
def test_ollama_down_or_too_slow_gives_an_llm_error(monkeypatch, error):
    # The service turns an LLMError into 502 (test_service_flow.py), not into a crash
    fake_post(monkeypatch, error=error)
    with pytest.raises(llm.LLMError, match="not reachable"):
        llm.chat(MESSAGES)


@pytest.mark.parametrize("reply, message", [
    (Reply(status=404), "is not in Ollama"),
    (Reply(status=500), "Ollama answered 500"),
    (Reply(body={"error": "out of memory"}), "out of memory"),
], ids=["model missing", "HTTP 500", "error in the reply"])
def test_an_error_reply_of_ollama_gives_an_llm_error(monkeypatch, reply, message):
    fake_post(monkeypatch, reply)
    with pytest.raises(llm.LLMError, match=message):
        llm.chat(MESSAGES)


@pytest.mark.xfail(strict=True, raises=requests.exceptions.JSONDecodeError,
                   reason="found on 02/12/2026: a reply that is not JSON raises a JSON decoding error instead of an "
                          "LLMError; rag/app/main.py answers 502 only for an LLMError, so this reply does not get 502")
def test_a_reply_that_is_not_json_gives_an_llm_error(monkeypatch):
    fake_post(monkeypatch, Reply(text="<html>bad gateway</html>"))
    with pytest.raises(llm.LLMError):
        llm.chat(MESSAGES)
