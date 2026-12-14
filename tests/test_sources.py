"""Unit tests of how an answer is shown: the citation check (src/citations.py, KAN-128) and the sources line
with the version date (src/sources.py, KAN-126; O2 (c)). The evaluation scores the answers as they are shown.
The basic citation removal is tested by tests/test_checks.py; these tests cover what it does not.

They use the real chunks of data/chunks.jsonl, but no model. Run from the repository root: pytest
"""
import glob
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from citations import NO_ANSWER, check_citations  # noqa: E402
from sources import add_sources, shown_answer  # noqa: E402

CHUNKS = {c["chunk_id"]: c for c in map(json.loads, (ROOT / "data" / "chunks.jsonl").open(encoding="utf-8"))}
SOURCES = "Sources (consolidated text of 27/07/2026): "


def chunks(*ids):
    return [CHUNKS[i] for i in ids]


def test_every_chunk_has_the_version_date_of_the_source_text():
    assert {c["version_date"] for c in CHUNKS.values()} == {"27/07/2026"}


def test_the_sources_line_lists_each_cited_provision_with_the_version_date():
    answer = "Grading tools are listed in Annex III, point 3(b). Article 6(3)(a) gives an exception."
    shown, sources = add_sources(answer, chunks("ANX3-3-b", "ART6-3-a", "ART9-1"))
    assert shown.startswith(answer)
    assert shown.splitlines()[-1] == SOURCES + "Annex III, point 3(b); Article 6(3), second subparagraph, point (a)"
    assert sources == ["Annex III, point 3(b)", "Article 6(3), second subparagraph, point (a)"]   # not Article 9(1): not cited


def test_a_provision_cited_twice_is_listed_once():
    shown, sources = add_sources("Article 10(2) applies. As Article 10(2) says, ...", chunks("ART10-2"))
    assert sources == ["Article 10(2)"]
    assert shown.count("Article 10(2)") == 3          # twice in the answer, once in the sources line


def test_a_point_inside_a_retrieved_paragraph_is_listed_as_the_answer_wrote_it():
    shown, sources = add_sources("Data sets are examined for possible biases (Article 10(2)(f)).", chunks("ART10-2"))
    assert sources == ["Article 10(2)(f)"]
    assert shown.endswith(SOURCES + "Article 10(2)(f)")


def test_an_answer_without_a_citation_gets_no_sources_line():
    assert add_sources(NO_ANSWER, chunks("ART10-2")) == (NO_ANSWER, [])


def test_a_sentence_with_one_retrieved_and_one_other_citation_is_removed_whole():
    # The sentence is not cut in the middle: it goes, and the sentences around it stay
    answer = "Article 10(2) and Article 99 apply. Article 10(3) also applies."
    shown, removed = check_citations(answer, [c["ref"] for c in chunks("ART10-2", "ART10-3")])
    assert shown == "Article 10(3) also applies."
    assert removed == ["Article 99"]


def test_the_shown_answer_is_checked_first_and_then_gets_the_sources_line():
    answer = "Article 10(3) requires relevant and representative data sets. Article 99 sets the fines."
    shown, sources, removed = shown_answer(answer, chunks("ART10-3"))
    assert "Article 99" not in shown
    assert removed == ["Article 99"]
    assert shown.endswith(SOURCES + "Article 10(3)")


# KAN-22 criterion 4 (TC-22.4): the text of a source card is the text of the stored consolidated source.
# src/verify_shown_sources.py does the comparison; this test runs it on the final Sprint 3 val answers.
def test_every_source_card_of_the_final_val_run_matches_the_stored_source():
    from verify_shown_sources import DEFAULT_ANSWERS, differences  # noqa: E402

    files = sorted(glob.glob(str(ROOT / DEFAULT_ANSWERS)))
    assert files, "the saved answers of the final val run are missing"
    assert differences(files) == []
