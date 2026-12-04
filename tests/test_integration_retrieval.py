"""Integration tests of the search (rag/app/retrieval.py, D11, D13, D14, E3, E4): the real bge-m3 model, the
Chroma store written by rag/ingest.py and BM25, joined by weighted RRF with the settings of config/rag.yaml.

Run by src/run_tests.ipynb (Colab T4), or with ELIZA_INTEGRATION=1 after `python rag/ingest.py`.
"""
import pytest

from rag.app.config import CHUNKS, CONFIG

pytestmark = pytest.mark.integration

TOP_K = CONFIG["retrieval"]["top_k"]


def test_the_store_holds_every_chunk(retriever):
    assert retriever.col.count() == len(CHUNKS) == 105


def test_a_question_gets_top_k_different_chunks(retriever, val_questions):
    found = retriever.search(val_questions["A-01"]["question"])
    ids = [c["chunk_id"] for c in found]
    assert len(ids) == TOP_K == 10
    assert len(set(ids)) == TOP_K
    assert set(ids) <= {c["chunk_id"] for c in CHUNKS}


@pytest.mark.parametrize("qid", ["A-01", "A-06", "D-05"])
def test_a_gold_provision_is_among_the_chunks(retriever, val_questions, qid):
    # val questions whose first gold provision was at rank 1 in E4 (src/search_and_k.ipynb)
    gold = {g.strip() for g in val_questions[qid]["gold_ids"].split(";")}
    ids = [c["chunk_id"] for c in retriever.search(val_questions[qid]["question"])]
    assert gold & set(ids), f"{qid}: no gold provision among {ids}"


def test_the_same_question_gets_the_same_chunks(retriever, val_questions):
    # Twice with the same search, and once with a new search loaded again from the Chroma store
    from rag.app.retrieval import Retriever
    question = val_questions["B-01"]["question"]
    first = [c["chunk_id"] for c in retriever.search(question)]
    assert first == [c["chunk_id"] for c in retriever.search(question)]
    assert first == [c["chunk_id"] for c in Retriever().search(question)]


def test_bm25_keeps_the_legal_words_and_removes_the_others(retriever):
    # E4, risk 2: words like "must" and "only" carry legal meaning and stay in BM25
    for word in CONFIG["bm25"]["keep_words"]:
        assert word not in retriever.remove
    for word in ("the", "of", "paragraph"):
        assert word in retriever.remove
    # The words BM25 really gets from a question, with the tokenizer of the search
    from rag.app.retrieval import words
    kept = [w for w in words("The provider must only use the data under paragraph 2.") if w not in retriever.remove]
    assert {"must", "only", "under", "provider", "data"} <= set(kept)
    assert not {"the", "paragraph"} & set(kept)

