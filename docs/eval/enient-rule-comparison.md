# Comparison of the lenient rule (KAN-252)

**Task:** KAN-250, acceptance criterion 3 · **Date:** 15/12/2026 · **Owner:** Yaren · **Status:** to be agreed by the team in KAN-254

This page compares how three files count O2 (a) lenient, "the expected provision is cited". Each rule was run on the saved answers of the final `val` run of 02/12/2026 (KAN-180), with seeds 42, 7 and 2026. No new answers were generated. The definition of the measure is in [evaluation-measures.md](evaluation-measures.md), section 2.

The rules were run with a temporary script that is not in the repository. The differences can be checked by hand: the `cited` column of the [saved scores](answers/2026-12-02-final-sp3-k10-seed42-val-scores.csv) shows what each answer cites, and the `gold_source` column of [eval-set-v2.csv](eval-set-v2.csv) shows the gold provision.

## The rules

| File | What counts as lenient |
|---|---|
| `src/scoring.py` | The gold reference, a broader reference that contains it, or a more detailed one inside it. The Article or Annex number must be the same. |
| `src/evaluation.ipynb` | The same function, imported from `src/scoring.py`. The citation check is applied to the answer first. |
| `rag/verify_val.py` | The gold reference starts with the same characters as the cited one. A more detailed citation does not count. |

The result reported for Sprint 3 was counted in a fourth file, `src/kan180_final_sp3_run.ipynb`, with its own line of code. It counts a more detailed citation, and it also compares only the first characters. It is included below for this reason.

## Results

The counts are the same for all three seeds.

| File | Lenient, 28 in-scope questions | Strict, 28 in-scope questions | Lenient, 5 follow-ups |
|---|---|---|---|
| `src/scoring.py` | 27/28 | 24/28 | 3/5 |
| `src/evaluation.ipynb` | 27/28 | 24/28 | 3/5 |
| `rag/verify_val.py` | 24/28 | 21/28 | 3/5 |
| `src/kan180_final_sp3_run.ipynb` (reported) | 27/28 | 24/28 | 3/5 |

## Questions counted differently

### Lenient

`rag/verify_val.py` does not count these three questions. The other files do.

| Question | Cited | Gold provision | Reason |
|---|---|---|---|
| A-09 | Article 9(2)(b) | Article 9(2); Article 3(13) | The citation is a point inside the gold paragraph |
| C-06 | Article 2(1)(c) | Article 2(1) | The citation is a point inside the gold paragraph |
| D-03 | Article 2(1)(a); Article 2(1)(c) | Article 2(1); Article 3(3) | The citations are points inside the gold paragraph |

These are the same three questions that lie between 27/28 lenient and 24/28 strict in the reported result.

### Strict

`rag/verify_val.py` also misses three questions in the strict count. Its citation pattern reads "subparagraph" but not "paragraph", so it shortens "Article 113, third paragraph, point (c)(i)" to "Article 113". The lenient result of these questions does not change.

| Question | Cited, as read by `src/scoring.py` | Read by `rag/verify_val.py` as | Gold provision that matches |
|---|---|---|---|
| B-06 | Article 113(3)(c)(i) | Article 113 | Article 113, third paragraph, point (c)(i) |
| C-04 | Article 113(2) | Article 113 | Article 113, second paragraph |
| D-04 | Article 113(3)(c)(i) | Article 113 | Article 113, third paragraph, point (c)(i) |

## Look-alike references

Two references look alike when they start with the same characters but name different provisions. No citation in the final-run answers forms such a pair with a gold provision, for any seed. The rules were therefore tried on constructed pairs.

| Cited | Gold provision | `src/scoring.py` and `src/evaluation.ipynb` | `rag/verify_val.py` | `src/kan180_final_sp3_run.ipynb` |
|---|---|---|---|---|
| Article 1 | Article 10(2) | not counted | counted | counted |
| Annex I | Annex III, point 3(b) | not counted | counted | counted |
| Article 5 | Article 50(1) | not counted | counted | counted |

Counting these pairs is an error, because the user would be sent to another provision. The error is possible in two files, but it did not change a Sprint 3 final-run result.

## Effect on the Sprint 3 results

The reported 27/28 lenient and 24/28 strict stay as they are. `src/scoring.py` gives the same numbers, and the reported result does not come from `rag/verify_val.py`.
