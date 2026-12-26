"""Retriever (D11, D13, D14): the search of src/rag_vs_no_rag.ipynb (cell "search"), moved into a module.

Dense search: the question's bge-m3 vector against the Chroma store in data/vector-store/ (D11, cosine
distance), written once by rag/ingest.py. Keyword search: BM25 on the chunks' embed_text without stopwords
and jury words. The two lists are merged by weighted Reciprocal Rank Fusion with the settings of
config/rag.yaml. The steps and their order follow the notebook, with one change: the BM25 ranking uses a
stable sort, so chunks with the same score (often 0) keep the order of data/chunks.jsonl. The notebook's
default sort orders such ties differently on Intel and ARM processors (Colab and a Mac), so its keyword
list was not the same on every computer. rag/verify_val.py checks the service against
docs/eval/answers/val-with-retrieval-llama-3-1-8b.csv (docs/eval/service-vs-notebook.md).
"""
import os
import re
from collections import Counter

import numpy as np

from .config import CHUNKS, CONFIG, VECTOR_STORE_PATH

R = CONFIG["retrieval"]
words = lambda text: re.findall(r"[a-z0-9]+", text.lower())


class Retriever:
    def __init__(self, chunks=CHUNKS, store_path=VECTOR_STORE_PATH, embedder=None):
        """The service uses the defaults. The sample mode (rag/sample.py) gives its own chunks and store, and an
        embedder that returns saved vectors, so the same search runs without bge-m3."""
        # Heavy imports only here, so the service can start (and answer in no_rag mode) before they are loaded.
        import chromadb
        from rank_bm25 import BM25Okapi
        from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

        if not store_path.exists():
            raise FileNotFoundError(f"vector store not found at {store_path}; run rag/ingest.py first")
        self.col = chromadb.PersistentClient(path=str(store_path)).get_collection("chunks")
        stored = set(self.col.get(include=[])["ids"])
        if stored != {c["chunk_id"] for c in chunks}:
            raise RuntimeError("the vector store does not hold the chunks of data/chunks.jsonl; run rag/ingest.py again")

        self.chunks = chunks
        self.by_chunk = {c["chunk_id"]: c for c in chunks}
        self.ids = [c["chunk_id"] for c in chunks]
        self.remove = ((set(ENGLISH_STOP_WORDS) - {"not", "no", "nor"}) | set(CONFIG["bm25"]["jury_words"])) - set(CONFIG["bm25"].get("keep_words", []))   # E4: legal words stay
        self.bm25 = BM25Okapi([[w for w in words(c["embed_text"]) if w not in self.remove] for c in chunks])
        if embedder is None:
            import torch
            from sentence_transformers import SentenceTransformer
            device = os.environ.get("EMBED_DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu")
            embedder = SentenceTransformer(CONFIG["embedding"]["model"], device=device)
        self.embedder = embedder

    def search(self, question, k=None):
        """The k chunks of the chosen search (D14), best first."""
        return [chunk for chunk, _, _ in self.search_with_scores(question, k)]

    def search_with_scores(self, question, k=None):
        """The same k chunks as (chunk, fused score, cosine similarity). The order follows the fused score; the
        similarity is None for a chunk that only BM25 found."""
        k = k or R["top_k"]
        query = self.embedder.encode([question], normalize_embeddings=True)[0]
        found = self.col.query(query_embeddings=[query.tolist()], n_results=R["candidates"])
        dense = found["ids"][0]
        distances = found["distances"][0] if found.get("distances") else []
        similarity = {cid: 1 - distance for cid, distance in zip(dense, distances)}   # the store has cosine distances (D11)
        scores = self.bm25.get_scores([w for w in words(question) if w not in self.remove])
        keyword = [self.chunks[n]["chunk_id"] for n in np.argsort(-scores, kind="stable")][:R["candidates"]]
        fused = Counter()
        for weight, ranked in ((R["dense_weight"], dense), (1 - R["dense_weight"], keyword)):
            for rank, cid in enumerate(ranked, 1):
                fused[cid] += weight / (R["rrf_k"] + rank)
        return [(self.by_chunk[cid], score, similarity.get(cid)) for cid, score in fused.most_common(k)]
