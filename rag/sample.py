"""Sample mode: runs the search on a small sample, without a language model and without downloading bge-m3.

From the repository root:

    pip install -r rag/requirements-sample.txt
    python rag/sample.py                    # the first 3 questions of the evaluation set
    python rag/sample.py --question A-01    # one of them

It builds a Chroma store from saved bge-m3 vectors (data/sample/embeddings.npz: 16 chunks and 3 questions) and runs
each question through the search of the service (rag/app/retrieval.py). For each question it prints the retrieved
chunks with their similarity, and the prompt that the service would send to the model (rag/app/prompt.py).
The full store in data/vector-store/ is not touched.

`python rag/sample.py --build` computes the saved vectors again. It needs bge-m3 (pip install -r rag/requirements.txt),
and is only needed when the chunks, the questions or the embedding model change.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rag.app.config import CHUNKS, CONFIG, ROOT  # noqa: E402
from rag.app.prompt import build_messages  # noqa: E402
from rag.app.retrieval import Retriever  # noqa: E402
from rag.ingest import write_store  # noqa: E402

VECTORS_PATH = ROOT / "data" / "sample" / "embeddings.npz"
STORE_PATH = ROOT / "data" / "vector-store-sample"
EVAL_SET = ROOT / "docs" / "eval" / "eval-set-v2.csv"
N_QUESTIONS = 3

# The 8 expected provisions of the 3 questions, then 8 other chunks: 3 close to them and 5 on other subjects.
CHUNK_IDS = [
    "ART10-2", "ART10-3", "ART10-4", "ART12-1", "ART12-2", "ART14-4", "ANX3-3-a", "ART50-1",
    "ART10-1", "ART14-1", "ANX3-3-d", "ART2-5", "ART3-9", "ART9-4", "ART16-k", "ART113-1",
]
# The chunk each question should retrieve first (also in README.md).
EXPECTED_FIRST = {"A-01": "ART10-2", "A-02": "ART14-4", "A-03": "ANX3-3-a"}


class SavedVectors:
    """Stands in for bge-m3 in the search: returns the saved vector of a sample question."""

    def __init__(self, vectors):
        self.vectors = vectors

    def encode(self, texts, normalize_embeddings=True):
        return np.array([self.vectors[text] for text in texts])


def load_questions():
    """The first questions of the evaluation set, and the text of every question (for the follow-ups)."""
    with EVAL_SET.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return rows[:N_QUESTIONS], {r["id"]: r["question"] for r in rows}


def sample_chunks():
    by_id = {c["chunk_id"]: c for c in CHUNKS}
    return [by_id[cid] for cid in CHUNK_IDS]


def build():
    """Computes the saved vectors with bge-m3, as rag/ingest.py and the service do."""
    from sentence_transformers import SentenceTransformer

    chunks, (questions, _) = sample_chunks(), load_questions()
    model = SentenceTransformer(CONFIG["embedding"]["model"], device="cpu")
    embed = lambda texts: model.encode(texts, normalize_embeddings=True).astype("float32")
    VECTORS_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez(VECTORS_PATH, model=CONFIG["embedding"]["model"],
             chunk_ids=[c["chunk_id"] for c in chunks], chunk_vectors=embed([c["embed_text"] for c in chunks]),
             questions=[q["question"] for q in questions], question_vectors=embed([q["question"] for q in questions]))
    print("written:", VECTORS_PATH.relative_to(ROOT))


def load_retriever(store_path=STORE_PATH):
    """Builds the sample store from the saved vectors and opens it with the search of the service."""
    chunks, (questions, _) = sample_chunks(), load_questions()
    saved = np.load(VECTORS_PATH)
    if (str(saved["model"]) != CONFIG["embedding"]["model"] or saved["chunk_ids"].tolist() != CHUNK_IDS
            or saved["questions"].tolist() != [q["question"] for q in questions]):
        sys.exit("the saved vectors do not match the sample; run: python rag/sample.py --build")
    write_store(chunks, saved["chunk_vectors"], store_path)
    vectors = dict(zip(saved["questions"].tolist(), saved["question_vectors"]))
    return Retriever(chunks=chunks, store_path=store_path, embedder=SavedVectors(vectors))


def show(q, history, results):
    line = "=" * 100
    print(f"\n{line}\n{q['id']}: {q['question']}")
    if history:
        print(f"(follow-up of: {history[0]['question']})")
    print(f"{line}\n\nRETRIEVED CHUNKS (top {len(results)} of {len(CHUNK_IDS)}, in the order of the hybrid search)\n")
    print(f"{'rank':<6}{'chunk':<12}{'similarity':<12}{'fused score':<13}provision")
    for rank, (chunk, score, similarity) in enumerate(results, 1):
        shown = "-" if similarity is None else f"{similarity:.3f}"
        print(f"{rank:<6}{chunk['chunk_id']:<12}{shown:<12}{score:<13.5f}{chunk['ref']}")
    print("\nPROMPT (not sent: the sample mode has no language model)\n")
    for message in build_messages(q["question"], history, [chunk for chunk, _, _ in results]):
        print(f"--- {message['role']} ---\n{message['content']}\n")


def main():
    parser = argparse.ArgumentParser(description="Search and prompt on a small sample, without a language model.")
    parser.add_argument("--question", choices=list(EXPECTED_FIRST), help="only this question")
    parser.add_argument("--build", action="store_true", help="compute the saved vectors again (needs bge-m3)")
    args = parser.parse_args()
    if args.build:
        build()

    retriever = load_retriever()
    questions, text = load_questions()
    first = {}
    for q in questions:
        if args.question and q["id"] != args.question:
            continue
        previous = q["context"].removeprefix("follows ") if q["context"].startswith("follows ") else None
        history = [{"question": text[previous]}] if previous else []
        results = retriever.search_with_scores(q["question"])
        show(q, history, results)
        first[q["id"]] = results[0][0]["chunk_id"]

    print("=" * 100 + "\nCHECK: the chunk each question retrieves first\n")
    for qid, found in first.items():
        print(f"{qid}: {found:<10} expected {EXPECTED_FIRST[qid]:<10} {'OK' if found == EXPECTED_FIRST[qid] else 'DIFFERENT'}")
    sys.exit(0 if all(found == EXPECTED_FIRST[qid] for qid, found in first.items()) else 1)


if __name__ == "__main__":
    main()
