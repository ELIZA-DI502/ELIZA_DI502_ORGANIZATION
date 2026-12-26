# ELIZA: an EU AI Act assistant for teams building AI systems in education

ELIZA helps technical teams that build AI systems for education find the provisions of the EU AI Act (Regulation (EU) 2024/1689, consolidated text of 27/07/2026) that relate to their system. It answers only from the official text, cites the Article or Annex for every statement, and never gives a legal decision. DI 502, METU, Fall 2026.

**Status (Sprint 4, release candidate):** the whole pipeline runs with its interface in three containers (*Run the assistant*): a question typed in the browser goes through the input check, the retrieval, the answer model and the output check, and the answer is shown with its citations and the version date. The input and output checks are rule-based; their unit tests are in `tests/`. The Sprint 2 baseline (retrieval measured on `val`, answers compared with a baseline without retrieval, KAN-99) is kept in the notebooks below.

## Sample mode: the search without a language model

Shows what the system retrieves and what it would send to the model, on a small sample. It needs only **Git** and **Python 3.12 or 3.13** on macOS or Linux: no Docker, no Ollama and no model download (about 600 MB of Python packages).

```bash
git clone https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION.git
cd ELIZA_DI502_ORGANIZATION
python3.13 -m venv .venv                # or python3.12
source .venv/bin/activate
pip install -r rag/requirements-sample.txt
python rag/sample.py
```

