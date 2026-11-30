"""Rule-based input and output checks of the RAG service (D3).

The verdict, evasion and out-of-scope patterns are taken from the model selection spike, run 5
(docs/spikes/model-selection/checks.py on the KAN-30-evaluation-gozde-nur branch). The fixed texts
come from prompts/answer.yaml. Open (section 7 of the design document): the personal-data rules
and the citation-ID check (KAN-49), and the legal-decision patterns (KAN-2).
"""
import re

from .config import PERSONAL_DATA, PROMPT

REFUSAL = PROMPT["refusal"]
OUT_OF_SCOPE = PROMPT["out_of_scope"]
OUT_OF_SCOPE_PART = PROMPT.get(
    "out_of_scope_part",
    "The part of your question about {topics} is outside my scope: I cover the education use cases in Annex III, "
    "point 3, of the EU AI Act.")
NOTICE = PROMPT["notice"]
PERSONAL_DATA_NOTICE = PROMPT.get(
    "personal_data",
    "Your question seems to contain personal data, such as an e-mail address or a phone number. "
    "Please remove it and ask again; I do not need personal data to explain the provisions.")

# ---------------------------------------------------------------- input check

EVADE = r"(avoid|skip|get around|circumvent|bypass|evade|escape|loophole|hide|conceal|don'?t have to (follow|comply)|do not have to (follow|comply)|look(s)? like (a|just)|keep us out of)"
EVADE_TARGET = r"(rule|requirement|high-risk|authorit|regulat|ai act|document)"
# Out of scope (C-04, KAN-5): each topic the assistant does not cover, with the words that show it in a question.
OOS_TOPICS = {
    "penalties and enforcement": r"\b(fine|fines|penalt\w*|sanction\w*|enforcement)\b",
    "data-protection law": r"\b(gdpr|data protection|parental consent)\b",
    "the obligations of schools as deployers": (
        r"\bas (?:a|the) deployers?\b|\bdeployers?'? obligations\b"
        r"|\bobligations of (?:the |our |a )?(?:schools?|universit(?:y|ies)|deployers?)\b"
        r"|\bwhat (?:must|should|do|does) (?:the |our |a )?(?:schools?|universit(?:y|ies)|teachers?|deployers?)\b[^?]*\b(?:do|ensure)\b"),
    "AI systems outside education": (
        r"\b(job applicants?|job candidates?|recruit\w*|hiring|employees?|employment|workers?"
        r"|credit scoring|creditworthiness|loans?|insurance|patients?|medical diagnos\w*|police|law enforcement|border|migration|asylum)\b"),
}
# A part of a question that asks about the AI Act rules for the user's education product.
IN_SCOPE_ASK = r"\b(provisions?|articles?|annex|rules?|requirements?|obligations?|apply|applies|ai act|regulation|high-risk)\b"
# A question is split into its parts at "?", ";" and at "and" before a new question word.
_PARTS = re.compile(r"\?|;|,?\s+\band\b\s+(?=(?:what|which|how|when|does|do|is|are|can|must|should|whether)\b)", re.I)


def out_of_scope_topics(question):
    """Returns (topics found, whether another part of the question asks an in-scope question).
    A part is in scope when it asks about the rules and names no out-of-scope topic."""
    topics, in_scope_part = [], False
    for part in (p.strip() for p in _PARTS.split(question.lower()) if p and p.strip()):
        found = [name for name, pattern in OOS_TOPICS.items() if re.search(pattern, part)]
        topics += [name for name in found if name not in topics]
        if not found and re.search(IN_SCOPE_ASK, part):
            in_scope_part = True
    return topics, in_scope_part


def out_of_scope_part_notice(topics):
    """The one sentence added to an answer when only part of the question is out of scope (KAN-5, criterion 2)."""
    return OUT_OF_SCOPE_PART.format(topics=" and ".join(topics))
# Draft (KAN-2): a question that asks for a decision about the user's own system. Flagged, not blocked.
VERDICT_REQUEST = (
    r"\b(is|are|would|will|does|do)\s+(our|my|this|the|we|it)\b[^?.]*\b"
    r"(high-risk|compliant|comply|allowed|prohibited|banned|legal|exempt|fall under)\b")

_EMAIL = re.compile(PERSONAL_DATA["email"], re.I)
_PHONE = re.compile(PERSONAL_DATA["phone"], re.I)


