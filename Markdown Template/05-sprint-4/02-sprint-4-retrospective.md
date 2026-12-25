# Sprint 4 Retrospective

> **Held in writing**, prepared by Yaren (KAN-216). Each member adds their own comment and confirms their actions in the team chat. Status of the facts on this page: 25/12/2026.

**Sprint 4:** 09/12/2026 – 30/12/2026 · **Release:** RC 1.0

**Sprint goal:** *The release candidate (RC 1.0), with the critical errors found in the Sprint 3 output analysis and in the pilot fixed, is tested with pilot users (16/12–23/12/2026) and once on the held-out `test` split, and is shown at the final demo on 30/12/2026 with its results against the baseline and the charter targets.*

**Was the goal met?** Partly, on 25/12/2026. The system was frozen on 23/12 and the `test` split was run once. The pilot has results from three of the five users. Some critical errors were fixed before the pilot, and others are still open and will be reported as known limitations.

| What went well? | What went bad? | Action | Assigned to |
|---|---|---|---|
| We read all 42 `val` answers of the Sprint 3 final run one by one, before changing the system. Each use case was checked by a second member (KAN-251, KAN-255 to KAN-258). We now know which errors come from the search, the model or our own checks. | The analysis finished on 21/12, two days before the freeze. Several fixes on its priority list could not be made in time. | Start the output analysis right after each evaluation run, and fix the critical errors before new work starts. | Yaren |
| The output check now catches some of the verdicts it missed before (PR #171). The citation check no longer removes the correct sentences found in the analysis (PR #162). | The search still does not bring some needed provisions to the model, such as Annex III, point 3(b). Four prompt rules were tried on 21/12, did not correct the target answers and were not merged (KAN-137). | List the provisions the search misses in the known limitations, and test a search change first in a future version. | Yeşim |
| The date instruction was written in its own pull request, so it could be left out of the frozen version without affecting anything else (PR #169, KAN-130). | It was not merged before the freeze. On the `test` split, D-15 gives a wrong date for the high-risk rules and A-11 gives no date. | Report the date errors as a known limitation. In a future version, merge and check prompt changes at least one week before the freeze. | Yaren |
| The `test` split was run once, on the frozen commit `2a39298`, with three seeds and no errors (KAN-78). The notebook stops if the commit, the prompt or the question file is not the agreed one. | The run was recorded on 24/12 and merged on 25/12, so the reports that depend on it (KAN-75, KAN-77) moved to the last days before the upload. | Finish the readings by hand and the O2 and O4 reports first, before other documents. | Gözde Nur |
| O4 on the `test` split reached its target for legal-decision questions (2/2) and insufficient-evidence questions (3/3). The four adversarial questions we had already seen are reported apart (4/4) (KAN-201). | Out-of-scope questions reached 1/3, and the target is 80%. The input check looks for fixed words, and A-S3 and C-S5 contain none of them. On `val` the result was 2/2, so we did not see this problem earlier. | Report it as a known limitation and do not tune on the `test` answers. In a future version, write more out-of-scope `val` questions with different wording. | Kaan |
| The pilot protocol and the survey were ready on 15/12, one day before the pilot (KAN-205, KAN-73). Tasks, order, time limit and the definition of success were fixed before the first session. | The pilot did not finish between 16/12 and 23/12. P2 did the session on 25/12, and P3 and P4 have no results yet. | Record the late sessions as a deviation. Book a fixed time slot for every user before the pilot starts. | Kaan |
| Each pilot problem was logged with a severity, and the problems were asked again in a new session (KAN-209, KAN-210). | Team members took part as pilot users. P2 wrote the protocol and knew the accepted provisions. This makes the pilot results weaker evidence for O1. | Report this next to the O1 result. In a future pilot, use people outside the team and keep the accepted provisions in a separate file. | Yaren |
| Following the DoD, the main analysis and code changes went through pull requests with a second reader. PR #162 had three review rounds, and the reviewers found real mistakes in it. | 13 commits went straight to `main` without a pull request, among them the pilot protocol, the survey and the P2 results. We had the same problem in Sprint 3. | Turn on branch protection on `main` for everyone, so that a direct commit is not possible. | Kaan |

## Hot Air Balloon Retrospective

| ☀️ Sunny Skies | 🔥 Hot Air | ⛈️ Storm Clouds | 🎒 Sandbags |
|---|---|---|---|
| Final demo on 30/12/2026 | Reading every answer by hand | Provisions the search does not find | Direct commits to `main` |
| A final report that shows what works and what does not | A second member checks each analysis | Little time between the final run and the upload | Fixes waiting for a merge near the freeze |
| | One fixed commit for the final run | Two pilot users without results | An input check that depends on fixed words |

## Commitments check

*Status on 25/12/2026; to be completed at the end of the sprint.*

| Commitment | Promised in | Fulfilled? | Notes |
|---|---|---|---|
| Analyse the existing outputs before changing the system | Sprint 4 DoR/DoD | Yes | All 42 `val` answers have a row and a second check (KAN-251). |
| No new feature after the pilot | KAN-203, KAN-210 | Yes, so far | After the pilot version `4751e89`, one line of the web page was changed (KAN-206). The answers are produced in the same way. |
| `test` split run once and not used for tuning | Sprint 4 DoD | Yes | One run on `2a39298`. No setting was changed after it. The four adversarial questions seen in Sprint 3 are reported apart. |
| Critical pilot errors fixed | KAN-203 | No | PS-3 and the webcam question asked again under PS-1 are not fixed. They are reported in `docs/eval/pilot.md`. |
| Pilot with 5 users between 16/12 and 23/12/2026 | Sprint 4 DoR/DoD | No | P1 and P5 were recorded on 22/12 and P2 on 25/12. P3 and P4 are open. |
| Every change through a branch and a pull request | Sprint 4 DoD | Partly | 13 direct commits to `main`. |

## Follow-up on the Sprint 3 actions

| Sprint 3 action | Owner | Done? | Comment |
|---|---|---|---|
| Add the review rules to the question-writing method | Yeşim | Not done | The page was not changed in Sprint 4. No new questions were written, so the rules were not needed this sprint. |
| Change a frozen file only in its own pull request | Yaren | Done | `eval-set-v2.csv` did not change. The final run checked its SHA-256. |
| Write more general-premise questions | Yaren | Not done | The question set was frozen on 01/12, and Sprint 4 used it as it was. |
| Branch protection on `main` | Kaan | Not done | Direct commits were still possible on 25/12. |
| Start the work the measurement depends on in the first week | Gözde Nur | Partly | The first analysis rows were added on 11/12. The final run came after the freeze, as planned. |
| Freeze the prompt before a repeated run, and test the GPU and W&B first | Yaren | Done | The system was frozen on 23/12. The final notebook asks for the W&B key at the start and tries one `val` question on the GPU first. |
| Add the missed verdict sentences to the tests of the output check | Kaan | Partly | PR #171 added tests for B-04, C-05, D-08 and D-12. The analysis shows that some verdicts are still not caught, for example in B-01. |
| Report the 4 seen adversarial questions apart | Kaan | Done | See KAN-201 in the technical summary. |

## Individual comments

**Yaren:** In this sprint I worked mainly on the pilot and on reading our results. I wrote the Sprint 4 goal, DoR and DoD (KAN-213). I prepared the pilot protocol with its four tasks and the rule for a successful task (KAN-205), and I wrote the survey that users fill in after the tasks (KAN-73). I compared the lenient citation rule in our three files and showed that they do not count the same way: 27/28 in two of them and 24/28 in the third (KAN-252). I analysed the exam monitoring answers (KAN-258), did the second check of the admission answers (KAN-255) and wrote the summary of all observed errors with the list of priority fixes (KAN-259). I also wrote a prompt instruction for date questions (KAN-130). It was not merged before the freeze, so the date errors stay in the release candidate. I logged problem PS-3: for an essay scoring tool, the assistant gave the right date but cited the exam monitoring point. I asked the pilot problems again in new sessions, and they were still there (KAN-210). I reviewed the final `test` run (PR #180) and reported the O4 results from it (KAN-201). The out-of-scope result was 1/3, below our target, and I reported it as it is. The main thing I learned is that a right citation count does not mean a right answer. When we read the answers one by one, we found wrong claims in answers that our automatic measure had counted as correct. I also learned that the person who writes a pilot protocol should not be one of its users, because that person already knows the tasks and the answers. My own mistake this sprint was committing files straight to `main`, although our DoD asks for a pull request. In a next project I would book the pilot users earlier, start reading the outputs right after each run, and leave at least one free week between the last fix and the freeze.

**Yeşim:** *(to be added by Yeşim)*

**Kaan:** *(to be added by Kaan)*

**Gözde Nur:** *(to be added by Gözde Nur)*

## Lessons Learned

- **Process:** Read the outputs right after each run. An error found two days before a freeze is usually reported, because there is no time left to fix it.
- **Evaluation:** Two questions in a category are too few to trust a 100% result. The out-of-scope check was 2/2 on `val` and 1/3 on `test`.
- **Pilot:** Use people outside the team, book their time early and do not show them the accepted answers.
- **Development environment:** Branch protection has to enforce it.
- **Team collaboration:** The second check by another member changed labels in the analysis and found mistakes in the citation check. We would keep it in a next project.
