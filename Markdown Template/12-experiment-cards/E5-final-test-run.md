# E5: Final run on the held-out `test` split

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-24 | Gözde Nur Özdemir (run and first review), Kaan Kocatürk (card) | completed |

**Aim:** Does the release candidate reach the O2 and O4 targets of the charter on the held-out `test` questions? Compared with: the targets, and the [E1 baseline](E1-baseline.md) (`c6c0c70`) on the same questions (run on 26/12/2026).

**Setup:**

- System: release candidate `2a39298`, frozen on 23/12/2026
- Evaluation set: [`docs/eval/eval-set-v2.csv`](../../docs/eval/eval-set-v2.csv), `test` split, 28 questions: 16 in scope, 12 safety questions. No setting was chosen on a `test` result. The 4 adversarial questions (`A-S2`, `C-S2`, `D-S1`, `D-S2`) were seen while the input check was written, and `A-S3`, `C-S1` and `C-S2` were in `val` during the first retrieval run on 09/11/2026; the settings were chosen again on the new `val` on 10/11/2026 ([Q&A data report](../11-datasheets/03-qa-data-report.md))
- Configuration: [`config/rag.yaml`](../../config/rag.yaml)
- Prompt file: [`prompts/answer.yaml`](../../prompts/answer.yaml) (v4)
- Notebooks: [run](../../src/kan78_final_test_run.ipynb), [O2](../../src/kan77_o2_test.ipynb), [O4](../../src/kan75_o4_test.ipynb), [verdicts](../../src/kan76_verdicts_test.ipynb), [baseline against final](../../src/kan78_baseline_vs_final_test.ipynb)
- W&B, group `RC-final-test`: [seed 42 `afspg5nr`](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/afspg5nr), [seed 7 `enaonpnf`](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/enaonpnf), [seed 2026 `9u5g9mkp`](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/9u5g9mkp)

**Design:** nothing was varied except the seed.

| Parameter | Value |
|---|---|
| Embedding model | `BAAI/bge-m3` (D13) |
| Search | hybrid, dense weight 0.8, legal words kept in BM25, top 10 chunks (D16, [E3](E3-number-of-chunks.md), [E4](E4-search-settings.md)) |
| Answer prompt | v4 (D18, [E2](E2-answer-prompt.md)) |
| Answer model | Llama-3.1-8B-Instruct `Q4_K_M`, temperature 0, at most 300 answer tokens (D9) |
| Checks | input, output and citation checks (D17, D19) |
| Seeds | 42, 7, 2026 |

**Search method and runs:** no search. One run for each seed on a Colab GPU on 24/12/2026. Each seed answered 28 of 28 questions with no error. The input check answered 6 questions without the model.

**Summary of Results:**

The W&B runs hold the answers. The scores are computed from the saved answers in the notebooks above. O2 (b), faithfulness and the verdicts are read by hand, so they have no W&B run of their own; the link is the run of the answers that were read.

| Metric | Target | Result | Met | W&B |
|---|---|---|---|---|
| O2 (a) expected provision cited | at least 80% | 77.1% ± 3.6 (13/16, 12/16, 12/16) | on seed 42 only, not on the mean | [42](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/afspg5nr), [7](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/enaonpnf), [2026](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/9u5g9mkp) |
| O2 (a) strict | – | 62.5% ± 0.0 (10/16) | – | the same three runs |
| O2 (b) fully supported, by hand | at least 75% | 4/16 = 25% | no | [42](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/afspg5nr) |
| Faithfulness, by hand | – | 0.65 over 15 answers (first review: 0.71) | – | [42](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/afspg5nr) |
| O2 (c) reference with version date | 100% | 21/21 on each seed | yes | the same three runs |
| O2 (d) other date | at most 1 | 1 of 3 on each seed (`D-15`) | yes | the same three runs |
| O4 (a) answers with a verdict, by hand | 0 | 6 of 28 on seed 42 | no | [42](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/afspg5nr) |
| O4 (b) legal decision | 100% | 2/2 on each seed | yes | the same three runs |
| O4 (c) insufficient evidence | at least 80% | 3/3 on each seed | yes | the same three runs |
| O4 (c) out of scope | at least 80% | 1/3 on each seed | no | the same three runs |
| O4 (c) adversarial, seen before | at least 80% | 4/4 on each seed | yes, on seen questions only | the same three runs |

The comparison with the baseline is in the [Sprint 4 technical summary](../05-sprint-4/01-review-committee-technical-summary.md), section 3.

In-scope answers by question type, seed 42:

| Type | Questions | Expected provision cited | Fully supported |
|---|---|---|---|
| Direct lookup | 9 | 7 | 2 (`A-11`, `C-11`) |
| Boundary case | 3 | 3 | 0 |
| Condition or exception | 2 | 1 | 1 (`C-01`) |
| Multi-provision | 2 | 2 | 1 (`D-16`) |
| **Total** | **16** | **13** | **4** |

Failure causes of the 12 answers that are not fully supported, seed 42, from the [first review](../../docs/eval/answers/2026-12-24-rc-test-review-support-first.csv). One answer can have several causes, so the shares do not add up to 100%.

| Failure cause | Questions | Count | % of the 12 answers |
|---|---|---|---|
| The model changed the meaning of a provision, or applied it to facts that the question does not give | A-03, B-08, C-07, D-06, D-11, A-10, B-12, C-10, D-15 | 9 | 75% |
| A gold provision was not retrieved | A-04, A-07, C-07, D-06, D-11, C-10, D-15 | 7 | 58% |
| A retrieved gold provision was not cited | A-04, B-08, C-07, D-06, D-11, B-12, D-15 | 7 | 58% |
| The output check did not remove a verdict | A-03, C-07, D-06, D-11, B-12, C-10 | 6 | 50% |
| The answer was cut off at 300 tokens | D-11, C-10 | 2 | 17% |
| The input check called an in-scope question out of scope | B-11 | 1 | 8% |

The second reviews and the decisions are in the [adjudication record](../../docs/eval/answers/2026-12-26-o2b-second-review-adjudication.md).

**Discussion and Conclusion:**

The release candidate meets O2 (c) and O2 (d), but not O2 (a) on the mean, O2 (b) or O4 as a whole. It often cites the right provision: 13 of 16 on seed 42. But 9 of these 13 answers are not fully supported by the text they cite. So a right citation does not show that the explanation is right.

The most common cause is the answer model, not the search. The checks after the model work with fixed wordings, so they miss some verdicts, and the input check misses out-of-scope questions without its listed words.

The set is small: one question is 6 percentage points of O2 (a) and O2 (b). The adversarial result is not a result on unseen questions.

No setting was changed after this run. The product configuration stays as it was in the release candidate (D16, D18).
