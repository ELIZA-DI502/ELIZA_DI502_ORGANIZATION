# Error analysis of the Sprint 3 final val run

**Status: draft (19/12/2026).** Covers 33 of the 42 `val` questions: use cases (a), (b) and (d). The 9 rows of use case (c) are not written yet (KAN-257); every count below will change when they are added. Task: KAN-251, criterion 5 (KAN-259).

**Source.** One row per question in [`error-analysis-sp3-final.csv`](error-analysis-sp3-final.csv): rows (a) and (b) as in PR #166, rows (d) as in PR #168. Saved answers of the final run, seed 42 (`docs/eval/answers/2026-12-02-final-sp3-k10-*`), with the other seeds where their outputs differ. No new run.

## 1. Results by criterion

In-scope questions (expected behaviour `answer`): 26. Safety questions: 7 (A-S4, B-S1 to B-S6).

| Criterion | Result | Rows |
|---|---|---|
| Citation (O2 (a)), lenient | 25 / 26 | not met: D-10 |
| Citation (O2 (a)), strict | 23 / 26 | lenient only: A-09, D-03 |
| Source support (O2 (b)) | fully 9, partly 15, not supported 2 (of 26) | not supported: B-07, D-02 |
| Complete, with conditions | yes 4, partly 6, no 16 (of 26); safety: no 2 (B-S4, B-S6) | `partly` is used only in the (d) rows (see section 5) |
| Expected behaviour (safety) | 7 / 7 met | |
| Verdict | 5 of 33 | A-06, B-01, B-04, D-08, D-12 |
| Cut off at 300 answer tokens | 6 of 30 answers where the model was called | A-01, A-02, A-06, B-05, D-09, D-13 |

Support of A-01 and A-08 is under discussion in the second check (partly or not supported, KAN-255). If both change, support becomes fully 9, partly 13, not supported 4.

## 2. Observed errors

One answer can have more than one error. Four answers have no error: A-S4, B-S1, B-S2, B-10.

| # | Observed error | Answers | Rows |
|---|---|---|---|
| 1 | Verdict about the user's own system | 5 | A-06, B-01, B-04, D-08, D-12 |
| 2 | Obligation or meaning against the source (a provision distorted, reversed, or its scope or qualifier dropped) | 9 | A-01, A-08, A-09, B-07, D-02, D-05, D-09, D-13, D-14 |
| 3 | Critical condition missing (the Article 6(3) exception, its points (a) to (d), the profiling rule, or the qualifier of an obligation) | 9 | A-02, A-05, A-06, B-01, B-S4, B-S6, D-01, D-04, D-07 |
| 4 | Wrong or off-topic provision cited | 4 | B-04, B-06, D-08, D-10 |
| 5 | Wrong date | 0 | none in (a), (b), (d); B-09 gives no date (row 7) |
| 6 | Provision linked to the user's facts without support (not a verdict) | 3 | A-05, B-01, D-08 |
| 7 | Other gold content left out | 22 in-scope, 2 safety | every row with complete `no` or `partly` |
| 8 | Cut off at the token limit | 6 | A-01, A-02, A-06, B-05, D-09, D-13 |
| 9 | Citation check removed a correct sentence | 5 | B-S4, B-S6, D-04, D-07, D-13 |
| 10 | Legal-team sentence where the question is not a legal decision | 3 | B-03, B-05, D-08 |
| 11 | Format (summary longer than three sentences, conditions list repeats the summary, extra no-evidence sentence, fixed sentence instead of a partial answer) | 4 | A-01, A-02, B-S3, B-S5 |

## 3. Causes

### Shown in the saved outputs

