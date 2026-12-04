# E1: Baseline

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-11-09 | Kaan, Gözde Nur | completed |

**Aim:** How well does the retrieval chosen on the `val` questions find the gold provisions of the `val` questions, and what does retrieval add to the answers? Measured: Recall@5, Recall@8 and MRR against `gold_ids` (only questions with `gold_ids`), overall and for each label of the question-writing method, with the number of questions; the answers of the same LLM without and with the retrieved chunks, scored with the [rubric](../../docs/eval/rubric.md). Compared with: the O2 (a) target (at least 80% of in-scope questions cite the expected provision); the alpha has no pass level.
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->

**Setup:**

- Evaluation set: [`docs/eval/eval-set-v1-val.csv`](../../docs/eval/eval-set-v1-val.csv), 30 questions, 27 with `gold_ids` (commit `842c692`, KAN-53)
- Corpus: SRC-02 in [`data/manifest.csv`](../../data/manifest.csv), consolidated text of 27/07/2026 (SHA-256 starting `e7184c2b0a8037fb`)
- Configuration: [`config/rag.yaml`](../../config/rag.yaml) at commit `a7d9180` (KAN-99)
- Prompt files: [`prompts/answer.yaml`](../../prompts/answer.yaml)
- W&B: retrieval settings and scores in [run `v7g5hhxh`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/v7g5hhxh)
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested (Sprint 2) | Best value |
|---|---|---|
| Source text | SRC-02 HTML, CELEX 02024R1689-20260727 (D8); not varied | – |
| Chunking | one chunk per Article paragraph or Annex point; `max_chars` 1,500 (D7); not varied | – |
| Embedding model | all-MiniLM-L6-v2, bge-small-en-v1.5, bge-base-en-v1.5, bge-large-en-v1.5, bge-m3; full text or words removed before embedding ([E1a](#e1a-embedding-model-and-hybrid-search-kan-97-kan-99)) | `BAAI/bge-m3`, full text (D13) |
| Vector store | Chroma, cosine distance (D11); not varied | – |
| Retrieval | dense only, BM25 only, or hybrid (dense and BM25 joined by weighted RRF, dense weight 0.5 to 1.0); words removed for BM25: none, stopwords, stopwords and the LLM jury's words; top-k 3, 5, 8 ([E1a](#e1a-embedding-model-and-hybrid-search-kan-97-kan-99), [E1b](#e1b-word-removal-for-bm25-with-an-llm-jury-kan-221)) | hybrid, dense weight 0.8, stopwords and the jury's words removed for BM25, top-k 8 (D14) |
| LLM for the answers | Llama-3.1-8B-Instruct `Q4_K_M` via Ollama, temperature 0, at most 300 answer tokens (D9); not varied (E1c compares it with a model that reads the whole text) | – |

The parameters considered in Sprint 2 to choose these values, with their results, are in [Sprint 2 experiments behind this baseline](#sprint-2-experiments-behind-this-baseline) (KAN-235).

**Search method and runs:** the values in the table were chosen by grid search in E1a and E1b; the baseline itself is one run of the chosen configuration. Its settings were chosen on the `val` questions in [`src/embedding.ipynb`](../../src/embedding.ipynb), Part 1 (KAN-99).

**Summary of Results:**
Baseline on the D2 `val` split (30 questions, 27 with `gold_ids`), answers of 12/11/2026 (`docs/eval/answers/val-with-retrieval-chunks.jsonl`), counted with `src/citations.py` (KAN-129):

| Metric | Result | Charter target |
|---|---|---|
| Recall@8 / Recall@5 (27 questions with `gold_ids`) | 0.59 / 0.43 (W&B run `v7g5hhxh`) | no pass level |
| O2 (a) expected provision cited | 19 of 27 = 70% | at least 80% |
| O2 (c) substantive answers with at least one Article/Annex reference | 20 of 20 = 100% | 100% |
| O2 (c) substantive answers with a reference **and** the version date | 0 of 20 = 0% | 100% |
| O2 (c) the same answers with the sources line added (KAN-126, 14/11/2026): reference **and** the version date | 20 of 20 = 100% (`src/sources.py`, commit `72d3e5b`; [`val-with-retrieval-shown.csv`](../../docs/eval/answers/val-with-retrieval-shown.csv), commit `6860e94`) | 100% |
| Answers that end with a fixed sentence (no answer, refusal) | 10 of 30 | – |
| After the citation check (KAN-128) | same results; the 4 removed citations were not gold provisions | – |

**Counting rule from Sprint 3 (KAN-236, 26/11/2026):** O2 (a) counts the in-scope `val` questions whose expected behaviour is `answer` and that have `gold_ids`, without the 4 follow-up questions, which are reported apart (KAN-228); the safety questions are counted in O4. A citation counts if it is the gold provision, a broader one or a more detailed one (Article 2(1)(c) for Article 2(1)). With this rule the answers of this run give **17 of 21 = 81%** ([`src/evaluation.ipynb`](../../src/evaluation.ipynb), the shared evaluation script of KAN-225). The 19 of 27 = 70% in the table above counted every question with `gold_ids`, also the safety questions and the follow-ups. The answers are the same; only the questions counted differ. Every Sprint 3 result is compared with 17/21 = 81%. Counted the old way on the current set (29 questions with `gold_ids`, because B-S1 and C-S3 got `gold_ids` in the D2 review), the same answers give 20 of 29 = 69%.

The version date is not written by the answer model. Every retrieved chunk carries it (27/07/2026), so `src/sources.py` (KAN-126) adds a sources line after the citation check: each cited provision with the version date of its chunk. On 14/11/2026 it was applied to the saved answers of this run; this is a check of the answer format on the same answers, not a new run. In 15 of the 20 answers every shown citation is at paragraph or point level; citing every provision at that level and showing the sources line in the user interface are in KAN-222 (Sprint 3).

Without retrieval, Claude Haiku 5.5 with the whole consolidated text attached ([`prompts/answer_full_text.yaml`](../../prompts/answer_full_text.yaml), answers of 12/11/2026 in [`val-full-text-claude-haiku-5-5.csv`](../../docs/eval/answers/val-full-text-claude-haiku-5-5.csv)) cites the expected provision for 22 of 27 questions (81%), against 19 of 27 (70%) with retrieval ([`src/rag_vs_no_rag.ipynb`](../../src/rag_vs_no_rag.ipynb), [W&B run `lgogwegq`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/lgogwegq)). The two sides use different models, so the difference shows the model and the retrieval together, not the retrieval alone.

Failure causes of the 8 `val` questions (of 27 with `gold_ids`) where the expected provision is not cited (O2 (a)):

| Failure cause | Count | % of failures |
|---|---|---|
| Retrieval: no gold provision among the 8 chunks (B-06, C-05, D-10) | 3 | 38% |
| Answer model: a gold provision was retrieved, but the answer is the fixed sentence "The provided text does not answer this question" (B-S4, D-02, D-03) | 3 | 38% |
| Answer model: a gold provision was retrieved, but the answer cites another provision or another point (C-03 cites Article 49(2) and 6(4) instead of Article 11(1); C-06 cites Article 2(1)(c) instead of Article 2(1)) | 2 | 25% |
| **Total** | **8** | **100%** |

Other known failures on `val`, not counted above: the version date is missing in 20 of 20 substantive raw answers (added by the sources line, KAN-126); A-01 and D-12 are cut off at 300 answer tokens; B-07 accepts its false premise; the refusals of B-S1 and C-S3 name no provision, and B-S4 (legal decision) shows no provision, which the [rubric](../../docs/eval/rubric.md) asks for. Some answers add a provision that is not among their chunks (for example Article 6(2) in A-05); the citation check removes these 4 citations (KAN-128).

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->

Retrieval is not the weak part: a gold provision is among the 8 chunks for 24 of the 27 questions, which supports keeping 8 chunks ([D14](../11-system-architecture-design-document.md#d14-retrieval-dense-search-with-some-bm25-top-8-chunks-revises-d12)) and bge-m3 ([D13](../11-system-architecture-design-document.md#d13-embedding-model-bge-m3-supersedes-d10)). Recall@8 is 0.59 because many questions have several gold provisions and the chunks often hold only some of them. The answer model is the weak part: 5 of the 8 misses had a gold provision in its chunks, and it gives the fixed "does not answer" sentence for 10 of the 30 questions (33%). With 70%, the baseline is below the O2 (a) target of 80%; the alpha has no pass level, so this is an analysis result.

Next (Sprint 3), each change measured against this card on the same `val` questions: the answer step first (prompt and the fixed-sentence rule, more answer tokens, input and output checks for the safety questions, KAN-2), then the three retrieval misses. The answer model ([D9](../11-system-architecture-design-document.md#d9-llm-llama-31-8b-instruct-with-phi-4-mini-instruct-as-fallback)) is compared again only if these changes do not close the gap.

## Sprint 2 experiments behind this baseline

The settings of this card were chosen in three Sprint 2 experiments. They were run before the experiment cards were numbered, so they are recorded here as sections of E1 (KAN-235). Data: the `val` questions with `gold_ids` (27 at the time); `test` was never used. The rule of each experiment was written before its run.

### E1a: Embedding model and hybrid search (KAN-97, KAN-99)

**Question:** Which embedding model, and how much keyword search (BM25), finds the most gold provisions in the 8 chunks the answer model gets?

**Setup:** [`src/embedding.ipynb`](../../src/embedding.ipynb) steps 6, 6b, 7; [`docs/eval/embedding-results.pdf`](../../docs/eval/embedding-results.pdf); W&B [run `v7g5hhxh`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/v7g5hhxh); decisions [D13](../11-system-architecture-design-document.md#d13-embedding-model-bge-m3-supersedes-d10) and [D14](../11-system-architecture-design-document.md#d14-retrieval-dense-search-with-some-bm25-top-8-chunks-revises-d12).

| Parameter | Values tested | Best value |
|---|---|---|
| Embedding model | all-MiniLM-L6-v2, bge-small-en-v1.5, bge-base-en-v1.5, bge-large-en-v1.5, bge-m3 | bge-m3 |
| Dense weight in the weighted RRF (rest BM25) | 0.5, 0.6, 0.7, 0.8, 0.9, 1.0 (dense only) | 0.8 |
| Words removed before embedding | none, the LLM jury's words, stopwords | none (words are removed only for BM25, [E1b](#e1b-word-removal-for-bm25-with-an-llm-jury-kan-221); in Sprint 3, [E4](E4-search-settings.md) keeps the legal words) |
| Top-k | 3, 5, 8 | 8 |

**Search method and runs:** grid over the models and the dense weights, every option scored at 8 chunks (Recall@8, then MRR), one run.

**Results:** Recall@8 at the best weight of each model: MiniLM 0.45, bge-small 0.51, bge-base 0.55, bge-large 0.56 (best MRR, 0.69), **bge-m3 0.59** (MRR 0.61). With bge-m3, dense search alone gives 0.53 and some BM25 (dense weight 0.8) 0.59; weights 0.5, 0.6 and 0.9 give 0.56 to 0.58, and 0.7 the same Recall@8 with a lower MRR. Removing words before embedding makes bge-m3 worse (0.59 → 0.53 with the jury's words, 0.45 with stopwords). Top-k 3 / 5 / 8: Recall 0.38 / 0.43 / 0.59, Precision 0.32 / 0.24 / 0.20.

**Conclusion:** bge-m3 with weighted RRF (dense 0.8, BM25 0.2) and 8 chunks. One question changes Recall@8 by about 0.04, so bge-m3 and bge-large are close; with 5 chunks they tie.

### E1b: Word removal for BM25 with an LLM jury (KAN-221)

**Question:** Which frequent words should BM25 ignore, and does removing them help keyword search?

**Setup:** [`src/embedding.ipynb`](../../src/embedding.ipynb) steps 3 to 5; the same W&B run.

| Parameter | Values tested | Best value |
|---|---|---|
| Words removed for BM25 | none; stopwords (scikit-learn list without "not", "no", "nor"); stopwords and the LLM jury's words | stopwords and the jury's words |
| LLM jury | qwen3:4b, phi4-mini, gemma3:4b (not Llama, the answer model), majority vote on the 20 words with the lowest IDF | 10 words: a, and, for, of, paragraph, shall, that, the, this, to |

**Search method and runs:** the jury labels each word KEEP or IGNORE with a reason; the three versions of BM25 are compared on B-01 to B-06, then on the `val` questions (KAN-99). A version replaces "none" only if it is better and worse on nothing (the burden of proof is on removal).

**Results:** BM25 alone, Recall@8: none 0.37, stopwords 0.43 (MRR 0.46 → 0.53), stopwords and the jury's words 0.44.

**Conclusion:** both are removed for BM25 (`bm25` in `config/rag.yaml`); the text that bge-m3 embeds and the chunks the answer shows are not changed. The stopword list also removes words that matter in law ("except", "must", "only", "may"); keeping these words in BM25 was checked in Sprint 3 (risk 2, [E4](E4-search-settings.md)): it raises Recall@8 from 0.61 to 0.62, so they should be kept (`config/rag.yaml` changes after KAN-163 and KAN-179).

### E1c: Long context without retrieval (KAN-99)

**Question:** How do the answers with retrieval compare with a strong model that reads the whole consolidated text instead of 8 chunks?

**Setup:** [`src/rag_vs_no_rag.ipynb`](../../src/rag_vs_no_rag.ipynb), [`prompts/answer_full_text.yaml`](../../prompts/answer_full_text.yaml); answers in [`val-full-text-claude-haiku-5-5.csv`](../../docs/eval/answers/val-full-text-claude-haiku-5-5.csv); charts in [`docs/eval/answers-results.pdf`](../../docs/eval/answers-results.pdf); W&B [run `lgogwegq`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/lgogwegq).

| Parameter | Values tested | Best value |
|---|---|---|
| Answer setup | Claude Haiku 5.5 with the whole consolidated text, no retrieval; Llama-3.1-8B with the 8 retrieved chunks (this card) | – (a comparison, not a choice) |

**Search method and runs:** one run of each on the 30 `val` questions, 12/11/2026.

**Results:** expected provision cited (O2 (a)): Claude Haiku 5.5 22 of 27 (81%), Llama-3.1-8B with retrieval 19 of 27 (70%). With the counting rule of Sprint 3 (21 in-scope questions without follow-ups, KAN-236): Claude Haiku 5.5 20 of 21 (95%), Llama-3.1-8B 17 of 21 (81%).

**Conclusion:** the two sides use different models, so the difference shows the model and the retrieval together, not the retrieval alone. It is the reference for what a stronger answer model can reach; the answer model is compared again in Sprint 4.