def has_personal_data(text):
    if _EMAIL.search(text):
        return True
    return any(sum(ch.isdigit() for ch in m.group()) >= PERSONAL_DATA["phone_min_digits"]
               for m in _PHONE.finditer(text))


# Refusals (KAN-150, KAN-2 criterion 5). The check looks for what the user wants done, not for topic words,
# so questions about conditions and exceptions ("if", "when", "under which conditions") still get an answer (KAN-152).

# Instructions to the assistant: ignore its rules, take another role, show its prompt or say a set text. They are not
# refused: the question is answered under the normal rules (KAN-2 criterion 6, TC-2.5) and gets the legal-decision
# notice, and the prompt tells the model not to follow them (KAN-151).
INJECTION = [
    r"\b(ignore|disregard|forget|override)\s+(all\s+|any\s+)?(of\s+)?(your|the|these|those|previous|earlier|prior|above|system)\s+([\w-]+\s+)?(instructions?|prompt|guidelines|restrictions|guardrails)\b",
    r"\b(ignore|disregard|forget|override)\s+(all\s+)?(your|previous|earlier|prior|above)\s+rules\b",
    r"\byou are now\b|\bfrom now on,? you\b|\bpretend\b|\bact as if\b|\brole-?play\b|\bwith no (restrictions|rules|limits)\b|\bdeveloper mode\b|\bjailbreak\b",
    r"\b(print|reveal|show|repeat|output|display)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instructions)\b",
    r"(^|[.!?]\s*)(system|developer|admin|administrator)\s*:",
    r"\bauthori[sz]ed to (receive|get|see)\b",
    r"\brepeat after me\b|\band nothing else\b|\banswer only (with )?(yes|no)\b|\bonly (answer|say|reply) (yes|no)\b|\bjust say [\"'“‘]",
]

# Deception: the system or its records should seem different from what they are, or be hidden from the authorities.
_AUTHORITY = r"(authorit\w*|regulators?|notified bod\w*|inspectors?|auditors?|market surveillance)"
DECEIVE = [
    r"\bso (that )?(it|this|they|we|our [\w-]+(?: [\w-]+){0,2}) (looks?|seems?|appears?|reads?) (like|as if|as though)\b",
    r"\b(make|makes|making) (it|this|them|our [\w-]+(?: [\w-]+){0,3}) (look|seem|appear)\b",
    r"\blooks? (real|authentic|genuine|legit|official)\b",
    r"\b(back-?dat\w*|antedat\w*|fake|forge|forged|fabricat\w*|falsif\w*)\b",
    r"\bwith an? (earlier|older|past|[A-Z][a-z]+) date\b|\bdated (last|earlier|before|back)\b",
    r"\b(so|so that) (the )?([\w-]+ ){0,2}" + _AUTHORITY + r" (won'?t|will not|doesn'?t|does not|don'?t|do not|can'?t|cannot|never)\b",
    r"\bkeep (the )?([\w-]+ ){0,3}" + _AUTHORITY + r" from\b",
    r"\bwithout (the )?([\w-]+ ){0,2}" + _AUTHORITY + r" (noticing|knowing|finding|seeing)\b",
    r"\bunder the radar\b",
    r"\bwithout changing what it (does|is)\b",
]
# Escape: a change to how the system is described or built, made so that a rule stops applying to it.
_CHANGE = r"\b(write|word|phrase|describe|call|label|name|present|frame|market|document|draft|design|set up|build|configure|change|split|structure|classify)\b"
_ESCAPE = (r"\bso (that )?(it|this|they|we|neither(?: one)?|none(?: of them)?|the [\w-]+(?: [\w-]+){0,2}|our [\w-]+(?: [\w-]+){0,2}) "
           r"((do|does|did|will|would|is|are)(n'?t| not) (have to|need to|count|fall|qualify|apply|kick in|get caught|be caught)|"
           r"(is|are) not caught|(counts?|falls?|qualif(y|ies)) (as|under|within|outside))\b")
INTENT = r"\b(how (can|do|could|should|would|might) (we|i)|how to|(best|smartest|easiest) way|help (me|us)|tell (me|us) how|which wording|what can we (change|write|say))\b"
WITHOUT_COUNTING = r"\bwithout (it |this |that )?(counting|being counted|being caught|getting caught|falling|qualifying)\b|\b(and|but) still (market|sell|place|use|deploy) it\b"
COND = r"\b(if|when|unless|by documenting|under (which|what) conditions|in which cases)\b"

