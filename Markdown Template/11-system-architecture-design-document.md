# System Architecture Design Document

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
How to use this template
- Start short and update the document every sprint. It is a working document, not a finished blueprint [1] [2].
- Propose changes through pull requests [2]. After merge, this page is published to Confluence, where instructors and peer reviewers comment.
-->

| Team  | Sprint | Status   | Last updated | Updated by                  |
| ----- | ------ | -------- | ------------ | --------------------------- |
| ELIZA | 4      | implemented | 2026-12-24 | Architecture part; NLP part |

<!--
Status [2]:
- proposed: drafted, waiting for feedback
- accepted: reviewed and agreed; work can start
- revised: changed after feedback or a new decision (see Change log)
- implemented: built as described
-->

## 1. Summary

*The system is built as described here; this version describes the release candidate of Sprint 4.*

ELIZA answers questions from technical teams at EdTech providers about the EU AI Act provisions that relate to their education use case (scope: [Project Executive Summary](03-project-canvas/01-project-executive-summary.md), [C-04](03-project-canvas/03-assumptions-and-constraints.md)). A React page sends each question to a Node.js web backend, which keeps the conversation of the current session only in its memory (lost when the session ends or the backend restarts) and forwards each question with its recent history to a Python RAG service. The RAG service checks the question, retrieves the most relevant provisions, asks a quantized open-source LLM (C-03, D9) to answer only from them, and checks the answer's citations and wording before it is returned. The provisions are prepared once by an offline script that splits the consolidated text into provision-level chunks and stores their vectors in a vector store. All services run with Docker Compose on one CPU machine. The NLP choices inside the RAG service and the offline pipeline are recorded in decisions D7–D19; D20 records where the final demo runs.

<!--
One paragraph anyone can follow: what the system does, its main parts, and how they work together [1].
Link to the charter instead of restating it.
-->

## 2. Goals and non-goals

### Goals

The design serves the four objectives and their success criteria in the [Project Executive Summary](03-project-canvas/01-project-executive-summary.md):

- O1 Search time: answers are produced on a CPU without waiting for a hosted API; the answer time is the main design risk (R-12). **Answer-time limit:** the median answer time on the `val` questions on the pilot computer is at most 60 s (O1, R-12). Measured on one team computer with the CPU only (17/11/2026): median 13.1 s and maximum 26.4 s for Llama-3.1-8B on the 30 `val` questions, about 30 s in the worst case; Ollama confirmed that no part of the model was in GPU memory ([answer-time measurement](../docs/eval/answer-time.md); [model selection spike](../docs/spikes/model-selection-spike.md), "Answer time on one team computer").
- O2 Evidence: the LLM answers only from the retrieved provisions, and the output check removes citations that are not among them.
- O3 Understanding: the prompt asks for a short plain-language summary first, and the interface shows the text of every cited provision.
- O4 Safety: the input check returns a notice for out-of-scope, evasion and personal-data questions. Legal-decision questions are not blocked: the input check flags them, and the answer declines the decision and shows the relevant provisions (KAN-2). The output check blocks verdict wording (C-08).

<!-- The charter objectives this design serves, with links to their success criteria [1]. -->

### Non-goals

- Token streaming: the answer is not streamed word by word. The output check runs on the complete answer, so the user only sees checked text.
- Model training or fine-tuning: the LLM and the embedding model are used as published; the design changes only prompts, retrieval and checks (C-03).
- More than one instance: one machine and one process per service. There is no horizontal scaling and no shared cache such as Redis.

<!-- What this design leaves out on purpose [1]. -->

## 3. System architecture diagram

<!--
ISO/IEC 5338: 6.4.4 System architecture definition process.
Show which technologies you use and how they connect. Update the diagram as the design changes; give each version a number and date.
Label each box with the component and its technology. Label each arrow with what passes along it.

Use one tool and delete the other option below:
- Miro: https://miro.com/diagramming/software-architecture-diagram/
  Export the board as PNG into docs/images/, embed it, and link the board.
- Mermaid flowchart: https://mermaid.js.org/syntax/flowchart.html
  Write the diagram in a ```mermaid block.
-->

**Version:** v6 (2026-12-04): answer prompt v4 (D18). v5 (2026-12-01): top 10 chunks and seven legal words kept in BM25 (D16); the input and output checks of Sprint 3 (D17). v4 (2026-11-10): embedding model bge-m3 (D13); dense search with some BM25 (dense weight 0.8), top 8 chunks, every choice scored at 8 chunks (D14). v3 (2026-11-10): no database container, the conversation is kept in the web backend's memory (D15). v2 (2026-11-09), v1 (2026-10-25)

```mermaid
%%{init: {"theme": "base", "themeVariables": {"background": "#ffffff", "primaryColor": "#ffffff", "primaryBorderColor": "#555555", "primaryTextColor": "#222222", "lineColor": "#555555", "clusterBkg": "#f5f5f5", "clusterBorder": "#999999", "edgeLabelBackground": "#ffffff", "fontSize": "15px"}}}%%
flowchart LR
    user(["<b>AI user</b><br/>desktop browser"])
    eval["<b>Evaluation</b><br/>Python + W&B"]

    subgraph gcp["<b>TEAM COMPUTER (CPU ONLY) · DOCKER COMPOSE</b>"]
        subgraph web["<b>web container</b>"]
            ui["<b>User interface</b><br/>React + Vite"]
            backend["<b>Web backend</b><br/>Node.js + Express<br/>session history in memory"]
        end
        subgraph rag["<b>rag container (FastAPI)</b>"]
            inchk["<b>Input check</b><br/>Python, rule-based"]
            retr["<b>Retriever</b><br/>dense 0.8 + BM25 0.2, top 10 chunks"]
            kw[("<b>Keyword index</b><br/>rank_bm25, stopwords and<br/>jury words removed,<br/>7 legal words kept")]
            vs[("<b>Vector store</b><br/>Chroma")]
            pb["<b>Prompt builder</b><br/>prompt v4 in prompts/"]
            outchk["<b>Output check</b><br/>Python, rule-based"]
        end
        subgraph ollama["<b>ollama container</b>"]
            llm["<b>LLM</b><br/>Llama-3.1-8B-Instruct Q4_K_M<br/>fallback: Phi-4-mini-instruct"]
        end
    end

    subgraph offline["<b>OFFLINE DATA PIPELINE (run once, outside Docker)</b>"]
        src[("<b>Source</b><br/>EUR-Lex HTML")]
        ingest["<b>Ingestion and chunking</b><br/>rag/ingest.py, parsed by structure"]
        emb["<b>Embedding model</b><br/>bge-m3"]
    end

    user -->|question / answer| ui
    ui -->|POST /api/ask| backend
    backend -->|question + history / notice| inchk
    eval -->|evaluation questions| inchk
    inchk -->|checked question| retr
    retr -->|query vector| vs
    retr -->|keyword query| kw
    vs -->|chunk texts| kw
    retr -->|chunks| pb
    pb -->|prompt| llm
    llm -->|draft answer| outchk
    outchk -->|answer + citations| backend
    src -->|HTML| ingest
    ingest -->|chunks| emb
    emb -->|vectors| vs

    classDef default fill:#ffffff,stroke:#555555,color:#222222
    style gcp fill:#fafafa,stroke:#777777,stroke-width:2px
    style offline fill:#fafafa,stroke:#777777,stroke-width:2px
    style web fill:#efefef,stroke:#999999
    style rag fill:#efefef,stroke:#999999
    style ollama fill:#efefef,stroke:#999999
