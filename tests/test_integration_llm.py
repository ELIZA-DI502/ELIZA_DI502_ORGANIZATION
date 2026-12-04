"""Integration tests of the LLM call (rag/app/llm.py, D9): the real answer model (Llama-3.1-8B-Instruct Q4_K_M) in Ollama,
with prompt v4 (prompts/answer.yaml) and the chunks of the real search.

Run by src/run_tests.ipynb (Colab T4), or with ELIZA_INTEGRATION=1 when Ollama is running with the answer model.
How the client handles Ollama's failures is tested without a model in test_llm_client.py.
"""
import os
import re
import time

import pytest

from rag.app.config import CHUNKS, CONFIG, GENERATION, OLLAMA_URL
from rag.app.prompt import build_messages

pytestmark = pytest.mark.integration

NUM_PREDICT = CONFIG["answer"]["num_predict"]
MODEL_DIGEST = "c584bf675053"       # `ollama list` on 02/12/2026: the model file behind the model reference
OLLAMA_LOG = os.environ.get("OLLAMA_LOG", "/tmp/ollama.log")


def citations_of(text):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from citations import CITE
    return CITE.findall(text)


def loaded_models():
    import requests
    return [m["name"] for m in requests.get(f"{OLLAMA_URL}/api/ps", timeout=10).json().get("models", [])]


def unload_model():
    """Unloads the answer model and waits until Ollama no longer lists it, so the next call starts without the cache
    of the earlier calls."""
    import requests
    r = requests.post(f"{OLLAMA_URL}/api/generate", json={"model": GENERATION["model"], "keep_alive": 0}, timeout=60)
    r.raise_for_status()
    for _ in range(30):
        if GENERATION["model"] not in loaded_models():
            return
        time.sleep(1)
    pytest.fail("the answer model was not unloaded")


def service_context():
    """The context Ollama gives the answer model when the service calls it (the service sets no num_ctx in rag mode),
    and where the number comes from: /api/ps for the loaded model, else Ollama's log. Fails if neither gives it."""
    import requests
    from rag.app import llm
    llm.chat([{"role": "user", "content": "Say OK."}])           # load the model with the options of the service
    for m in requests.get(f"{OLLAMA_URL}/api/ps", timeout=10).json().get("models", []):
        if m.get("name") == GENERATION["model"] and m.get("context_length"):
            return int(m["context_length"]), "/api/ps"
    if os.path.exists(OLLAMA_LOG):
        found = re.findall(r"default_num_ctx=(\d+)", open(OLLAMA_LOG, encoding="utf-8", errors="ignore").read())
        if found:
            return int(found[-1]), "Ollama log"
    pytest.fail("the context of the model could not be read from /api/ps or the Ollama log")


def prompt_tokens(messages):
    """The prompt tokens as Ollama counts them, with a large context so that nothing is cut and one answer token."""
    import requests
    payload = {"model": GENERATION["model"], "messages": messages, "stream": False,
               "options": {"num_ctx": 16384, "num_predict": 1, "temperature": 0, "seed": 42}}
    r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=600)
    r.raise_for_status()
    return r.json()["prompt_eval_count"]


def token_rank(text, n):
    """The prompt tokens of one message holding the text, to rank texts by length in tokens. A different number in front
    of every text keeps Ollama from reusing the start of the previous prompt, which would lower the count."""
    return prompt_tokens([{"role": "user", "content": f"{n:04d} {text}"}])


def exact_prompt_tokens(messages):
    """The tokens of a whole prompt, measured from an unloaded model, so no cached start is left out."""
    unload_model()
    return prompt_tokens(messages)


@pytest.fixture(scope="module")
def answers(retriever, ollama, val_questions):
    """Real answers to three val questions: A-06 (a condition), A-01 (several provisions), B-01 (a classification)."""
    out = {}
    for qid in ("A-06", "A-01", "B-01"):
        chunks = retriever.search(val_questions[qid]["question"])
        messages = build_messages(val_questions[qid]["question"], [], chunks)
        text, tokens = ollama.chat(messages)
        out[qid] = {"chunks": chunks, "messages": messages, "text": text, "tokens": tokens}
    return out


