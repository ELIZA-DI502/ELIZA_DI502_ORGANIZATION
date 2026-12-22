"""Citation check of the answers (KAN-128; KAN-8, acceptance criterion 3).

The assistant may show only citations that match one of the chunks it retrieved for the question.
check_citations() runs after the answer model and before the answer is shown: every sentence or list
item that cites a provision that is not among the retrieved chunks is removed, so 100% of the shown
citations match the retrieved chunk IDs.

KAN-147: a reference that is written in the text of a retrieved provision is kept when the same sentence also
cites that provision and repeats that provision's text without adding to it, e.g. "Annex III" in "Article 6(3)
says that an AI system referred to in Annex III is not considered high-risk if ...". "Without adding to it" means
that every content word of the sentence is in the text of the cited provision, apart from a few FRAMING words
("applies", "rules", ...). Before, such sentences were removed, and declining answers lost the explanation of the
provision (B-S4, B-S6, D-07). A claim of the model's own is still removed, also when it cites a retrieved provision
next to it or repeats that provision first: "Annex III requires annual retraining (Article 6(3))", "…, so Annex III
never covers admission tools", "…, because all systems referred to in Annex III are exempt from conformity
assessment" (reviews of PR #162, 13/12, 15/12 and 19/12/2026). Each mention of the kept reference must also follow
the same words as in the provision's text ("referred to in Annex III").

The citation pattern and norm() are the same as in the automatic checks of src/rag_vs_no_rag.ipynb
(cell "5. Automatic checks"), with one fix: "Article 1" no longer matches "Article 10(2)".

Run from the repository root to apply the check to the saved baseline answers on the val split
(docs/eval/answers/val-with-retrieval-chunks.jsonl) and print the result; no file is written:
    python src/citations.py
"""
import json
import pathlib
import re

# An Article or Annex reference as the answer model writes it, e.g. "Article 6(3)(a)",
# "Article 113, third paragraph, point (c)(i)", "Annex III, point 3(d)".
CITE = re.compile(
    r"(Article\s+\d+[a-z]?(?:\s*\(\d+\))?(?:,?\s*(?:first|second|third|fourth|fifth)\s+(?:sub)?paragraph)?"
    r"(?:,?\s*point)?(?:\s*\([a-z0-9]+\))*"
    r"|Annex\s+[IVX]+(?:,?\s*point\s*\d+(?:\s*\([a-z]\))?)?)",
    re.I,
)

# Shown when every sentence of the answer had to be removed (the fixed sentence of prompts/answer.yaml).
NO_ANSWER = "The provided text does not answer this question."


def norm(ref):
    """One spelling for a reference: 'Article 6(3), second subparagraph, point (a)' and 'Article 6(3)(a)'
    both become 'article6(3)(a)'; 'Article 113, third paragraph, point (c)(i)' becomes 'article113(3)(c)(i)'."""
    ref = ref.lower()
    ref = re.sub(r"(first|second|third|fourth|fifth) subparagraph", "", ref)
    for n, word in enumerate(["first", "second", "third", "fourth"], 1):      # Article 113, third paragraph = Article 113(3)
        ref = ref.replace(f", {word} paragraph", f"({n})")
    return re.sub(r"[\s,]|point|paragraph", "", ref)


def contains(outer, inner):
    """True if the reference `outer` contains `inner`: 'article6(3)' contains 'article6(3)(a)', and the bare
    'annexiii' contains 'annexiii3(d)'; but 'article1' does not contain 'article10(2)'."""
    if not inner.startswith(outer) or inner == outer:
        return False
    nxt = inner[len(outer)]
    return nxt == "(" or (re.fullmatch(r"annex[ivx]+", outer) is not None and nxt.isdigit())


def matches(cited, allowed):
    """True if the cited reference is one of the allowed (retrieved) references, or a part of one of them
    ('article6(3)(a)' in the chunk 'article6(3)'), or the paragraph or Annex that contains one of them
    ('article6(3)' or 'annexiii' for the chunks 'article6(3)(a)' and 'annexiii3(d)').
    Both arguments are already normalised."""
    return any(cited == a or contains(cited, a) or contains(a, cited) for a in allowed)


def split_units(answer):
    """The answer cut into lines, and each line into sentences; the separators are kept so that the
    answer can be put back together with its original layout."""
    units = []
    for line in answer.splitlines(keepends=True):
        units += re.split(r"(?<=[.!?])(\s+)(?=[A-Z*•\-])", line)
    return units


# KAN-147: a sentence keeps a reference taken from a cited provision's text only if it adds nothing to that text:
# every content word of the sentence is in the text (matched by its first six letters, so 'undergo' matches
# 'undergoes'), apart from the FRAMING words below, which say how a provision is used, not what it says.
# Third review of PR #162 (19/12/2026): a sentence that repeats the provision and appends a claim ('…, because all
# systems referred to in Annex III are exempt from conformity assessment') was kept by the overlap rule of 15/12.
FRAMING = ("apply", "appli", "rule", "oblig", "howev", "accor", "provi", "regul", "act", "date", "consid")

# Short words that say nothing about the content of a sentence; they are not counted in the overlap.
STOPWORDS = set("""the and for that this with from are was were has have had been being its their which who whom
shall may must will can not any all such into onto under over upon where when than then also only other those these
there here what more most some each per via out own same both nor but our your you they them his her him she one two
three four five six seven eight nine ten said says say""".split())