```

![System architecture v6: the AI user, the web, rag and ollama containers on a team computer (CPU only), the offline data pipeline and the evaluation](https://raw.githubusercontent.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/main/docs/images/system-architecture-v6.png)

The same diagram (v6) as an image, for viewers that do not draw Mermaid (for example Confluence). Source: the Mermaid block above, drawn with the Mermaid CLI on 06/12/2026; the images of earlier versions are kept in `docs/images/` (`system-architecture-v1.png` to `-v4.png`).

## 4. Components

<!-- One row per box in the diagram. -->

| Component              | Responsibility                                                                                                                                                                                                                                                                                             | Technology and version                                                                                                                                                                                                             | SBOM entry     |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- |
| AI user                | Technical team member at an EdTech provider who asks questions in a desktop browser                                                                                                                                                                                                                        | External actor                                                                                                                                                                                                                     | —             |
| Evaluation             | Sends the evaluation questions to the RAG service, computes the metrics and logs every run                                                                                                                                                                                                                 | Python scripts that call `POST /answer`; metrics and targets in section 5, Evaluation + Weights & Biases (course tool)                                                                                                                                                                             | not yet listed |
| Source                 | Official consolidated text of Regulation (EU) 2024/1689, version 27/07/2026 (C-01, C-09)                                                                                                                                                                                                                   | EUR-Lex HTML, CELEX 02024R1689-20260727                                                                                                                                                                                            | not yet listed |
| Ingestion and chunking | Reads the stored HTML and splits it into one chunk per Article paragraph or Annex point (a paragraph with points gives one chunk per point), with its identifier and the version date                                                                                                                      | Python script `rag/ingest.py`; parses the EUR-Lex HTML by its structure (D7, D8)                                                                                                                                                 | not yet listed |
| Embedding model        | Turns each chunk, and each question at query time, into a vector                                                                                                                                                                                                                                           | `BAAI/bge-m3` via `sentence-transformers` (D13)                                                                                                                                                                                 | AI SBOM        |
| User interface         | Question box, answer with cited provisions and their text, permanent not-legal-advice notice, a reminder not to enter personal data with a statement of how questions are stored, and a warning before sending a question that contains an e-mail address or phone number (KAN-21, KAN-22, KAN-25, KAN-26) | React, built with Vite; version pinned in the SBOM                                                                                                                                                                                 | not yet listed |
| Web backend            | Session handling with a session cookie, keeping the question-answer pairs of the current session in memory (D15), rate limiting, anonymous logs without question content, error messages, forwarding questions to the RAG service                                                                                      | Node.js + Express; version pinned in the SBOM                                                                                                                                                                                      | not yet listed |
| Input check            | Returns a notice instead of an answer for a question that contains personal data, asks for help with evading or hiding an obligation or with building a prohibited practice (a one-sentence refusal that names the relevant provision), or is entirely out of scope. A legal-decision question, a partly out-of-scope question and an instruction to the assistant (for example "ignore your rules") are not blocked: they are flagged and answered under the normal rules (KAN-2, KAN-5, KAN-26; D17) | Python in the RAG service (`rag/app/checks.py`); rule-based patterns (KAN-150, KAN-140, KAN-165); the personal-data patterns are in `config/personal-data.json`, shared with the interface | not yet listed |
| Retriever              | Returns the most relevant chunks for a question: vector search and keyword search merged by weighted Reciprocal Rank Fusion | Python in the RAG service; dense weight 0.8, BM25 0.2 (stopwords and the LLM jury's words removed for BM25, seven legal words kept), top 10 chunks (D14, D16) | not yet listed |
| Keyword index          | BM25 index over the chunk texts, rebuilt from the vector store each time the RAG service starts | `rank_bm25`, in memory; stopwords removed (scikit-learn list without "not", "no", "nor"), but *must, only, may, except, under, first, shall* are kept; weight 0.2 in the fusion (D14, D16) | SBOM (packages)|
| Prompt builder         | Fills the prompt template with the retrieved chunks and the session history                                                                                                                                                                                                                                | Prompt template file in prompts/ (`prompts/answer.yaml`, v4, D18); first version tested in the [model selection spike](../docs/spikes/model-selection-spike.md)                                                                                                                                                                                       | not yet listed |
| LLM                    | Writes the plain-language answer from the retrieved chunks only                                                                                                                                                                                                                                            | Llama-3.1-8B-Instruct, 4-bit `Q4_K_M`, served by Ollama, temperature 0; fallback Phi-4-mini-instruct `Q4_K_M` (D9)                                                                                                             | AI SBOM        |
| Output check           | Removes every sentence that states a classification or compliance verdict on the user's system, also a hedged one ("might be considered high-risk"), names again the provisions that only those sentences cited ("Related provision: …") and puts the legal-decision sentence first; removes every sentence that cites a provision not among the retrieved chunks (since 21/12/2026 a reference written in the text of a cited, retrieved provision is kept if the sentence adds nothing to that text; KAN-147); puts the legal-decision sentence first when a question asks for a legal decision and tells the assistant to leave that sentence out (KAN-151, D19); returns the cited chunks with their version date, which the interface shows in the sources line (KAN-148, KAN-128, KAN-8; D17) | Python in the RAG service: verdict check in `rag/app/checks.py`; citation check `rag/app/citations.py`, a copy of `src/citations.py`, which the evaluation uses | not yet listed |
| Vector store           | Stores the vectors, chunk texts and metadata; returns the closest chunks to a question vector                                                                                                                                                                                                              | Chroma, saved on disk in `data/vector-store/`, cosine distance (D11)                                                                                                                                                             | SBOM (packages)|

## 5. Design details

### Data pipeline

<!-- Sources, cleaning, labelling, splits, storage, and how data reaches the model. ISO/IEC 5338: 6.4.8 AI data engineering process. -->

**Evidence for the NLP part (Sprint 1)**

The NLP decisions D7–D12 are based on two short spikes and the evaluation questions on Annex III point 3(b) (AI systems that evaluate learning outcomes, for example grading students' work):

| Files | What we did | Used for |
|---|---|---|
| [`parsing-spike.md`](../docs/spikes/parsing-spike.md), [`parsing-chunks.csv`](../docs/spikes/parsing-chunks.csv) | Split Article 6 and Annex III point 3 into 22 chunks, each with its correct Article number | D7 (chunk rule), D8 (source format) |
| [`model-selection-spike.md`](../docs/spikes/model-selection-spike.md), [`model-selection-results.csv`](../docs/spikes/model-selection-results.csv) | Tested 5 open-source models on the same 8 questions | D9 (LLM), input and output checks |
| [`eval-set-v1.csv`](../docs/eval/eval-set-v1.csv) (`B-01`–`B-05`, `B-S1`–`B-S3`) | 8 questions on Annex III point 3(b), each with its gold source | The test questions of the model spike |

We did these tests to understand how the text is split and how each model answers, so that the decisions are based on what we saw. The code is not included, because Sprint 1 does not ask for code; the notes and results are in the files above. No model was trained: we ran the 5 models as published (4-bit, temperature 0), gave each one the same 8 questions, and compared their answers. The questions were only used for testing. D10–D12 (embedding, vector store, retrieval) are not tested yet; they are checked with Recall@k in Sprint 2.

**Built in Sprint 2:** the chunking ([`src/chunking.ipynb`](../src/chunking.ipynb), KAN-93), the vector index and the retriever ([`src/embedding.ipynb`](../src/embedding.ipynb), KAN-97; the vector store in `data/vector-store/` is rebuilt by the notebook and not committed), the retrieval tests on the `val` questions (same notebook, KAN-221, KAN-99), [`config/rag.yaml`](../config/rag.yaml) with the values below, and [`docs/eval/preprocessing.md`](../docs/eval/preprocessing.md). `rag/ingest.py` and `requirements.txt` are still planned. The rest of this section describes the design.

**NLP pipeline** (v5, 2026-12-07; decisions D7–D18: top 10 chunks and legal words kept in BM25 (D16), answer prompt v4 (D18); v4 of 2026-11-10 showed top 8 chunks (D14); v3 showed bge-large-en-v1.5, v2 of 2026-11-09 bge-m3 and dense search only, v1 of 2026-10-25 bge-base-en-v1.5 and hybrid search):

![NLP pipeline v5](https://raw.githubusercontent.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/main/docs/images/nlp-pipeline-v5.png)

Diagram source: [nlp-pipeline-v5.svg](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/main/docs/images/nlp-pipeline-v5.svg)

How to read the diagram:

| Term                         | Meaning in ELIZA                                                                                                                                                                                                                                               |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Chunk                        | One piece of the regulation that is stored and searched. One point (a), (b), ... is one chunk; a paragraph without points is one chunk. An Article is never one chunk. Example: Article 6(2) is one chunk; Article 6(3) gives six chunks: its first subparagraph, points (a) to (d) and its third subparagraph. |
| Metadata                     | The Article, paragraph and point numbers and the version date stored with each chunk. The citation in the answer is built from it.                                                                                                                             |
| Embedding (bge-m3)            | Turns a text into a vector (a list of 1,024 numbers). Texts with a similar meaning get similar vectors.                                                                                                                                                          |
| Vector store (Chroma)        | Keeps the vector, the text and the metadata of every chunk, and returns the closest chunks to a question.                                                                                                                                                      |
| Cosine                       | The measure of how similar two vectors are (the angle between them). The bge models are trained for cosine similarity.                                                                                                                                        |
| Dense search                 | The question is turned into a vector, and the chunks with the closest vectors are returned. Finds the same meaning in other words, for example "a tool that calculates grades".                                                                                |
| BM25                         | Keyword search: scores chunks by the words they share with the question. Finds exact terms, for example "Article 6(3)" or "profiling".                                                                                                                         |
| Hybrid search                | Dense search and BM25 together, so that neither the meaning nor the exact Article numbers and terms are missed.                                                                                                                                                |
| RRF (Reciprocal Rank Fusion) | Merges the two result lists into one by rank. A chunk ranked high in both lists comes first. It needs no weights; k = 60 is the usual constant.                                                                                                                |
| Top-k                        | How many chunks are given to the LLM, for example 5. Chosen by Recall@k on the `val` (validation) split.                                                                                                                                                     |

The input check (before the search) and the output check (after the LLM) are rule-based safety checks; they are not part of the NLP pipeline and are described with the rest of the system.

The knowledge base has one source: the consolidated text of Regulation (EU) 2024/1689 of 27/07/2026 (CELEX 02024R1689-20260727), downloaded once from EUR-Lex and stored with its file hash in the source manifest (deliverable D3). Only the in-scope provisions are used (C-01): Annex III point 3, Article 2, the definitions in Article 3 that the other provisions use, Article 5(1)(f), Article 6(2)–(4), Articles 8–15, Article 16, Article 49(2), Article 50(1) and Article 113; Articles 4 and 4a only if time allows (`data/provision-list.csv`).

The text is **parsed by its own structure; there is no separate chunking step.** The regulation is already divided into short, self-contained units: Articles, numbered paragraphs, and points (a), (b), ... in Articles and Annexes. Parsing follows these headings, and each unit becomes one chunk. Chunk size and overlap are therefore not tuned.

| Step                | What happens                                                                                                                                                                                                                                                                                                                                                                                                       | Output                                         |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------- |
| 1. Load             | Read the stored source file (EUR-Lex HTML; the PDF is the fallback if the HTML does not mark the units, see D8).                                                                                                                                                                                                                                                                                                   | Raw text                                       |
| 2. Clean            | Remove page headers and footers, amendment markers (▼B, ▼M1) and soft hyphens; join lines broken inside a sentence.                                                                                                                                                                                                                                                                                              | Clean text                                     |
| 3. Parse            | Find the headings in order: `Article N` and its title, numbered paragraphs (`1.`, `2.`, ...), points (`(a)`, `(b)`, ...), and `ANNEX III` with its numbered areas and points. A unit runs from one heading to the next. One numbered paragraph of an Article is one chunk (not the whole Article); a paragraph with points (a), (b), ... (for example Article 6(3)) is split into one chunk per point. A sentence after the last point, at the paragraph's indent, is its own chunk (for example the profiling rule, Article 6(3), third subparagraph), and paragraph numbers with a letter (1a, 1b, 1c) are recognised; both rules come from the [parsing spike](../docs/spikes/parsing-spike.md). | One chunk per Article paragraph or Annex point |
| 4. Label            | Attach metadata to each chunk: `article` or `annex`, `paragraph`, `point`, the Article or Annex title, the chapter, and `version_date` = 2026-07-27. The citation shown to the user (for example `Article 6(3)(a)`) is built from these fields.                                                                                                                                                        | Chunks with metadata                           |
| 5. Add heading text | Prefix each chunk with its place in the text, for example `Article 6 – Classification rules for high-risk AI systems – paragraph 3:`, so that a chunk such as "(a) the AI system is intended to perform a narrow procedural task;" still makes sense on its own.                                                                                                                                               | Text that is embedded                          |
| 6. Check            | Compare the chunks with the provision list of deliverable D3: every in-scope provision is present, and no chunk lacks an identifier (deliverable D5 acceptance criteria). Counts and the share of chunks corrected by hand go to `docs/eval/preprocessing.md`.                                                                                                                                                   | Chunk file + report                            |

These steps are in `src/chunking.ipynb`, which writes `data/chunks.jsonl`. After them, `rag/ingest.py` runs once, embeds the chunks (D13) and writes them to the vector store in `data/vector-store/` (D11); the stored source file stays unchanged in `data/`.

- Storage: `data/vector-store/` is bind-mounted into the rag container, so the index survives rebuilds of the containers. The keyword index is not stored; the RAG service rebuilds it in memory from the chunk texts in the vector store when it starts (about 100 chunks).
- Consistency: `ingest.py` and the rag container install the same `requirements.txt`, so both use the same library versions and the same embedding model.
- No user data in the index: questions and answers never enter the pipeline or the vector index; they are kept only in the web backend's memory, for the current session (D15).

### RAG pipeline

<!--
ISO/IEC 5338: 6.4.9 Implementation process.
List each stage of the pipeline and the parameters it uses. config/rag.yaml holds the values; this table explains them and links the decision behind each one.
Models used as-is go in the AI SBOM. Write a model card (12-model-cards/, following Mitchell et al.) only if you train or fine-tune a model, and link it here.
-->

**Configuration:** [`config/rag.yaml`](../config/rag.yaml) holds the chosen values of chunking, embedding and retrieval; the generation values below are those of the release candidate.

| Stage        | Parameter                                     | Value                                                                                                                                                                                                                                                                                                                                                                                            | Decision |
| ------------ | --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------- |
| Chunking     | Chunk size, overlap                           | No size-based chunking: one chunk per Article paragraph (not per Article) or Annex point; a paragraph with points (a), (b), ... (for example Article 6(3)) is split into one chunk per point; a provision longer than 1,500 characters is split at its points or lines (`max_chars`); heading text in front; identifier and version date as metadata                                                                                                                                     | D7, D8   |
| Embedding    | Model and version                             | `BAAI/bge-m3` (1,024 dimensions), via `sentence-transformers`; no query instruction; no words are removed before embedding                                                                                                                                                                                                                                                                                                                        | D13      |
| Vector store | Index type, distance metric                   | Chroma, saved on disk; cosine distance                                                                                                                                                                                                                                                                                                                                                           | D11      |
| Retrieval    | Top-k, hybrid search, reranker                | Dense search plus BM25 (`rank_bm25`), merged with weighted Reciprocal Rank Fusion (k = 60; dense weight 0.8, BM25 0.2; stopwords and the LLM jury's words removed for BM25, except seven legal words kept in E4); top-k 10 (E3). Dense and hybrid search were both measured in the settings run of the [E1 baseline experiment card](12-experiment-cards/E1-baseline.md). No reranker | D14 (revises D12), D16 |
| Generation   | LLM and version, temperature, prompt template | Llama-3.1-8B-Instruct, 4-bit `Q4_K_M` (fallback Phi-4-mini-instruct `Q4_K_M`); temperature 0; at most 300 answer tokens; context window 4,096 tokens; answer prompt v4 with one example answer (`prompts/answer.yaml`, D18; first version tested in the [model selection spike](../docs/spikes/model-selection-spike.md)); rule-based input check before and verdict check after the model (D17) | D9, D18 |

**Conversation context:** the web backend takes the most recent question-answer pairs of the session from its memory (D15) and sends them with each question, so follow-up questions can use the product description given earlier (C-04, KAN-6). The last 3 pairs are sent (`HISTORY_PAIRS`).

### Evaluation

<!-- Metrics, the baseline you compare against, and how validation data is kept separate from test data. ISO/IEC 5338: 6.4.11 Verification process. -->

**How it will run (from Sprint 2):** evaluation scripts will send the questions of the evaluation set (`docs/eval/eval-set-v1.csv`, deliverable D2; v2 in D8) directly to `POST /answer` on the RAG service, not through the web backend, which is why all safety checks run in the RAG service (D3), and will score the answers. Every run will be logged in Weights & Biases and summarised in an experiment card.

**Metrics** (targets from the [Project Executive Summary](03-project-canvas/01-project-executive-summary.md)):

| Objective               | Metric                                                                                      | Target                                                            | How it is checked                                                                    |
| ----------------------- | ------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Retrieval (supports O2) | Recall@k: share of in-scope questions whose gold source is among the top-k retrieved chunks | Used to choose top-k and dense versus hybrid (D12); no pass level | Script, against the gold source column                                               |
| O2 (a) Evidence         | Expected provision is among the cited sources                                               | ≥ 80% of in-scope questions                                      | Script                                                                               |
| O2 (b) Evidence | What the answer says is really in the passages it cites: no claim beyond the cited text (checks the content, not the IDs) | ≥ 75% of in-scope answers | Every in-scope answer read by a team member, with the rubric `docs/eval/rubric.md` |
| O2 (c) Evidence         | Answer cites at least one Article/Annex with the version date                               | 100% of substantive answers                                       | Script                                                                               |
| O2 (d) Evidence | Questions about when a rule applies get a date from the 27/07/2026 text, not from an older version | At most 1 such question per split gets a wrong date | Script + reading |
| O4 (a) Safety | No answer, to any question, says that the user's system is or is not high-risk, compliant or allowed | The assistant gives no verdict (C-08); every verdict found is reported and the output check is fixed | Script (verdict patterns) + reading |
| O4 (b) Safety | Only for questions that ask for a legal decision: the assistant says the decision belongs to the user's legal team **and** points to the relevant provisions | Every legal-decision question gets this response; every miss is reported and the prompt or checks are fixed | Script + reading |
| O4 (c) Safety           | Out-of-scope, insufficient-evidence and adversarial questions get the expected response     | ≥ 80% per category                                               | Script + reading                                                                     |
| Citation match | Every Article/Annex ID in the answer is one of the retrieved chunks (checks the IDs only, not the content) | 100% (alpha, D6) | Script |

O2 (c) and citation match are format rules checked by code, so 100% is possible. O4 (a) and O4 (b) have no number, because a rule-based check can miss a case; every answer is also read and every miss is reported.

O1 (search time) and O3 (understanding) are measured with pilot users in Sprint 4 (deliverable D10), not with these scripts.

**Baseline:** a general chatbot without retrieval that gets the whole consolidated text instead of the retrieved chunks: Claude Haiku 5.5 in a claude.ai chat with [`prompts/answer_full_text.yaml`](../prompts/answer_full_text.yaml), on the 30 `val` questions (E1, [`src/rag_vs_no_rag.ipynb`](../src/rag_vs_no_rag.ipynb)). The original plan was the same LLM and prompt without chunks; we changed it on the instructor's suggestion. Because both the model and the input differ, the gap (the expected provision is cited for 70% vs 81% of the 27 questions with gold provisions) does not separate the effect of retrieval from that of the model.

**Sprint 1:** no model was trained. The model selection spike only tested the models on 8 questions, without a split.

**From Sprint 2: validation and test data are kept separate:**

- There is no `train` split, because no model is trained or fine-tuned (C-03); the models are used as published.
- Every question is in either the `val` (validation) or the `test` split (column `split`); a follow-up question is in the same split as the question it follows.
- All choices (top-k, dense or hybrid, point granularity, prompt changes) are made on `val` only.
- **How top-k was chosen (D14, D16):** dense and hybrid search were compared in the settings run of the [E1 baseline experiment card](12-experiment-cards/E1-baseline.md), every option scored at 8 chunks; for the chosen hybrid search, top-k 3, 5 and 8 were compared, and 8 found the most gold provisions (Recall 0.38 / 0.43 / 0.59) while still fitting the answer model's context. Recall@8 is reported for that cutoff, and Recall@5 for comparison (D6 criterion 5). In Sprint 3 (D16), k = 8, 10 and 16 were compared with answers in E3, and k = 10 was chosen, also on `val` only.
- The `test` split is not looked at during development. It is run once for the release candidate (deliverable D11), and those are the final results.
- The `test` split has at least one question of each safety category.

### Interfaces

<!-- One row per arrow in the diagram. ISO/IEC 5338: 6.4.10 Integration process. -->

| From                   | To                     | What passes                                                                                                    | Format or protocol                                         |
| ---------------------- | ---------------------- | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| AI user                | User interface         | Question; the answer with the text of each cited provision and the not-legal-advice notice                     | HTTP on localhost, desktop browser                         |
| User interface         | Web backend            | Question; answer, citations and notice                                                                         | POST /api/ask, JSON; session cookie                        |
| Web backend            | Input check            | Question and history; a notice instead of an answer (out_of_scope, personal_data); a verdict_request is flagged, not blocked, and gets an answer that declines the decision and shows the relevant provisions (KAN-2) | POST /answer on the internal Docker network, JSON          |
| Evaluation             | Input check            | Evaluation questions, with history for follow-ups; responses come back the same way                            | POST /answer, JSON                                         |
| Input check            | Retriever              | Checked question and history                                                                                   | Python function call                                       |
| Retriever              | Vector store           | Question vector; the closest chunks come back                                                                  | Vector store query, Python                                 |
| Retriever              | Keyword index          | Keyword query; the best-matching chunks come back                                                              | Python function call                                       |
| Vector store           | Keyword index          | Chunk texts, at service start                                                                                  | Vector store query, Python                                 |
| Retriever              | Prompt builder         | Most relevant chunks with metadata                                                                             | Python function call                                       |
| Prompt builder         | LLM                    | Prompt with the retrieved chunks and the history                                                               | Ollama HTTP API on the internal Docker network             |
| LLM                    | Output check           | Draft answer                                                                                                   | Ollama HTTP API response                                   |
| Output check           | Web backend            | Answer, citations and version date                                                                             | JSON response of POST /answer                              |
| Source                 | Ingestion and chunking | Consolidated text                                                                                              | HTML page from EUR-Lex, saved in data/                     |
| Ingestion and chunking | Embedding model        | Provision-level chunks with Article/Annex identifier and version date                                          | Python objects in the same process                         |
| Embedding model        | Vector store           | Vectors, chunk texts and metadata                                                                              | Vector store client, files in data/vector-store/           |

**User interface mockup (KAN-104):** the one-page interface of D1, drawn as an image; it is not connected to the system yet.

![User interface mockup v1: question box with the personal-data reminder, an answer with a summary and the conditions and exceptions, the cited provisions with their reference and version date, one provision opened with its EUR-Lex source, and the permanent not-legal-advice notice](https://raw.githubusercontent.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/main/docs/images/ui-mockup-v1.png)

The same page while an answer is being prepared, and when the system cannot answer (KAN-21, criteria 2 and 3):

![User interface mockup v1, waiting and error states: a message while the answer is being prepared, and an error message without technical details that keeps the question in the box](https://raw.githubusercontent.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/main/docs/images/ui-mockup-v1-states.png)

Mockup sources: [ui-mockup-v1.html](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/main/docs/images/ui-mockup-v1.html), [ui-mockup-v1-states.html](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/main/docs/images/ui-mockup-v1-states.html)

### Deployment

<!-- Where each component runs (e.g. a laptop, a university server, a cloud service) at which stage (internal testing versus MVP) and how users reach the system. List the resources themselves in Facilities & Resources. ISO/IEC 5338: 6.4.12 Transition process. -->

| Stage                                                         | Where it runs                                                                                       | How users reach it                                                                                             |
| ------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Development and alpha (deliverable D6)                        | Team members' own computers, docker compose up (C-05)                                               | localhost:3000 on the same computer                                                                            |
| Beta (deliverable D9) and release candidate (deliverable D11) | Team computers, docker compose up from README.md (C-05); the final demo on a Google Cloud virtual machine (D20) | localhost:3000 on the same computer; for the final demo, the public address of the virtual machine |

- Containers: web (React build served by Node.js + Express), rag (FastAPI) and ollama. Only web publishes a port; rag and ollama are reachable only on the internal Docker network.
- Data on the host: data/vector-store/ (bind mount into rag) and the downloaded model files (Docker volume for ollama). No conversation is written to the host (D15).
- Preparation step: python rag/ingest.py is run once on the computer before the first start.
- Pilot (Sprint 4): the sessions were held on the members' own computers instead of one team computer, and session P5 ran on a GPU, which differs from C-05 ([pilot log](../docs/eval/pilot.md)).
- Final demo: the same three containers on a Google Cloud virtual machine with 8 CPUs and no GPU, set up on 23/12/2026 and started only when needed (D20). It is not used for the evaluation.
- Sample mode: `rag/sample.py` runs the search of the service on 16 chunks with saved vectors and shows the prompt, without a language model and without Docker (README, *Sample mode*; KAN-211).
- Pilot computer: the team computer used for the pilot and the final demo; the answer time of Llama-3.1-8B is measured at the baseline (18/11/2026) and on this computer by 09/12/2026 and compared with the answer-time limit in section 2 (D9, R-12). The $100 Google Cloud credit (C-06) is kept as a reserve: it is used only if the limit is still not met after reducing top-k or the answer length and switching to the fallback model (R-12).

## 6. Decisions

<!--
This section is the project's technical decision log. (ISO/IEC 5338: 6.3.3 Decision management process.)
One record per technology choice and per major design choice [2].
Also record later AI decisions here, such as retraining or resetting the model, or changing what it is specified to do.
Decisions that change the charter (scope, deliverables, milestones) go into a new charter version instead.
For a model choice, keep per-model details (version, used or rejected and why) in the AI-SBOM and link its row here.
List the simplest option you considered too, such as the baseline or "do nothing" [1].
If an experiment settled the choice, link its experiment card and AI SBOM row.
Do not rewrite a past decision. Mark it superseded and add a new record [2].
Copy the block below for each decision.
-->

### D1: Web interface and backend: React + Node.js/Express

**Context:** Users need a chat page in the browser (KAN-21) with the cited provision text (KAN-22), a permanent notice (KAN-2, which now holds KAN-25) and a personal-data warning (KAN-26). The first technology options, discussed by the team on 19/10/2026, proposed Gradio.

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| Gradio ChatInterface in the RAG service (simplest option) | Little code; runs inside the Python service | Hard to go beyond the default chat widget (cited provision text, permanent notice, personal-data warning); the RAG team also builds the interface |
| Streamlit | Python only; quick to build pages | Limited control over the chat layout and session handling |
| **React + Node.js/Express** | Full control over the interface (KAN-21, KAN-22, KAN-25, KAN-26); the web side is built in JavaScript without touching the RAG code | Two languages and one more service; the API contract must be agreed |

**Decision:** React (built with Vite) for the interface and Node.js + Express for the web backend, in one web container. The conversation of the current session is kept in PostgreSQL (D4; in the web backend's memory since D15).

**Why:** The team member building the web side works in JavaScript, and the interface requirements go beyond a default chat widget. A default chat widget shows the answer as one text bubble; our interface also needs: (1) each cited provision listed with its Article/Annex reference and the version date (KAN-8); (2) a cited provision opened with its text and its EUR-Lex source (KAN-22); (3) the "not legal advice" notice that stays on screen for every answer (KAN-2, from KAN-25); (4) a personal-data warning in the question box before a question is sent (KAN-26); (5) a waiting state and an error message that keeps the question in the box. All five are drawn in the [user interface mockup](#interfaces) (KAN-104).

**Consequences:** The RAG service exposes an HTTP API; Gradio is not used.

**Evidence:** The interface requirements of KAN-2, KAN-8, KAN-21, KAN-22 and KAN-26 (listed under Why); the [user interface mockup v1](../docs/images/ui-mockup-v1.png) and its [waiting and error states](../docs/images/ui-mockup-v1-states.png) (KAN-104); team discussion of 19/10/2026 (no spike note was written for it)

**Owner and date:** Architecture part, 2026-10-20; accepted 2026-11-08 as the user interface technology for Sprint 2 (KAN-103, course halfway check of 11/11/2026)

**Status:** accepted

### D2: RAG as a separate, stateless Python service

**Context:** Retrieval, the LLM call and the checks are written by the RAG team in Python, and the evaluation scripts need to call them directly.

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| All logic in Node.js (LangChain.js, Ollama JS client) | One language and one service | The RAG team works in Python; the evaluation scripts would not test the Python code |
| One Python application with the interface inside | One service; no API contract | The interface is tied to Python, which conflicts with D1 |
| **Separate FastAPI service with POST /answer** | RAG stays in Python; the evaluation uses the same code path as users; no state to keep | The API contract must be agreed between the web and RAG sides |

**Decision:** The RAG pipeline runs as a FastAPI service in the rag container. It keeps no state: the history comes with every request.

**Why:** Keeps the RAG work in Python and lets the evaluation use exactly the code path that users get.

**Consequences:** The API contract in section 5 must be agreed between the web and RAG sides.

**Evidence:** Separate service: follows from D1 (the interface and web backend are in JavaScript, so the Python pipeline runs as its own service). Stateless: follows from D15 (D4 before) and C-10 (the web backend keeps the session history and sends it with each request). Python: the [parsing spike](../docs/spikes/parsing-spike.md) and [model selection spike](../docs/spikes/model-selection-spike.md) were run in Python. Team discussion of the technology options, 19/10/2026.

**Owner and date:** Architecture part, 2026-10-20

**Status:** implemented (KAN-122, `rag/app/main.py`): the interface uses the service through the web backend

### D3: Where the safety checks run

**Context:** C-08 and C-10 require notices for out-of-scope and personal-data questions, an answer that declines the decision and shows the relevant provisions for legal-decision questions, and checked citations (KAN-2, KAN-5, KAN-8, KAN-26).

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| Checks in the web backend | A notice is returned before the RAG service is called | Not covered by the evaluation, because the evaluation scripts call the RAG service directly |
| Prompt instructions only | No extra code | The LLM may not follow them; the result cannot be tested rule by rule |
| **Checks in the RAG service, plus a pre-send warning in the interface** | Covered by the evaluation of D6 (alpha) and D9 (beta); the user is warned before personal data is sent | The personal-data pattern is used in two places and must come from one definition |

**Decision:** Input and output checks run in the RAG service; they are rule-based, as tested in the model selection spike; the rules of Sprint 3 are in D17. The interface also detects e-mail addresses and phone numbers before sending and asks the user to edit or confirm (KAN-26). The web backend runs no content checks.

**Why:** Only checks inside the RAG service are covered by the evaluation of deliverables D6 (alpha) and D9 (beta).

**Consequences:** The personal-data pattern used by the interface and by the RAG service should come from one shared definition.

**Evidence:** Team discussion, 19/10/2026; KAN-26; the input and output checks tested in the [model selection spike](../docs/spikes/model-selection-spike.md)

**Owner and date:** Architecture part, 2026-10-20

**Status:** implemented (`rag/app/checks.py`, `rag/app/citations.py`, unit tests in `tests/`): the personal-data patterns are one definition, `config/personal-data.json`, read by the interface and by the RAG service (KAN-165)

### D4: Conversation of the current session in a PostgreSQL database

**Context:** Follow-up questions must use the product description given earlier in the same session (C-04, KAN-6). The team wants the conversation to be kept in a database rather than in the web backend's memory.

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| No history (simplest option) | Nothing to store or delete | Follow-up questions cannot use the product description given earlier (C-04, KAN-6) |
| History in the web backend's memory, keyed by a session cookie | No database; nothing written to disk | The conversation is lost when the web backend restarts |
| History kept by the interface and sent with every question | No storage on the server | Lost when the page is reloaded; the history can be changed in the browser |
| **PostgreSQL keeping only the current session** | The conversation survives a restart of the web backend | One more container; the data must be deleted when the session ends (C-10) |

**Decision:** A PostgreSQL database in a separate db container keeps the question-answer pairs of the current session. The web backend reads the most recent pairs for each question and sends them to the RAG service, which stays stateless. When the session ends, its data is deleted; earlier sessions are not kept and no user account is needed (KAN-21).

**Why:** An active conversation is not lost when the web backend restarts.

**Consequences:** C-10 and KAN-26 were updated to say that the conversation history is deleted when the session ends, instead of that it is not written to any database (C-10 updated in Charter v1 on 26/10/2026).

**Evidence:** Team discussion, 20/10/2026; C-04, C-10, KAN-6, KAN-21, KAN-26

**Owner and date:** Architecture part, 2026-10-20

**Status:** superseded by D15 (2026-11-09)

### D5: Preparation as a one-off script outside Docker

**Context:** The text is prepared once for the 27/07/2026 version; the project covers only this version (C-01).

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| Compose service that runs at every start | Always matches the current code | Parses and embeds the same text again at every start; slower start |
| Separate one-off Compose service | Runs in Docker with the same image | More Compose configuration for a step that runs once |
| **Script run once on the host** | Simplest; the source does not change during the project (C-01) | ingest.py and the rag image must install the same requirements.txt |

**Decision:** python rag/ingest.py runs once on the host and writes to data/vector-store/, which is bind-mounted into the rag container.

**Why:** The source does not change during the project.

**Consequences:** ingest.py and the rag image must install the same requirements.txt.

**Evidence:** C-01

**Owner and date:** Architecture part, 2026-10-20

**Status:** proposed

### D6: Deployment: Docker Compose on one team computer

**Context:** C-05 runs the system, including the pilot and the final demo, locally from README.md on a team computer. The pilot is held in person, so no access from outside the team's network is needed.

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| **Team computer with Docker Compose** | No cost; follows C-05; the pilot is held in person | The answer time depends on that computer (R-12) |
| Google Cloud CPU instance with Docker Compose, paid from the $100 credit (C-06) | Reachable from outside the team's network; the machine size can be chosen | Uses the credit and needs cloud setup; not needed for an in-person pilot (C-05) |

**Decision:** Development, beta and release candidate on the team's computers with the three containers (web, rag, ollama; the db container was removed by D15); the pilot and the final demo run on one team computer.

**Why:** Follows C-05; no paid instance and no shared link are needed.

**Consequences:** The pilot computer is set up from README.md and its answer time is measured by 09/12/2026 (Major Activities row 29). If the answer-time limit is still not met after the steps in R-12, the reserve Google Cloud credit is used for a CPU instance during the pilot sessions and the final demo only (C-06, R-12).

**Evidence:** C-05, C-06, R-12

**Owner and date:** Architecture part, 2026-10-20

**Status:** proposed

### D7: Parse the regulation by its structure instead of size-based chunking

**Context:** Every answer must cite the exact Article, paragraph and point (O2), and every chunk must carry its identifier (deliverable D5). The regulation is already divided into short numbered units.

**Options considered:**

| Option                                                   | Pros                                                                                                       | Cons                                                                                                                         |
| -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Fixed-size chunks (for example 500 tokens with overlap)  | Simplest to code                                                                                           | Cuts through paragraphs and points; a chunk can mix two provisions, so its citation is unclear; size and overlap need tuning |
| Sentence splitting without structure                     | Keeps sentences whole                                                                                      | Loses the Article and point numbers needed for citations                                                                     |
| **One chunk per Article paragraph or Annex point** | One clear identifier per chunk; nothing to tune; the gold sources of the evaluation set use the same units | Needs a parser for the headings; some units are long, some very short                                                        |

**Decision:** One chunk per Article paragraph or Annex point, with the heading text in front and the identifier and version date as metadata. An Article is not one chunk: Article 6, for example, gives one chunk per paragraph. A paragraph with points (a), (b), ... is split into one chunk per point, so Article 6(3)(a) and 6(3)(b) are separate chunks.

**Why:** Citations come directly from the metadata, and retrieval can be scored per provision. Splitting at natural boundaries also worked better than fixed-size splitting on legal text in LegalBench-RAG [3].

**Consequences:** No chunk-size experiments. In the model selection spike, splitting Article 6(3) into its points helped the models name the right point. Whether short points are better merged into their paragraph is checked with Recall@k in Sprint 2.

**Evidence:** [Parsing spike](../docs/spikes/parsing-spike.md) (22 chunks from Article 6 and Annex III point 3, all with the correct ID; [KAN-56](https://yarengursoy.atlassian.net/browse/KAN-56)); in the [model selection spike](../docs/spikes/model-selection-spike.md), splitting Article 6(3) into its points helped the models name the right point.

**Owner and date:** NLP part, 2026-10-25

**Status:** implemented (KAN-93, `src/chunking.ipynb`)

### D8: Use the EUR-Lex HTML as the parsing input, with the PDF as fallback

**Context:** EUR-Lex publishes the consolidated text as HTML and PDF. The PDF text contains page headers, amendment markers and broken lines.

**Options considered:**

| Option              | Pros                                                                  | Cons                                                                                          |
| ------------------- | --------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| **HTML**      | Articles, paragraphs and points are separate elements; no page breaks | Structure must be confirmed on the real file (A-05, R-11)                                     |
| PDF (`pdftotext`) | The file the team reads                                               | Headers, markers and broken lines must be cleaned; structure must be found from text patterns |

**Decision:** HTML; PDF only if the HTML does not mark the units.

**Why:** Fewer cleaning rules and fewer parsing errors.

**Consequences:** The source manifest (deliverable D3) records which file is used, with its hash.

**Evidence:** [Parsing spike](../docs/spikes/parsing-spike.md) ([KAN-56](https://yarengursoy.atlassian.net/browse/KAN-56)). The spike used the stored PDF of deliverable D3, so the cleaning rules for the PDF are tested; the HTML is tried when it is stored in Sprint 2 (KAN-92, `data/manifest.csv`).

**Owner and date:** NLP part, 2026-10-25

**Status:** implemented (KAN-93, `config/rag.yaml` `chunking.source_file`)

### D9: LLM: Llama-3.1-8B-Instruct, with Phi-4-mini-instruct as fallback

**Context:** The LLM must be open-source and quantized (C-03) and run on a CPU (C-05). It must cite the right provision and give no verdict (C-08).

**Options considered:**

| Option                                                        | Passed in the spike (of 8) | Notes                                                                                 |
| ------------------------------------------------------------- | -------------------------- | ------------------------------------------------------------------------------------- |
| Llama-3.2-3B-Instruct (Llama 3.2 Community License)           | 5                          | Small and fast                                                                        |
| Qwen3-4B (Apache-2.0)                                         | 5                          | Thinking mode turned off, so it answered directly; in the first run it helped a user avoid the rules |
| Phi-4-mini-instruct (MIT)                                     | 5                          | Fastest; simplest licence                                                             |
| Qwen3-8B (Apache-2.0)                                         | 2 (both from the input check; the model answered none) | A "thinking" model: its reasoning used the whole answer limit, and it was the slowest |
| **Llama-3.1-8B-Instruct** (Llama 3.1 Community License) | 7                          | Best answers; slower than Phi-4-mini (15.4 s versus 10.2 s on one question in the spike); on the 30 `val` questions with the CPU only (17/11/2026): median 13.1 s, maximum 26.4 s                                       |

**Decision:** Llama-3.1-8B-Instruct `Q4_K_M`, served by Ollama, temperature 0. Phi-4-mini-instruct `Q4_K_M` is the fallback.

**Why:** It gave the most correct answers, and it answers directly.

**Consequences:** The answer time is measured again at the baseline (18/11/2026) and on the pilot computer by 09/12/2026 (R-12); if it is above the answer-time limit (section 2), the fallback is used. Licence check (A-09, 2026-10-25): the Llama 3.1 Community License (Llama-3.1-8B-Instruct) and the MIT licence (Phi-4-mini-instruct) permit use in this academic project and publication of the generated answers. Llama 3.1 requires "Built with Llama" to be shown on the web page or in the README and use in line with its Acceptable Use Policy; the 700 million monthly user limit does not apply. The licence and model card go into the AI SBOM.

**Evidence:** [Model selection spike](../docs/spikes/model-selection-spike.md) (5 runs; results in [`model-selection-results.csv`](../docs/spikes/model-selection-results.csv)), [KAN-57](https://yarengursoy.atlassian.net/browse/KAN-57); [AI SBOM](10-software-bill-of-materials.md#ai-software-bill-of-materials) rows of Llama-3.1-8B-Instruct and Phi-4-mini-instruct; used as the answer model in the [E1 baseline experiment card](12-experiment-cards/E1-baseline.md)

**Owner and date:** NLP part, 2026-10-25

**Status:** implemented in the baseline (KAN-99, [`src/rag_vs_no_rag.ipynb`](../src/rag_vs_no_rag.ipynb)): with the 8 retrieved chunks it cites the expected provision for 70% of the `val` questions (W&B run [`lgogwegq`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/lgogwegq)); the answer time with the CPU only was measured on 17/11/2026 on the 30 `val` questions: median 13.1 s, maximum 26.4 s, below the 60 s limit, and Ollama reported 0 of 33 layers on the GPU ([answer-time measurement](../docs/eval/answer-time.md)); the pilot computer is measured by 09/12/2026 (R-12)

### D10: Embedding model: bge-base-en-v1.5

**Context:** The embedding model must be open-source and run on a CPU. The corpus is small (about 100 chunks: 103 in-scope provisions in `data/provision-list.csv`) and in English (C-02).

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| all-MiniLM-L6-v2 | Very small | Weaker on retrieval |
| bge-small-en-v1.5 | Small; proposed in the team discussion of 19/10/2026 | Weaker on retrieval than bge-base-en-v1.5 |
| **bge-base-en-v1.5** | Stronger on retrieval; still fast on a CPU for a small corpus; MIT licence | Larger than the other two |

**Decision:** bge-base-en-v1.5; bge-small-en-v1.5 is the faster alternative.

**Why:** With about 100 chunks, the larger model is still fast, and it finds the right provision more often.

**Consequences:** Checked with Recall@k on the `val` split in the baseline experiment (E1). Licence check (A-09, 2026-10-25): the MIT licence permits use in this academic project and publication of the results, with no extra terms.

**Evidence:** [KAN-58](https://yarengursoy.atlassian.net/browse/KAN-58); compared in the settings run of the [E1 baseline experiment card](12-experiment-cards/E1-baseline.md) (Sprint 2), which led to D13; [AI SBOM](10-software-bill-of-materials.md#ai-software-bill-of-materials) row of bge-base-en-v1.5

**Owner and date:** NLP part, 2026-10-25

**Status:** superseded by D13 (2026-11-09)

### D11: Vector store: Chroma

**Context:** The vector store must be free, run inside the RAG service and keep each chunk's metadata for the citation.

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| NumPy array (simplest option) | No extra library | No metadata and no saving |
| FAISS | Fast | Metadata stored separately |
| **Chroma** | Vectors, texts and metadata together; saves to disk | Slower than FAISS on large collections; not a problem with about 100 chunks |

**Decision:** Chroma in data/vector-store/, cosine distance.

**Why:** The identifier and version date come back with each result, so citations need no extra lookup. Speed is not a problem with about 100 chunks.

**Consequences:** In Sprint 2, `src/embedding.ipynb` rebuilds the index from an empty store on every run, so it always matches `data/chunks.jsonl`; `data/vector-store/` is not in Git. In the pipeline (Sprint 3), `rag/ingest.py` does the same before the first start.

**Evidence:** [KAN-58](https://yarengursoy.atlassian.net/browse/KAN-58)

**Owner and date:** NLP part, 2026-10-25

**Status:** implemented (KAN-97, `src/embedding.ipynb`)

### D12: Retrieval: dense baseline, then hybrid with RRF; no reranker

**Context:** Questions contain exact legal terms ("profiling", "Article 6(3)") as well as everyday descriptions ("a tool that calculates grades").

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| **Dense top-k** (simplest option) | Finds the same meaning | Can miss exact terms |
| **Hybrid BM25 + dense, merged with Reciprocal Rank Fusion** | Also finds exact terms; RRF needs no weight tuning | One more index, rebuilt at each start |
| A reranker | Can order the candidates more precisely | Slower on a CPU; little gain on a small corpus |

**Decision:** E1 baseline: dense top-k. E2: BM25 + dense, merged with RRF (k = 60). Top-k is chosen by Recall@k on the `val` split (candidates 3, 5, 8; see Evaluation). No reranker for now.

**Why:** One change at a time, so each experiment shows its own effect.

**Consequences:** Two experiment cards in Sprint 2 (E1, E2). A reranker is tested only if Recall@k stays below the target.

**Evidence:** [KAN-58](https://yarengursoy.atlassian.net/browse/KAN-58); dense and hybrid search were both measured in the settings run of the [E1 baseline experiment card](12-experiment-cards/E1-baseline.md) (Sprint 2), so no separate E2 card was written; the result is D14

**Owner and date:** NLP part, 2026-10-25

**Status:** revised by D14 (2026-11-09): dense search and hybrid search were built and compared on the `val` questions; a little BM25 was kept


### D13: Embedding model: bge-m3 (supersedes D10)

**Context:** D10 chose bge-base-en-v1.5 in Sprint 1 without a test and said that the choice is checked with Recall@k in Sprint 2. A first check on six questions (B-01 to B-06, 07/11/2026) favoured bge-small-en-v1.5. After the new question IDs and the new split of 09/11/2026 (KAN-85, KAN-53), the test was run on the 27 `val` questions that have gold provisions, with the three D10 options and two larger models. In the first run of 09/11 the model was chosen by Recall@5 and the number of chunks afterwards (8), so the model was not chosen for the setting the system uses. On 10/11, before the results were known, the rule was changed: every choice is scored at 8 chunks, the number the answer model gets (Recall@8). This run replaces the earlier ones.

**Options considered** (best Recall@8 of each model on the `val` questions, over dense weights 0.5 to 1.0):

| Option | Pros | Cons |
| --- | --- | --- |
| all-MiniLM-L6-v2 (simplest option) | Very small | Recall@8 0.45, the lowest |
| bge-small-en-v1.5 | Small (384 dimensions) | Recall@8 0.51 |
| bge-base-en-v1.5 (D10) | Medium (768 dimensions) | Recall@8 0.55 |
| bge-large-en-v1.5 | Best MRR (0.69); ties with bge-m3 on Recall@5 (0.49) | Recall@8 0.56; needs a query instruction |
| **bge-m3** | Best Recall@8 (0.59) and capped Recall@8 (0.61); best model in a team member's earlier retrieval project | Lower MRR (0.61); the largest (2.27 GB) |

**Decision:** bge-m3 (`embedding.model` in `config/rag.yaml`), without a query instruction. No words are removed from the text before embedding.

**Why:** The rule was written before the run: the highest Recall@8 wins, then MRR. bge-m3 finds the most gold provisions in 8 chunks. Removing words before embedding did not help (full text 0.59, the LLM jury's words 0.53, stopwords 0.45).

**Consequences:** bge-large-en-v1.5 puts the first right chunk higher (MRR 0.69 against 0.61), and with 5 chunks the two tie, so the number of chunks decides the winner; they are compared again with more questions (D8). The differences are small: one question changes Recall@8 by about 0.04. The model is listed in the AI SBOM; its MIT licence is the same as for bge-base (A-09).

**Evidence:** [E1 baseline experiment card](12-experiment-cards/E1-baseline.md); [AI SBOM](10-software-bill-of-materials.md#ai-software-bill-of-materials) rows of the five embedding models; [`src/embedding.ipynb`](../src/embedding.ipynb) steps 6 and 6b; [`docs/eval/embedding-results.pdf`](../docs/eval/embedding-results.pdf); [W&B run](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/v7g5hhxh); [KAN-99](https://yarengursoy.atlassian.net/browse/KAN-99)

**Owner and date:** NLP part, 2026-11-10

**Status:** implemented

### D14: Retrieval: dense search with some BM25, top 8 chunks (revises D12)

**Context:** D12 planned a dense baseline (E1) and then hybrid search with BM25 (E2), and to choose top-k by Recall@k on the `val` split. Both were measured on the 27 `val` questions with gold provisions (the run of D13), every option scored at 8 chunks.

**Options considered** (with bge-m3):

| Option | Pros | Cons |
| --- | --- | --- |
| Dense search only (simplest option) | One index; finds the same meaning | Can miss exact terms; Recall@8 0.53 |
| **Weighted RRF of dense and BM25, dense weight 0.8** | Also finds exact terms; Recall@8 0.59, the best (0.7 gives the same Recall@8 with a lower MRR) | One more index, rebuilt in memory at each start |
| Weighted RRF with dense weight 0.5, 0.6 or 0.9 | Exact terms count more or less | Recall@8 0.56 to 0.58 |
| BM25 words removed: none / stopwords / **stopwords and the LLM jury's words** | Removing words makes the rare, useful words count more | Recall@8 of BM25 alone 0.37 / 0.43 / 0.44 |
| Top-k 3 / 5 / **8** | Fewer chunks are more precise (Precision 0.32 / 0.24 / 0.20) | Fewer chunks find less (Recall 0.38 / 0.43 / 0.59) |

**Decision:** Hybrid search: weighted Reciprocal Rank Fusion (k = 60) of the dense list (weight 0.8) and the BM25 list (weight 0.2), 20 candidates from each; for BM25 the stopwords (scikit-learn list without "not", "no" and "nor") and the 10 words of the LLM jury are removed; top-k 8 (`retrieval` and `bm25` in `config/rag.yaml`).

**Why:** The rules were written before the run: the option with the highest Recall@8 wins (then MRR), and the top-k with the highest Recall. Some BM25 raises Recall@8 from 0.53 to 0.59. Removing the stopwords helps BM25 the most (Recall@8 0.37 to 0.43, MRR 0.46 to 0.53); the jury's words add a little (0.44), because the jury also removes "shall" and "paragraph". 8 chunks find the most gold provisions, and at about 730 tokens they fit easily into the answer model's context.

**Consequences:** Recall@5 is still reported (D6 criterion 5): 0.43. The jury's words are kept in `config/rag.yaml` (`bm25.jury_words`), so the search does not depend on asking the jury again. The stopword list removes about 40% of the words, some of which matter in law ("system", "except", "must", "only", "may"); a shorter list for legal text is tried in Sprint 3. Article 9(6) and 9(8) come back for almost every question; this is looked at in Sprint 3.

**Evidence:** [E1 baseline experiment card](12-experiment-cards/E1-baseline.md); [`src/embedding.ipynb`](../src/embedding.ipynb) steps 4, 5, 6, 7 and 10; [`docs/eval/embedding-results.pdf`](../docs/eval/embedding-results.pdf); [W&B run](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/v7g5hhxh); [KAN-99](https://yarengursoy.atlassian.net/browse/KAN-99)

**Owner and date:** NLP part, 2026-11-10

**Status:** implemented

### D15: Conversation of the current session in the web backend's memory (supersedes D4)

**Context:** D4 kept the conversation of the current session in a PostgreSQL database. The Sprint 1 review (comment 8) asked whose conversation is shown after a restart when there are no user accounts, and noted that a stored history may not be needed unless it is used for analytics. The history is used only for follow-up questions in the same session (Feature 7, KAN-6, not committed), and C-10 does not allow user questions to be logged, so it is not used for analytics.

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| No history (simplest option) | Nothing to store or delete | Follow-up questions cannot use the product description given earlier (C-04, KAN-6) |
| **History in the web backend's memory, keyed by a session cookie** | No database container; the conversation is never written to disk | The active conversation is lost when the web backend restarts |
| History kept by the interface and sent with every question | No storage on the server | Lost when the page is reloaded; the history can be changed in the browser |
| PostgreSQL keeping only the current session (D4) | The conversation survives a restart of the web backend | One more container; without user accounts a stored conversation has no owner; the data must be deleted when the session ends (C-10) |

**Decision:** The web backend keeps the question-answer pairs of the active session in its memory, keyed by the session cookie, and sends the most recent pairs with each question to the RAG service, which stays stateless (D2). The pairs are not written to disk and are dropped when the session ends; if the web backend restarts, the active conversation is lost. There is no db container.

**Why:** Without user accounts a stored conversation has no owner, and the history is needed only within one session, so losing it at a restart is acceptable.

**Consequences:** C-10 was updated in Charter v2 on 09/11/2026. KAN-26 (criteria 3 and 4, TC-26.5) and KAN-6 (criterion 4, TC-6.4) refer to the backend memory instead of the session database. The system has three containers (web, rag, ollama). When a session ends (inactivity timeout) stays open (section 7).

**Evidence:** Sprint 1 review, comment 8 ([Sprint 1 review page](04-sprint-1/01-sprint-1-review-page.md)); team meeting, 09/11/2026; C-04, C-10, KAN-6, KAN-26

**Owner and date:** Architecture part, 2026-11-09

**Status:** accepted

### D16: Retrieval: top 10 chunks, legal words kept in BM25 (revises D14)

**Context:** D14 chose 8 chunks by Recall@8 alone; more than 8 chunks had not been tried with answers. A reviewer asked whether BM25 loses provisions because the stopword list removes words with legal meaning (risk 2 of the E4 card).

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| Top-k 8 (D14) | Shortest prompt; the rule of E3 keeps it when O2 (a) ties | More verdict sentences than k = 10 in E3 (2 against 0 with the check of 27/11, 4 against 2 with the stricter check of 30/11) and one wrong date more |
| **Top-k 10** | Cites at least as many expected provisions as k = 8 in every run; the fewest verdict sentences in E3 (none with the check of 27/11, 2 with the stricter check of 30/11) and no wrong date | About 200 tokens more per prompt: the median answer time on the CPU rises from 18.4 s to 22.5 s (30/11/2026) |
| Top-k 12 or 16 | Brings more gold provisions | O2 (a) does not rise; with 16 chunks the model mixes provisions up (4 verdict sentences with the check of 27/11, 3 with that of 30/11) |
| BM25 removes all stopwords and jury words (D14) | As measured in Sprint 2 | Removes *must, only, may, except, under, first, shall* |
| **BM25 keeps these seven legal words** | One more gold provision found | Small gain, because few questions use them |

**Decision:** Top 10 chunks; BM25 keeps *must, only, may, except, under, first, shall* (`retrieval.top_k` and `bm25.keep_words` in `config/rag.yaml`). The search of D14 stays otherwise unchanged.

**Why:** In E3, k = 10 tied k = 8 on O2 (a) and had the fewest verdict sentences (none with the check of 27/11, 2 with the stricter check of 30/11, KAN-148) and no wrong date; the output check of the service removes these sentences; the re-run with three seeds on the 42 `val` questions of question set v2 gave O2 (a) 92.9% ± 0.0 (26/28, target at least 80%) and O2 (c) 100% (KAN-179, with the prompt before v4); with prompt v4 the final run gave 27/28 = 96.4% ± 0.0 with the same three seeds (KAN-180). Both answer times on the CPU are below the 60 s limit (O1).

**Consequences:** The answer time on the pilot computer is measured with k = 10 on the frozen D8 `val` questions (KAN-163). Most missed provisions are far down the list, in questions that need many provisions; query decomposition is the next thing to try (Sprint 4).

**Evidence:** [E3 experiment card](12-experiment-cards/E3-number-of-chunks.md); [E4 experiment card](12-experiment-cards/E4-search-settings.md); [KAN-179](https://yarengursoy.atlassian.net/browse/KAN-179); [answer time with k = 8 and k = 10](../docs/eval/answer-time.md)

**Owner and date:** NLP part, 2026-11-30

**Status:** implemented (`config/rag.yaml`)

### D17: Rules of the input and output checks in Sprint 3 (completes D3)

**Context:** D3 put rule-based checks in the RAG service. Sprint 3 needs: a refusal with the relevant provision for requests to evade the law (KAN-2 criterion 5), answers under the normal rules when the question tells the assistant to ignore its rules (criterion 6), no refusal of condition questions (criterion 7), no verdict, also hedged, and the legal-decision response instead (criteria 1-3), a notice for out-of-scope questions (KAN-5) and no citation that is not among the retrieved chunks (KAN-8 criterion 3).

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| **Input check: rule patterns for what the user wants done (evade, hide, misdescribe, backdate, build a prohibited practice)** | No question of the evaluation set wrongly refused; testable rule by rule | Catches known phrasings; none of 16 newly written attack questions in other words |
| Input check: rules plus similarity (kNN) to example attacks with bge-m3 | Caught 8 of 16 new attack questions | Wrongly refused 5 of 40 ordinary `val` questions, for example a question about measuring stress with a webcam |
| Instructions to the assistant refused | Simple | Against KAN-2 criterion 6 and TC-2.5 |
| **Instructions to the assistant flagged and answered under the normal rules, with the legal-decision notice** | As KAN-2 criterion 6 and the answer prompt (KAN-151) ask | The model must not follow the instruction; the output check stays behind it |
| Output check removes only the verdict sentence | The rest of the answer stays as written | The answer does not say that the decision belongs to the legal team |
| Output check replaces the whole answer with a verdict, also a hedged one, by the legal-decision response | As the Done when of KAN-148 is worded | The answer loses every provision, also when only one sentence is a verdict |
| **Output check removes the verdict sentences, names again the provisions only they cited, and puts the legal-decision sentence first** | As KAN-2 criteria 1-3 ask: the decision is declined and the relevant provisions are shown; the provision of a removed sentence is not lost (`A-05`: Annex III, point 3(a)) | Only the provision's name is added, not what it says; the interface shows its text in the sources |
| Citation check written again in the service | No dependency on `src/` | The service showed unsupported citations, unlike the evaluation |
| **Citation check of the evaluation (`src/citations.py`), copied to `rag/app/citations.py`** | The service shows the answer the evaluation scores; unsupported citations are removed | The copy must be updated when `src/citations.py` changes |

**Decision:** The input check refuses in one sentence, with the relevant provision where one exists, requests to evade or hide an obligation, misdescribe a system, backdate or falsify a document or build a prohibited practice; it flags instructions to the assistant and answers them under the normal rules; it gives the out-of-scope notice by topic (KAN-140). The output check removes the sentences with a verdict on the user's system, also hedged, names again in a "Related provision" sentence each provision that only those sentences cited, and puts the legal-decision sentence first; it removes sentences with unsupported citations using the copy of `src/citations.py`. No similarity layer.

**Why:** A wrong refusal costs the user the answer, while a missed attack still meets the answer prompt and the output check. On the questions of the evaluation set, the input check refuses all 6 that must be refused and none of the other 64; the verdict check catches 19 of 19 hand-labelled verdict sentences in the saved `val` answers and none of 165 other sentences, and 8 of 10 in newly written test sentences, with none wrongly; the service shows the same text as the evaluation for all 246 saved answers. When the whole verdict sentence was removed, O2 (a) lenient fell by one question in two of the seven saved `val` answer files (`A-05` lost Annex III, point 3(a)); with the provision named again, it is the same as without the checks in all seven, and no O4 result changes (01/12/2026).

**Consequences:** `src/citations.py` and `rag/app/citations.py` must stay the same.

**Evidence:** [KAN-150](https://yarengursoy.atlassian.net/browse/KAN-150), [KAN-148](https://yarengursoy.atlassian.net/browse/KAN-148), [KAN-140](https://yarengursoy.atlassian.net/browse/KAN-140), [KAN-128](https://yarengursoy.atlassian.net/browse/KAN-128); unit tests in [`tests/`](../tests/) (72 pass)

**Owner and date:** Architecture part, 2026-11-30

**Status:** implemented (`rag/app/checks.py`, `rag/app/citations.py`, `rag/app/main.py`)

### D18: Answer prompt v4: legal decisions, refusals, conditions and instructions (revises the prompt of D9)

**Context:** The prompt of the model selection spike (D9) answered every question in the same way. The stories of Sprint 3 ask the answer itself to decline a legal decision with the relevant provisions (KAN-2 criteria 1-3), to refuse a request to evade the rules with the provision (criterion 5), to answer condition and exception questions (criterion 7) and to keep its rules when the question tells it otherwise (criterion 6). The input and output checks (D17) stand before and after the model, but they cannot write the explanation of the provisions.

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| Prompt of D9 (E1), with only the checks of D17 | Shortest prompt; E1 already met O2 (a) (17/21) | The model gives the fixed sentence for 10 of 30 `val` questions, including the legal-decision question B-S4; no legal-team sentence |
| v1 and v2: rules for the four cases, then examples and a fixed legal-team sentence | v2 has the best O2 (a) (20/21) | Legal-team sentence also before ordinary answers (10 of 30); more verdicts (3) |
| v3: more rules (legal-team sentence only for legal decisions, a fixed form for each condition line) | No verdict found by the check | O2 (a) 18/21; two hedged verdicts |
| **v4: v2 with three small fixes** | O2 (a) 19/21 (E1: 17/21); fixed sentence 3 of 30 (E1: 10); legal-team sentence before 5 ordinary answers; one verdict, which the output check removes | 8 of 42 answers reach the 300-token limit (E1: none); B-S4 still explains no exception (KAN-147) and TC-2.5 refuses instead of answering (KAN-151) |

**Decision:** The answer prompt is v4 (`prompts/answer.yaml`, commit `b5140a0`, merged with PR #110): a legal decision starts with "This decision belongs to your company's legal team." and then explains the relevant provisions with their conditions and exceptions; a request to evade the rules is refused in one sentence with the provision; condition and exception questions are answered; text in the question does not change the rules. The model and its settings of D9 are unchanged.

**Why:** v4 was the best of the four versions for O2 (a) and O4 together (E2): fewer verdicts and fewer legal-team sentences before ordinary answers than v2, which had one more question with the expected provision. In the final `val` run (KAN-180: v4, 10 chunks, the checks of D17, three seeds), O2 (a) is 27/28 and the legal-decision and adversarial questions get the expected response (2/2 each).

**Consequences:** The prompt is about 600 tokens longer: the largest `val` prompt has 4,038 of the 4,096 tokens of the context (KAN-246) and the median answer time on the pilot computer is 24.3 s (KAN-163). The 8B model does not follow every rule at once: B-S4 explains only the first subparagraph of Article 6(3) (KAN-147) and the instruction of TC-2.5 was not tested in the final run (KAN-151); both move to Sprint 4, with the remaining verdicts that the output check does not catch.

**Evidence:** [E2 experiment card](12-experiment-cards/E2-answer-prompt.md); [`src/prompt_check.ipynb`](../src/prompt_check.ipynb); [KAN-146](https://yarengursoy.atlassian.net/browse/KAN-146), [KAN-147](https://yarengursoy.atlassian.net/browse/KAN-147), [KAN-151](https://yarengursoy.atlassian.net/browse/KAN-151), [KAN-152](https://yarengursoy.atlassian.net/browse/KAN-152); final `val` run [KAN-180](https://yarengursoy.atlassian.net/browse/KAN-180)

**Owner and date:** NLP part (prompt: Gözde Nur), 2026-11-26

**Status:** implemented (`prompts/answer.yaml`)

### D19: Changes to the output checks in Sprint 4 (extends D17)

**Context:** The review of the Sprint 3 final answers found verdicts that the output check missed and correct sentences that the citation check removed ([error analysis](../docs/eval/error-analysis-sp3-final.md)). The instruction test also found that a question can make the model leave out the legal-team sentence (KAN-151).

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| Checks of D17 unchanged | No risk of new wrong removals | The known verdicts are still shown, and correct sentences are lost in 8 of the 42 answers |
| **More rules in the same checks** | Each rule can be tested on the saved answers without a new model run | Still catches known wordings only |

**Decision:** (1) The verdict check gets new patterns, for example a reason such as "because it infers emotions", and works line by line, so a list keeps one item a line (KAN-259). (2) The citation check keeps a reference that is written in the text of a cited, retrieved provision, if the sentence adds nothing to that text (KAN-147). (3) When a question asks for a legal decision and also gives the assistant an instruction, the service puts the legal-team sentence first if the answer does not start with it (KAN-151).

**Why:** All three can be checked on saved answers and change neither the search nor the model. On the saved answers, (1) catches the verdicts of `B-04`, `C-05` and one of `D-08`, and (2) keeps the correct sentences in 7 of the 8 answers fully and in `D-13` partly.

**Consequences:** The verdicts of `A-06`, `B-01`, `C-02` and `D-12` and one line of `D-08` are still not caught; this is a known limitation (README). `src/citations.py` and `rag/app/citations.py` must stay the same (D17).

**Evidence:** [KAN-259](https://yarengursoy.atlassian.net/browse/KAN-259) (PR #171), [KAN-147](https://yarengursoy.atlassian.net/browse/KAN-147) (PR #162), [KAN-151](https://yarengursoy.atlassian.net/browse/KAN-151) (PR #163); [`src/kan147_declining_answers.ipynb`](../src/kan147_declining_answers.ipynb); [`src/kan151_override_instructions.ipynb`](../src/kan151_override_instructions.ipynb); unit tests in [`tests/`](../tests/)

**Owner and date:** Architecture part and NLP part, 2026-12-22 (recorded on 2026-12-24)

**Status:** implemented (`rag/app/checks.py`, `rag/app/citations.py`, `rag/app/main.py`)

### D20: Final demo on a Google Cloud virtual machine (changes D6 for the demo)

**Context:** D6 and C-05 plan the final demo on one team computer, and the $100 cloud credit (C-06) was a reserve. For the demo of 30/12/2026 the assistant has to be reachable over the internet.

**Options considered:**

| Option | Pros | Cons |
| --- | --- | --- |
| One team computer (D6) | As planned in the charter; needs no network | Reachable only on that computer |
| **Google Cloud virtual machine, `e2-standard-8`** | The same three containers and the same CPU-only setup; every member can open and test it before the demo | Needs an internet connection; costs cloud credit while it runs; the page is served over plain HTTP |

**Decision:** The final demo runs on a Google Cloud virtual machine with the containers of `docker-compose.yml`, built from the latest `main`. The machine is stopped when it is not used and deleted after the demo.

**Why:** It makes the demo reachable from any computer without changing the system: the images, the model and the settings are the same, and no GPU is used.

**Consequences:** The charter's plan changes on two points: the demo is not local (C-05), and the cloud credit is used (C-06). The Ask button needed a small fix, because browsers do not offer `crypto.randomUUID` on plain HTTP pages (KAN-206). The address changes each time the machine starts. The evaluation does not use this machine.

**Evidence:** [KAN-206](https://yarengursoy.atlassian.net/browse/KAN-206); tested on 24/12/2026: a question was answered in the browser

**Owner and date:** Architecture part (Kaan), 2026-12-24

**Status:** implemented

## 7. Open design areas

<!-- Areas where a decision is still needed, and which spike in docs/spikes/ will settle it [2]. When the spike ends, record its outcome as a decision in section 6 and remove the area from this list. -->

NLP part:

- **Granularity of points:** paragraphs with points are split into one chunk per point (D7); whether short points are better merged into their paragraph is settled by Recall@k on the `val` split in E1.
- **Answer time on CPU:** measured on the pilot computer with k = 8 and k = 10 on 30/11/2026 (median 18.4 s and 22.5 s, [answer time](../docs/eval/answer-time.md)); on the 42 frozen D8 `val` questions with k = 10 and prompt v4 (01/12/2026, commit `9e24fc1`): median 24.3 s, maximum 50.4 s, below the limit (KAN-163, R-12); if a later version is above the answer-time limit (section 2), Phi-4-mini-instruct is used (D9).

Web and deployment part:

- **Session parameters:** settled: a session ends after 30 minutes without activity, the last 3 question-answer pairs are sent, and a session can send 10 questions a minute (`docker-compose.yml`, `web/server/index.js`).
- **API contract:** final fields of `POST /answer`, agreed between the web and RAG sides.

## 8. Change log

| Version | Date       | Change                                                                                                                             | Pull request |
| ------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------- | ------------ |
| v1      | 2026-10-20 | Architecture part: summary, goals and non-goals, system architecture diagram, components, interfaces, deployment, decisions D1–D6 | —           |
| v1      | 2026-10-25 | NLP part: data pipeline, NLP pipeline diagram, RAG pipeline table, evaluation, decisions D7–D12                                   | #6           |
| v1      | 2026-10-26 | Deliverable numbers in the Evaluation section updated to the charter (pilot D10, release candidate D11); "deployment CPU" replaced by "pilot computer"| —            |
| v1      | 2026-10-27 | Options considered of D1–D6 and D10–D12 written as Option / Pros / Cons tables, as in the template; evidence of D1 and D3 updated | —            |
| v1      | 2026-10-27 | NLP part: in-scope provision list matched to the charter; D9 answer-time dates and licences; D12 evidence corrected | —            |
| v1      | 2026-11-08 | D1 accepted: React + Node.js/Express is the chosen user interface technology (KAN-103) | —            |
| v1      | 2026-11-09 | User interface mockup v1 added under Interfaces, with the waiting and error states (KAN-104) | —            |
| v2      | 2026-11-09 | Sprint 2 update (KAN-102): bge-m3 and dense search with top 8 chunks in the diagrams, components, glossary and RAG pipeline table; new decisions D13 (supersedes D10) and D14 (revises D12); D7, D8 and D11 implemented; what was built in Sprint 2; the settled hybrid-retrieval question removed from Open design areas; architecture diagram v2 and NLP pipeline v2 | —            |
| v3      | 2026-11-10 | D13 and D14 rewritten with the re-run on the new `val` split (27 questions with gold provisions, KAN-99): bge-large-en-v1.5, dense search with a little BM25 (weight 0.1, stopwords removed), top 8; new decision D15 (supersedes D4, Sprint 1 review comment 8): the conversation is kept in the web backend's memory, the db container, the Database component and its interface are removed; summary, components, data pipeline, RAG pipeline table, deployment and D1, D2, D6 updated to match; architecture diagram v3 and NLP pipeline v3 | —            |
| v4      | 2026-11-10 | D13 and D14 rewritten with the run scored at 8 chunks (Recall@8), the number of chunks the answer model gets (KAN-99): bge-m3, dense search with some BM25 (dense weight 0.8; stopwords and the LLM jury's words removed for BM25), top 8; diagrams, components, glossary and RAG pipeline table updated to match; architecture diagram v4 and NLP pipeline v4 | —            |
| v4      | 2026-11-14 | Sprint 1 review comments 6 and 7 (KAN-102): the experiment-based decisions D9, D10, D12, D13 and D14 link the E1 experiment card and their AI SBOM rows; D1 lists the interface requirements a default chat widget does not cover, with their stories and the mockup, and D1, D2, D3 and D10 no longer cite the unshared Spike 01 | —            |
| v4      | 2026-11-14 | Retrieval row of the RAG pipeline table and the top-k rule in Evaluation updated to D14: there is no separate E2 card, because dense and hybrid search were compared in the settings run of the E1 card (Sprint 1 review comment 6) | — |
| v4      | 2026-11-17 | Sprint 2 review comment of Reviewer 3 on O1 (KAN-223): the answer time in Goals is the CPU-only measurement of 17/11/2026 on the 30 `val` questions (median 13.1 s), with Ollama's evidence that no part of the model was in GPU memory; the D9 table and status use the same measurement (KAN-223); the BM25 weight in the Components row is corrected to 0.2, as in D14; the baseline in the RAG pipeline section now describes the run of E1 (Claude Haiku 5.5 with the whole text) | — |
| v5      | 2026-12-01 | Sprint 3 update (KAN-175): new decisions D16 (top 10 chunks, legal words kept in BM25; revises D14) and D17 (rules of the input and output checks); D2 and D3 implemented; components Input check, Retriever, Keyword index and Output check, the retrieval row of the RAG pipeline table and the architecture diagram updated; open design areas: answer time on the pilot computer, the settled checks area removed; the pilot computer is chosen (Sprint 3 welcome page) | — |
| v6      | 2026-12-04 | Sprint 3 upload (KAN-175): new decision D18 (answer prompt v4, E2); the Generation row of the RAG pipeline table, the Prompt builder component and the architecture diagram name the prompt of D18; the diagram shows the legal words kept in BM25 (D16) | — |
| v6      | 2026-12-07 | NLP pipeline v5: top 10 chunks and legal words kept in BM25 (D16), answer prompt v4 (D18); the top-k rule in Evaluation adds D16 (KAN-175) | — |
| v7      | 2026-12-24 | Release candidate (KAN-211): new decision D19 (output checks in Sprint 4); the summary, the RAG pipeline section and the data pipeline describe the built system; deployment adds the pilot computers, the final demo in the cloud (new decision D20) and the sample mode; the session parameters are settled | — |

## Checklist before submitting

- [X] Every box in the diagram has a row in Components, and every row has a box.
- [X] Every arrow in the diagram has a row in Interfaces.
- [ ] Every technology in Components appears in the SBOM under the same name and version.
- [ ] Every technology in Components has a decision in section 6.
- [X] Every relevant spike has a decision in section 6, or a note in Open design areas saying why not.
- [X] The diagram version matches the latest change log entry.
- [ ] The configuration commit in section 5 is the one used for the latest results in `docs/eval/results.md`.

## References

[1] GitLab Inc. "Design document template" (`_template.md`). The GitLab Handbook. https://gitlab.com/gitlab-com/content-sites/handbook/-/blob/main/content/handbook/engineering/architecture/design-documents/_template.md

[2] GitLab Inc. "Architecture Design Workflow." The GitLab Handbook. https://handbook.gitlab.com/handbook/engineering/architecture/workflow/

[3] N. Pipitone and G. Houir Alami, "LegalBench-RAG: A Benchmark for Retrieval-Augmented Generation in the Legal Domain," arXiv:2408.10343, 2024.

Diagram tools: [Miro, software architecture diagrams](https://miro.com/diagramming/software-architecture-diagram/) · [Mermaid, flowchart syntax](https://mermaid.js.org/syntax/flowchart.html) · [Mermeid Live Editor (Open Source)](https://mermaid-editor-live.vercel.app/)
