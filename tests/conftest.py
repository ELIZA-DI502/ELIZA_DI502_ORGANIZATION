"""Shared settings of the tests.

Unit tests need no model. GitHub Actions installs only pytest and PyYAML, so there the unit tests that need FastAPI,
requests or numpy (test_api_input, test_service_flow, test_llm_client, test_retrieval_fusion) are skipped;
src/run_tests.ipynb runs them all.
Integration tests (marked `integration`) use the real services: bge-m3 and the Chroma store for the search,
Ollama with the answer model for the LLM, and the FastAPI service. They are skipped unless ELIZA_INTEGRATION=1;
src/run_tests.ipynb sets this up on a Colab T4 and runs them.
"""
import os

import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "integration: uses bge-m3, the Chroma store and Ollama (src/run_tests.ipynb)")


def pytest_collection_modifyitems(config, items):
    if os.environ.get("ELIZA_INTEGRATION") == "1":
        return
    skip = pytest.mark.skip(reason="integration test: run src/run_tests.ipynb, or set ELIZA_INTEGRATION=1")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(scope="session")
def val_questions():
    """The val questions of the frozen evaluation set (docs/eval/eval-set-v2.csv), by ID. Test questions are never used."""
    import csv
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / "docs" / "eval" / "eval-set-v2.csv"
    with path.open(encoding="utf-8-sig") as f:
        val = {r["id"]: r for r in csv.DictReader(f) if r["split"] == "val"}
    assert val and all(r["split"] == "val" for r in val.values())
    return val


@pytest.fixture(scope="session")
def retriever():
    """The search of the service (rag/app/retrieval.py) on the Chroma store written by rag/ingest.py."""
    from rag.app.retrieval import Retriever
    return Retriever()


@pytest.fixture(scope="session")
def ollama():
    """Fails with a clear message if Ollama or the answer model is missing."""
    from rag.app import llm
    from rag.app.config import GENERATION, OLLAMA_URL
    models = llm.available()
    if models is None:
        pytest.fail(f"Ollama is not running at {OLLAMA_URL}")
    if GENERATION["model"] not in models:
        pytest.fail(f"the answer model {GENERATION['model']} is not in Ollama; run: ollama pull {GENERATION['model']}")
    return llm
