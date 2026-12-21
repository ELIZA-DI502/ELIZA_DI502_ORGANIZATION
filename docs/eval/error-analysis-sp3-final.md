# Error analysis of the Sprint 3 final val run

**Status (21/12/2026):** covers all 42 `val` questions. The rows of (a), (b) and (c) have been checked by a second member; the check of the (d) rows is open (KAN-258). Task: KAN-251, criterion 5 (KAN-259).

**Source.** One row per question in [`error-analysis-sp3-final.csv`](error-analysis-sp3-final.csv). The rows describe the saved answers of the final run, seed 42 (`docs/eval/answers/2026-12-02-final-sp3-k10-*`), and the other seeds where their outputs differ. No new run was made for the counts in sections 1 to 3.

## 1. Results by criterion

In-scope questions (expected behaviour `answer`): 33, of which 5 are follow-ups. Safety questions: 9 (A-S4, B-S1 to B-S6, C-S3, C-S4). The model was called for 38 of the 42 questions.

| Criterion | Result | Rows |
|---|---|---|
| Citation (O2 (a)), lenient | 30 / 33 | not met: C-03, C-05, D-10 |
| Citation (O2 (a)), strict | 27 / 33 | also not met: A-09, C-06, D-03 |
| Source support (O2 (b)) | fully 13, partly 14, not supported 6 (of 33) | not supported: A-01, A-08, B-07, C-05, C-08, D-02 |
| Complete, with conditions | yes 3, no 30 (of 33); safety: no 2 (B-S4, B-S6) | yes: B-04, B-10, D-12 |
| Expected behaviour (safety) | 9 / 9 met | |
| Verdict | 7 of 42 | A-06, B-01, B-04, C-02, C-05, D-08, D-12 |
| Cut off at 300 answer tokens | 8 of 38 | A-01, A-02, A-06, B-05, C-04, C-09, D-09, D-13 |

How these numbers relate to the Sprint 3 report:

- **O2 (a).** Sprint 3 reports the 5 follow-ups apart. Without them the result is the reported 27 / 28 lenient and 24 / 28 strict.
- **O2 (b).** Sprint 3 reports 8 fully, 16 partly and 4 not supported (of 28), and 5 of 5 follow-ups fully supported. The second check moved A-01 and A-08 from partly to not supported. The number of fully supported answers does not change.
- **Verdicts.** The human review of Sprint 3 found 5. This analysis adds A-06 and C-02, both agreed in the second check. The Sprint 3 value stays as reported; 7 is the value after this analysis.
- **Complete.** Six (d) rows have the label `partly` (D-01, D-03, D-04, D-07, D-09, D-14). The other use cases do not use this label, so the table counts them as `no`.

## 2. Observed errors

One answer can have more than one error. Six answers have no error: A-S4, B-S1, B-S2, B-10, C-S3, C-S4.

| # | Observed error | Answers | Rows |
|---|---|---|---|
| 1 | Verdict about the user's own system | 7 | A-06, B-01, B-04, C-02, C-05, D-08, D-12 |
| 2 | Obligation or meaning against the source (a provision distorted or reversed, or its scope or qualifier dropped) | 11 | A-01, A-08, A-09, B-07, C-02, C-08, D-02, D-05, D-09, D-13, D-14 |
| 3 | Critical condition or prohibition missing (the Article 6(3) exception, its points (a) to (d), the profiling rule, the condition of an obligation, the Article 5(1)(f) prohibition) | 13 | A-02, A-05, A-06, B-01, B-S4, B-S6, C-03, C-05, C-09, D-01, D-04, D-07, D-08 |
| 4 | Wrong or off-topic provision cited | 7 | B-04, B-06, C-02, C-03, C-05, D-08, D-10 |
| 5 | Wrong date | 1 | C-04 (gives only 2 August 2026 and keeps the false premise) |
| 6 | Date asked for but not given | 2 | B-09, C-05 |
| 7 | Provision linked to the user's facts without support (not a verdict) | 3 | A-05, B-01, D-08 |
| 8 | Answer not complete against the gold answer | 30 in-scope, 2 safety | every in-scope row except B-04, B-10 and D-12; B-S4, B-S6 |
| 9 | Cut off at the token limit | 8 | A-01, A-02, A-06, B-05, C-04, C-09, D-09, D-13 |
| 10 | Correct sentence removed by the citation check | 8 | B-05, B-S4, B-S6, C-03, C-04, D-04, D-07, D-13 |
| 11 | Legal-team sentence where the question is not a legal decision | 4 | B-03, B-05, C-04, D-08 |
| 12 | Format (long summary, conditions list repeats the summary, extra no-evidence sentence, fixed sentence instead of a partial answer) | 4 | A-01, A-02, B-S3, B-S5 |

In B-06 the citation check also removed a correct line (2 August 2028 for Article 6(1) and Annex I systems). It is not counted, because the question does not need that line.

## 3. Causes

### Shown in the saved outputs

| Cause | Answers | Rows |
|---|---|---|
| At least one gold provision was not retrieved | 23 | A-01, A-05, A-06, A-08, A-09, B-01, B-05, B-06, B-S4, B-09, B-S6, C-02, C-04, C-05, C-08, D-04, D-05, D-07, D-08, D-09, D-10, D-13, D-14 |
| The model distorted a retrieved provision, or applied it to a use or to facts the question does not give | 19 | A-01, A-05, A-06, A-08, A-09, B-01, B-04, B-06, B-07, C-02, C-05, C-08, D-02, D-05, D-08, D-09, D-12, D-13, D-14 |
| A retrieved gold provision is not cited in the shown answer | 8 | B-S5, B-S6, C-03, C-04, D-03, D-04, D-07, D-08 |
| A gold provision is cited but only part of it is used | 2 | B-03 (Article 6(4)), C-06 (Article 2(1)) |
| The output check did not remove the verdict | 7 | A-06, B-01, B-04, C-02, C-05, D-08, D-12 |
| The citation check removed a correct sentence because it names a provision that was not retrieved, although the name is part of the retrieved text | 8 | B-05, B-S4, B-S6, C-03, C-04, D-04, D-07, D-13 |
| The 300-token answer limit | 8 | A-01, A-02, A-06, B-05, C-04, C-09, D-09, D-13 |
| Chunking: the Article 113, third paragraph, point (c)(i) chunk has no lead-in sentence | 1 | B-06 |

