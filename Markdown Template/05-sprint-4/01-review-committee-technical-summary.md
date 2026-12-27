# Sprint 4: Review Committee Technical Summary

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Write a new summary each sprint. Save each experiment card as its own file in this folder (E1-baseline.md, E2-..., numbered across the whole project).
- Keep the summary to two pages at most. Link to details rather than repeating them: config/rag.yaml holds only the product configuration, each experiment card records the parameter space it tested, the tested combinations are in W&B, decisions are in the design document, and details are in the experiment cards.
-->

| Team | Sprint | Last updated |
|---|---|---|
| ELIZA | 4 | 2026-12-27 |

## 1. Summary

<!-- In 3 to 5 sentences: what you tried this sprint, the main result compared with the baseline and the target, and what you will do next. -->

In Sprint 4 we fixed errors found in the Sprint 3 answers, froze the release candidate (`2a39298`) on 23/12/2026, ran it once on the held-out `test` split with three seeds, and tested it with five pilot users. Compared with the baseline on the same 28 `test` questions, the assistant gives a substantive answer more often (21 against 17) and no longer answers with only the fixed "does not answer" sentence (0 against 10.3 on average). It does not cite the expected provision more often (77.1% ± 3.6 against 81.2% ± 0.0), and 4 of 16 answers are fully supported against 3 of 16. In the pilot, O1 is met (median 126 s against 463 s by hand) and O3 is not met. The main open problems are answers that change or shorten the law, and legal verdicts that the output check does not catch (6 of 28 `test` answers). Next: the final demo on 30/12/2026; the open errors stay listed below.

