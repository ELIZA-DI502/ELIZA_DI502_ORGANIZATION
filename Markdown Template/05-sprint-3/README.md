# Sprint 3 Welcome Page

Welcome. This is the main page of Sprint 3 of team **ELIZA**: an information assistant on the EU AI Act for technical teams at EdTech providers ([project overview](../../README.md)).

| Sprint 3 · Beta 0.5 | |
|---|---|
| Dates | 18/11/2026 – 09/12/2026 (upload 06/12/2026, review 09/12/2026) |
| Release | Beta 0.5 (D9): the whole pipeline with its interface, run from `README.md`, measured on the frozen `val` split of Q&A dataset v2 (D8) |
| Team | Yeşim (Product Owner) · Yaren (Scrum Master) · Kaan and Gözde Nur (Data Scientists) |
| Jira | Project KAN, sprint "KAN Sprint 3": 9 user stories and 5 tasks, 109 story points |
| Submitted version | Submission version will be identified by the [`sprint-3`](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/tree/sprint-3) tag after this page's final update is merged. |

**Screenshot:** [the interface answering a question](interface-answering-a-question.png) (KAN-174).

## Sprint goal

> The whole pipeline, user interface included, runs from `README.md` on a team computer with paragraph-level citations, boundary notices and the personal-data reminder (D9), Q&A dataset v2 (D8) is ready with `val` frozen on 01/12/2026, and the beta is measured against the baseline and the charter targets for the Sprint 3 review on 09/12/2026.

