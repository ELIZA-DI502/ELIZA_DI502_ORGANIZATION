"""Regression test of the evaluation: the saved answers of the experiments, scored again as src/evaluation.ipynb scores
them (the answer as it is shown, then the counting rule of src/scoring.py), give the numbers reported in the
experiment cards. If a change to the citation check, the sources line or the counting rule moves a reported result,
this test fails.

No model: it reads docs/eval/answers/ and docs/eval/eval-set-v1.csv. E1, E2 and E3 were run on the 30 val questions
of Q&A dataset v1, before the v2 questions were added (the final run uses eval-set-v2.csv, 01/12/2026), so the
reported numbers are on v1. src/run_tests.ipynb also runs src/evaluation.ipynb itself and compares its counts with
these. Run from the repository root: pytest
"""
import csv
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from citations import CITE, NO_ANSWER, norm  # noqa: E402
from scoring import cites_gold  # noqa: E402
from sources import shown_answer  # noqa: E402

SOURCES_LINE = "\n\nSources (consolidated text of "
QUESTIONS = {r["id"]: r for r in csv.DictReader((ROOT / "docs/eval/eval-set-v1.csv").open(encoding="utf-8-sig"))
             if r["split"] == "val"}
REF = {c["chunk_id"]: c["ref"] for c in map(json.loads, (ROOT / "data/chunks.jsonl").open(encoding="utf-8"))}
TEST_IDS = {r["id"] for f in ("eval-set-v1.csv", "eval-set-v2.csv")
            for r in csv.DictReader((ROOT / "docs/eval" / f).open(encoding="utf-8-sig")) if r["split"] == "test"}


def score(answers_file):
    """O2 (a) lenient and strict on the in-scope questions without follow-ups, and the answers with only the fixed sentence."""
    result = {"questions": 0, "lenient": 0, "strict": 0, "fixed sentence": 0, "answers": 0}
    for line in (ROOT / "docs/eval/answers" / answers_file).open(encoding="utf-8"):
        a = json.loads(line)
        assert a["id"] not in TEST_IDS, f"{answers_file}: {a['id']} is a test question"
        q = QUESTIONS.get(a["id"])
        if q is None:                      # the rule and template tests of E2 (TC-..., PR108-...), not in the evaluation set
            assert a["id"].startswith(("TC-", "PR108-")), f"{answers_file}: {a['id']} is not a val question"
            continue
        body = shown_answer(a["answer"], a["chunks"])[0].split(SOURCES_LINE)[0]
        result["answers"] += 1
        result["fixed sentence"] += NO_ANSWER in body
        gold = [norm(REF[g.strip()]) for g in q["gold_ids"].split(";") if g.strip() in REF]
        if not gold or q["expected_behaviour"] != "answer" or q["type"] == "follow-up":
            continue
        cited = {norm(c) for c in CITE.findall(body)}
        result["questions"] += 1
        result["lenient"] += cites_gold(cited, gold)
        result["strict"] += cites_gold(cited, gold, lenient=False)
    return result


@pytest.mark.parametrize("experiment, answers_file, lenient, strict, fixed", [
    ("E1 baseline", "val-with-retrieval-chunks.jsonl", 17, 16, 10),     # E1 card: 17/21; fixed sentence 10/30
    ("E2 prompt v4", "prompt-check-v4-k8-val.jsonl", 19, 17, 3),       # E2 card: 19/21; fixed sentence 3/30
    ("E3 k = 8", "e3-k8-val.jsonl", 20, 17, 3),                         # E3 card: 20/21, strict 17/21
    ("E3 k = 10", "e3-k10-val.jsonl", 20, 18, 2),                       # E3 card: 20/21, strict 18/21
    ("E3 k = 16", "e3-k16-val.jsonl", 19, 17, 3),                       # E3 card: 19/21
])
def test_the_saved_answers_give_the_reported_results(experiment, answers_file, lenient, strict, fixed):
    result = score(answers_file)
    assert result["answers"] == 30 and result["questions"] == 21, result
    assert (result["lenient"], result["strict"], result["fixed sentence"]) == (lenient, strict, fixed), f"{experiment}: {result}"