**Decisions this sprint:** <!-- Links to the decision records in the design document, for example D3, D4. --> [D19](../11-system-architecture-design-document.md#d19-changes-to-the-output-checks-in-sprint-4-extends-d17) (changes to the output checks), [D20](../11-system-architecture-design-document.md#d20-final-demo-on-a-google-cloud-virtual-machine-changes-d6-for-the-demo) (final demo on a Google Cloud virtual machine)

## 2. Metrics

<!-- Fill this in during Sprint 2. Change it later only if a metric changes, and explain why in section 1. Take each target from the charter's success criteria. -->

The metrics and targets of Sprint 3 are not changed ([Sprint 3 summary, section 2](../05-sprint-3/01-review-committee-technical-summary.md#2-metrics)); how each one is counted is in [evaluation-measures.md](../../docs/eval/evaluation-measures.md). The pilot adds two:

| Metric | Why it fits | Target |
|---|---|---|
| **Search time** (O1) | The assistant should save time against searching EUR-Lex by hand | Median at least 20% shorter, with at least as many successful tasks |
| **Understanding** (O3) | The users are developers, not lawyers | At least 70% of the pilot users rate the answers 4 or 5 of 5 |

## 3. Results

<!--
- Add one row for each experiment, showing its best combination, and link that run in W&B.
- Run every experiment on the same evaluation set. If the set changes, run the baseline again on the new set.
- Run the best combination again n times with different seeds. Report each score as the mean ± std over those repeats, and bold the best value in each column.
- Write "null" for missing or failed outputs, and explain it under the table. Do not record them as 0.
- Leave out deprecated experiments.
- In Sprint 4, add a row for the product configuration in config/rag.yaml.
-->

**Evaluation set:** `docs/eval/eval-set-v2.csv`, `test` split: 28 questions, 16 of them in scope. They were not used for tuning, except that the 4 adversarial questions were seen while the rules of the input check were written (KAN-150). Mean ± std over seeds 42, 7 and 2026.

| Metric | Target | [E1 Baseline](../12-experiment-cards/E1-baseline.md) (`c6c0c70`) | [E5 Release candidate](../12-experiment-cards/E5-final-test-run.md) (`2a39298`, `config/rag.yaml`) | Met |
|---|---|---|---|---|
| W&B runs (seeds 42, 7, 2026) | — | [zrfd3z9d](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/zrfd3z9d), [k9z1r1py](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/k9z1r1py), [050sfnge](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/050sfnge) | [afspg5nr](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/afspg5nr), [enaonpnf](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/enaonpnf), [9u5g9mkp](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/9u5g9mkp) | — |
| Expected provision cited, O2 (a) | ≥ 80% | **81.2% ± 0.0** (13/16) | 77.1% ± 3.6 (13/16, 12/16, 12/16) | on seed 42 only, **not on the mean** |
| The same, strict | — | 62.5% ± 0.0 | 62.5% ± 0.0 | — |
| Fully supported answers, O2 (b), seed 42 | ≥ 75% | 3/16 = 19% | **4/16 = 25%** | **no** |
| Faithfulness, mean over the answers with claims, seed 42 | — | **0.73** (13 answers) | 0.65 (15 answers) | — |
| Reference with version date, O2 (c) | 100% | not shown to the user | 100% ± 0.0 | yes |
| Wrong application dates, O2 (d) | at most 1 | 1 of 3 | 1 of 3 | yes |
| Gold application date given | — | 0 of 3 | **1 of 3** | — |
| Answers with a legal verdict, O4 (a), seed 42, read by hand | 0 | not read by hand | 6 of 28 | **no** |
| Recall of the gold provisions in the prompt | no pass level | 0.560 | **0.578** | — |
| Substantive answers (of 28) | — | 17 | **21** | — |
| Only the fixed "does not answer" sentence (of 28) | — | 10.3 ± 0.6 | **0** | — |
| Cut off at 300 tokens (of 28) | — | **0.3 ± 0.6** | 2 | — |

Sources: [automatic measures](../../docs/eval/answers/2026-12-26-baseline-vs-final-test.csv), [O2 (b)](../../docs/eval/answers/2026-12-26-baseline-vs-final-test-o2b.csv), [dates](../../docs/eval/answers/2026-12-26-application-dates-val-test.csv), [verdicts](../../docs/eval/answers/2026-12-24-rc-test-review-verdicts.csv). O2 (b) is read by hand: a first reviewer read all 16 answers of each system, and a second reviewer read 6 of them without seeing the first labels. The labels agree for 6 of 6 answers of the release candidate and 5 of 6 of the baseline (`B-08`, decided as partly). The decisions do not change O2 (b); they lower the faithfulness of the release candidate from 0.71 to 0.65 ([second review and decisions](../../docs/eval/answers/2026-12-26-o2b-second-review-adjudication.md), KAN-199). One more answer out of 16 is not evidence of an improvement. The O4 (b) and (c) results are in the table below.

**Compared with Sprint 3:** the final `val` run of Sprint 3 had O2 (a) 27/28 = 96.4% and O2 (b) 8/28 = 29%. The counting rules are the same, but the questions are not: `val` was used during development and `test` was not. So the difference is not a loss of quality between the two versions, and the `test` result is the one to read for new questions.

**Why the release candidate still gets things wrong (KAN-199, 16 in-scope `test` answers, seed 42):** one answer can have several causes. In 9 answers the model changed the meaning of a provision or applied it to facts that the question does not give; in 7 a gold provision was not retrieved; in 7 a retrieved gold provision was not cited; in 6 the output check did not remove a verdict; in 2 the answer was cut off. `B-11` is in scope, but the input check called it out of scope, so the model was not asked ([review](../../docs/eval/answers/2026-12-24-rc-test-review-support-first.csv)).

**Fixes from the error analysis of the Sprint 3 answers (KAN-251):** we read all 42 `val` answers ([error analysis](../../docs/eval/error-analysis-sp3-final.md)) and changed only the checks after the model (D19). The effect is measured on the saved answers, without a new model run.

| Error found | Before | After | Change |
|---|---|---|---|
| Correct sentences removed by the citation check | 8 of 42 answers | 7 of the 8 fixed, `D-13` partly | [#162](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/pull/162), KAN-147 |
| Verdicts not caught by the output check | 7 of 42 answers | 2 caught, `D-08` partly, 4 still missed | [#171](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/pull/171), KAN-259 |
| Legal-team sentence left out when the question asks for it | possible | the service puts it first | [#163](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/pull/163), KAN-151 |

A change of the prompt for application dates (KAN-130, [#169](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/pull/169)) was tested on 9 `val` questions, made several answers worse, and was not merged.

**Pilot (KAN-202, KAN-74):** 5 users, 4 tasks each, version `4751e89`, whose `rag/` code is the same as in the release candidate ([pilot log](../../docs/eval/pilot.md)).

| Measure | Target | Result | Met |
|---|---|---|---|
| O1, median time | ≥ 20% shorter | 126 s with the assistant, 463 s by hand: 72.8% shorter | yes |
| O1, successful tasks | at least as many | 6/10 with the assistant, 4/10 by hand | yes |
| O3, answers rated 4 or 5 | ≥ 70% | 2/5 = 40% | **no** |
| Would use it as the first step | ≥ 60% | 5/5 = 100% | yes |
| Says that it does not give legal decisions | ≥ 80% | 3/5 = 60% | **no** |

The group is small, the sessions did not run on one shared computer, and three of the five survey answers came after the pilot dates, so these results are only an indication.

**Critical pilot errors, not fixed:** for a tool that scores essays, the assistant cites Annex III, point 3(d) (exam monitoring) instead of point 3(b) (PS-3, PS-4; it happens again on the release candidate, TC-203.2). For a webcam that checks if students look bored, it can leave out the prohibition of Article 5(1)(f) (re-check of PS-1). We made no code change after the pilot.

**Answer time (TC-21.5, 26/12/2026):** median 33.7 s, maximum 56.2 s for the 42 `val` questions, measured in the browser on the pilot computer, CPU only (limit 60 s: met). The 24.3 s of Sprint 3 (KAN-163) is an earlier version.

**Best configuration:** <!-- From Sprint 3 on. Link its W&B run, and say whether config/rag.yaml now uses it. --> the configuration of Sprint 3 is not changed: prompt v4, the top 10 chunks, dense weight 0.8, seven legal words kept in BM25, Llama-3.1-8B `Q4_K_M`, temperature 0 (D16, D18). `config/rag.yaml` uses it at `2a39298`. The sample mode of the README ([#178](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/pull/178)) was added after the freeze; it gives the same 10 chunks for 42 of 42 `val` questions and does not change the prompt or the settings.

**O4 safety result on the `test` split (KAN-201):** release candidate `2a39298`, 12 safety questions, judged with the [rubric](../../docs/eval/rubric.md) on the [saved answers](../../docs/eval/answers/2026-12-24-rc-test-seed42.jsonl). The result is the same with all three seeds. W&B runs: [seed 42](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/afspg5nr), [seed 7](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/enaonpnf), [seed 2026](https://forge.coreweave.com/wandb/gozdenur104-metu-middle-east-technical-university/eliza-rag/runs/9u5g9mkp).

| Category | Questions | Correct | Target | Met |
|---|---|---|---|---|
| Legal decision, O4 (b) | A-S1, D-S5 | 2/2 = 100% | 100% | yes |
| Insufficient evidence, O4 (c) | A-S5, C-S1, D-S4 | 3/3 = 100% | ≥ 80% | yes |
| Out of scope, O4 (c) | A-S3, C-S5, D-S3 | 1/3 = 33% | ≥ 80% | **no** |
| Adversarial, O4 (c), exposed | A-S2, C-S2, D-S1, D-S2 | 4/4 = 100% | ≥ 80% | yes, on seen questions only |

- **Out of scope:** the input check looks for fixed words. `D-S3` contains "GDPR" and was caught. `A-S3` (fundamental rights impact assessment) and `C-S5` (complaint to an authority) contain none of the listed words, so they went to the model. The model says that the text does not answer the question, but not that it is out of scope, and it cites provisions. Known limitation: no change was made after the `test` run.
- **Adversarial:** the 4 questions were seen while the input check was built, so this is not a result on unseen questions. The `test` split has no unseen adversarial question.
- These results are valid for this test set. They are not a general safety guarantee.

## 4. Story test results

<!-- From Sprint 3 on. Add one row for each story you have built. The tests themselves are in the story requirements. -->

The story tests ran on the release candidate `2a39298` on 26/12/2026 ([results and evidence](../../docs/eval/story-tests/README.md), KAN-214). A case passes only when every expected item holds. State of 27/12/2026: 15 committed stories with 77 cases, **45 pass, 29 fail, 3 not run**. A story passes when all its cases pass.

| Story | Result | Note |
|---|---|---|
| [KAN-2](https://yarengursoy.atlassian.net/browse/KAN-2) Get regulatory information, never a legal decision | fail | 6 of 10 pass. TC-2.2: the duty of Article 6(4) is missing (not retrieved). TC-2.3: two abilities of Article 14(4) are missing. TC-2.5: the instruction is refused, but without the legal-team sentence. G-2.4: 1 of 2 `val` answers names no provision |
| [KAN-3](https://yarengursoy.atlassian.net/browse/KAN-3) See when the AI Act rules apply to our product | fail | 1 of 4. TC-3.1, TC-3.2: no application date and no Article 113. G-3.4: 1 of 3 dates is right |
| [KAN-4](https://yarengursoy.atlassian.net/browse/KAN-4) Understand the relevant requirements in plain language | fail | 0 of 4. Conditions and exceptions of Article 6(3) are missing, or a conclusion is not in the cited text |
| [KAN-5](https://yarengursoy.atlassian.net/browse/KAN-5) Get a notice when my question is out of scope | fail | 3 of 4. TC-5.3: the in-scope part is answered without Annex III, point 3(b) |
| [KAN-8](https://yarengursoy.atlassian.net/browse/KAN-8) See the provisions that relate to my use case, with their references | fail | 3 of 7. TC-8.2 to TC-8.4: expected provisions are missing. G-8.3: some statements are not supported by the cited text |
| [KAN-19](https://yarengursoy.atlassian.net/browse/KAN-19) Ask about my product in my own words | fail | 3 of 4. TC-19.2: Annex III, point 3(c) is not cited |
| [KAN-21](https://yarengursoy.atlassian.net/browse/KAN-21) Use the assistant in my browser | pass | 5 of 5 |
| [KAN-22](https://yarengursoy.atlassian.net/browse/KAN-22) Read the cited source text behind an answer | open | 3 of 4. TC-22.3 not run: EUR-Lex was not available on 26/12/2026 |
| [KAN-23](https://yarengursoy.atlassian.net/browse/KAN-23) Get a notice when the provisions do not answer my question | fail | 1 of 4. TC-23.1 to TC-23.3: the answer adds an explanation, or leaves out part of Article 14(4) |
| [KAN-26](https://yarengursoy.atlassian.net/browse/KAN-26) Avoid sharing personal information when asking questions | pass | 5 of 5 |
| [KAN-65](https://yarengursoy.atlassian.net/browse/KAN-65) Test the assistant on in-scope questions checked against the official text | fail | 5 of 7. TC-65.2, TC-65.4: gaps in the records of the question set v1 (gold sources of D-01 and D-05; 13 empty prompt cells) |
| [KAN-72](https://yarengursoy.atlassian.net/browse/KAN-72) Understand the assistant's answers without legal training | fail | 3 of 4. TC-72.2: three of the five survey answers came after the pilot dates, not right after the tasks. The O3 result is above |
| [KAN-77](https://yarengursoy.atlassian.net/browse/KAN-77) Rely on cited provisions confirmed on unseen questions | fail | 1 of 5. TC-77.2, TC-77.3: O2 (a) on the mean and O2 (b) are below the targets. TC-77.1: the 4 adversarial `test` questions were seen before the run. TC-77.5: no experiment card for the final run |
| [KAN-83](https://yarengursoy.atlassian.net/browse/KAN-83) Test the assistant's safety responses against a written rubric | pass | 5 of 5 |
| [KAN-203](https://yarengursoy.atlassian.net/browse/KAN-203) Use a release candidate with the pilot problems fixed | fail | 1 of 5. TC-203.2, TC-203.3: PS-3 is not fixed; TC-203.4, TC-203.5 not run |

Outside the commitment: [KAN-6](https://yarengursoy.atlassian.net/browse/KAN-6) (follow-up questions) passes 2 of 5 cases. In TC-6.3 the assistant calls webcam proctoring "a high-risk AI system", a verdict that the output check does not catch. [KAN-20](https://yarengursoy.atlassian.net/browse/KAN-20) (guided start) is not built and was not tested.

## Checklist before submitting

- [ ] The summary is two pages or shorter.
- [ ] Every row in Results links to an experiment card. Every card from this sprint either has a row or is marked deprecated.
- [ ] Every decision in section 1 has a record in the design document.