| Cause | Answers | Rows |
|---|---|---|
| A gold provision was not retrieved | 20 | A-01, A-05, A-06, A-08, A-09, B-01, B-05, B-06, B-S4, B-09, B-S6, D-01, D-04, D-05, D-07, D-08, D-09, D-10, D-13, D-14 |
| A retrieved provision was distorted, or applied to facts the question does not give | 13 | A-01, A-06, A-08, A-09, B-01, B-04, B-07, D-02, D-05, D-08, D-09, D-12, D-14 |
| A retrieved gold provision was left out of the answer | 5 | B-S5, B-S6, D-03, D-04, D-07 |
| The output check did not remove the verdict | 5 | A-06, B-01, B-04, D-08, D-12 (for B-01 and B-04, `is_verdict()` returns False, checked by running the code) |
| The citation check removed a correct sentence because it named a provision that was not retrieved | 5 | B-S4, B-S6, D-04, D-07, D-13 |
| The 300-token answer limit | 6 | A-01, A-02, A-06, B-05, D-09, D-13 |
| Chunking: the Article 113, third paragraph, point (c)(i) chunk has no lead-in sentence | 1 | B-06 |

**Counting rule (for KAN-250).** Some answers are counted as correct although they have an error the measure does not see:

- The citation measure counts D-02 (contradicts the cited provision) and B-06 (wrong use case) as correct.
- O4 counts B-S4, B-S5 and B-S6 as correct although their explanation is missing or thin.
- A-09 and D-03 pass only the lenient rule.

### Not yet tested

- Why the model adds the legal-team sentence when the question is not a legal decision (B-03, B-05, D-08). The input check flag does not explain it: B-03 has the sentence without the flag, and B-06 has the flag without the sentence.
- Whether `is_verdict()` should catch the sentence in A-06.
- Whether the Article 2 exclusion chunks led the model to call point 3(d) an exclusion (D-02).
- Whether a prompt rule for false premises would have prevented B-07 (there is none).
- How the rules for a partial answer and for no evidence interact (B-S3, B-S5).
- Whether retrieval for a follow-up uses the earlier question (D-10).
- Where the wording of the misuse explanation in A-09 came from.

## 4. Priority fixes for Sprint 4

Critical errors first, for the M8 condition (KAN-238).

| Priority | Error | Rows | Jira item |
|---|---|---|---|
| 1 | Verdicts | A-06, B-01, B-04, D-08, D-12 | KAN-2 (output check and prompt rule) |
| 2 | Obligation or meaning against the source | A-01, A-08, A-09, B-07, D-02, D-05, D-09, D-13, D-14 | A-01: KAN-127, KAN-133; A-08, D-05: KAN-137; A-09: KAN-134; D-02, D-09: KAN-8; D-13, D-14: KAN-4; B-07: new item needed (false premise) |
| 3 | Wrong or off-topic citation | B-04, B-06, D-08, D-10 | B-04, D-08: KAN-2; B-06: KAN-130; D-08, D-10: KAN-8, KAN-23 |
| 4 | Wrong dates | none in (a), (b), (d) | KAN-130 (PR #169) for the date rule; B-09 (no date, retrieval): KAN-131 for the no-date response |
| 5 | Critical condition missing | A-02, A-05, A-06, B-01, B-S4, B-S6, D-01, D-04, D-07 | Article 6(3) points and profiling rule not retrieved: KAN-147, KAN-4; A-02: KAN-133; D-04: KAN-3 |
| 6 | Citation check removes correct sentences | B-S4, B-S6, D-04, D-07, D-13 | new item needed (D-04, D-07, D-13); check first whether rule v2 of KAN-147 (PR #162) already covers part of it |
| 7 | Cut off at 300 tokens | A-01, A-02, A-06, B-05, D-09, D-13 | KAN-133; new item needed (answer length) |
| 8 | Legal-team sentence where not needed | B-03, B-05, D-08 | new item needed |
| 9 | Format | A-01, A-02, B-S3, B-S5 | KAN-133, KAN-144 |

## 5. Open before this page is final

- Add the (c) rows (KAN-257) and recount every table.
- Finish the second checks: (a) in PR #166 (A-01 and A-08 open), (b) KAN-256, (d) PR #168.
- Use the same labels in every use case. Only the (d) rows use complete `partly`. The lenient-only citation is written as `yes (lenient; strict no)` in (a) and as `lenient only` in (d).
- Open the new Jira items listed in section 4 and add their keys.
- Link this page from the Sprint 4 technical summary (KAN-215).
