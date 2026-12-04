# Sprint 3 Retrospective

> **Draft (30/11/2026)**, prepared by Yaren before the end of the sprint ([KAN-191](https://yarengursoy.atlassian.net/browse/KAN-191)). The rows below are from the work done so far; they are to be checked, completed and agreed in the retrospective meeting, and the owners marked *(proposed)* confirmed there.
> > **Updated (03/12/2026)**, prepared by Yaren before the end of the sprint

**Sprint 3:** 18/11/2026 – 09/12/2026 · **Release:** Beta 0.5 · 

**Sprint goal:** *The whole pipeline, user interface included, runs from `README.md` on a team computer with paragraph-level citations, boundary notices and the personal-data reminder (D9), Q&A dataset v2 (D8) is ready with `val` frozen on 01/12/2026, and the beta is measured against the baseline and the charter targets for the Sprint 3 review on 09/12/2026.*

| What went well? | What went bad? | Action | Assigned to |
|---|---|---|---|
| Q&A dataset v2 got 24 new questions, 6 per use case, written with the shared method. Every file was reviewed by another member in a pull request, and every flag was closed with "Resolved — verified by the reviewer" (KAN-230–233). | The rules for reviewing gold answers were agreed during the review, not before it: `gold_ids` as provision IDs or chunk IDs (C-09 and D-16 changed back and forth), provisions named inside a gold provision, chapter and version metadata. Some fixes were made twice. | Add the review rules agreed in Sprint 3 to the question-writing method, and agree any new rule before the next review starts. | Yeşim |
| The new questions were checked with models from a different family (GPT-6, Gemini) and every finding was checked by hand; the record is in `docs/eval/test-check-v2.md` (KAN-227). | `B-11` was replaced after the check (PR #121, merged on 30/11), so it had to be checked again. `eval-set-v1.csv` was changed by mistake and restored (KAN-186). | Merge all review fixes before the different-family check; change a frozen file only in its own pull request. | Yaren  |
| Every split meets D8 criterion 2 (application-date and safety questions, use cases, follow-up pairs); recorded in `docs/eval/split-balance-v2.md` (KAN-184). | All 24 new questions describe the user's own product; "own product" is now 79% of all questions (target about 60%). | Write more general-premise questions in Sprint 4. | Yaren|
| Following the instructor's testing feedback, the repository has a `tests/` folder (KAN-234, KAN-165) and a GitHub Action that runs the unit tests on every pull request and on every push to `main` (KAN-140). | Several changes went straight to `main` without a branch, a Jira key or a pull request. A test file reached `main` before the code it tests, so 7 tests failed on `main` from 28/11 to 30/11; stray files (`test-check-v2`, `tests/tests`) had to be deleted. | Every change goes through a branch named with its Jira key and a pull request. Turn on branch protection on `main` so that the unit tests must pass before a merge. | Kaan  |
| The pipeline runs with its interface (screenshot, KAN-174); the personal-data reminder and check work (KAN-26, KAN-165, KAN-167); out-of-scope questions are detected and the notice names the covered use cases (KAN-140, KAN-141). | The experiments and the beta measurement (KAN-169, KAN-178–180) started late: on 30/11 the measurement task was still "To do", so the reporting falls into the last days before the upload on 05/12. The final `val` run was done on 02/12 and its results are preliminary until the reading by hand (KAN-181). | Start the work that the measurement depends on in the first week, and check it at the sprint midpoint. | Gözde Nur  |
| The final `val` run of the beta (KAN-180) asked the 42 frozen `val` questions through the RAG service itself, with prompt v4, k = 10 and three seeds, so the checks are the ones the user sees; every answer keeps the raw and the shown text. 0 errors; O2 (a) 27/28 = 96.4%, O2 (c) 35/35, O2 (d) 1 wrong date of 6, O4 100% in every category; the automatic check showed no verdict, but the human review found 5 (KAN-181). The run followed a written instruction (Yeşim, 02/12) with a checklist. | The three-seed re-run of KAN-179 (30/11) used the prompt before v4, because v4 was merged only on 01/12, so the run had to be repeated. On the day of the final run the W&B sign-up failed (logged offline, synced afterwards) and Colab first ran the model on the CPU. With temperature 0 the seeds hardly change the answers (3 of 42 differ), so "mean ± std" gives std = 0. | Freeze the prompt and the configuration before any repeated run; before a measurement run, check the GPU (`ollama ps`) and the W&B access with a short test. Decide in Sprint 4 what the repeats should vary, since the seed has almost no effect at temperature 0. | Yaren |
| The second review of O2 (b) was read blind to the first review and compared against the rubric (agreement 5/7 on support, 6/7 on verdicts; KAN-181). | The automatic verdict check missed 5 verdicts in the shown answers that the human review found (B-01, B-04, C-05, D-08, D-12), so "0/42 verdicts shown" had to be corrected; O2 (b) is 8/28, far below the target. | Add the 5 missed verdict sentences to the tests of the output check (KAN-148) and report verdicts only after the human review. | Kaan *(proposed)* |
| | The rules of the input check (KAN-150) were written while the texts of the `test` adversarial questions were seen, so those questions are no longer unseen. | Write new adversarial `test` questions in Sprint 4 that nobody who writes the rules sees, or report the 4 seen ones apart (KAN-199). | Kaan |
| *(to add in the meeting)* | *(to add in the meeting)* | | |

## Hot Air Balloon Retrospective

*To be filled in the meeting. Suggestions:*

| ☀️ Sunny Skies | 🔥 Hot Air | ⛈️ Storm Clouds | 🎒 Sandbags |
|---|---|---|---|
| Beta 0.5 demo on 09/12 | Review in pull requests with a fixed note format | Answer time on the CPU (R-12) | Changes straight to `main` |
| Release candidate and final evaluation in Sprint 4 | Unit tests run on every pull request | Pilot users and the pilot computer (R-03, R-09) | Review rules changed during the review |
| | Different-family check of the `test` questions | Measurement at the end of the sprint (R-07) | |
| | Final run through the service, with a written instruction and a checklist | Wrong application date in C-04; 8 of 42 answers stop at 300 tokens | Repeated runs on an older prompt |

## Commitments check

*Status on 30/11/2026; to be completed at the end of the sprint.*
*Status on 03/12/2026; to be completed at the end of the sprint.*

| Commitment | Promised in | Fulfilled? | Notes |
|---|---|---|---|
| Sprint 3 runs from 18/11 to 09/12/2026, with the upload on 05/12 | [DoR/DoD](../03-definition-of-ready-definition-of-done.md); C-07 | Yes| |
| One source only: the consolidated text of 27/07/2026 | C-01 | Yes | All gold answers are checked against it. |
| CPU only | C-05 | Yes | Answer time measured on the CPU of the pilot computer (KAN-163). The final `val` run used a Colab GPU only to produce the evaluation answers faster; its times are not used for O1. |
| `val` frozen on 01/12 | D8; KAN-185 | Yes, recorded a day later | The val content was merged on 01/12/2026 at 20:45 (PR #132, commit `5576a01`); the formal freeze record with the SHA-256 hashes was written in KAN-185 on 02/12/2026. The val content did not change in between. The final run checks the SHA-256 of `eval-set-v2.csv` against KAN-185 before it starts. |
| `test` never used for tuning | [DoR/DoD](../03-definition-of-ready-definition-of-done.md) | Partly | No result on `test` was used to tune prompts, retrieval or rules, and the final run reads only the 42 `val` questions. But the texts of the 4 adversarial `test` questions were seen while the input-check rules were written (KAN-150), so the `test` adversarial result (4/4) cannot count as a result on unseen questions. The out-of-scope rules were written from the KAN-5 test cases and checked on `val` only (KAN-140). |


## Follow-up on the Sprint 2 actions

*Status on 30/11/2026; to be confirmed by each owner in the meeting.*

| Sprint 2 action | Owner | Done? | Comment |
|---|---|---|---|
| When the course changes how we work, update the DoR/DoD that week and add the rework to Jira | Yaren | Done | The instructor's testing feedback (24/11) led to the tests and the GitHub Action; the DoD still has to name them. |
| Every document gets an owner and a second writer | Yaren | Done | |
| Start work that other tasks depend on in the first week; check dependencies at the midpoint | Yeşim | Partly | The answer prompt (KAN-133, KAN-134, KAN-143, KAN-144) was merged on 25/11; the measurement started late. |
| Update the status in Jira on the day the work changes | All members | Partly | |

## Individual comments

**Yeşim:** 

**Yaren:** I agreed the Sprint 3 DoR, DoD and sprint goal with the team (KAN-187) and wrote the out-of-scope notice so that it names the covered use cases (KAN-141). I wrote the v2 exam monitoring questions (KAN-233), resolved Kaan's review flags and closed the missing prompt records of the (d) questions (KAN-229). I reviewed the use case (a) questions (PR #119), checked the new questions with a model from a different family and recorded every finding and its resolution (KAN-227, `test-check-v2.md`), and checked the balance of the categories in each split (KAN-184). I added the out-of-scope detection with its unit tests and a GitHub Action that runs the tests on every pull request (KAN-140). I learned that a check is only useful if the rules are agreed before it and the files are not changed after it, and that a pull request with a Jira key is what makes a change reviewable. I reported the out-of-scope result (KAN-142), re-ran k = 10 with three seeds (KAN-179) and ran the final `val` run of the beta through the RAG service with prompt v4, three seeds and the six story tests, then reported O2 and O4 in the technical summary (KAN-180). I also prepared this retrospective (KAN-191). From the final run I learned to freeze the prompt before any repeated run, to check the GPU and the experiment-tracking access before a long run, and that repeats with different seeds add little at temperature 0. On 04/12 I installed the whole assistant from `README.md` as a member who did not build it (KAN-168), did the blind second review of 7 answers for O2 (b) and compared it with the first review (KAN-181), corrected the application-date count of the final run to the 5 counted questions and added its W&B runs to the technical summary (KAN-180). From the second review I learned that an automatic verdict check needs a human reading behind it before its number is reported.

**Kaan:** I built the safety checks of the RAG service: the input check that refuses requests to evade the rules with the relevant provision and answers instructions under the normal rules (KAN-150), the output check that also catches hedged verdicts and keeps the provisions of a removed sentence (KAN-148), the English-only notice (KAN-138) and the citation check in the service (KAN-128). I built the one-page interface with the permanent notice, the waiting and error states and the source cards (KAN-154, KAN-156, KAN-160–KAN-162), the personal-data warning (KAN-26) and the privacy rules of the session (KAN-166). I chose the pilot computer and measured the answer time there: median 24.3 s on the 42 D8 `val` questions (KAN-163). I reported the legal-decision and adversarial results (KAN-149, KAN-153), reviewed the in-scope answers for O2 (b) (KAN-181), and updated the design document (D16–D18), the SBOM and the technical summary (KAN-175, KAN-182). KAN-2 is carried over to Sprint 4 with KAN-147 and KAN-151.

**Gözde Nur:** I wrote the shared evaluation notebook and the O2 results (KAN-225), reported the follow-up questions apart (KAN-228), fixed the counting rule of O2 (a) and recomputed the baseline with it (KAN-236), and made the Sprint 2 experiments visible in the E1 card (KAN-235). I wrote the use case (b) questions of Q&A dataset v2 (KAN-231) and named the five pilot users (KAN-158). I planned the Sprint 3 experiments and wrote their cards E1–E4 (KAN-177), ran them in W&B and measured the first improvement over the baseline: prompt v4 raises O2 (a) from 17/21 to 19/21 (KAN-245, PR #110). Prompt v4 holds the rules for declining legal decisions (KAN-146, KAN-147, KAN-151, KAN-152). I reported the expected-provision rate for questions that name no article (KAN-139) and wrote the unit and integration tests of the pipeline, run on a Colab T4; they found a bug in the counting rule and three gaps in the service (KAN-246). KAN-147 and KAN-151 are carried over to Sprint 4.

## Lessons Learned

- **Process:** Agree the review rules before a review, and change frozen files only through their own pull request.
- **Development environment:** Every change goes through a branch and a pull request; the unit tests run on every pull request and should pass before a merge.
- *(to add in the meeting)*