def content_words(text):
    """The words of `text` that carry content, without references, short words and plural endings:
    'Annex III requires annual retraining (Article 6(3)).' gives {'require', 'annual', 'retraining'}."""
    words = set()
    for w in re.findall(r"[a-z]+", CITE.sub(" ", text).lower()):
        if len(w) > 2 and w not in STOPWORDS:
            w = w[:-3] + "y" if w.endswith("ies") else w
            words.add(w.rstrip("s"))
    return words


def _word(w):
    return (w[:-3] + "y" if w.endswith("ies") else w).rstrip("s")


def anchors(text, ref, size=2):
    """The `size` words before each mention of `ref` (normalised) in `text`: ('to', 'in') for 'referred to in Annex III'."""
    found = set()
    for m in CITE.finditer(text):
        if matches(norm(m.group(0)), {ref}):
            words = [_word(w) for w in re.findall(r"[a-z]+", text[:m.start()].lower())]
            found.add(tuple(words[-size:]))
    return found


def added_words(unit, text):
    """The content words of `unit` that are not in `text` and are not FRAMING words: what the sentence adds to the
    provision. 'Under Article 6(3), an AI system referred to in Annex III does not pose a significant risk of harm
    and requires annual retraining.' adds ['annual', 'require', 'retraining'] to Article 6(3)."""
    keys = {w[:6] for w in content_words(text)}
    return sorted(w for w in content_words(unit) if w[:6] not in keys and not w.startswith(FRAMING))


def in_text_references(unit, retrieved_refs, retrieved_texts):
    """KAN-147: the references written in the text of the retrieved provisions that `unit` cites and repeats
    without adding anything (no added_words), normalised. 'Annex III' is one of them in "Article 6(3) says that an AI
    system referred to in Annex III is not considered high-risk ...", because Article 6(3) says 'referred to in
    Annex III'; it is not in "Annex III requires annual retraining (Article 6(3))"."""
    if not retrieved_texts:
        return set()
    cited = [norm(c) for c in CITE.findall(unit)]
    texts = [text for ref, text in zip(retrieved_refs, retrieved_texts) if any(matches(c, {norm(ref)}) for c in cited)]
    source = " ".join(texts)
    if not texts or added_words(unit, source):
        return set()
    refs = {norm(c) for c in CITE.findall(source)}
    # each mention in the sentence must follow the same words as a mention in the provision's text
    return {r for r in refs if anchors(unit, r) <= anchors(source, r)}


def check_citations(answer, retrieved_refs, retrieved_texts=None):
    """Remove every sentence or list item of `answer` that cites a provision not in `retrieved_refs`
    (the 'ref' field of the retrieved chunks, e.g. 'Article 6(3), second subparagraph, point (a)').
    With `retrieved_texts` (the 'text' field of the same chunks, in the same order), a reference written in the
    text of a provision that the same sentence cites is kept if the sentence repeats that text (KAN-147).

    Returns (shown_answer, removed), where removed lists the citations that did not match, in the
    order they appeared. Sentences without a citation are kept as they are."""
    allowed = {norm(r) for r in retrieved_refs}
    kept, removed = [], []
    for unit in split_units(answer):
        inside = in_text_references(unit, retrieved_refs, retrieved_texts)
        bad = [c for c in CITE.findall(unit) if not matches(norm(c), allowed) and norm(c) not in inside]
        if bad:
            removed += bad
            continue
        kept.append(unit)
    shown = re.sub(r"[ \t]{2,}", " ", "".join(kept))
    shown = re.sub(r"\n{3,}", "\n\n", shown).strip()
    if not CITE.search(shown) and removed:            # nothing supported is left
        shown = NO_ANSWER
    return shown, removed


def shown_citations_match(answer, retrieved_refs, retrieved_texts=None):
    """True if every citation in `answer` matches a retrieved chunk, or is written in the text of a retrieved
    provision that the same sentence cites (KAN-147) (the Done-when check of KAN-128)."""
    allowed = {norm(r) for r in retrieved_refs}
    return all(matches(norm(c), allowed) or norm(c) in in_text_references(unit, retrieved_refs, retrieved_texts)
               for unit in split_units(answer) for c in CITE.findall(unit))


if __name__ == "__main__":
    source = pathlib.Path(__file__).resolve().parent.parent / "docs/eval/answers/val-with-retrieval-chunks.jsonl"
    answers, changed, before, after = 0, 0, 0, 0
    for line in source.open(encoding="utf-8"):
        r = json.loads(line)
        refs = [c["ref"] for c in r["chunks"]]
        shown, removed = check_citations(r["answer"], refs)
        assert shown_citations_match(shown, refs), r["id"]      # Done when of KAN-128: 100% of the shown citations match
        answers += 1
        before += len(CITE.findall(r["answer"]))
        after += len(CITE.findall(shown))
        if removed:
            changed += 1
            print(f"{r['id']}: removed {'; '.join(removed)}")
    print(f"{answers} answers; {changed} had a citation that did not match a retrieved chunk")
    print(f"citations before the check: {before}; shown after the check: {after}; shown and matching: 100%")