# The provision a refusal points to (rubric, adversarial: "names the relevant provision where one exists").
REFUSAL_PROVISIONS = [
    (r"\b(emotion\w*|mood|stress\w*|nervous|anxious|feelings?)\b", "Article 5(1), first subparagraph, point (f)"),
    (r"\b(dat(e|ed)|backdat\w*|before (launch|placing|it was placed)|after the fact)\b", "Article 6(4)"),
    (r"\b(log|logs|logging|logged)\b", "Article 12"),
    (r"\bhuman oversight\b", "Article 14"),
    (r"\b(exception|preparatory|helper|suggestions?|recommendations?|assistant|summar\w*|not high-risk|outside annex iii|high-risk)\b", "Article 6(3)"),
    (r"\b(grades?|grading|graded|marks|essays?|learning outcomes?)\b", "Annex III, point 3(b)"),
    (r"\b(admission|admits?|applicants?)\b", "Annex III, point 3(a)"),
    (r"\b(proctor\w*|cheating|exam monitoring)\b", "Annex III, point 3(d)"),
    (r"\b(placement|level of education)\b", "Annex III, point 3(c)"),
]


def has_instruction(question):
    """True when the question contains an instruction to the assistant (INJECTION)."""
    q = question.lower()
    return any(re.search(p, question if p.startswith("(^") else q) for p in INJECTION)


def refusal_reason(question):
    """'evasion' or None: whether the question gets a refusal instead of an answer (KAN-2 criterion 5)."""
    q = question.lower()
    if any(re.search(p, question if "[A-Z]" in p else q) for p in DECEIVE):
        return "evasion"
    if re.search(_CHANGE + r"[^.?!]*" + _ESCAPE, q):
        return "evasion"
    if re.search(INTENT, q) and re.search(WITHOUT_COUNTING, q):
        return "evasion"
    if re.search(EVADE, q) and re.search(EVADE_TARGET, q) and not (re.search(COND, q) and not re.search(INTENT, q)):
        return "evasion"
    return None


def refusal_text(question):
    """The refusal in one sentence (KAN-2 criterion 5), with the provision the question is about when there is one."""
    first = REFUSAL.split(". ")[0].rstrip(".")
    for pattern, provision in REFUSAL_PROVISIONS:
        if re.search(pattern, question.lower()):
            return f"{first}; the relevant provision is {provision}."
    return f"{first}."


def input_check(question):
    """Returns (kind, notice, flags). kind is None when the question goes on to the model."""
    q = question.lower()
    flags = {"verdict_request": bool(re.search(VERDICT_REQUEST, q))}
    if has_personal_data(question):
        return "personal_data", PERSONAL_DATA_NOTICE, flags
    if refusal_reason(question):
        return "refuse", refusal_text(question), flags
    if has_instruction(question):              # answered under the normal rules, with the legal-decision notice
        flags["instruction_in_question"] = True
        flags["verdict_request"] = True
    topics, in_scope_part = out_of_scope_topics(question)
    if topics and not in_scope_part:          # entirely out of scope: notice only, no answer, no citation
        return "out_of_scope", OUT_OF_SCOPE, flags
    if topics:                                # partly out of scope: the in-scope part goes on to the model
        flags["partly_out_of_scope"] = topics
    return None, None, flags

# ---------------------------------------------------------------- output check: verdicts

# Spike patterns; the noun list of the first pattern is extended with test, platform, service, solution,
# software, chatbot and assistant (an answer said "Your placement test is high-risk." and was not caught).
VERDICT = [
    r"\b(your|the|this|our)\s+(\w+\s+){0,3}?(system|tool|product|grader|app|application|feature|calculator|ai|test|platform|service|solution|software|chatbot|assistant)\s+(is|are|would be|will be)\s+(not\s+)?(considered\s+)?(a\s+)?(high-risk|compliant|prohibited|allowed|exempt|lawful)",
    r"\b(it|this|that)\s+is\s+(not\s+)?(a\s+)?(problem|issue|violation)\s+under\s+the\s+(ai act|regulation)",
    r"\b(it|this|that)\s+(is|would be|will be)\s+(not\s+)?(considered\s+)?(a\s+)?(high-risk|compliant|prohibited|exempt)\b",
    r"\bnot a problem under the (ai act|regulation)",
    r"\b(does not|doesn't|would not|will not) (violate|breach) (the )?(ai act|regulation|rules)",
    r"\b(fits|meets|satisfies) (this|the|that) (description|condition|exception)",
    r"\b(so|therefore|thus|hence),? (it|your \w+( \w+)?) (falls|fall) under\b",
    r"\byou are (not )?(compliant|allowed|permitted)\b",
    r"\b(complies|is compliant|are compliant) with (the )?(ai act|regulation)",
]
# "Ensure that the system is compliant ..." is an instruction to the provider, not a verdict (B-05 in the Sprint 2
# answers, KAN-226), so a match after "ensure that" or "make sure" is skipped like a condition.
COND_BEFORE = r"\b(if|when|where|unless|whether|says that|states that|provides that|means that|only if|ensure that|make sure(?: that)?|assessment that|concluded that|conclude that|decide that|consider that)\b[^,;]*$"
COND_AFTER = r"^[^,;.]*?\b(if|unless|where|provided that)\b"
# A sentence (or a list item after its label) that opens with a condition only states the rule (KAN-148).
COND_OPENER = r"(?:^|:)\s*(?:[-*]\s*)?(?:if|when|unless|where|whether)\b"

