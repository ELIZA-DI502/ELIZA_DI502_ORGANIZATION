"""Unit tests of the counting rule of O2 (a) (src/scoring.py), used by src/evaluation.ipynb (KAN-225, KAN-236).

No model and no data files are needed. Run from the repository root: pytest
"""
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from citations import norm  # noqa: E402
from scoring import cites_gold  # noqa: E402


def n(*refs):
    return [norm(r) for r in refs]


def test_the_gold_provision_itself_counts_in_both_rules():
    cited, gold = n("Article 6(3), first subparagraph"), n("Article 6(3), first subparagraph")
    assert cites_gold(cited, gold, lenient=False)
    assert cites_gold(cited, gold)


@pytest.mark.parametrize("cited, gold", [
    ("Article 6(3)", "Article 6(3), second subparagraph, point (a)"),   # broader: the paragraph of the gold point
    ("Annex III", "Annex III, point 3(b)"),                            # broader: the whole Annex
    ("Annex III, point 3", "Annex III, point 3(b)"),
    ("Article 2(1)(c)", "Article 2(1)"),                               # more detailed: a point of the gold paragraph (C-06)
])
def test_a_broader_or_more_detailed_citation_counts_only_in_the_lenient_rule(cited, gold):
    assert cites_gold(n(cited), n(gold))
    assert not cites_gold(n(cited), n(gold), lenient=False)


@pytest.mark.parametrize("cited, gold", [
    ("Annex I", "Annex III, point 3(b)"),     # same first letters, another Annex
    ("Article 1", "Article 10(2)"),           # same first digit, another Article
    ("Article 6(2)", "Article 6(3)"),
    ("Article 6(3)(a)", "Article 6(3)(b)"),
])
def test_a_citation_that_only_starts_with_the_same_characters_does_not_count(cited, gold):
    assert not cites_gold(n(cited), n(gold))


def test_no_citation_never_counts():
    assert not cites_gold([], n("Article 6(3)"))
    assert not cites_gold(n("Article 6(3)"), [])


def test_one_matching_citation_among_several_is_enough():
    assert cites_gold(n("Article 9(1)", "Article 10(2)", "Annex III, point 3(a)"), n("Annex III, point 3(a)"))


def test_the_evaluation_notebook_uses_this_rule():
    # The tested function must be the one that src/evaluation.ipynb counts with, not a copy of it.
    cells = json.loads((ROOT / "src" / "evaluation.ipynb").read_text(encoding="utf-8"))["cells"]
    code = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")
    assert "from scoring import cites_gold" in code
    assert 'row["expected_lenient"] = cites_gold(cited, gold)' in code
    assert 'row["expected_strict"] = cites_gold(cited, gold, lenient=False)' in code
