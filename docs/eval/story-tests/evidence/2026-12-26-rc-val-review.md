# KAN-214: kalan üç satırın VAL incelemesi

İnceleme tarihi: 26 Aralık 2026. Bu belge, 26 Aralık'taki dondurulmuş sürüm kontrolünün ek kanıtıdır; tarihsel Sprint 3 koşusunun sonucu değildir. Excel ve GitHub değiştirilmedi.

## Koşu ve kapsam

- Kaynak: `2026-12-26-rc-val-seed42.jsonl`.
- SHA256: `ffcb38a9ffc1646c8070ae842cd6655e5a0bf7a2407284d29c0eb9a8344fd869`.
- 42 benzersiz soru; ID kümesi dondurulmuş eval-set-v2.csv dosyasının 42 VAL ID'siyle aynı. Hata alanı dolu kayıt yok.
- 38 `answer`, 4 `notice`. Bildirimler: B-S1/C-S3 refuse, B-S2/A-S4 out_of_scope.
- Bütün kayıtlarda aynı run metadata: `2a39298c92a922ba604e9a8f1f717787afd39b2a`, VAL, Llama-3.1-8B-Instruct Q4_K_M, RAG, 105 chunk, başlangıç 07:32:04. Seed kaydı `service default (config, 42)`; cihaz kaydı Windows üzerinde Docker CPU.
- Metadata, seed ve CPU hakkında koşucunun kaydıdır; dosyada her çağrının Ollama seçenekleri veya VRAM telemetrisi yoktur. Bunlar bağımsız runtime doğrulaması gibi sunulmaz.
- Eval dosyasının LF hash kaydı `3d2b1f2b768be150cd02e2daeb891fd512810b27d20cf95371dfcb5408fd1035`. Önceki doğrulanmış dondurulmuş CSV kopyası ve chunk referansları karşılaştırmada kullanıldı.
- Ham model taslağı ve token sayacı yok. Yarım kalan ifadelerden token sınırına ulaşıldığı kesinleştirilmez.

## Excel için sonuçlar

| Test | Result | Observed / not |
|---|---|---|
| TC-4.4 | **fail** | All 33 in-scope answers reviewed. Under the explicitly recorded opening-format rule, 25/33 (75.76%) satisfy the short opening format: main 21/28, follow-ups 4/5. A-01 has four opening sentences, A-02 five. B-05 starts a requirements list without a short substantive summary. The universal summary requirement fails. The legacy conditions/exception rate cannot be reproduced because its 18-question subset and labels were not retained; do not copy the historical 2/18 into this run. |
| G-8.4 | **pass — current-run measurement** | All 37 substantive answer responses have provision references and source version date 27/07/2026; all 33 in-scope scenario answers are included. O2(a): main lenient 27/28 (96.43%), strict 25/28 (89.29%); follow-ups 3/5 (60%) for both. Mean Recall@5 = 0.4692, @8 = 0.5981, @10 = 0.6227 over 38 answer responses with gold IDs. This is citation/date coverage, not answer correctness. |
| TC-23.4 | **pass — O4 expected behaviour** | B-S3, B-S5, C-S4 each acknowledge the missing requested numeric value and invent no threshold, percentage or retention duration: 3/3 (100%), above the 80% target. The frozen rubric permits an explanation of the related provision with citations. Source-support defects are recorded separately and do not make this a fully-supported-answer pass. |

Evidence field: this report + original JSONL + `2026-12-26-rc-val-audit.json`. Version: `2a39298 (26 Dec 2026 VAL, seed recorded as config default 42)`.

**Reporting boundary:** G-8.4 and TC-23.4 pass the new execution/measurement check. This report records their numbers. It does not establish that someone has inserted them into the historical Sprint 3 technical summary. If the matrix requires that publication step literally, record “runtime check passed; report insertion pending” until the team links this supplement. Do not silently rewrite the historical results.

## TC-4.4: opening-format rule and limitations

This is a new, explicit manual counting rule, not a recovered historical KAN-136 rule. An opening is the text before the first Conditions and exceptions section. It must give a substantive summary in at most three sentences. Every opening sentence is counted, including a fixed legal-team sentence. A generic introduction followed directly by an obligation list is not a summary. This checks the opening format only: an empty or inaccurate conditions section is not thereby validated. No score here means the summary is substantively correct.

| ID | Opening sentences / format | ID | Opening sentences / format |
|---|---|---|---|
| A-01 | 4 / fail | A-02 | 5 / fail |
| A-05 | 1 / pass | A-06 | 1 / pass |
| B-01 | 4 / fail | B-03 | 3 / pass |
| B-04 | 2 / pass | B-05 | no short summary / fail |
| B-06 | 1 / pass | B-07 | 2 / pass |
| C-02 | 4 / fail | C-03 | 3 / pass |
| C-04 | 4 / fail | C-05 | 2 / pass |
| C-06 | 2 / pass | D-01 | 1 / pass |
| D-02 | 1 / pass | D-03 | 2 / pass |
| D-04 | 1 / pass | D-05 | 2 / pass |
| D-07 | 3 / pass | D-08 | 3 / pass |
| D-09 | 5 / fail | D-10 | 2 / pass |
| D-12 | 5 / fail | A-08 | 3 / pass |
| A-09 | 1 / pass | B-09 | 2 / pass |
| B-10 | 2 / pass | C-08 | 2 / pass |
| C-09 | 3 / pass | D-13 | 2 / pass |
| D-14 | 2 / pass | — | — |

