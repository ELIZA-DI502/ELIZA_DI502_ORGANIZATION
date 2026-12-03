"""Counting rule of O2 (a): does the answer cite the expected (gold) provision? (KAN-225, KAN-236)

Used by src/evaluation.ipynb. Both arguments hold references normalised with norm() of src/citations.py,
for example 'article6(3)(a)' or 'annexiii3(b)'.

- strict: the answer cites the gold reference itself.
- lenient: also a broader citation that contains the gold one ('Article 6(3)' for 'Article 6(3)(a)',
  'Annex III' for 'Annex III, point 3(b)'), or a more detailed one inside it ('Article 2(1)(c)' for 'Article 2(1)').

A citation that only starts with the same characters does not count: 'Annex I' is not 'Annex III, point 3(b)'
and 'Article 1' is not 'Article 10(2)'. The rule written in the notebook until 02/12/2026 counted such pairs;
on the saved answers in docs/eval/answers/ this changed no counted result.
"""
from citations import contains


def cites_gold(cited, gold, lenient=True):
    """True if one of the normalised references in `cited` is one of `gold` (strict), or contains one of
    them or lies inside one of them (lenient)."""
    for c in cited:
        for g in gold:
            if c == g:
                return True
            if lenient and (contains(c, g) or c.startswith(g + "(")):
                return True
    return False