Partly met. The beta runs with its interface, boundary notices and personal-data reminder, D8 is ready and frozen, and the beta is measured. Two parts are open: 79/80 citation entries in the final answers are at paragraph or point level; KAN-239 remains incomplete (Sprint 4). And the install from `README.md` by a member who did not build the pipeline needed one local fix, which is in the repository since 05/12/2026; a repeat install from `README.md` on 06/12/2026, by a member who built parts of the pipeline, ran without a local change ([record](readme-install-test.md#repeat-install-after-the-opentelemetry-pin-06122026), KAN-168).

## What we achieved

- **A beta with its interface.** The RAG service with the input, output and citation checks ([D17](../11-system-architecture-design-document.md#d17-rules-of-the-input-and-output-checks-in-sprint-3-completes-d3)), answer prompt v4 ([D18](../11-system-architecture-design-document.md#d18-answer-prompt-v4-legal-decisions-refusals-conditions-and-instructions-revises-the-prompt-of-d9)), the top 10 chunks ([D16](../11-system-architecture-design-document.md#d16-retrieval-top-10-chunks-legal-words-kept-in-bm25-revises-d14)) and a one-page interface with the permanent notice, the personal-data warning and a source card for each cited provision. It runs in Docker on the pilot computer (below).
- **Measured against the baseline and the charter.** On the same 21 in-scope `val` questions as the baseline, the expected provision is cited for 20/21 (E1: 17/21). In the final run on the 42 frozen `val` questions (KAN-180, three seeds): **O2 (a) 27/28 = 96.4%** (target ≥ 80%), **O2 (c) 35/35**, O2 (d) 1 wrong date of 5 (limit 1); median answer time on the CPU **24.3 s** (limit 60 s). All four O4 category response-rate targets are met; however, the separate zero-verdict target is not met: human review found five shown answers containing verdicts. **Also not met:** O2 (b), 8 of 28 answers fully supported by the passages they cite (target 75%). Details: [technical summary](01-review-committee-technical-summary.md).
- **Q&A dataset v2 (D8).** [`eval-set-v2.csv`](../../docs/eval/eval-set-v2.csv): 70 questions, the 46 of v1 and 24 new ones, 23 of them written from a baseline finding; 42 `val` / 28 `test`; `val` frozen on the merge of 01/12/2026 (record of 02/12/2026, KAN-185). Every new question was reviewed by another member and checked with a model of a different family. The [data card](../11-datasheets/03-qa-data-report.md#change-log-v1--v2) lists every change from v1 and what of the `test` split has been seen.
- **Experiments in W&B.** Cards [E2](../12-experiment-cards/E2-answer-prompt.md) (answer prompt), [E3](../12-experiment-cards/E3-number-of-chunks.md) (number of chunks) and [E4](../12-experiment-cards/E4-search-settings.md) (search settings), all compared with [E1](../12-experiment-cards/E1-baseline.md).
- **Tests.** Unit, regression and integration tests in [`tests/`](../../tests/README.md), and a GitHub Action that runs the unit tests on every pull request (KAN-140, KAN-246); they found a bug in the counting rule (fixed) and two gaps in the service (fixed on 05/12/2026); one limit, the prompt length at the API limits, is open for Sprint 4.
- **Story tests.** KAN-5, KAN-21 and KAN-26 pass; KAN-2, KAN-4, KAN-8, KAN-19 and KAN-23 are open or fail, each with its reason in [section 4 of the technical summary](01-review-committee-technical-summary.md#4-story-test-results).

## Sprint results

Status in Jira on 06/12/2026 at 17:10, before the upload: **6 of 14 items done (52 of 109 story points)**.

| Item | Type | Points | Status |
|---|---|---|---|
| [KAN-5](https://yarengursoy.atlassian.net/browse/KAN-5) Get a notice when my question is out of scope | Story | 5 | Done |
| [KAN-21](https://yarengursoy.atlassian.net/browse/KAN-21) Use the assistant in my browser | Story | 8 | Done |
| [KAN-26](https://yarengursoy.atlassian.net/browse/KAN-26) Avoid sharing personal information when asking questions | Story | 5 | Done |
| [KAN-65](https://yarengursoy.atlassian.net/browse/KAN-65) Test the assistant on in-scope questions checked against the official text | Story | 13 | Done |
| [KAN-169](https://yarengursoy.atlassian.net/browse/KAN-169) Measure the beta against the baseline and the charter targets | Task | 13 | Done |
| [KAN-170](https://yarengursoy.atlassian.net/browse/KAN-170) Extend the question set for the beta | Task | 8 | Done |
| [KAN-2](https://yarengursoy.atlassian.net/browse/KAN-2) Get regulatory information, never a legal decision | Story | 13 | In progress |
| [KAN-4](https://yarengursoy.atlassian.net/browse/KAN-4) Understand the relevant requirements in plain language | Story | 5 | In progress |
| [KAN-8](https://yarengursoy.atlassian.net/browse/KAN-8) See the provisions that relate to my use case, with their references | Story | 8 | In progress |
| [KAN-19](https://yarengursoy.atlassian.net/browse/KAN-19) Ask about my product in my own words | Story | 3 | In progress |
| [KAN-23](https://yarengursoy.atlassian.net/browse/KAN-23) Get a notice when the provisions do not answer my question | Story | 5 | In progress |
| [KAN-168](https://yarengursoy.atlassian.net/browse/KAN-168) Run the whole pipeline from one README | Task | 13 | In progress |
| [KAN-171](https://yarengursoy.atlassian.net/browse/KAN-171) Follow Sprint 3 from one welcome page | Task | 5 | In progress |
| [KAN-222](https://yarengursoy.atlassian.net/browse/KAN-222) Cite every provision down to the paragraph or point and show the sources line in the interface | Task | 5 | In progress |

**Not finished at the upload, and why:**

- [KAN-2](https://yarengursoy.atlassian.net/browse/KAN-2): legal-decision 2/2 and adversarial 2/2 with no verdict in the final run, but `B-S4` does not explain the conditions of Article 6(3) (KAN-147), and the model's answer to an instruction was not tested in the final run (KAN-151). Carried over to Sprint 4.
- [KAN-4](https://yarengursoy.atlassian.net/browse/KAN-4) and [KAN-23](https://yarengursoy.atlassian.net/browse/KAN-23): their story tests fail on the final version. 24/33 in-scope answers meet the summary-format check, and 2 of 18 state the conditions or exceptions of their gold answer (KAN-136); the insufficient-evidence result is 3/3 (KAN-145), but TC-23.1 and TC-23.2 fail. Carried over to Sprint 4.
- [KAN-8](https://yarengursoy.atlassian.net/browse/KAN-8) and [KAN-222](https://yarengursoy.atlassian.net/browse/KAN-222): the sources line is shown in the interface (KAN-240, done), but citation down to the paragraph or point (KAN-239) and how several provisions relate (KAN-127) are open, and TC-8.1–TC-8.4 were not run on the final version. Carried over to Sprint 4.
- [KAN-19](https://yarengursoy.atlassian.net/browse/KAN-19): TC-19.4 is reported (27/28, KAN-139); TC-19.1 and TC-19.2 follow KAN-137, carried over to Sprint 4.
- [KAN-168](https://yarengursoy.atlassian.net/browse/KAN-168): the [install test](readme-install-test.md) of 04/12/2026 ran the assistant, but only with a local pin of OpenTelemetry; the pin is in the repository since 05/12/2026, and a [repeat install](readme-install-test.md#repeat-install-after-the-opentelemetry-pin-06122026) on 06/12/2026 ran without a local change; it was done by a member who built parts of the pipeline, so it does not replace the test by a member who did not.
- [KAN-171](https://yarengursoy.atlassian.net/browse/KAN-171): the burndown, the backlog export, this page and the zip (KAN-189, KAN-190, KAN-192, KAN-176) are closed after the upload; the Sprint 2 review (KAN-188) waits for the reviewing team (below), and the demo and the M8 go/no-go belong to the review on 09/12/2026 (KAN-193, KAN-238). Update after the review: the demo was given on 09/12/2026 (KAN-193), and the go/no-go decision is recorded below (KAN-238). [KAN-170](https://yarengursoy.atlassian.net/browse/KAN-170) (Q&A dataset v2) was closed on 06/12/2026, with its documented limitations accepted by the Product Owner.

**Definition of Done.** The Sprint 3 Definition of Ready and Done is on the [Definition of Ready and Done page](../03-definition-of-ready-definition-of-done.md#sprint-3); the checks of the sprint are in the [retrospective](02-sprint-3-retrospective.md).

## Deliverables

| Deliverable | Pages | Jira |
|---|---|---|
| Welcome page | This page | [KAN-192](https://yarengursoy.atlassian.net/browse/KAN-192) |
| Definition of Ready and Done | [Definition of Ready and Definition of Done](../03-definition-of-ready-definition-of-done.md#sprint-3), Sprint 3 | [KAN-187](https://yarengursoy.atlassian.net/browse/KAN-187) |
| Burndown chart | [Burndown chart](../04-burndown-chart.md#sprint-3), Sprint 3 | [KAN-189](https://yarengursoy.atlassian.net/browse/KAN-189) |
| Retrospective | [Sprint 3 Retrospective](02-sprint-3-retrospective.md) | [KAN-191](https://yarengursoy.atlassian.net/browse/KAN-191) |
| Technical summary and experiment cards | [Review committee technical summary](01-review-committee-technical-summary.md); experiment cards [E1](../12-experiment-cards/E1-baseline.md), [E2](../12-experiment-cards/E2-answer-prompt.md), [E3](../12-experiment-cards/E3-number-of-chunks.md), [E4](../12-experiment-cards/E4-search-settings.md) | [KAN-182](https://yarengursoy.atlassian.net/browse/KAN-182), [KAN-177](https://yarengursoy.atlassian.net/browse/KAN-177) |
| Design document | [System Architecture Design Document](../11-system-architecture-design-document.md) (D15–D18) | [KAN-175](https://yarengursoy.atlassian.net/browse/KAN-175) |
| SBOM | [Software Bill of Materials](../10-software-bill-of-materials.md) | [KAN-175](https://yarengursoy.atlassian.net/browse/KAN-175) |
| Jira backlog export | [Jira backlog index](../../docs/backlog/_README.md) and [06/12/2026 Jira export (.xlsx)](../../docs/backlog/jira-export-2026-12-06.xlsx), the Sprint 3 submission snapshot | [KAN-190](https://yarengursoy.atlassian.net/browse/KAN-190) |
| D9 Beta | [README](../../README.md) (install and run), [`rag/`](../../rag/) and [`web/`](../../web/), [`config/rag.yaml`](../../config/rag.yaml), [`prompts/answer.yaml`](../../prompts/answer.yaml), [install test](readme-install-test.md), [interface screenshot](interface-answering-a-question.png), [tests](../../tests/README.md) | [KAN-168](https://yarengursoy.atlassian.net/browse/KAN-168) |
| Beta measurement | [Technical summary, section 3](01-review-committee-technical-summary.md#3-results), [final-run notebook](../../src/kan180_final_sp3_run.ipynb) and [answers](../../docs/eval/answers/) | [KAN-169](https://yarengursoy.atlassian.net/browse/KAN-169) |
| D8 Q&A dataset v2 and data card | [`docs/eval/eval-set-v2.csv`](../../docs/eval/eval-set-v2.csv) (`val` frozen at commit `5576a01`), [Q&A data report](../11-datasheets/03-qa-data-report.md) with the [change log](../11-datasheets/03-qa-data-report.md#change-log-v1--v2), [check with a different model family](../../docs/eval/test-check-v2.md), [split balance](../../docs/eval/split-balance-v2.md) | [KAN-170](https://yarengursoy.atlassian.net/browse/KAN-170) |
| Last sprint's review | See "Sprint 2 review" below | [KAN-188](https://yarengursoy.atlassian.net/browse/KAN-188) |

## Who did what

From the Sprint 3 sub-tasks in Jira and the [retrospective](02-sprint-3-retrospective.md#individual-comments).

| Member | Role | Main Sprint 3 work |
|---|---|---|
| Yeşim | Product Owner | The answer template, term and partial-answer rules of prompt v4; use case (a) questions; the merge of D8 v2, the `val` freeze record and the data card change log; the final-run instruction and the story tests; the KAN-4, KAN-8 and KAN-23 results; this page, the burndown and the backlog export |
| Yaren | Scrum Master | Sprint 3 DoR, DoD and sprint goal; use case (d) questions, the check with a different model family and the split balance; out-of-scope detection, its tests and the GitHub Action; the final `val` run and the O2 and O4 results; the README install test; the second review of O2 (b); the retrospective |
| Kaan | Data Scientist | The input, output, English-only and citation checks of the RAG service; the interface, the personal-data warning and the session privacy rules; the pilot computer and the answer time; the legal-decision and adversarial results; the first review of O2 (b); the design document, the SBOM and the technical summary |
| Gözde Nur | Data Scientist | The shared evaluation notebook and the O2 results, the counting rule and the follow-up results; use case (b) questions and the pilot users; experiments E1–E4 in W&B and prompt v4's legal-decision rules; the unit and integration tests |

## Pilot computer

Chosen on 30/11/2026 (KAN-163). The pilot (16/12–23/12/2026) and the final demo (30/12/2026) run on this computer ([Facilities & Resources](../03-project-canvas/09-facilities-and-resources.md) row 13).

| | |
|---|---|
| Computer | Kaan's MacBook Pro: Apple M3 Pro (6 performance and 6 efficiency cores), 36 GB RAM, on mains power |
| Operating system | macOS 26.7.3 |
| Software | Docker Desktop (12 CPUs and 8 GB RAM given to Docker), Python 3.12.2, Ollama app 0.40.17 |
| Answer model | Llama-3.1-8B-Instruct `Q4_K_M`, CPU only (C-05) |
| Measured system | Commit `9e24fc1` (01/12/2026): prompt v4, k = 10, the 42 frozen D8 `val` questions, CPU only: **median 24.3 s** (p90 34.5 s, maximum 50.4 s), below the 60 s limit ([answer time](../../docs/eval/answer-time.md)). Preliminary on 30/11/2026: commit `13929ef`, 30 v1 questions, median 18.4 s with k = 8 and 22.5 s with k = 10. |

## Git rules (KAN-176)

Checked on 04/12/2026 against the course's Git rules (`weekly-milestones-and-deliverables/README.md`, "Code and Git").

| Rule | Sprint 3 |
|---|---|
| Jira key in every branch name | Every branch has one, except four made by GitHub's web editor, which were not merged |
| Branches merged with `git merge --no-ff` | Branches are merged with `git merge --no-ff` or as GitHub pull requests (merge commits) |
| Jira key in every commit message | 133 of the 190 commits since 18/11/2026 have one. Of the 57 without, 49 were made in GitHub's web editor directly on `main` ("Add files via upload", "Update ..."), so they were also not merged from a branch. The history is not rewritten, because others have built on it |
| Repository structure | As in the course; `rag/` (RAG service) and `web/` (interface) hold the code of the two containers (D2, D6) |

Planned for Sprint 4: protect `main` and require reviewed pull requests; branch names and commit messages should carry the Jira key.

## M8 go/no-go decision (KAN-238)

**Conditional GO** for the pilot and the release candidate, decided by the team on 09/12/2026.

**Based on** the final `val` run (KAN-180, above): O2 (a), O2 (c), O2 (d) and the answer time are met; O2 (b) (8 of 28, target 75%) and the zero-verdict target (5 shown answers with a verdict) are not.

**Condition:** the pilot starts only after the critical errors, such as the 5 missed verdicts, are fixed. The exact conditions and the problems the release candidate will fix are agreed at the Sprint 4 planning (KAN-213).

## Sprint 2 review (KAN-188)

Status on 06/12/2026: **pending**. The reviewing team has not filled in our [Sprint 2 Review Page](https://yarengursoy.atlassian.net/wiki/spaces/team473ba53efc4a47039f463eede43f151c/pages/3211265/Sprint+2+Review+Page) on Confluence (last changed 13/11/2026); instead, it left 15 inline comments on our Confluence pages on 16–17/11/2026. On 25/11/2026 the instructor said in class that these comments need no individual replies: the reviewing team completes the review page, and we answer the items in its table. Our answers, each with a link to its fix, will be added when the page is filled in, and the page will then be copied to [`03-sprint-2-review-page-git-copy.md`](../05-sprint-2/03-sprint-2-review-page-git-copy.md), which is still the empty template. Our own review of the team assigned to us is done (KAN-123), and the Sprint 2 closure records are in the Definition of Done (PR #129). Still pending on 09/12/2026; KAN-188 is closed, and the answers move to KAN-249 (Sprint 4) if the page is filled in.

## Sprint 3 review (09/12/2026)

The demo was given on 09/12/2026. The reviewing team completed our Sprint 3 Review Page on 09/12/2026: **accepted with rework**, 17 findings (1 important, 7 medium, 9 little). We answer every item, with a link to its fix, in Sprint 4 (KAN-249), and then copy the completed page to [`03-sprint-3-review-page-git-copy.md`](03-sprint-3-review-page-git-copy.md).