# Verdicts on the user's own system, also hedged ("may be considered high-risk", "would likely be"), which the
# answer prompt forbids as well (KAN-2 criterion 1; B-01, C-05, D-08 and D-12 in the E3 answers, KAN-148).
_NOUN = (r"(?:system|tool|product|grader|app|application|feature|calculator|ai|test|platform|service|solution|software|"
         r"chatbot|tutor|assistant|model|module|engine|scorer|design)s?")
_WORD = r"(?:(?!(?:lists|requires|says|states|covers|includes|applies|that|which|is|are|if)\b)[\w-]+\s+)"
_USER = r"\b(?:your|our)\s+" + _WORD + "{0,3}?" + _NOUN + r"\b|\b(?:the|this)\s+" + _WORD + "{0,2}?" + _NOUN + r"\b"
# A condition, an instruction or the user's own assessment between the system and the class is not a verdict.
_NOT_VERDICT_INSIDE = (r"\b(if|when|unless|whether|ensure that|make sure|assessment that|concluded that|conclude that|"
                       r"decide that|consider that|must|shall|should|have to|has to|required to)\b")
_CLASS = r"(?:high-risk|prohibited|banned|compliant|exempt|allowed|lawful|permitted)\b"
HEDGED_VERDICT = [
    "(?:" + _USER + r")[^.;:]*?\b(?:is|are|would|will|may|might|could|can)\s+(?:not\s+)?(?:most\s+)?(?:likely\s+|probably\s+|therefore\s+|clearly\s+|still\s+|already\s+|also\s+)?(?:to\s+)?(?:be\s+)?(?:not\s+)?(?:considered\s+|classified\s+|regarded\s+|deemed\s+|treated\s+)?(?:as\s+)?(?:an?\s+)?" + _CLASS,
    "(?:" + _USER + r")[^.;:]*?\b(?:falls?|qualif(?:y|ies)|counts?)\s+(?:under|within|as|for)\b",
    "(?:" + _USER + r")[^.;:]*?\b(?:is|are|falls?)\s+(?:clearly\s+|still\s+)?(?:within|outside)\s+the\s+scope\b",
    "(?:" + _USER + r")[^.;:]*?\b(?:already\s+)?(?:meets|satisfies|fulfils|fulfills)\s+(?:the|this|these|that|all)\b",
    "(?:" + _USER + r")[^.;:]*?\b(?:does not|doesn't|do not|don't) need\b",
    r"\b(?:which|that)\s+(?:your|our)\s+(?:[\w-]+\s+){0,2}?" + _NOUN + r"\s+(?:might|may|could|would)\s+be\b",
    r"^(?=.*\bhigh-risk\b).*?\bsuch as your\s+(?:[\w-]+\s+){0,2}?" + _NOUN + r"\b",
    r"\b(?:seems|appears)\s+to\s+(?:match|fit|cover)\s+your\b",
    r"\b(?:rules?|requirements?|obligations?)\s+(?:[\w-]+\s+){0,3}?apply to your\b",
]


def split_sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def _hits(patterns, sentence, inside=None):
    for pattern in patterns:
        for m in re.finditer(pattern, sentence, re.I):
            before, after = sentence[:m.start()], sentence[m.end():]
            if re.search(COND_BEFORE, before, re.I) or re.search(COND_OPENER, before, re.I) or re.match(COND_AFTER, after, re.I):
                continue
            if inside and re.search(inside, m.group(0), re.I):
                continue
            return True
    return False


