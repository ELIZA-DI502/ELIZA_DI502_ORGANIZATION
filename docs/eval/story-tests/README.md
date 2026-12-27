# User story tests (KAN-214)

This package records the user-story acceptance checks, including completed and not-run cases. Each acceptance criterion is a test case; the completed ones were run on the release candidate `2a39298` (interface on a team computer, or a script on saved answers). One row per test case: `story-tests.csv` (the same table as `story-tests.xlsx`, sheet *Test cases*). Each row gives the steps, the expected result, what was observed, the result (pass / fail / not run), the evidence, the cause where it is known, the tester and the date. Evidence files are in `evidence/`; other evidence is named by its path in the repository.

Rules: a test passes only if every part of its expected result holds. A row is *not run* when the check depends on something that has not happened yet (the final demo, the upload) or on a page that was not available (EUR-Lex), or when the story is outside the commitment (Features 5 and 7, KAN-20 and KAN-6). Participants of the pilot are named only P1–P5; no personal data is in the evidence (the e-mail address and phone number in the KAN-26 screenshots are made up for the test).

## Results (27/12/2026)

TC-72.4 and TC-77.5 were checked again on 27/12/2026, after the Sprint 4 technical summary was merged (`main` at `bb01280`); TC-77.5 was checked once more after the experiment card of the final run was merged (`main` at `1be1ced`).

| Scope | Test cases | Pass | Fail | Not run |
|---|---|---|---|---|
| Committed stories | 77 | 46 | 28 | 3 |
| Outside commitment (KAN-20, KAN-6) | 11 | 2 | 3 | 6 |

| Story | Pass | Fail | Not run |
|---|---|---|---|
| KAN-2 | 6 | 4 | – |
| KAN-3 | 1 | 3 | – |
| KAN-4 | – | 4 | – |
| KAN-5 | 3 | 1 | – |
| KAN-8 | 3 | 4 | – |
| KAN-19 | 3 | 1 | – |
| KAN-21 | 5 | – | – |
| KAN-22 | 3 | – | 1 |
| KAN-23 | 1 | 3 | – |
| KAN-26 | 5 | – | – |
| KAN-65 | 5 | 2 | – |
| KAN-72 | 3 | 1 | – |
| KAN-77 | 2 | 3 | – |
| KAN-83 | 5 | – | – |
| KAN-203 | 1 | 2 | 2 |
| KAN-6 (outside commitment) | 2 | 3 | – |
| KAN-20 (outside commitment) | – | – | 6 |

Every test of KAN-21, KAN-26 and KAN-83 passes. The failures and their causes are in the *Observed* and *Cause* columns; the main ones are answers that leave out a condition or an exception of the cited provision, wrong or missing citations (PS-3, PS-4), the O2 (b) result (4/16 fully supported against a 75% target), the late survey responses (TC-72.2) and the 4 adversarial test questions seen during development (TC-77.1).
