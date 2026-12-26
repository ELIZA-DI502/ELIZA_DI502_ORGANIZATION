"""Test of the sample mode (rag/sample.py, KAN-211): the search of the service on the saved vectors of 16 chunks and 3
questions, without bge-m3 and without a language model. Needs the packages of rag/requirements-sample.txt; skipped
without them. Run from the repository root: pytest
"""
import subprocess
import sys

import pytest

for package in ("numpy", "chromadb", "rank_bm25", "sklearn"):
    pytest.importorskip(package)

from rag import sample  # noqa: E402
from rag.app.prompt import build_messages  # noqa: E402


@pytest.fixture(scope="module")
def sample_retriever(tmp_path_factory):
    return sample.load_retriever(tmp_path_factory.mktemp("sample") / "store")


def test_the_sample_is_small_and_uses_the_first_questions():
    questions, _ = sample.load_questions()
    assert [q["id"] for q in questions] == ["A-01", "A-02", "A-03"] == list(sample.EXPECTED_FIRST)
    assert 10 <= len(set(sample.CHUNK_IDS)) == len(sample.CHUNK_IDS) <= 20
    gold = {g for q in questions for g in q["gold_ids"].split(";")}
    assert gold < set(sample.CHUNK_IDS)          # the expected provisions, and other chunks too


def test_each_question_retrieves_its_expected_chunk_first(sample_retriever):
    questions, _ = sample.load_questions()
    for q in questions:
        results = sample_retriever.search_with_scores(q["question"])
        assert results[0][0]["chunk_id"] == sample.EXPECTED_FIRST[q["id"]]
        assert results[0][0]["chunk_id"] in q["gold_ids"].split(";")
        assert all(0 < similarity < 1 for _, _, similarity in results)
        assert [c for c, _, _ in results] == sample_retriever.search(q["question"])


def test_the_retrieved_chunks_are_in_the_prompt(sample_retriever):
    questions, _ = sample.load_questions()
    chunks = sample_retriever.search(questions[0]["question"])
    last = build_messages(questions[0]["question"], [], chunks)[-1]["content"]
    assert questions[0]["question"] in last and all(c["text"] in last for c in chunks)


def test_the_sample_mode_loads_no_model(tmp_path):
    # in a new process, because other tests may have loaded these packages
    code = ("import sys, pathlib, rag.sample as s; s.load_retriever(pathlib.Path(sys.argv[1])); "
            "sys.exit(any(m in sys.modules for m in ('torch', 'sentence_transformers')))")
    assert subprocess.run([sys.executable, "-c", code, str(tmp_path / "store")], cwd=sample.ROOT).returncode == 0
