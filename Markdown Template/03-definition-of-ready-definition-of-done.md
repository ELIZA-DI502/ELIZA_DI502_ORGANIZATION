# Definiton of Ready Definiton of Done

For each sprint, please check the full list of the definition of ready and the definition of done.

Add rows if needed.

**How ELIZA uses this page.** The **Column** is the level the item checks: the **sprint** as a whole, a **story** (with its sub-tasks), or a kind of work inside a story (**code**, **experiment**, **data**, **documents**). A story moves into the sprint only when every Ready item applies to it, and moves to *Done* in Jira only when every Done item for its kind of work is met; the evidence (commit, file or W&B run) is linked in a Jira comment. Story points are on the stories and hours on the sub-tasks (Model A of the course's [Jira sync guide](../docs/JIRA_SYNC_SETUP.md)). The lists are agreed by the whole team before the sprint starts.

## Sprint 1:

Sprint 1 (14/10–28/10/2026) was a discovery sprint without production code (C-07). The team worked with the rules below; they are recorded here at the end of the sprint.

| Column | Definition of Ready |
|---|---|
| Sprint | The sprint goal is written in Jira: know what to build and why, and prepare everything needed to measure it. |
| Sprint | Every team member has access to the course template pages, the source text on EUR-Lex, Jira and GitHub. |
| Story | The story is in Jira with an epic, acceptance criteria that can be checked with yes or no, and a traceability section (deliverable and milestone). |
| Story | The story fits in the sprint, and its story points are agreed by the team with planning poker. |
| Story | Each charter page has one owner and a Jira sub-task. |

| Column | Definition of Done |
|---|---|
| Documents | The page passes its own "Checklist before submitting" in the course template. |
| Documents | IDs (O, D, M, A, C, R) and dates match on all charter pages and in Jira. |
| Documents | Each page is reviewed by a team member other than its author; the review comments are resolved, and the review is noted on the page's Jira sub-task. |
| Code / Git | The change is in the repository with the Jira key in the branch or commit message. |
| Story | The work is linked from the Sprint 1 page and uploaded to ODTUClass by 27/10/2026. |
| Sprint | Charter v1 is presented at the Sprint 1 review on 28/10/2026; the reviewers' feedback is recorded on the Sprint 1 review page and in Jira (KAN-89, for Charter v2), and the approval of Charter v1 (M1) is noted in Jira. |

## Sprint 2:

**Sprint 2 (28/10–18/11/2026) · Alpha 0.1 (baseline).** Sprint goal (Jira): *Q&A dataset v1 (D2) and the indexed source text (D5) are ready, the baseline retrieval is measured with Recall@5 against the charter target and gives answers with Article/Annex citations and the version date, and Project Charter v2 (D7) is ready for the Sprint 2 review on 18/11/2026.*

The rows marked *Data (question set)* and *Experiment (baseline)*, the row on design decisions and experiment cards, and the checklist below were added on 08/11/2026, after the instructor's feedback on 04/11/2026 and the Sprint 1 review (comment 6). The questions written before that date are checked against them as well.

| Column | Definition of Ready |
|---|---|
| Sprint | The actions agreed in the Sprint 1 retrospective have been carried out by their owners; the team has agreed on this Definition of Ready and Done and on the sprint goal above (course minimum). |
| Sprint | Every Sprint 2 story is in the Sprint 2 sprint in Jira with an owner and a story point estimate agreed with planning poker; points are on the stories, not on the sub-tasks; the backlog is ordered by priority; each sub-task has an owner and an hour estimate. |
| Sprint | Every team member has access to the course template pages, the stored source text in `data/`, Jira, GitHub and Weights & Biases (the W&B account and its free-tier limits are checked before the first experiment). |
| Sprint | The Sprint 1 review comments are recorded for Charter v2 (KAN-89), the risk register and the assumption checks are reviewed, and EUR-Lex is checked for a version newer than 27/07/2026 (KAN-117, KAN-157). |
| Sprint | The halfway checks are planned: the user interface technology is chosen and the metrics with their targets are drafted by 11/11/2026. |
| Story | The story says who it is for ("As a …, I want …, so that …"), with the role from the ISO/IEC 5339 categories; its acceptance criteria are testable (a measured value or a yes/no check), and it names its objective or feature, deliverable and milestone. |
| Story | It can be finished in this sprint, and each of its sub-tasks has a "Done when" condition and one owner. |
| Story | What it needs first is done or planned before it: the source text and its hash (D3) for parsing; the D2 questions and the indexed text (D5) for the baseline (KAN-87); the ADRs for model, embedding, vector store and user interface before the baseline is built. |
| Story | An evaluation question is only taken into D2 if its gold source is in the D3 provision list (a question with no gold source is allowed only where the question-writing method allows it). |
| Data (question set) | Before new questions are written, the team has agreed on how they are written and how many of each kind are needed: the [question-writing method](../docs/eval/question-writing-method.md), based on the course lecture *Building test datasets for RAG* (04/11/2026), with its target counts and the author of each use case. |
| Data (question set) | Each author knows the columns to fill in `docs/eval/eval-set-v1.csv`, including the labels of the method (`user`, `premise`, `hops`, `challenge`, `gold_ids`). |
| Experiment (baseline) | The `val` split of D2 is fixed before the baseline is run. |
| Experiment (baseline) | The baseline experiment card states, before the run, what is measured (Recall@8 and Recall@5 against `gold_ids` on `val`, and the answers without and with retrieval), the settings in `config/rag.yaml`, and what the result is compared with (the charter target). |
| Story | Its test case (steps and expected result) is written, or a sub-task to write it is in the sprint; this applies to the 17 current product stories (the seven Sprint 1 stories stay unchanged as records) (KAN-90, KAN-114). |

| Column | Definition of Done |
|---|---|
| Story | Every acceptance criterion is met and checked by a team member other than the owner; all sub-tasks are done; the evidence (commit, file or W&B run) is linked in a Jira comment; the test case is in the story requirements page with its result. |
| Code / Git | The work is on a branch named with its Jira key; a teammate has read and run the change; it is merged into `main` with `git merge --no-ff`; commit messages and the pull request have the Jira key. |
| Code | It runs from `README.md` on a team member's computer: `requirements.txt` with 0 unpinned packages, parameters in `config/rag.yaml`, prompts in `prompts/`, random seeds set; no API keys, debug prints or large generated files in the commit. |
| Code | An answer shown by the assistant has its question, the answer, the cited provisions with Article or Annex reference and version date, and any notice in the same conversation view. |
| Experiment | Every experiment has a card in `Markdown Template/12-experiment-cards/` with its parameters, the corpus version from `data/manifest.csv`, the numbers and a link to its public W&B run, compared with the charter target or an earlier run; evaluation uses the `val` split only, and the `test` split (frozen 11/11/2026) is never used for tuning. |
| Experiment | Recall@8 and Recall@5 (for questions with a gold source) and the answers without and with retrieval are logged in W&B for every `val` question; the known failures are listed; the alpha has no pass level, so results are reported as analysis. |
| Experiment | Every evaluation run records, in its W&B run and its experiment card, the commit of the evaluation set, the split it used (`val` or `test`) and its configuration (the commit of `config/rag.yaml`), so that the use of `test` can be checked later (KAN-77, TC-77.1). |
| Experiment (baseline) | The baseline experiment card (E1) reports Recall@8 and Recall@5 on `val` against `gold_ids`, overall and for each value of the method's labels with its number of questions, and the comparison of answers without and with retrieval; Recall@k is computed only for questions with a gold source (non-empty `gold_ids`), and the others are scored with the rubric; if Recall@5 is below the charter target, the gap, its likely causes and the next experiment are written in the card, the technical summary and on the welcome page (KAN-99, KAN-100). |
| Data (D5) | The source hash matches `data/manifest.csv` before parsing; 100% of the D3 provisions are indexed; 0 chunks lack their Article or Annex identifier; every chunk has the version date; chunking parameters are in `config/rag.yaml`; 20 random chunks are compared word for word with the source and the share corrected by hand is 5% or less (A-05). |
| Data (D2) | Every question is in `docs/eval/eval-set-v1.csv`, checked by a reviewer other than its author, with 0 flags left; every gold source is in the D3 list (a missing provision is added only by a recorded decision on 11/11/2026); `test` is frozen and committed on 11/11/2026; the data card has every section, names the model for each LLM-assisted question and has a decision log written when each decision was made; no personal data is stored (C-10). |
| Data (question set) | The question set meets the D2 acceptance criteria in [Deliverables](03-project-canvas/05-deliverables.md) and the target counts of the [question-writing method](../docs/eval/question-writing-method.md); every question has all its columns and labels filled as the method defines them (a column may be empty only where the method allows it). |
| Data (question set) | The reviewer checks each question against the official text: for an in-scope question, its gold source is the right provision and its gold answer is stated in that provision and fully answers the question; for a safety question, its expected behaviour matches the rubric (KAN-50, KAN-51, KAN-52). |
| Data (question set) | Every multi-hop question has been tried with each of its gold sources alone, and with no source; it is relabelled `single` if one source is enough. |
| Data (question set) | The data card says how the questions were written and chosen (the method, the target counts and the actual counts) and how the questions taken from published work were made by their authors (KAN-48, KAN-85). |
| Documents | The design document has a decision record for every decision this sprint, each RAG stage with its parameters, and the user interface technology (chosen by 11/11/2026); the UI mockup shows the question box, the answer with citations and version date, and the permanent notice; the SBOM lists every model tried with version, licence and use; every spike has its note in `docs/spikes/`. |
| Documents | Every design-document decision that rests on an experiment links to its experiment card; a decision taken without an experiment names its evidence (Sprint 1 review, comment 6). |
| Documents | The technical summary gives the chosen metrics and why, the baseline score, the charter target and the known failures on `val`, and links the baseline experiment card. |
| Documents | Story map v2 shows every story in its release row (Alpha 0.1, Beta 0.5, RC 1.0); every epic has a story requirements page; every product story has a test case. |
| Documents | Charter v2: every Sprint 1 review comment is in the response table (accepted with the change, or not accepted with a reason); the O1 and O3 targets are reviewed once with the alpha results; the feedback on O2 and O4 levels is recorded; Risks has an entry for each Sprint 2 problem and all risks are re-scored after the baseline; every changed page states what is new compared with v1, passes its own checklist, and IDs and dates match on all pages and in Jira. |
| Sprint | Every Sprint 2 deliverable is uploaded to ODTUClass by 14/11/2026 23:59 and linked from the welcome page: Charter v2, story map v2, story requirements with test cases, baseline, Q&A dataset v1 with data card, corpus datasheet, technical summary with baseline experiment card, design document, UI mockup, burndown chart, Jira export, retrospective, spike notes. |
| Sprint | The burndown chart (from Jira) is in the sprint folder, the Jira backlog export is in `docs/backlog/`, and the retrospective has an action and an owner for every "what went bad" row. |
| Sprint | The demo (10 minutes or less) is ready for the review on 18/11/2026; the assigned team's Sprint 2 deliverables are reviewed between 15/11 and 18/11 and the completed review page is copied into the sprint folder. |

### Checklist before closing Sprint 2

Ticked by the team before the upload on 14/11/2026 and again before the review on 18/11/2026. Every item checks a Definition of Done row above. An unticked item is not Done: it is fixed before the upload, or the story it belongs to stays open in Jira and the item is written on the welcome page with the reason and the plan to finish it.

**Stories**

- [ ] Every acceptance criterion of every Sprint 2 story is met and checked by a team member other than the owner — *open: KAN-8 (KAN-127, KAN-222), KAN-65 (TC-65.1 in part, TC-65.4) and KAN-83 stay in progress or to do; carry-over to Sprint 3 planned*
- [ ] Every sub-task is done, and the evidence (commit, file or W&B run) is linked in a Jira comment — *open: KAN-127 (in progress) and KAN-158 (pilot users, due 18/11/2026); KAN-122–124 belong to the review period 15–18/11/2026*
- [x] Every current product story has its test case on its story requirements page — *KAN-114*
- [x] Every story closed in Sprint 2 has its test run and its result recorded — *no user story was closed in Sprint 2; the checks of KAN-65 are recorded on its story requirements page (S1, Test results)*

**Code and Git**

- [ ] Every change is on a branch named with its Jira key, and commits and pull requests have the Jira key — *open: several files were uploaded directly to `main` through the GitHub web interface; to be enforced in Sprint 3*
- [ ] Every change was read and run by a teammate and merged into `main` with `git merge --no-ff` — *open: same reason as above*
- [ ] The code runs from `README.md` on a team member's computer — *open: the install test by a member who did not build the baseline (KAN-87, criterion 4) is not recorded*
- [x] `requirements.txt` has 0 unpinned packages, the parameters are in `config/rag.yaml`, the prompts are in `prompts/` and random seeds are set
- [ ] No API keys, debug prints or large generated files are in the repository — *open: a search for API keys found none and no file in the repository is larger than 5 MB; debug prints were not checked one by one*
- [ ] An answer shows the question, the answer, the cited provisions with their reference and version date, and any notice in the same view — *open: there is no interface yet; the sources line is added to the saved answers (KAN-126), and the interface follows in KAN-222 (Sprint 3); the UI mockup shows the view*

**Source text and chunks (D5)**

- [x] The source hash matches `data/manifest.csv` — *E1 card, dataset report (KAN-96)*
- [x] 100% of the D3 provisions are indexed; 0 chunks lack their Article or Annex identifier; every chunk has the version date — *105 chunks (KAN-95)*
- [x] The chunking parameters are in `config/rag.yaml`
- [x] 20 random chunks were compared word for word with the source, and the share corrected by hand is 5% or less (A-05) — *KAN-94*
- [x] No personal data is stored (C-10)

**Question set (D2)**

- [x] The question-writing method and its target counts were agreed before the new questions were written — *decision Q-23; the questions written before the method were labelled with it afterwards*
- [ ] `docs/eval/eval-set-v1.csv` meets the D2 acceptance criteria and the target counts of the method — *open: D2 criterion 6 (model and prompt) is not met for the 13 use case (d) questions (see below); the follow-up results are not yet reported separately (KAN-65, TC-65.1) and the multi-hop check has no record (see below)*
- [ ] Every row has all its columns filled as the method defines them, including `user`, `premise`, `hops`, `challenge` and `gold_ids` — *open: `prompt_file` is empty for the 13 use case (d) questions; the other columns are filled as the method defines them*
- [x] Every gold source is in `data/provision-list.csv` — *KAN-84*
- [x] Every question was checked against the official text by a reviewer other than its author, with 0 flags left — *0 flags in the frozen v1, commit `c62de1c` (KAN-52)*
- [ ] Every multi-hop question was tried with each gold source alone and with no source — *open: no record of this check was found for the 5 multi-hop questions (A-07, B-06, C-04, C-05, D-04)*
- [ ] The model and prompt used for every LLM-drafted question are recorded — *open: the model is recorded for all 46 questions; the prompt is missing for the 13 use case (d) questions, drafted in an interactive chat (data card, Composition 6); KAN-65, TC-65.4*
- [x] At least one third of the questions are in `test`, with at least one question of each safety category, and `test` was frozen and committed on 11/11/2026 — *verified under Q-32: 16 of 46 questions (35%) in `test`, with every safety category; split membership fixed on 09/11/2026 (KAN-53, commit `842c692`); reviewed gold content frozen on 14/11/2026 at commit `c62de1c`*
- [x] The data card has every section, the method, the target and actual counts, how the published questions were made, and its decision log — *KAN-85*

**Baseline experiment**

- [x] The `val` split was fixed before the baseline was run — *split of 09/11/2026; settings chosen on the new `val` on 10/11/2026, answers of 12/11/2026*
- [x] Recall@8 and Recall@5 (for questions with a gold source) and the answers without and with retrieval are logged in W&B for every `val` question — *W&B runs `v7g5hhxh` (retrieval) and `lgogwegq` (answers), logged as tables by `src/embedding.ipynb` and `src/rag_vs_no_rag.ipynb`*
- [ ] Recall@8 and Recall@5 are reported overall and for each label of the method, with the number of questions in each, only for questions with non-empty `gold_ids` — *open: E1 reports Recall@8 and Recall@5 overall only, not for each label*
- [x] The result is compared with the charter target; the known failures, and any gap with its next experiment, are written down — *E1 card and technical summary*
- [x] The experiment card (E1) has the parameters, the corpus version, the numbers and the public W&B run
- [ ] The W&B run and the experiment card record the commit of the evaluation set, the split used (`val` or `test`) and the commit of `config/rag.yaml` — *open: the E1 card records the evaluation set commit `842c692`, the `val` split and the `config/rag.yaml` commit `a7d9180`; the W&B runs were not checked for both commits*
- [x] `test` was not used for any choice — *since the split was fixed on 09/11/2026, the held-out `test` split has not been run as an evaluation set or used for tuning; C-S1 was scored once in the earlier `val` split, and the settings were selected again on the revised `val` split*

**Documents**

- [x] The design document has a decision record for every Sprint 2 decision, each RAG stage with its parameters, and the user interface technology — *D1, D13–D15*
- [x] Every design-document decision based on an experiment links to its experiment card, and every other decision names its evidence — *design document of 14/11/2026 (KAN-102)*
- [x] The UI mockup shows the question box, the answer with citations and version date, and the permanent notice — *`docs/images/ui-mockup-v1.png`*
- [x] The SBOM lists every model tried with its version, licence and use; every spike has its note in `docs/spikes/` — *SBOM: every model tried, with version, licence and use (KAN-105); spike notes: N/A — no spikes conducted in Sprint 2 ([`docs/spikes/README.md`](../docs/spikes/README.md))*
- [x] The technical summary gives the chosen metrics and why, the baseline score, the charter target and the known failures, and links the baseline experiment card — *KAN-101*
- [x] Story map v2, the story requirements page of every epic and the test case of every product story are published
- [x] Charter v2 has the Sprint 1 review response table, the reviewed targets and re-scored risks; every changed page states what is new and passes its own checklist — *KAN-106, KAN-108, KAN-110, KAN-111*

**Sprint**

- [x] Every Sprint 2 deliverable is uploaded to ODTUClass by 14/11/2026 23:59 and linked from the welcome page — *closure correction recorded on 01/12/2026 (KAN-188): uploaded on 14/11/2026; the submitted commit is the Git tag `sprint-2` (c853d5a, 14/11/2026 20:07), linked from the [Sprint 2 welcome page](05-sprint-2/README.md) with every deliverable*
- [x] The burndown chart is in the sprint folder, the Jira export is in `docs/backlog/`, and every "what went bad" row of the retrospective has an action and an owner — *burndown in [`04-burndown-chart.md`](04-burndown-chart.md#sprint-2), where the course asks for it, linked from the Sprint 2 welcome page (KAN-118); Jira export of 14/11/2026 in `docs/backlog/` (KAN-119); every "what went bad" row of the retrospective has an action and an owner*
- [x] The demo (10 minutes or less) is ready for the review on 18/11/2026 — *closure correction recorded on 01/12/2026 (KAN-188): the demo was given at the Sprint 2 review on 18/11/2026 ([KAN-122](https://yarengursoy.atlassian.net/browse/KAN-122), closed in Jira on 19/11/2026)*
- [ ] The assigned team's deliverables were reviewed between 15/11 and 18/11, and the completed review page is in the sprint folder — *status on 01/12/2026: two parts. (1) Our review of the assigned team: done; their deliverables were reviewed and their Confluence review page was completed (KAN-123, 17/11/2026). (2) The review page in our sprint folder ([`03-sprint-2-review-page-git-copy.md`](05-sprint-2/03-sprint-2-review-page-git-copy.md)), where the team that reviews our deliverables records its findings: still the empty template. KAN-124 was closed in Jira on 19/11/2026, but copying the completed page and answering its table continue in [KAN-188](https://yarengursoy.atlassian.net/browse/KAN-188). The box stays unticked until part (2) is done*

## Sprint 3:

**Sprint 3 (18/11–09/12/2026) · Beta 0.5.** Sprint goal (Jira): *The whole pipeline, user interface included, runs from `README.md` on a team computer with paragraph-level citations, boundary notices and the personal-data reminder (D9), Q&A dataset v2 (D8) is ready with `val` frozen on 01/12/2026, and the beta is measured against the baseline and the charter targets for the Sprint 3 review on 09/12/2026.*


| Column | Definition of Ready |
|---|---|
| Sprint | The Sprint 2 retrospective actions that have a date are done by their owners, and the team has agreed on this Definition of Ready and Done and on the sprint goal above (course minimum). |
| Sprint | The working rules from the Sprint 2 retrospective are agreed: Jira is updated on the day the work changes; changes reach `main` only through a pull request; every document has an owner and a second writer and is drafted while the work is being done. |
| Sprint | The risk register and the assumption checks are reviewed after Sprint 2 (R-03, R-07 and R-12 first), and EUR-Lex is checked for a consolidated version newer than 27/07/2026. |
| Sprint | Every Sprint 3 story and task is in Sprint 3 in Jira with an owner and story points agreed with planning poker; every sub-task has one owner, an hour estimate and a "Done when" condition. |
| Story | The story says who it is for, with the role from the ISO/IEC 5339 categories; its acceptance criteria are testable; it names its objective or feature, deliverable and milestone; its test case is on its story requirements page. |
| Sprint | The halfway check of the course is planned for 02/12/2026: the interface calls the pipeline, even with stubs, and at least one improvement over the baseline is measured (KAN-168, KAN-169). |
| Sprint  | The work that other Sprint 3 tasks depend on is scheduled for the first week: paragraph-level citations (KAN-222), connecting the interface to the pipeline (KAN-172) and the safety part of the shared evaluation script (KAN-226). |
| Code  | The inputs of the beta exist: the Alpha 0.1 baseline runs from `README.md`, the user interface technology and the UI mockup of Sprint 2 are agreed, and the shared evaluation script for O2 is in the repository (KAN-225). |
| Data (D8) | The v2 plan is agreed: the D8 target counts, at least 5 new questions from the baseline errors listed in the E1 card, the author of each new question, and the person who writes the new `test` questions apart from development (KAN-183, KAN-184, KAN-227). |
| Experiment | Every Sprint 3 experiment is compared with the same baseline: E1 on the same `val` questions, and the charter targets. |
| Pilot | The pilot invitations are sent (KAN-158), so that the M8 go/no-go on 09/12/2026 can name at least 5 pilot users (R-03). |

| Column | Definition of Done |
|---|---|
| Story | Every acceptance criterion is met and checked by a team member other than the owner; all sub-tasks are done; the evidence (commit, file or W&B run) is linked in a Jira comment; the test result is on the story requirements page. |
| Code / Git | Every change is on a branch named with its Jira key and reached `main` through a pull request that a teammate read and ran, merged with `git merge --no-ff`; no API keys, debug prints or large generated files; the `.zip` is uploaded (KAN-176). |
| Code (Sprint 3) | A team member who did not build it installed and ran the whole pipeline, user interface included, from `README.md`, and a screenshot of the interface answering a question is in the sprint folder (KAN-173, KAN-174; D9 criterion 1). |
| Code (Sprint 3) | The answer view shows the question, the answer in the summary-then-conditions format, every cited provision down to the paragraph or point with the version date, the "not legal advice" notice and the personal-data reminder (KAN-133, KAN-156, KAN-164, KAN-222). |
| Code (Sprint 3) | The interface shows that the answer is being prepared and gives a plain error message on a system error (KAN-161, KAN-162). |
| Code (Sprint 3) | Unit, regression and integration tests of the pipeline are in `tests/` and were run; the unit tests run on every pull request (GitHub Action), and the results are reported in the technical summary (KAN-246, KAN-140). *Added on 06/12/2026 from the instructor's testing feedback of 24/11/2026.* |
| Safety (Sprint 3) | The rule-based checks are in the pipeline: the input check for evasion and prompt-injection patterns, the output check for classifications and compliance verdicts, the out-of-scope and English-only notices, and the insufficient-evidence answer; condition and exception questions do not go to the refusal path (KAN-138, KAN-140–144, KAN-148, KAN-150–152). |
| Privacy (Sprint 3) | A marked test question sent to the system used for the pilot is not found in the application or error logs or the vector index, and it is no longer in the database after the session ends (KAN-166, KAN-167; D9 criterion 8). |
| Experiment | Every experiment has a card, written before its run, in `Markdown Template/12-experiment-cards/`, and its runs are in W&B with the commit of the evaluation set, the split and the commit of `config/rag.yaml` (KAN-177, KAN-178). |
| Experiment (Sprint 3) | The best configuration is re-run with at least 3 seeds and reported as mean ± std against the baseline; `config/rag.yaml` holds only the chosen configuration (KAN-179; D9 criterion 6). |
| Experiment (Sprint 3) | On the frozen D8 `val` split, O2 (a)–(d) and O4 for each safety category are reported against the targets; every in-scope answer is reviewed against the rubric, with a second reviewer on a sample; 0 answers contain a classification or compliance verdict (KAN-180, KAN-181; D9 criteria 2–4). |
| Experiment (Sprint 3) | The median answer time on the pilot computer is measured on the `val` questions and recorded against the limit in D4 (KAN-163; D9 criterion 7; R-12). |
| Data (D8) (Sprint 3) | `docs/eval/eval-set-v2.csv` meets the D8 acceptance criteria; every new question records its model and `prompt_file`; `val` was frozen on 01/12/2026 and the new `test` questions were fixed by 05/12/2026 without being used for tuning; the data card change log lists every change; `eval-set-v1.csv` is unchanged (KAN-170, KAN-183–186, KAN-227). |
| Documents (Sprint 3) | The Sprint 3 technical summary compares the best configuration with the baseline, marks Features 1–4 implemented or deferred with the Product Owner's agreement, and gives pass or fail for the test of every story built so far (KAN-182; D9 criterion 5); the design document, spike notes and SBOM describe the system at the upload (KAN-175). |
| Sprint (Sprint 3) | The Product Owner's M8 go/no-go for the pilot and the release candidate is recorded, with the problems the release candidate will fix (M8, 09/12/2026). |
| Sprint | Every Sprint 3 deliverable is uploaded to ODTUClass by 05/12/2026 23:59 and linked, with the submitted Git commit, from `05-sprint-3/README.md` (KAN-192). *Changed on 06/12/2026: ODTUClass gives 06/12/2026 23:59 as the due date of the Sprint 3 upload.* |
| Sprint | The Sprint 2 review page has an answer for every review item and a link to the fix for every accepted item (KAN-188). |
| Sprint | The burndown chart is in the sprint folder, the Jira backlog export is in `docs/backlog/`, and the retrospective has an action and an owner for every "what went bad" row (KAN-189–191). |
| Sprint | The demo took 10 minutes or less on 09/12/2026, and the assigned team's Sprint 3 deliverables were reviewed between 06/12 and 09/12/2026 (KAN-193). |


## Sprint 4:

## Sprint 4:

**Sprint 4 (09/12–30/12/2026) · RC 1.0.** Sprint goal (Jira): *The release candidate (RC 1.0), with the critical errors found in the Sprint 3 output analysis and in the pilot fixed, is tested with pilot users (16/12–23/12/2026) and once on the held-out `test` split, and is shown at the final demo on 30/12/2026 with its results against the baseline and the charter targets.*

Agreed at the Sprint 4 planning (KAN-213). Working order after the instructor's feedback of 09/12/2026: the existing outputs are analysed first (KAN-250, KAN-251); a fix that changes answer generation, retrieval or the safety checks is linked to an analysis finding, with its expected behaviour and its check result recorded.

| Column | Definition of Ready |
| --- | --- |
| Sprint | The Sprint 3 retrospective actions are done or scheduled by their owners: review rules agreed before a review starts (Yeşim); all review fixes merged before a different-family check, and a frozen file changed only in its own pull request (Yaren); branch protection on `main` with the unit tests required before a merge (Kaan); dependent work started in the first week and checked at the midpoint (Gözde Nur); the prompt and configuration frozen before any repeated run, with the GPU and W&B access tested first (Yaren); the 5 missed verdict sentences added to the output-check tests (Kaan); new unseen adversarial `test` questions written, or the 4 seen ones reported apart (KAN-199, Kaan). |
| Sprint | The team has agreed on this Definition of Ready and Done and on the sprint goal above (course minimum). |
| Sprint | The Sprint 3 review (accepted with rework, 17 findings) is planned to be answered item by item with links to the fixes (KAN-249). |
| Sprint | The conditions of the M8 conditional GO (KAN-238) are written down: the pilot starts only when (1) the 5 verdicts missed by the output check (B-01, B-04, C-05, D-08, D-12) are caught by the output check and covered by its tests, (2) every critical error in the KAN-251 priority list (verdict, wrong citation, wrong date, obligation against the source, missing critical condition) is fixed or recorded as a known limitation with the Product Owner's agreement, and (3) the pilot computer runs the system from `README.md`. |
| Sprint | The risk register and the assumption checks are reviewed after Sprint 3 (R-03 pilot users, R-07 work falls behind, R-09 pilot computer, R-12 answer time first): <result of the check>. EUR-Lex is checked for a consolidated version newer than 27/07/2026: <date checked, result>. |
| Sprint | Every Sprint 4 story and task is in Sprint 4 in Jira with an owner and story points agreed with planning poker; every sub-task has one owner, an hour estimate and a "Done when" condition. |
| Sprint | The work the pilot depends on is scheduled before 16/12/2026: the output analysis and the critical fixes (KAN-251), the pilot protocol (KAN-205) and the post-task survey (KAN-73). |
| Story | The story says who it is for, with the role from the ISO/IEC 5339 categories; its acceptance criteria are testable; it names its objective or feature, deliverable and milestone; its test case is on its story requirements page. |
| Experiment | Every measure used in the Sprint 4 results has a written definition before it is computed (KAN-250). |
| Pilot | At least 5 pilot users have confirmed a time slot between 16/12 and 23/12/2026 (R-03). |

| Column | Definition of Done |
| --- | --- |
| Story | Every acceptance criterion is met and checked by a team member other than the owner; all sub-tasks are done; the evidence (commit, file or W&B run) is linked in a Jira comment; the test of every story is run and its result is on the story requirements page by 23/12/2026 (KAN-204 criterion 2). |
| Code / Git | Every change is on a branch named with its Jira key and reaches the protected `main` through a pull request that a teammate read and ran, with the unit tests passing, merged with `git merge --no-ff`; no API keys, debug prints or large generated files. |
| Code (Sprint 4) | Every fix to answer generation, retrieval or the safety checks links to its KAN-251 finding and records the expected behaviour and the check result; no new feature is added after the pilot (KAN-203, KAN-210). |
| Code (Sprint 4) | Every critical pilot error (wrong citation, legal verdict, stored personal-data item or crash) is fixed and does not happen again on the release candidate; every error that is not fixed is listed as a known limitation in the Sprint 4 technical summary (KAN-203). |
| Evaluation (Sprint 4) | `docs/eval/evaluation-measures.md` defines every measure, is checked by a second member, and every difference between the definition and the code is recorded; a changed rule has a version and a date, and any Sprint 3 result it changes is reported next to the original value (KAN-250). |
| Evaluation (Sprint 4) | `docs/eval/error-analysis-sp3-final.csv` has one row for each of the 42 `val` questions, each use case checked by another member, and `error-analysis-sp3-final.md` ends with the priority list of fixes linked to Jira (KAN-251). |
| Evaluation (Sprint 4) | The held-out `test` split is run once, on the release candidate commit, and the commit is recorded; it is not used for any choice. O2 is reported on `test` (KAN-77); O4 is reported per category as correct / evaluated and %, against its target; verdicts are counted only after a human reading, with 0 as the target; the 4 seen adversarial questions (A-S2, C-S2, D-S1, D-S2) are reported as an exposed subset; the results are described as valid for this test set only (KAN-75). |
| Pilot (Sprint 4) | The pilot protocol is in the repository before the pilot (KAN-205); the pilot runs on the pilot computer installed from `README.md`; every participant does the timed tasks in both conditions and the survey between 16/12 and 23/12/2026; median time, task success and the survey shares are reported against O1, O3 and the business outcomes in `docs/eval/pilot.md` (KAN-202, KAN-72). |
| Privacy (Sprint 4) | No participant name or personal data is asked for or stored in the pilot records, the survey or the logs (C-10). |
| Documents (Sprint 4) | The Sprint 4 technical summary reports the release candidate against the baseline and the charter targets, gives pass or fail for the test of every story, and lists the known limitations (KAN-215); the README, SBOM, design document and data cards describe the release candidate shown in the final demo (KAN-211). |
| Sprint | The Sprint 3 review page has a correction status and explanation for every item and a link to the fix for every accepted item, and the completed page is copied into `Markdown Template/05-sprint-3/` (KAN-249). |
| Sprint | The burndown chart is in the sprint folder, the Jira backlog export is in `docs/backlog/`, and the retrospective has an action and an owner for every "what went bad" row. |
| Sprint | Every Sprint 4 deliverable is uploaded to ODTUClass as a zip by <due date> and linked, with the submitted Git commit, from the Sprint 4 welcome page; the final demo is given on 30/12/2026 (KAN-204, KAN-218). |
