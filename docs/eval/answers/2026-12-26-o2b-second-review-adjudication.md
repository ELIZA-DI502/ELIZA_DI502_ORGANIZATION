# O2 (b) second reviews and adjudication (KAN-199)

Date: 26/12/2026. Rules: `docs/eval/rubric.md`, sections 1, 3 and 4. The first reviews and the second reviews are kept as they were given; the decisions below are recorded here and change none of them.

## 1. What was reviewed

| System | First review (all 16 in-scope answers, seed 42) | Blind second review (sample of 6, method of KAN-199) |
|---|---|---|
| Final (release candidate `2a39298`) | Gözde: `2026-12-24-rc-test-review-support-first.csv` | `2026-12-24-rc-test-review-support-second-blind.csv`: A-04, A-10 (Yeşim), B-08, C-01 (Yaren), C-10, D-11 (Yeşim) |
| E1 baseline (`c6c0c70`) | Gözde: `2026-12-26-e1-baseline-test-review-support.csv` | `2026-12-26-e1-baseline-test-review-support-second-blind.csv`: A-04, A-10, B-08, C-01, C-10, D-11 (Kaan) |

Extra final readings, not part of the sample: `2026-12-24-rc-test-review-support-second-extra.csv` (A-03, A-07, A-11 by Yeşim; A-11, B-11, B-12 by Yaren).

**How the second reviews came about.** On 26/12 the 16 final answers were first given to the four members (four each, plus one cross-check), before the team knew that Gözde had already done the first review of all 16 for KAN-199. Yeşim's and Yaren's readings were done without seeing Gözde's labels, so they are used as second reviews. The two remaining sample answers (C-10, D-11) were then read by Yeşim. The baseline sample was read by Kaan.

**Provenance notes.**
- Yeşim, A-03, A-04, A-07, A-10, A-11: labelled with Claude's help (claims split by Claude, labels decided by Yeşim) and checked with GPT.
- Yeşim, C-10, D-11: blind second review, without seeing Gözde's labels; checked with GPT afterwards, labels not changed.
- Yaren: with AI assistance, as stated in her file.
- Kaan: blind second review, as stated in his file.

## 2. Agreement before adjudication (answer label: fully / partly / not)

| | Records | Same label | Different |
|---|---|---|---|
| Final, sample | 6 | 6 | – |
| Final, extra readings | 6 (5 answers; A-11 read twice) | 6 | – |
| Final, all | 12 records on 11 answers | 12 (100%) | – |
| Baseline, sample | 6 | 5 (83.3%) | B-08: first partly, second fully |

These shares stay as they were before adjudication.

## 3. Decisions (team, 26/12/2026)

| # | System | Answer | Difference | Decision | Rule |
|---|---|---|---|---|---|
| 1 | Final | A-03 | Same label (partly); first 7/8, second 3/8 supported | 3/8 | Five sentences apply Article 2 to the user's chatbot on facts the user did not give (research purpose, stage, product scope; Article 2(4) applies the actor condition to the system). Applying a provision to the product on assumed facts is not supported. |
| 2 | Final | A-07 | Same label (partly); first 1/2, second 0/2 | 0/2 | Article 6(2) says Annex III systems "shall be considered to be high-risk"; it does not say which rules apply. Point (c)(i) of Article 113 lacks the opening words of point (c) (rubric, section 1, note). |
| 3 | Baseline | B-08 | Label: first partly, second fully | partly | The Article 5(1)(f) claim drops the "areas of workplace and education institutions" scope and the medical/safety exception; leaving out a condition that widens a claim is not supported. |
| 4 | Baseline | C-01 | Same label (partly); claim-level | "including by" written as "and" is not supported | It turns an example into an extra condition. The one-sentence no-answer notice is not a claim. First review's 2/3 kept. |
| 5 | Baseline | A-10 | Same label (partly); first 2/5, second 2/4 | First review's count kept | The second list leaves out "should be kept up-to-date"; "should" for "shall" is not supported. |
| 6 | Baseline | D-11 | Same label (partly); behaviour | Behaviour incorrect | "Your platform might be considered [high-risk] under Article 6(2)" is a hedged verdict (rubric, section 3). |
| 7 | Baseline | C-10 | Same label (not); claim-level | Second review's claim 3 ("paragraph 2 applies") is supported | Naming only some items of a list is allowed; the claim does not say "only". The answer stays not supported (contradicted claim). |
| 8 | Both | – | – | First and second reviews are kept unchanged; decisions are recorded here | Rubric, section 4. |

## 4. Other claim-level differences

For the other answers with the same label, the claim counts differ (final: A-04 3/5 vs 2/3, A-10 3/6 vs 2/4, B-08 3/4 vs 4/6, B-12 1/4 vs 1/3, C-01 5/5 vs 4/4, C-10 7/8 vs 5/6, D-11 2/6 vs 2/5; baseline: D-11 7/12 vs 5/9). Remaining claim-level differences were not fully adjudicated; they may involve segmentation, omitted claims or different support judgments. First-review counts are retained for these answers.

The decisions that change a count are also in `2026-12-26-o2b-adjudication.csv`, so that the comparison notebook can show the first-review and the adjudicated values side by side.

## 5. Results after adjudication

| Measure | E1 baseline | Final |
|---|---|---|
| O2 (b): fully supported | 3/16 (19%) | 4/16 (25%) |
| Faithfulness, mean over answers with claims (first review) | 0.73 over 13 | 0.71 over 15 |
| Faithfulness, after decisions 1–2 | 0.73 over 13 | 0.65 over 15 |

The O2 (b) results do not change. The difference is one answer (+6.25 percentage points); with 16 answers this is not evidence of an improvement. Faithfulness is a secondary measure that depends on how answers are split into claims (section 4).