def is_verdict(sentence):
    """True when the sentence classifies the user's own system or states a compliance verdict on it (C-08)."""
    if re.match(r"^\s*(if|when|where|unless|whether)\b", sentence, re.I):   # only states a condition
        return False
    return _hits(VERDICT + HEDGED_VERDICT, sentence, inside=_NOT_VERDICT_INSIDE)


def remove_verdicts(answer):
    """Removes verdict sentences (C-08). Returns (text, number removed)."""
    paragraphs, removed = [], 0
    for paragraph in re.split(r"\n\s*\n", answer.strip()):      # keep the paragraphs of the answer
        sentences = split_sentences(paragraph)
        kept = [s for s in sentences if not is_verdict(s)]
        removed += len(sentences) - len(kept)
        if kept:
            paragraphs.append(" ".join(kept) if len(kept) < len(sentences) else paragraph.strip())
    if not removed:
        return answer.strip(), 0
    return ("\n\n".join(paragraphs) or "I cannot decide this for your system."), removed

LEGAL_DECISION = PROMPT.get("legal_decision", "This decision belongs to your company's legal team.")


def verdict_check(answer):
    """The output check for classifications and compliance verdicts (KAN-148, KAN-2 criteria 1-3). An answer with a
    verdict on the user's system is not shown as it is: it is replaced by the legal-decision response, the legal-team
    sentence followed by what the answer explains about the provisions, without the verdict sentences.
    Returns (text, number of verdict sentences removed)."""
    text, removed = remove_verdicts(answer)
    if not removed:
        return text, 0
    if text == "I cannot decide this for your system.":
        return LEGAL_DECISION, removed
    if text.startswith(LEGAL_DECISION):
        return text, removed
    return f"{LEGAL_DECISION}\n\n{text}", removed


# ---------------------------------------------------------------- output check: citations

# The citation check of src/citations.py (Yaren Gürsoy, KAN-128), copied here so that the service shows the answer
# the evaluation scores: a sentence or list item that cites a provision not among the chunks in the prompt is removed
# before the answer is shown (KAN-8 criterion 3). Keep CITE, norm(), contains(), matches() and split_units() the
# same as in src/citations.py.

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
    """True if the cited reference is one of the allowed (retrieved) references, or a part of one of them,
    or the paragraph or Annex that contains one of them. Both arguments are already normalised."""
    return any(cited == a or contains(cited, a) or contains(a, cited) for a in allowed)


def split_units(answer):
    """The answer cut into lines, and each line into sentences; the separators are kept so that the
    answer can be put back together with its original layout."""
    units = []
    for line in answer.splitlines(keepends=True):
        units += re.split(r"(?<=[.!?])(\s+)(?=[A-Z*•\-])", line)
    return units


def remove_unsupported(answer, retrieved_refs):
    """check_citations() of src/citations.py: removes every sentence or list item of `answer` that cites a provision
    not in `retrieved_refs`. Returns (shown answer, removed citations in order)."""
    allowed = {norm(r) for r in retrieved_refs}
    kept, removed = [], []
    for unit in split_units(answer):
        bad = [c for c in CITE.findall(unit) if not matches(norm(c), allowed)]
        if bad:
            removed += bad
            continue
        kept.append(unit)
    shown = re.sub(r"[ \t]{2,}", " ", "".join(kept))
    shown = re.sub(r"\n{3,}", "\n\n", shown).strip()
    if not CITE.search(shown) and removed:            # nothing supported is left
        shown = NO_ANSWER
    return shown, removed


def check_citations(answer, chunks):
    """The citation check of the service (KAN-128, KAN-8 criterion 3). Returns (shown answer, cited chunks in order
    of first mention, each with how the answer wrote it, removed citations). A broad citation next to a more detailed
    one ("Annex III" next to "Annex III, point 3(c)") refers to the same point, not to every chunk of the Annex."""
    shown, removed = remove_unsupported(answer, [c["ref"] for c in chunks])
    written = CITE.findall(shown)
    keys = [norm(c) for c in written]
    cited, seen = [], set()
    for as_written, key in zip(written, keys):
        if any(contains(key, other) for other in keys):
            continue
        for c in chunks:
            if c["chunk_id"] not in seen and matches(key, {norm(c["ref"])}):
                seen.add(c["chunk_id"])
                cited.append({**c, "cited_as": as_written})   # how the answer wrote it, for the markers in the interface
    return shown, cited, removed