def test_the_model_file_is_the_expected_one(ollama):
    import requests
    models = {m["name"]: m["digest"] for m in requests.get(f"{OLLAMA_URL}/api/tags", timeout=10).json()["models"]}
    assert models[GENERATION["model"]].startswith(MODEL_DIGEST)


@pytest.mark.parametrize("qid", ["A-06", "A-01", "B-01"])
def test_the_model_answers_within_the_answer_tokens(answers, qid):
    a = answers[qid]
    assert a["text"].strip() and a["tokens"]["prompt"] > 0
    assert 0 < a["tokens"]["answer"] <= NUM_PREDICT


@pytest.mark.parametrize("qid", ["A-06", "A-01", "B-01"])
def test_the_raw_answer_cites_a_retrieved_provision(answers, qid):
    # The model's own answer, before the output check; the service then removes citations that were not retrieved
    # (test_service_flow.py).
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from citations import shown_citations_match
    a = answers[qid]
    cited = citations_of(a["text"])
    assert cited, a["text"]
    assert any(shown_citations_match(c, [ch["ref"] for ch in a["chunks"]]) for c in cited)


@pytest.mark.parametrize("qid", ["A-06", "A-01", "B-01"])
def test_the_same_prompt_gives_the_same_answer(answers, ollama, qid):
    # Temperature 0 and seed 42 (config/rag.yaml). On a GPU the result can still change when Ollama reuses the cache of an
    # earlier prompt or answers several requests in one batch, so both answers start from an unloaded model, one request
    # at a time (OLLAMA_NUM_PARALLEL=1 in src/run_tests.ipynb). This shows what we observed on the Colab T4, not a
    # guarantee for every machine.
    messages = answers[qid]["messages"]
    unload_model()
    first, _ = ollama.chat(messages)
    unload_model()
    second, _ = ollama.chat(messages)
    assert first == second


@pytest.fixture(scope="module")
def longest(ollama, val_questions):
    """The 10 chunks and the val question with the most tokens, measured by the model's tokenizer."""
    ranked = sorted(enumerate(CHUNKS), key=lambda nc: token_rank(f"[{nc[1]['ref']}] {nc[1]['text']}", nc[0]), reverse=True)
    questions = list(val_questions.values())
    question = max(enumerate(questions), key=lambda nq: token_rank(nq[1]["question"], 1000 + nq[0]))[1]["question"]
    by_tokens = [c for _, c in ranked]
    return by_tokens[:CONFIG["retrieval"]["top_k"]], question


def test_the_largest_val_prompt_fits_the_context(longest):
    # The largest prompt of the val questions: the 10 chunks with the most tokens, the val question with the most
    # tokens, asked as a follow-up of itself (the prompt carries only the last earlier question).
    chunks, question = longest
    used = exact_prompt_tokens(build_messages(question, [{"question": question, "answer": ""}], chunks))
    context, source = service_context()
    print(f"largest val prompt: {used} tokens + {NUM_PREDICT} answer tokens = {used + NUM_PREDICT}; "
          f"context of the service: {context} (from {source})")
    assert used + NUM_PREDICT <= context


@pytest.mark.xfail(strict=True, reason="the API accepts questions of up to 2,000 characters; with two such questions "
                                       "(question and earlier question) the prompt may exceed the context and be cut. "
                                       "Open risk: set num_ctx in rag/app/llm.py or lower max_length")
def test_a_prompt_at_the_api_limits_fits_the_context(longest, val_questions):
    chunks, _ = longest
    text = " ".join(q["question"] for q in val_questions.values())
    question, earlier = text[:2000], text[2000:4000]                # two questions of exactly 2,000 characters
    assert len(question) == len(earlier) == 2000
    used = exact_prompt_tokens(build_messages(question, [{"question": earlier, "answer": ""}], chunks))
    context, source = service_context()
    print(f"prompt at the API limits: {used} tokens + {NUM_PREDICT} answer tokens = {used + NUM_PREDICT}; "
          f"context of the service: {context} (from {source})")
    assert used + NUM_PREDICT <= context
