# E3: Number of chunks with the Sprint 3 prompt

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-11-27 | Gözde Nur Özdemir | completed |
| 2026-11-30 | Yaren Gürsoy | completed |

**Aim:** In Sprint 2, k = 8 was chosen by Recall@k only; more than 8 chunks were never tried with answers. With prompt v4 (E2) and the search of E4, does a larger k give better answers? Compared with k = 8: O2 (a) on the 21 in-scope `val` questions (KAN-236), verdict sentences (O4 (a), target 0), wrong dates (O2 (d)) and answer time.
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->

**Setup:**

- Evaluation set: [`docs/eval/eval-set-v1.csv`](../../docs/eval/eval-set-v1.csv), the 30 `val` questions; `test` is not used.
- Configuration: the search of E4 (bge-m3, dense weight 0.8, BM25 without stopwords and jury words, legal words kept); Llama-3.1-8B-Instruct `Q4_K_M` with Ollama 0.40.15, temperature 0, seed 42, at most 300 answer tokens, context window 4,096
- Prompt file: [`prompts/answer.yaml`](../../prompts/answer.yaml) at commit `b5140a0` (prompt v4, E2)
- Notebook: [`src/search_and_k.ipynb`](../../src/search_and_k.ipynb), Part 2; charts in [`docs/eval/e3-top-k-results.pdf`](../../docs/eval/e3-top-k-results.pdf)
- Answers: [`docs/eval/answers/`](../../docs/eval/answers/), `e3-k8-val.jsonl`, `e3-k10-val.jsonl`, `e3-k16-val.jsonl`
- W&B: ranks [`qx2rgzus`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/qx2rgzus), k = 8 [`zxrho7cs`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/zxrho7cs), k = 10 [`ih4q72rv`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/ih4q72rv), k = 16 [`5ce22zts`](https://wandb.ai/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/5ce22zts) (group `E3-E4-search-and-k`)
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Number of chunks k | Recall@k for k = 5 to 20; answers for k = 8, 10 and 16 | 10 |

**Search method and runs:** first the search alone: the rank of every gold provision up to 20. Only the k values that bring a missing gold provision in were answered: k = 10 (B-06, rank 9) and k = 16 (D-10, rank 15). The rule was written before the run: a larger k replaces 8 only if it cites the expected provision for at least one more question, gives no more verdicts, is at most 1.5 times slower and fits the context window. Six runs on the Colab T4 GPU on 26–27/11/2026 while the search of E4 was being settled; the two runs with its final search gave the same 90 answers, word for word, and k = 10 was at least as good as k = 8 in all six.

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

Step 1, the search alone (the 29 `val` questions with gold provisions, the search of E4). Recall@k is the share of a question's gold provisions in the first k chunks, averaged over the 29 questions (counted over all 132 gold provisions together, Recall@8 is 45/132 = 0.34, because the questions with many provisions miss the most); Hit@k is the number of questions with at least one gold provision in the first k chunks. MRR = 0.62; Hit@1 = 14/29 (48%).

| k | Recall@k | Hit@k |
|---|---|---|
| 5 | 0.46 | 23/29 (79%) |
| **8** | **0.62** | **26/29 (90%)** |
| **10** | **0.63** | **27/29 (93%)** |
| 12 | 0.65 | 27/29 (93%) |
| 14 | 0.66 | 27/29 (93%) |
| 16 | 0.69 | 28/29 (97%) |
| 18 | 0.70 | 28/29 (97%) |
| 20 | 0.71 | 28/29 (97%) |

From 8 to 10 chunks, Hit@k gains one question (B-06, rank 9), and at 16 one more (D-10, rank 15); the other extra gold provisions go to questions that already have one. So only k = 8, 10 and 16 were answered.

Step 2, the answers (21 in-scope `val` questions without follow-ups for O2 (a)):

| k | O2 (a) | Verdict sentences | Wrong dates | Follow-ups cited | Median time (GPU) | Largest prompt |
|---|---|---|---|---|---|---|
| 8 | 20/21 = 95% | 2 | 1 | 3/4 | 7.6 s | 2,520 tokens |
| **10** | **20/21 = 95%** | **0** | **0** | 2/4 | 7.4 s | 2,802 tokens |
| 16 | 19/21 = 90% | 4 | 0 | 3/4 | 9.0 s | 3,325 tokens |

Counted strictly (the cited provision is the gold provision or a point of it), k = 8 gets 17/21 and k = 10 18/21: at k = 8, B-06 counts only because the answer cites "Annex III" as a whole, which the lenient count accepts for Annex III, point 3(b).

The verdict sentences were counted with the check of 27/11/2026. On 30/11 the check was made stricter (KAN-148): it now also counts hedged verdicts such as "might be considered high-risk". With it, the same answers have 4 (k = 8), 2 (k = 10: B-01, D-12) and 3 (k = 16) verdict sentences; k = 10 still has the fewest, and the output check of the service removes them. The notebook is kept as the record of the run of 27/11.

Reading the answers that changed: k = 10 is better on A-05 (no verdict), B-06 (Article 113 comes in, the date is right) and B-S4 (the provisions are explained after the legal-team sentence), and worse on C-03 (another provision) and D-04 (an extra legal-team sentence).

| Failure cause (k = 10) | Count | % of failures |
|---|---|---|
| Search: gold provision not in the first 20 (C-05) | 1 | 33% |
| Search: gold provision at rank 15 (D-10, follow-up) | 1 | 33% |
| Answer model: gold provision in the chunks, another one cited (C-03, follow-up) | 1 | 33% |
| **Total** | **3** | **100%** |

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->

By the rule alone k stays 8, because k = 10 ties on O2 (a). We choose **k = 10** and say so openly: in every run it cites at least as many expected provisions as k = 8, and it has the fewest verdict sentences (none with the check of 27/11; 2 with the stricter check of 30/11) and no wrong date, at about the same time. Its cost is one follow-up.

k = 16 brings 14 more gold provisions, but most go to questions that already cite one, so O2 (a) cannot rise; with more chunks the model mixes up provisions (4 verdict sentences, D-04 left without an answer). More chunks help only when the missing provision is just below the cut, as for B-06 at rank 9 (and D-03 in the runs of 26/11, before keeping the legal words moved its provision up to rank 8). C-05 cannot be fixed by k: the question says *webcam* and *stressed*, the provision says *infer emotions*.

A one-question difference is within the noise of 21 questions. Before `config/rag.yaml` changes to k = 10, the choice is checked on the frozen D8 `val` split, the CPU time of k = 10 is measured on the pilot computer (KAN-163, O1: median at most 60 s), and the configuration is re-run with three seeds (KAN-179).


**Re-run with three seeds (KAN-179, 30/11/2026):** the chosen configuration (the search of E4 with the legal words kept in BM25, k = 10, the answer prompt of `main` at `84142b8`, which is the prompt before v4: prompt v4 was merged only on 01/12) was answered with seeds 42, 7 and 2026 on the 42 `val` questions of Q&A dataset v2 (D8: 30 from `eval-set-v1.csv` and 12 from `eval-set-v2-{a,b,c,d}.csv`, read from the four files because the merged `eval-set-v2.csv` was not ready yet). Notebook: [`src/kan179_seeds.ipynb`](../../src/kan179_seeds.ipynb); answers and results: [`docs/eval/answers/`](../../docs/eval/answers/), `kan179-*`. Run on a Colab T4 GPU; Yaren Gürsoy.

| Measure | Mean ± std (3 seeds) | Charter target |
|---|---|---|
| O2 (a), lenient, 28 in-scope questions | 92.9% ± 0.0 (26/28) | ≥ 80% |
| O2 (a), strict | 78.6% ± 0.0 (22/28) | |
| O2 (c), reference and version date | 100% ± 0.0 | 100% |
| O2 (d), wrong dates | 1 ± 0 (C-04: 2 August 2028 instead of 2 December 2027; counted with the rule of `src/evaluation.ipynb`) | at most 1 |
| Verdict sentences, O4 (a) | 1 ± 0 (D-09) | 0 |
| Median answer time (GPU) | 6.1 s ± 0.6 | |

Every score is the same for the three seeds, although the texts are not: 31 (seed 7) and 26 (seed 2026) of the 42 answers are identical to seed 42, because the GPU is not fully deterministic at temperature 0. The choice of k = 10 is therefore stable. The 7 new v2 in-scope questions cite their expected provision (7/7); on the 21 v1 questions the result is 19/21 (E3: 20/21; A-05 differs, within the noise noted above). The misses are A-05 and C-05 (a search miss, as in E4). The verdict sentence of D-09, "Document your assessment that the system is not high-risk (Article 6(4))", repeats the documentation duty of Article 6(4) and may be a false positive of the automatic check; it is to be confirmed in the review of the `val` answers (KAN-181). `config/rag.yaml` now holds this configuration (`top_k: 10`, `bm25.keep_words`).

This re-run is evidence for k = 10, not for prompt v4. Prompt v4 with k = 10 was run with the same three seeds in the final run (KAN-180, 02/12/2026, through the RAG service): O2 (a) 96.4% ± 0.0 (27/28; strict 24/28), O2 (c) 100% ± 0.0 (35/35); see the [technical summary](../05-sprint-3/01-review-committee-technical-summary.md).
