"""KAN-22, criterion 4 (TC-22.4): the text shown under an answer must be the text of the stored consolidated source.

For every provision cited in the saved answers of a run, the script compares the text of its source card with the
stored consolidated text of the source manifest (data/manifest.csv, SRC-02) and lists every provision whose text
does not match. It reads saved answers only: no model is called and no run is repeated.

The stored text is the EUR-Lex consolidated HTML, where a passage that an amendment changed is marked with
"▼M1" and the end of such a passage with "◄". The chunks keep the text without those marks, so the
comparison removes them, and it also unifies quotation marks, dashes and whitespace. Nothing else is changed:
a difference in wording still counts as a difference.

Run from the repository root:  python src/verify_shown_sources.py [answer files ...]
Without arguments it checks the final Sprint 3 val run (all three seeds).
"""
import glob
import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "CELEX_02024R1689-20260727_EN.html"      # manifest SRC-02
CHUNKS = ROOT / "data" / "chunks.jsonl"
DEFAULT_ANSWERS = "docs/eval/answers/2026-12-02-final-sp3-k10-seed*-val.jsonl"
VERSION_DATE = "27/07/2026"
CELEX = "02024R1689-20260727"

MARKER = re.compile(r"[▼◄▐▌]\s*(?:M\d+|B|C\d+|A\d+)?")   # consolidation marks of EUR-Lex
TAG = re.compile(r"<[^>]+>")
SCRIPT_OR_STYLE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)


def normalise(text):
    """The text without the consolidation marks, with one kind of quotation mark and dash and single spaces."""
    text = unicodedata.normalize("NFKC", html.unescape(text))
    text = text.replace(" ", " ").replace("’", "'").replace("‘", "'")
    text = text.replace("“", '"').replace("”", '"')
    text = re.sub(r"[‐-―]", "-", text)
    return re.sub(r"\s+", " ", MARKER.sub(" ", text)).strip()


def source_text(path=SOURCE):
    """The stored consolidated text as plain text, normalised as above."""
    return normalise(TAG.sub(" ", SCRIPT_OR_STYLE.sub(" ", path.read_text(encoding="utf-8"))))


def chunks(path=CHUNKS):
    return {c["chunk_id"]: c for c in map(json.loads, path.open(encoding="utf-8"))}


def shown_sources(answer_files):
    """{(chunk_id, shown text): [question IDs]} of every source card of the saved answers."""
    shown = {}
    for name in answer_files:
        with open(name, encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                for card in row.get("citations") or []:
                    where = f"{row['id']}@seed{row.get('seed')}"
                    shown.setdefault((card["chunk_id"], card["text"]), []).append(where)
    return shown


def differences(answer_files):
    """One entry per source card whose text, reference or version does not match the stored source."""
    source, by_id, found = source_text(), chunks(), []
    for (chunk_id, text), where in shown_sources(answer_files).items():
        chunk = by_id.get(chunk_id)
        if chunk is None:
            found.append((chunk_id, "not in chunks.jsonl", where))
            continue
        if normalise(text) != normalise(chunk["text"]):
            found.append((chunk_id, "shown text differs from the stored chunk", where))
        if normalise(text) not in source:
            found.append((chunk_id, f'{chunk["ref"]}: not found in the stored consolidated text', where))
        if chunk.get("version_date") != VERSION_DATE or chunk.get("celex") != CELEX:
            found.append((chunk_id, f'version {chunk.get("version_date")}, CELEX {chunk.get("celex")}', where))
    return found


def main(argv):
    files = argv[1:] or sorted(glob.glob(str(ROOT / DEFAULT_ANSWERS)))
    if not files:
        print("no answer file found")
        return 1
    shown = shown_sources(files)
    found = differences(files)
    print(f"answer files: {len(files)}")
    print(f"source cards checked: {len(shown)} ({len({k[0] for k in shown})} provisions)")
    print(f"differences: {len(found)}")
    for chunk_id, what, where in found:
        print(f"  - {chunk_id}: {what} (for example {', '.join(where[:3])})")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