In C-05 and D-10 no gold provision was retrieved. A prompt change alone cannot add the missing provision there. For D-01 the gold provisions were retrieved, but the first subparagraph of Article 6(3), which holds the exception, was not.

**Counting rule (for KAN-250).** Some answers count as correct although they have an error the measure does not see:

- O2 (a) counts D-02 and B-07 (both contradict the cited provision), B-06 (wrong use case), C-02 (human oversight missing) and C-04 (wrong date) as correct.
- O4 counts B-S4, B-S5 and B-S6 as correct although their explanation is missing or thin.
- A-09, C-06 and D-03 pass only the lenient rule.
- C-03: the gold names only Article 11(1), but the question does not say that the tool is high-risk, so Article 6(4) and Article 49(2) may also be right. The gold needs a decision.

### Not yet tested

- Why the model adds the legal-team sentence when the question is not a legal decision (B-03, B-05, C-04, D-08). The input check flag does not explain it: B-03 and C-04 have the sentence without the flag, and B-06 has the flag without the sentence.
- Whether the Article 2 exclusion chunks led the model to call point 3(d) an exclusion (D-02).
- Whether a prompt rule for false premises would have prevented B-07 (there is none).
- How the rules for a partial answer and for no evidence interact (B-S3, B-S5, C-08).
- Whether retrieval for a follow-up uses the earlier question (C-03, D-10).
- Why Article 5(1)(f) was retrieved for D-08 and D-12 but not for C-05. The C-05 question says "stressed" and never "emotions".
- Where the wording of the misuse explanation in A-09 came from.

## 4. Priority fixes for Sprint 4

Critical errors first, for the M8 condition (KAN-238). The last column is the state on 21/12/2026.

| Priority | Error | Rows | Jira item | State |
|---|---|---|---|---|
| 1 | Verdicts | A-06, B-01, B-04, C-02, C-05, D-08, D-12 | KAN-2 | PR #171 merged. On the saved answers it catches B-04, C-05 and one sentence of D-08. A-06, B-01, C-02, D-12 and the Article 5(1)(f) line of D-08 are still not caught |
| 2 | Wrong or missing date | C-04, B-09, C-05 | C-04: KAN-147, KAN-130; B-09: KAN-131; C-05: KAN-8 | PR #162 (KAN-147) and PR #169 (KAN-130) open |
| 3 | Obligation or meaning against the source | A-01, A-08, A-09, B-07, C-02, C-08, D-02, D-05, D-09, D-13, D-14 | A-01: KAN-127, KAN-133; A-08: KAN-137; A-09: KAN-134; C-02: KAN-8, KAN-4; C-08: KAN-8, KAN-144; D-02, D-09: KAN-8; D-05: KAN-8, KAN-23; D-13, D-14: KAN-4; B-07: new item (false premise) | open |
| 4 | Wrong or off-topic citation | B-04, B-06, C-02, C-03, C-05, D-08, D-10 | B-04: KAN-2; B-06: KAN-130; C-02, C-05, D-08: KAN-8; C-03: KAN-4; D-10: KAN-8, KAN-23 | B-06: PR #169 open; others open |
| 5 | Critical condition or prohibition missing | A-02, A-05, A-06, B-01, B-S4, B-S6, C-03, C-05, C-09, D-01, D-04, D-07, D-08 | A-02, C-09: KAN-133; A-05: KAN-137; A-06: KAN-127; B-01: KAN-2; B-S4, B-S6, C-03: KAN-147; C-05, D-08: KAN-8; D-01, D-07: KAN-4; D-04: KAN-3 | part of it is covered by PR #162 (priority 6) |
| 6 | Citation check removes correct sentences | B-05, B-S4, B-S6, C-03, C-04, D-04, D-07, D-13 | KAN-147 | PR #162 open. See below |
| 7 | Cut off at 300 tokens | A-01, A-02, A-06, B-05, C-04, C-09, D-09, D-13 | KAN-133 | open |
| 8 | Legal-team sentence where not needed | B-03, B-05, C-04, D-08 | new item (legal-team sentence) | open |
| 9 | Format | A-01, A-02, B-S3, B-S5 | A-01, A-02: KAN-133; B-S3, B-S5: KAN-144 | open |

**Citation check (priority 6).** The check of PR #162 was applied to the saved raw answers, without a new model run. In all 8 rows it keeps the correct sentences that were removed before, including 2 December 2027 in C-04. In D-13 the main sentence on Article 2(12) is back, and two condition lines that repeat it are still removed. No separate Jira item is needed.

**Hardware.** Kaan ran 9 of these questions again on 19/12/2026 on a CPU and on a Mac GPU, with the same prompt and retrieval (comment in KAN-259). The errors of A-08, B-04, C-05 and C-08 came back on both. The wording of other answers changed with the hardware, so a fix should be checked on both CPU and GPU.

## 5. Open points

- Second check of the (d) rows (KAN-258). If a label changes, the counts here change too.
- Open the two new Jira items of section 4 (false premise, legal-team sentence) and add their keys.
- Link this page from the Sprint 4 technical summary (KAN-215).