Check the version with `python3.13 --version`. With Python 3.14 or newer the installation can fail with "No matching distribution found for onnxruntime". If you have neither 3.12 nor 3.13, install one from [python.org](https://www.python.org/downloads/), or on a Mac with `brew install python@3.13`.

The last command builds a vector store from saved bge-m3 embeddings (`data/sample/embeddings.npz`: 16 chunks, 8 of them expected provisions and 8 others, and the first 3 questions of `docs/eval/eval-set-v2.csv`). It then runs each question through the search code of the full system (`rag/app/retrieval.py`). For each question it prints the 10 retrieved chunks with their similarity scores, and the full prompt. `python rag/sample.py --question A-01` shows one question.

Each question should retrieve this chunk first; the end of the output checks it:

| Question | First chunk | Provision |
|---|---|---|
| A-01: data sets and logging of an admissions system | `ART10-2` | Article 10(2) |
| A-02: what the people who oversee it must be able to do (follow-up of A-05) | `ART14-4` | Article 14(4) |
| A-03: a chatbot that only gives information about applications | `ANX3-3-a` | Annex III, point 3(a) |

The chunks are ordered by the fused score of the hybrid search (embeddings and BM25), so the first chunk does not always have the highest similarity. The sample shows that the search works; it is not an evaluation. With all 105 chunks, A-03 retrieves Article 10(6) first and Annex III, point 3(a) second.

## Quick start: run the assistant

You need **Git**, **Python 3.12 or 3.13** and **Docker Desktop** (running), and about 15 GB of free disk. The notebooks, the LLM jury and Weights & Biases further below are only for repeating the experiments; the assistant does not need them.

```bash
# 1. Get the code and the Python environment (once)
git clone https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION.git
cd ELIZA_DI502_ORGANIZATION
python3.13 -m venv .venv                # or python3.12
source .venv/bin/activate              # Windows: py -3.12 -m venv .venv, then .venv\Scripts\activate
pip install -r requirements.txt

# 2. Build the vector store (once; writes data/vector-store/; downloads bge-m3, about 4.5 GB, and can take an hour)
pip install -r rag/requirements.txt
python rag/ingest.py

# 3. Only after step 2 has ended: start the three containers and download the answer model (once, 4.9 GB)
docker compose up -d --build
docker compose exec ollama ollama pull hf.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF:Q4_K_M
```

4. Open http://localhost:3000 and ask a question. The first start downloads the embedding model bge-m3 again, into the container (about 2.3 GB); until it is loaded, the page answers "Eliza is still starting" (follow it with `docker compose logs -f rag`). The first answer takes a few minutes, because the answer model is loaded into memory; later answers take under a minute. If port 3000 is in use, run `cp .env.example .env`, set `WEB_PORT`, and start again.

Give Docker Desktop 16 GB of memory (Settings → Resources): with 8 GB, the `ollama` container was stopped for lack of memory on one of our computers. The downloads need access to huggingface.co, which some office networks block. A Hugging Face token (`HF_TOKEN`) makes the bge-m3 downloads faster but is not needed.

To stop: `docker compose down`. To start again later: `docker compose up -d` (with `--build` after a `git pull`). More options are in [Run the assistant](#run-the-assistant-docker-compose).

## What is where

| Folder or file | What it holds |
|---|---|
| `src/chunking.ipynb` | Splits the AI Act into 105 chunks, one per provision in scope, with metadata (KAN-92, KAN-93) |
| `src/split.ipynb` | Splits the evaluation questions into `val` and `test` and freezes `test` (KAN-53) |
| `src/embedding.ipynb` | Chooses the embedding model, keyword search, word removal and top-k on `val` (scored at 8 chunks), builds the search and logs the results and charts in Weights & Biases (KAN-97, KAN-221, KAN-99) |
| `src/rag_vs_no_rag.ipynb` | Answers the `val` questions with retrieval (Llama-3.1-8B and 8 chunks) and compares them with the answers of Claude Haiku 5.5 given the whole text without retrieval; logs both in W&B (KAN-99, KAN-125) |
| `src/rag_vs_no_rag_charts.ipynb` | Draws the charts of `src/rag_vs_no_rag.ipynb` from the saved answers and saves them in `docs/eval/answers-results.pdf` (CPU, a few seconds) (KAN-99) |
| `src/wandb_results.ipynb` | Opens the W&B run of `src/embedding.ipynb`, shows its charts and downloads the PDF (CPU, about 1 minute) (KAN-99) |
| `src/evaluation.ipynb` | Scores the saved answers of one system version: O2 (a), (c), (d), the citations and O4 (CPU, a few seconds) (KAN-225, KAN-226) |
| `src/follow_up_questions.ipynb` | Scores the follow-up questions apart from O2 (CPU, a few seconds) (KAN-228) |
| `src/prompt_check.ipynb` | Experiment E2: the answer prompt rules of PR #108 and PR #110, answered and read (KAN-146, KAN-147, KAN-151, KAN-152) |
| `src/search_and_k.ipynb` | Experiments E4 and E3: the search settings checked again, then the number of chunks chosen with the answers (KAN-245, KAN-177) |
| `src/run_tests.ipynb` | Runs all unit and integration tests on a Colab T4 and reports the results, with the saved run of 03/12/2026 (KAN-246) |
| `src/kan180_wandb_sync.ipynb` | Uploads the offline W&B runs of the final `val` run from the shared Drive folder (KAN-180) |
| `src/scoring.py` | The counting rule of O2 (a), used by `src/evaluation.ipynb` and tested in `tests/test_scoring.py` (KAN-236, KAN-246) |
| `config/rag.yaml` | The chosen settings of the system (chunking, models, top-k, LLM settings) |
| `prompts/` | The prompt templates, one file per template |
| `data/` | The stored AI Act text, its manifest, the provision list and the chunks ([data/README.md](data/README.md)) |
| `docs/eval/` | The evaluation questions: Q&A dataset v1 (`eval-set-v1.csv`, `-val.csv`, `-test.csv`) and v2 (`eval-set-v2.csv`, 70 questions: 42 `val`, frozen on 01/12/2026 (KAN-185), and 28 `test`), the rubric, how the questions were written, and the saved answers (`answers/`) |
| `docs/spikes/` | Spike notes |
| `Markdown Template/` | Course pages: project charter, user stories, design document, SBOM, datasheets, sprint folders, experiment cards |
| `requirements.txt` | The Python packages, with exact versions |
| `rag/` | The RAG service (FastAPI, `POST /answer`) with the search and prompt of `src/rag_vs_no_rag.ipynb`; `rag/ingest.py`, which builds the vector store once; `rag/sample.py`, the sample mode without a language model; and `rag/verify_val.py`, which compares the service with the Sprint 2 notebook |
| `web/` | The user interface (React + Vite, `web/client`) and the web backend (Node.js + Express, `web/server`) |
| `docker-compose.yml`, `.env.example` | The three containers (web, rag, ollama) and their settings |
| `tests/`, `pytest.ini` | Unit tests of the rule-based checks of the RAG service (KAN-234), and the unit, regression and integration tests of the prompt, evaluation, search, answer model and service (KAN-246); what each file tests is in [`tests/README.md`](tests/README.md) |

## What you need

- **Python 3.12 or 3.13** and **Git**
- **Docker Desktop** (or Docker Engine with Compose), to run the assistant (*Run the assistant*); its answer model runs in the `ollama` container.
- **Ollama 0.40.15** ([ollama.com](https://ollama.com), [releases](https://github.com/ollama/ollama/releases/tag/v0.40.15)) on the computer, only for the notebooks: the LLM jury in step 4 of `src/embedding.ipynb` and the answers of `src/rag_vs_no_rag.ipynb`. The three jury models need about 27 GB of disk and a computer with at least 16 GB of RAM; a GPU makes them much faster.
- About 5 GB of disk for the Python packages and the embedding models.
- A **Weights & Biases** account, only to log results (step 12 of `src/embedding.ipynb`).

No paid API is used.

## Install

macOS or Linux:

```bash
git clone https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION.git
cd ELIZA_DI502_ORGANIZATION
python3.13 -m venv .venv                # or python3.12
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, use `python -m venv .venv` and `.venv\Scripts\activate` instead. On a Linux computer without an NVIDIA GPU, you can install the smaller CPU build of PyTorch first: `pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`, then `pip install -r requirements.txt`.

Only for the experiments (not needed to run the assistant): for the LLM jury, install Ollama 0.40.15 (on Linux: `curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=0.40.15 sh`; check with `ollama --version`) and download the three models once:

```bash
ollama pull qwen3:14b
ollama pull phi4:14b
ollama pull gemma3:12b
```

## Run

Run the notebooks from the `src/` folder, in this order. In Jupyter, open each one and choose *Run All*, or run it from the terminal:

```bash
cd src
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 chunking.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 split.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 embedding.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 rag_vs_no_rag.ipynb
```

| Notebook | Needs | Time | Check |
|---|---|---|---|
| `chunking.ipynb` | CPU | about 15 seconds to run; in Colab, plus the time to download the repository and install the libraries | "103 of 103 provisions found", "105 chunks" |
| `split.ipynb` | CPU | a few seconds to run; in Colab, plus the time to download the repository and install the libraries | every rule says OK, and the SHA-256 of the test file is `f68bfa569b69…` |
| `embedding.ipynb` | Ollama with the three jury models; a GPU is recommended | about 1.5 hours on a Colab T4 GPU (most of it the download and the LLM jury), longer on a CPU | the settings table at the end matches `config/rag.yaml` |
| `rag_vs_no_rag.ipynb` | Ollama with Llama-3.1-8B; a GPU is recommended | about 15–20 minutes on a Colab T4 GPU, most of it the model download | the Recall@8 check prints 0.59, and every val question has an answer |
| `evaluation.ipynb` | CPU | a few seconds | O2 (a) 17/21 = 81% on the Sprint 2 answers |
| `prompt_check.ipynb` | Ollama with Llama-3.1-8B; a Colab T4 GPU (a CPU is enough when the answers are saved) | about 15 minutes on a T4 | prompt v4: O2 (a) 19/21 |
| `search_and_k.ipynb` | Ollama with Llama-3.1-8B and the 5 embedding models; a Colab T4 GPU | about 35 minutes on a T4 | bge-m3 with dense weight 0.8 wins; k = 8 and k = 10 both give O2 (a) 20/21 |
| `run_tests.ipynb` | Ollama with Llama-3.1-8B and the vector store; a Colab T4 GPU | about 20 minutes on a T4 | "All tests passed except the 1 known gap(s)" (unit and regression 65 passed, integration 25 passed; on 03/12/2026, before two gaps were fixed: 63 passed and 3 known gaps) |

`split.ipynb` uses seed 42, so the same questions always go to `val` and `test`. The `test` file was frozen on 09/11/2026 (SHA-256 `f68bfa569b69…`). Do not run `split.ipynb` again and commit its output: since the review of the questions (KAN-52), `eval-set-v1.csv` has changed, so running it would rewrite the `val` and `test` files and change the hash. `embedding.ipynb` builds the vector store in `data/vector-store/`; it is not in Git and is rebuilt on every run.

**In Google Colab:** upload a notebook (*File → Upload notebook*) and choose *Run all*. Its first code cell downloads this repository and, for `embedding.ipynb`, installs Ollama and the jury models. For `embedding.ipynb`, choose *Runtime → Change runtime type → T4 GPU* first.

## Run the assistant (Docker Compose)

The system runs in three containers (design document, section 5, Deployment): `web` (React page and Node.js + Express backend), `rag` (FastAPI RAG service) and `ollama` (the answer model). You need Docker Desktop (or Docker Engine with Compose) and the Python environment of *Install*.

1. Build the vector store once (D5, D11). It is written to `data/vector-store/` and is not in Git (running `src/embedding.ipynb` writes the same store):
   ```bash
   pip install -r rag/requirements.txt
   python rag/ingest.py
   ```
2. Optional: `cp .env.example .env` and change the settings. `ELIZA_MODE=no_rag` turns the retrieval off: the model gets all 105 chunks (about 8,700 tokens) instead of the 10 retrieved ones, with the same prompt and rules; the page then shows an "LLM mode" note. This mode is slower, because the first question of a session makes the model read the whole prompt. It is not the "without retrieval" side of KAN-99, which was Claude Haiku 5.5 with the whole text.
3. Start the containers and download the answer model of `config/rag.yaml` once (4.9 GB, kept in a Docker volume):
   ```bash
   docker compose up -d --build
   docker compose exec ollama ollama pull hf.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF:Q4_K_M
   ```
4. Open http://localhost:3000 (or the port set as `WEB_PORT` in `.env`, if 3000 is already in use). The first start of `rag` downloads bge-m3 (about 2.3 GB); until it is loaded, the `rag` mode answers "Eliza is still starting". Check with `docker compose logs -f rag`.

**Same results as the notebook.** `rag/app/retrieval.py` and `rag/app/prompt.py` are the `search` and `ask` cells of `src/rag_vs_no_rag.ipynb`, with the settings of `config/rag.yaml`. To check it, run from the repository root (in the environment of *Install*):

```bash
python rag/verify_val.py             # after rag/ingest.py: the retrieved chunks of every val question and Recall@8 (no Ollama needed)
python rag/verify_val.py --answers   # also the answers, with Ollama on this computer
```

This check belongs to the Sprint 2 settings (8 chunks): on 17/11/2026 the first command gave 28 of 30, no difference without a BM25 tie, and Recall@8 0.59. The product now uses 10 chunks and keeps seven legal words in BM25, so the lists are no longer the same ([`docs/eval/service-vs-notebook.md`](docs/eval/service-vs-notebook.md)). Answers on another computer can differ in a few words from the notebook's (Colab T4 GPU), even with temperature 0 and seed 42.

The `ollama` container uses only the CPU, also on a Mac. While developing on a Mac you can use the Ollama app instead (it uses the GPU): set `OLLAMA_URL=http://host.docker.internal:11434` in `.env` and pull the model with the app.

**API of the RAG service** (draft until the web and RAG sides agree, design document, section 7): `POST /answer` with `{"question": "...", "history": [{"question": "...", "answer": "..."}], "mode": "rag" | "no_rag"}`. The answer has `status` (`answer` or `notice`), `answer`, `notice`, `citations` (the cited provisions found among the chunks in the prompt, with their text and version date), `unsupported_citations`, `retrieved` (chunk IDs found by the retrieval, for Recall@k; empty in `no_rag` mode), `chunks_in_prompt` (10 or 105) and `timing_ms`. The evaluation scripts call it directly; with the containers running, the port is not published, so run them with `docker compose exec rag ...` or start the service on the host: `uvicorn rag.app.main:app --port 8000` (with `OLLAMA_URL=http://localhost:11434`).

## Keys and settings

- **Weights & Biases:** run `wandb login` once in the terminal (in Colab, the notebook asks for the key). The key is never written into a file of this repository. Put any other secret in a `.env` file; `.env` is in `.gitignore`.
- **Settings:** every chosen setting is in `config/rag.yaml`. The LLM settings are there too (temperature 0, so the jury gives the same answer every run).
- **Random seeds:** the split uses seed 42, the UMAP picture uses `random_state=42`.

## Evaluation and tests

- The evaluation questions are in `docs/eval/eval-set-v1.csv`. All tuning uses the `val` split; the `test` split is frozen and used only for the final evaluation. To check that `test` has not changed:
  ```bash
  sha256sum docs/eval/eval-set-v1-test.csv
  # expected: f68bfa569b69783ba2d0203c7ecbc2a0317c9bbf24225100f406e8f16aac9d0a
  ```
  (on macOS: `shasum -a 256 docs/eval/eval-set-v1-test.csv`)
- Since Sprint 3, the final runs use the `val` split of `docs/eval/eval-set-v2.csv` (42 questions, frozen on 01/12/2026; its SHA-256 is recorded in KAN-185).
- The retrieval scores on `val` are in `src/embedding.ipynb`, in [Weights & Biases](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/v7g5hhxh) and, as charts, in `docs/eval/embedding-results.pdf` (written by step 12 of the notebook).
- The answers without and with retrieval on `val` are in `src/rag_vs_no_rag.ipynb`, in [Weights & Biases](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/lgogwegq) and, as charts with Recall@8 and Recall@5, in `docs/eval/answers-results.pdf` (made by `src/rag_vs_no_rag_charts.ipynb`). The answers themselves are in `docs/eval/answers/`.
- With the Sprint 2 settings, the RAG service retrieved the same chunks as `src/rag_vs_no_rag.ipynb` on 28 of 30 `val` questions; the other two differ only because the service breaks ties in the BM25 ranking the same way on every computer (Recall@8 0.59 in both): [`docs/eval/service-vs-notebook.md`](docs/eval/service-vs-notebook.md), checked with `rag/verify_val.py`.
- The tests are in `tests/` ([`tests/README.md`](tests/README.md)). The unit and regression tests need no Ollama and no vector store; GitHub Actions runs them on every pull request. Run them from the repository root:
  ```bash
  pytest
  ```
  The integration tests use the real search, the answer model in Ollama and the service: `ELIZA_INTEGRATION=1 pytest -m integration`, or `src/run_tests.ipynb` on a Colab T4.

## Known limitations

From the [error analysis](docs/eval/error-analysis-sp3-final.md) of the 42 `val` answers of the Sprint 3 final run and the [pilot log](docs/eval/pilot.md):

- **A right citation does not mean a complete explanation.** The expected provision is cited for 27 of 28 in-scope questions, but only 8 of the 28 answers are fully supported by the text they cite. Conditions and exceptions are often missing, so read the cited text.
- **Some relevant provisions are not retrieved.** At least one expected provision was missing from the prompt for 23 of the 42 questions.
- **A legal verdict can pass the output check.** The check knows fixed wordings. It still misses the verdicts in at least 4 of the 42 saved answers. An answer of the assistant is never a legal decision.
- **Long answers can stop in the middle.** An answer has at most 300 tokens; 8 of 38 model answers were cut off.
- **English only,** and only the education use cases of Annex III, point 3.

## Source and licence

The only source is the consolidated text of Regulation (EU) 2024/1689 from EUR-Lex (CELEX 02024R1689-20260727), stored in `data/` with its SHA-256 hash in `data/manifest.csv`. EUR-Lex content may be reused with attribution (Commission Decision 2011/833/EU); only the text published in the Official Journal is legally binding. ELIZA gives information about the text, not legal advice.

## Course instructions

The course's instructions and templates come from the course repository ([volgasezen/di502](https://github.com/volgasezen/di502)): see [`weekly-milestones-and-deliverables/README.md`](weekly-milestones-and-deliverables/README.md) and [`online-course-register/README.md`](online-course-register/README.md).
