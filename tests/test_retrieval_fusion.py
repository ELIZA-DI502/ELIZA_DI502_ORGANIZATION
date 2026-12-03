"""Unit test of the hybrid search (rag/app/retrieval.py, D14): the dense list and the BM25 list are joined by weighted
Reciprocal Rank Fusion with the settings of config/rag.yaml. The embedding model, the Chroma store and BM25 are
replaced by fixed rankings, so the fusion itself is checked without a GPU. Needs NumPy; skipped without it.
Run from the repository root: pytest
"""
import pytest

np = pytest.importorskip("numpy")

from rag.app.config import CHUNKS, CONFIG  # noqa: E402
from rag.app.retrieval import Retriever  # noqa: E402

R = CONFIG["retrieval"]
IDS = [c["chunk_id"] for c in CHUNKS]


def fake_retriever(dense_ids, bm25_scores):
    """A Retriever whose dense search returns dense_ids and whose BM25 gives bm25_scores (one per chunk)."""
    r = Retriever.__new__(Retriever)
    r.chunks, r.by_chunk, r.ids = CHUNKS, {c["chunk_id"]: c for c in CHUNKS}, IDS
    r.remove = set()
    r.embedder = type("E", (), {"encode": lambda self, texts, normalize_embeddings: np.zeros((1, 4))})()
    r.col = type("C", (), {"query": lambda self, query_embeddings, n_results: {"ids": [dense_ids[:n_results]]}})()
    r.bm25 = type("B", (), {"get_scores": lambda self, words: np.array(bm25_scores, dtype=float)})()
    return r


def expected(dense_ids, keyword_ids, k):
    fused = {}
    for weight, ranked in ((R["dense_weight"], dense_ids[:R["candidates"]]), (1 - R["dense_weight"], keyword_ids[:R["candidates"]])):
        for rank, cid in enumerate(ranked, 1):
            fused[cid] = fused.get(cid, 0) + weight / (R["rrf_k"] + rank)
    return [cid for cid, _ in sorted(fused.items(), key=lambda x: -x[1])][:k]


def test_the_two_lists_are_joined_by_weighted_rrf():
    dense = IDS[:30]
    scores = [0.0] * len(IDS)
    for n, i in enumerate(range(50, 70)):            # BM25 ranks chunks 50..69, best first
        scores[i] = 20 - n
    found = [c["chunk_id"] for c in fake_retriever(dense, scores).search("q")]
    keyword = [IDS[i] for i in range(50, 70)] + [cid for cid in IDS if cid not in IDS[50:70]]
    assert found == expected(dense, keyword, R["top_k"])
    assert len(found) == R["top_k"] == 10 and len(set(found)) == 10


def test_a_chunk_found_by_both_searches_moves_up_and_comes_only_once():
    dense = IDS[30:60]                                # X is 12th in the dense list
    x = IDS[41]
    scores = [0.0] * len(IDS)
    scores[41] = 9.0                                  # and BM25's best chunk
    found = [c["chunk_id"] for c in fake_retriever(dense, scores).search("q")]
    keyword = [x] + [cid for cid in IDS if cid != x]
    assert found == expected(dense, keyword, R["top_k"])
    assert found[0] == x and found.count(x) == 1      # 0.8/(60+12) + 0.2/(60+1) is more than 0.8/(60+1)


def test_bm25_ties_keep_the_order_of_the_chunks():
    # all BM25 scores 0: the stable sort keeps the order of data/chunks.jsonl, on every processor
    dense = IDS[40:70]
    found = [c["chunk_id"] for c in fake_retriever(dense, [0.0] * len(IDS)).search("q")]
    assert found == expected(dense, IDS, R["top_k"])
