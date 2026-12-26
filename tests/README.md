# Tests of the prompt, the evaluation, the search, the answer model and the service

Run from the repository root:

```
pytest                                  # unit tests only (the integration tests are skipped)
ELIZA_INTEGRATION=1 pytest -m integration   # integration tests, with the vector store and Ollama ready
```

The easiest way to run everything is [`src/run_tests.ipynb`](../src/run_tests.ipynb) on a Colab T4: it installs the packages, writes the vector store with `rag/ingest.py`, starts Ollama with the answer model and runs both kinds of tests (about 15–20 minutes).

GitHub Actions runs the unit tests on every pull request to `main` ([`.github/workflows/tests.yml`](../.github/workflows/tests.yml)).

## Unit and regression tests

No model, no vector store and no network; some read the project's data files. GitHub Actions installs only pytest and PyYAML, so there `test_api_input`, `test_service_flow`, `test_llm_client` and `test_retrieval_fusion` are skipped; `src/run_tests.ipynb` runs all of them.

| File | What it tests |
|---|---|
| [`test_prompt.py`](test_prompt.py) | prompt v4 (`prompts/answer.yaml`: KAN-146, KAN-147, KAN-151, KAN-152), the prompt builder (`rag/app/prompt.py`) and the fixed settings in `config/rag.yaml` |
| [`test_scoring.py`](test_scoring.py) | the counting rule of O2 (a) (`src/scoring.py`), used by `src/evaluation.ipynb` (KAN-225, KAN-236) |
| [`test_sources.py`](test_sources.py) | the citation check (`src/citations.py`, KAN-128) and the sources line with the version date (`src/sources.py`, KAN-126; O2 (c)) |
| [`test_api_input.py`](test_api_input.py) | the input of `POST /answer` (`rag/app/main.py`): invalid requests get 422, requests at the limits are accepted |
| [`test_service_flow.py`](test_service_flow.py) | `POST /answer` with a fake search and a fake model: citations not retrieved are removed, history, 502 and 503 |
| [`test_llm_client.py`](test_llm_client.py) | the LLM client (`rag/app/llm.py`): the settings it sends and how it reports Ollama's failures |
| [`test_retrieval_fusion.py`](test_retrieval_fusion.py) | the weighted RRF of the hybrid search (`rag/app/retrieval.py`, D14), with fixed rankings |
| [`test_sample_mode.py`](test_sample_mode.py) | the sample mode (`rag/sample.py`, KAN-211): each of the 3 questions retrieves its expected chunk first, and no model is loaded; needs `rag/requirements-sample.txt` |
| [`test_evaluation_regression.py`](test_evaluation_regression.py) | regression: the saved answers of E1, E2 and E3, scored again, give the numbers of the experiment cards |

The rule-based checks of the service (`test_checks.py`, `test_out_of_scope.py`) are tested by their own files; the files above do not repeat them.

Tests marked `xfail` are known gaps of the service, written before the fix; they tell us when the gap is closed.

## Integration tests

Marked `integration`. They use the real internal and external services together, so they run only with `ELIZA_INTEGRATION=1`.

| File | What it tests |
|---|---|
| [`test_integration_retrieval.py`](test_integration_retrieval.py) | the search: bge-m3, the Chroma store and BM25 joined by weighted RRF (`rag/app/retrieval.py`, D14, E3, E4) |
| [`test_integration_llm.py`](test_integration_llm.py) | the answer model in Ollama (`rag/app/llm.py`, D9): the model file, answers within 300 tokens, the same answer twice from an unloaded model, the largest prompt against the model's context |
| [`test_integration_service.py`](test_integration_service.py) | the service end to end (`POST /answer`, D2): citations with the version date, a legal-decision question, a follow-up |

The integration tests use only `val` questions of `docs/eval/eval-set-v2.csv`, never `test` questions.

## User story tests

The test cases of the user stories (TC-…) are in the story requirements (`Markdown Template/06-user-stories/`). Their results on the `val` split come from the evaluation notebooks (`src/evaluation.ipynb`, `src/prompt_check.ipynb`) and are reported in the technical summary.