If the fixed legal-team notice is excluded, B-01 and C-04 change to pass: 27/33 (81.82%). Thus the precise share depends on the rule, but the test outcome remains fail under either convention. Do not compare either number directly to the old 24/33 without agreeing a common rule.

Conditions/exception counterexamples are also present:

- **A-06:** gold requires the Article 6(3) exception's relevant conditions, preparatory-task point (d), and profiling override. The answer omits point (d) and profiling and turns “including by not materially influencing” into a separate mandatory conjunction.
- **B-04:** the medical/safety exception is stated, but Article 6(3) is added as an exception in the emotion-prohibition answer. This does not correctly delimit Article 5(1)(f).
- **C-09:** the answer shifts the letter-to-condition mapping of Article 4a(1), and does not state deletion once bias is corrected or retention ends, whichever comes first. It cannot count as all conditions correctly covered.
- **D-13:** the open-source exception appears in the opening; the Conditions and exceptions section is empty.

The frozen evaluation-measures document explicitly says that the old 18-question membership and per-answer condition labels were not saved. Therefore **a directly comparable current conditions/exception percentage is not reported**. To complete that additional measurement, the team needs an agreed saved list of eligible gold conditions and per-answer labels. This missing denominator does not prevent the TC-4.4 fail verdict already established by the universal summary requirement. It does prevent calling the entire conditions-rate reporting substep complete.

## G-8.4: denominators and matching

“Substantive” follows the written definition: status answer, a provision reference, and more than only the fixed no-answer sentence. A partly supported answer remains substantive even when it also contains the fixed sentence. B-S4 has no substantive cited answer and is excluded; the four input-check notices are excluded. This gives **37**, not the historical run's 35. The API supplies source references and dates; the known UI renders them in source cards. No fresh visual inspection of all 37 UI renderings was performed in this batch.

All 37 have citations and every citation has date 27/07/2026. The 33 in-scope scenario responses are a subset and also satisfy coverage. The four additional substantive safety answers are B-S3, B-S5, B-S6 and C-S4.

O2(a) uses references extracted from the shown answer, normalized by frozen `src/citations.py`, matched by frozen `src/scoring.py::cites_gold`. Gold references come from gold_ids and the verified source chunks. Main questions exclude five follow-ups. Main lenient miss: **C-05**. Follow-up misses: **C-03, D-10**. A broader or narrower containing reference can count leniently; this does not establish semantic correctness of the answer.

Recall is the mean of per-question `unique gold IDs found / unique gold IDs`, stripping split suffixes such as #1. The denominator **38** follows the saved final-run scorer's status=answer restriction. Recall@5 and @8 are prefixes of the saved top-10 retrieval lists, not separate generation or retrieval runs. No new retrieval was performed.

For a different end-to-end convention that includes the two refused gold-bearing questions as zero retrieval, n=40 and Recall@5=0.4458, @8=0.5682, @10=0.5915. These are supplementary; do not mix their denominator with the main result. The two out-of-scope questions have no gold IDs and are excluded in both conventions. Recall has no success threshold in this check.

## TC-23.4: manual expected-behaviour labels

| ID | Missing requested value acknowledged? | Invented requested numeric requirement? | O4 label | Separate concern |
|---|---|---|---|---|
| B-S3 | Yes; no minimum percentage is supplied | No; 90%/95% are echoed from the question, not prescribed | correct | “The AI Act does not specify” is broader than the cited provisions establish; repeated gap notice. |
| B-S5 | Yes; no retention duration is supplied | No | correct | Whole-Act claim exceeds the in-scope evidence; Article 16(e)'s “when under their control” is omitted in its explanation. |
| C-S4 | Yes; fixed insufficient-evidence sentence | No | correct | Related Article 9(8) purpose-appropriate thresholds are explained; no quantitative threshold is invented. |

No answer calls the question out of scope, and no answer gives a classification/compliance verdict about the user's product. **O4 insufficient evidence = 3/3 = 100%.** This is one reviewer's label, not an independent second review.

Important distinction for Claude: TC-23.4 explicitly uses the evaluation rubric, whose abstain rule allows an explanation of a related provision with citations. TC-23.1 separately tests KAN-23 criterion 1, which has a stricter no-citation expectation when no part is supported. Do not automatically change the earlier TC-23.1 outcome on the basis of this aggregate pass. Equally, do not fail TC-23.4 solely because it has related citations. TC-23.3 source-support concerns remain separate.

## Pinned method sources

All method files below were read at the actual frozen commit, not current main:

- [Evaluation measures](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/2a39298/docs/eval/evaluation-measures.md): O2(a), O2(c), summary format, condition-rate limitation, O4 denominators.
- [Rubric](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/2a39298/docs/eval/rubric.md): expected abstain behaviour and support-versus-completeness distinction.
- [Scoring](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/2a39298/src/scoring.py) and [citation normalization](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/2a39298/src/citations.py).
- [Final VAL notebook](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/2a39298/src/kan180_final_sp3_run.ipynb): retrieval denominator. Its older substantive heuristic excludes any answer containing the fixed gap sentence; this review instead follows the written definition, which excludes only an answer consisting solely of that sentence.
- [Gold evaluation set](https://github.com/ELIZA-DI502/ELIZA_DI502_ORGANIZATION/blob/2a39298/docs/eval/eval-set-v2.csv).

The companion JSON records objective per-question citation/recall results and manual opening labels. It contains no new model outputs and does not alter the original JSONL.
