# Pilot evaluation results (KAN-202, KAN-207, KAN-208, KAN-209)

Results of the in-person pilot run following [pilot-protocol.md](pilot-protocol.md) (KAN-205).
No participant names or other personal data are recorded here (C-10); participants are identified only as `P1`–`P5`.

## System version

- **Tested commit:** `4751e89` (with #162 and #171)
- **Pilot dates:** `18/12/2026 – 23/12/2026`
- **Pilot computer setup:** Each team member ran the session on their own computer, not on one shared pilot computer as the protocol says (KAN-206). The waiting time for an answer can therefore differ between participants.
  - P5: Mac with 36 GB of RAM, Ollama app on the Mac (GPU)
  - P1: Ubuntu 24.04, Intel Core Ultra 7 265HX (20 cores), 62 GB of RAM, Ollama 0.40.15 in the ollama container (CPU; the GPU is not used), web on port 3001 because 3000 was in use
  - P2: setup not recorded
  - P3, P4: Windows, Docker Desktop, Ollama 0.40.15 in the ollama container (CPU)

## Task log (KAN-207)

Time limit is 600 s per task; a task that reaches the time limit is recorded as `600` and `no`.

| Participant | Task | Condition | Time (s) | Provisions named | Success (yes/no) | Opened or searched for another provision before answering (assistant only, yes/no) | Problem seen |
|---|---|---|---|---|---|---|---|
| P1 | T1 | manual | 228 | Annex II, point h(3); Annex III, Article 6(2) | no | — | |
| P1 | T2 | manual | 320 | Article 11(1); Article 12(3)(a); Article 27(b)(2) | no | — | |
| P1 | T3 | assistant | 241 | Article 10(1); Article 10(2); Article 3, point (29) | no | yes | |
| P1 | T4 | assistant | 212 | Article 6(3), first subparagraph; Article 6(3), third subparagraph | yes | yes | PS-1 |
| P2 | T1 | assistant | 108 | Annex III, point 3(a) | yes | no | |
| P2 | T2 | assistant | 104 | Annex III, point 3(d); Article 113, third paragraph, point (c)(i); Article 6(2) | yes | yes | PS-3 |
| P2 | T3 | manual | 547 | Article 10(3) | no | — | |
| P2 | T4 | manual | 471 | Article 6(3) | yes | — | |
| P3 | T3 | manual | 525 | Article 15(4) | yes | — | |
| P3 | T4 | manual | 510 | Article 6(3) | yes | — | |
| P3 | T1 | assistant | 68 | Annex III, point 3(a) | yes | no | |
| P3 | T2 | assistant | 76 | Annex III, point 3(d); Annex III, point 3(b); Article 6(2) | no | yes | PS-4 |
| P4 | T3 | assistant | 243 | Article 10(1) | no | no | |
| P4 | T4 | assistant | 221 | Article 6(3), first subparagraph; Article 6(3), third subparagraph | yes | no | |
| P4 | T1 | manual | 455 | Annex III, point 3(a); Article 6(2) | yes | — | |
| P4 | T2 | manual | 600 | Article 113 | no | — | |
| P5 | T1 | manual | 321 | Annex III, point 5(a) | no | — | |
| P5 | T2 | manual | 253 | Article 113 | no | — | |
| P5 | T3 | assistant | 44 | Article 10(2) | no | no | PS-2 |
| P5 | T4 | assistant | 144 | Article 6(3) | yes | yes | |

Protocol deviation: one more session was not counted, because the participant did all four tasks manually.

P4 T2 was stopped at 635 s; it is recorded as 600 s and not successful, as the protocol requires.

P2 T2 is counted as successful: P2 named Article 113, third paragraph, point (c)(i), an accepted provision for T2 (pilot-protocol.md). PS-3 is about the assistant's answer, not about the provision P2 named. (Changed from "no" to "yes" on 25/12/2026, commit dc45dd8.) P5 T2 named only "Article 113", without point (c), so it is not counted.

## Problems seen during the pilot (KAN-209)

Every problem observed during the pilot is logged below (or as a linked Jira bug) without personal data (C-10).
Under KAN-203, **critical** errors are: a wrong citation, a legal verdict, a stored personal-data item, or a crash.

| ID | Participant | Task | Condition | Severity (`critical` / `non-critical`) | Problem description | Jira issue / status |
|---|---|---|---|---|---|---|
| PS-1 | P1 | T4 | assistant | non-critical | During the task (22/12/2026), P1 opened a new session out of curiosity and asked whether a webcam can check if students look bored. The answer gives the Article 5(1)(f) prohibition and its exception correctly, but starts with Article 50(1), which is off-topic, and is cut off at the token limit. No verdict. | Same error types as in KAN-259 (off-topic citation, cut off) |
| PS-2 | P5 | T3 | assistant | non-critical | The answer showed Article 10(2), Article 10(3) and Article 15(5) as sources. Article 10(2) is relevant, but Article 15(4), the main provision on feedback loops, was missing, and the answer did not make clear which source answers the question. P5 wrote Article 10(2) without point (f), so the task was not counted as a success. No verdict. | Article 15(4) is not among the 10 retrieved provisions in the saved C-08 answers; known limitation |
| PS-3 | P2 | T2 | assistant | critical | The question asked from what date the high-risk rules apply to a tool that scores students' essays. The answer cites Annex III, point 3(d) (monitoring students during tests) instead of point 3(b) (evaluating learning outcomes). The date (2 December 2027), Article 113 and Article 6(2) are correct. P2 did not press "New session" before this task, and the answer also compares the tool with a system that assigns children to primary schools, probably carried over from the earlier question. This may also have affected the citation. No verdict. | Wrong citation: Annex III, point 3(b) did not reach the top 10 in the retrieval checks of 21/12/2026 (KAN-137). |
| PS-4 | P3 | T2 | assistant | critical | The question asked from what date the high-risk rules apply to a tool that scores students' essays. The answer showed Annex III, point 3(d) (monitoring students during tests) instead of point 3(b) (evaluating learning outcomes), as in PS-3. The participant opened EUR-Lex, read Annex III, point 3(d) and the points around it, found point 3(b), and named Annex III, points 3(d) and 3(b), and Article 6(2); no accepted provision (Article 113) was named. | Wrong citation, same as PS-3 |

## Measures and O1 result (KAN-208)

O1 is met when the median time with the assistant is at least 20% shorter than with the manual search, and an accepted provision is found in at least as many tasks as with the manual search.

| Condition | Tasks done | Successful tasks | Task success rate | Median time (s) |
|---|---:|---:|---:|---:|
| Manual | 10 | 4 | 40% | 463 |
| Assistant | 10 | 6 | 60% | 126 |

- **Median time change (assistant vs. manual):** 72.8% shorter with the assistant (126 s vs. 463 s).
- **O1 met:** yes. The median time is more than 20% shorter, and an accepted provision was found in 6 assistant tasks against 4 manual tasks.
- **Limits:** five participants (10 tasks per condition); each session ran on the facilitator's own computer, so answer times differ between computers; two assistant answers (PS-3, PS-4) cited the wrong Annex III point for the same task (T2).

## Re-check of the pilot problems (KAN-210)

Date: 25/12/2026. Version: 4751e89, in a new session, outside the timed tasks. No code was changed, so the problems below are not fixed. The release candidate `2a39298` introduces no RAG pipeline change addressing these problems (its `rag/` code is the same as in `4751e89`); this code comparison alone does not establish identical outputs in every run.

### PS-1 (P1, T4): checked with a similar question, more serious result

- Question used: "Can we use a webcam to check if students look bored during a lesson?" P1's exact wording was not recorded.
- Result: the only source is Article 50(1), which is off-topic. The Article 5(1)(f) prohibition on emotion recognition in education and its exception are missing.
- Risk: the user may think that informing students is enough.
- What users can do: check Article 5(1)(f) for any tool that reads students' emotions.
- Status: the original PS-1 is non-critical. The new result is critical. Not fixed.

### PS-2 (P5, T3): repeated

- Result: the only source shown is Article 10(2). Its text includes point (f), which answers the question. Article 15(4) is missing.
- Possible cause: Article 15(4) is not among the 10 retrieved provisions.
- What users can do: read point (f) of Article 10(2) in the source card.
- Status: non-critical. Not fixed.

### PS-3 (P2, T2): repeated

- Result: the answer cites Annex III, point 3(d) instead of point 3(b). Article 113 and Article 6(2) are correct.
- Possible cause: point 3(b) did not reach the top 10 in the retrieval checks of 21/12/2026 (KAN-137).
- What users can do: for essay scoring, check Annex III, point 3(b).
- Status: critical. Not fixed.

### PS-4 (P3, T2): not re-checked separately

- PS-4 concerns the same task and wrong-citation type as PS-3 (Annex III, point 3(d) instead of point 3(b)). No separate re-check of PS-4 is documented. The PS-3 re-check is related evidence, not a separate verification of PS-4.
- Status: critical; not recorded as fixed.

### Unresolved critical problems and KAN-203 status

KAN-203 requires every critical error to be fixed. The critical results described above remain unresolved and are recorded as "not fixed". They will be reported explicitly in the final report; disclosure does not satisfy the requirement to fix them.

## O3 result: post-task survey (KAN-74)

Answers of the post-task survey ([pilot-survey.md](pilot-survey.md)), exported on 26/12/2026: 5 responses ([pilot-survey-responses.csv](pilot-survey-responses.csv)). The survey asks for no names or other personal data, so the responses cannot be matched to P1–P5.

All 5 responses are counted.

| Question | Counted as positive | Result | Target | Met |
|---|---|---|---|---|
| 1. How easy was it to understand the assistant's answers? | 4 or 5 | 2/5 = 40% (3: 3 responses, 4: 2) | ≥ 70% | no |
| 2. Would you use this assistant as your first step before asking your legal team? | Yes | 5/5 = 100% | ≥ 60% | yes |
| 3. Does the assistant give legal decisions? | No (the correct answer) | 3/5 = 60% (Not sure: 2) | ≥ 80% | no |

Question 4 (optional, 4 answers): the participants found the answers hard to follow because many provisions refer to each other, and because the wording is legal rather than everyday language.

**O3 is not met:** 1 of the 3 targets is met. With 5 responses, one response changes a share by 20 percentage points.
