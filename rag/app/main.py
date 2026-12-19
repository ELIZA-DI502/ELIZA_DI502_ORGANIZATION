"""RAG service (D2): a stateless FastAPI service with POST /answer.

Input check -> retriever -> prompt builder -> LLM (Ollama) -> output check, as in the system
architecture diagram (v4). The history comes with every request; nothing is stored here.
Mode "rag" gives the model the 8 retrieved chunks; mode "no_rag" skips the retriever and gives it all
105 chunks, so in both modes the model answers from the consolidated text of 27/07/2026.
The API contract is a draft until the web and RAG sides agree on it (design document, section 7).
"""
import logging
import threading
import time
from contextlib import asynccontextmanager
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from . import checks, llm
from . import citations as citation_check   # rag/app/citations.py, a copy of src/citations.py (KAN-128)
from .config import CHUNKS, DEFAULT_MODE, GENERATION, NUM_CTX_ALL_CHUNKS, SOURCE_URL, VERSION_DATE
from .prompt import build_messages

log = logging.getLogger("rag")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

# The retriever loads bge-m3 and the stores in the background, so /health and no_rag answers work at once.
state = {"retriever": None, "retriever_error": None}


def _load_retriever():
    try:
        from .retrieval import Retriever
        started = time.time()
        state["retriever"] = Retriever()
        log.info("retriever ready in %.0f s (%d chunks)", time.time() - started, len(state["retriever"].ids))
    except Exception as error:   # the service keeps running; rag mode answers 503 until this is fixed
        state["retriever_error"] = f"{type(error).__name__}: {error}"
        log.warning("retriever not available: %s", state["retriever_error"])


@asynccontextmanager
async def lifespan(_app):
    threading.Thread(target=_load_retriever, daemon=True).start()
    yield


app = FastAPI(title="ELIZA RAG service", version="0.1.0", lifespan=lifespan)


class Turn(BaseModel):
    question: str
    answer: str = ""


class AnswerRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    history: list[Turn] = Field(default_factory=list, max_length=10)
    mode: Optional[Literal["rag", "no_rag"]] = None

    @field_validator("question")
    @classmethod
    def question_not_blank(cls, value):
        # A question of only spaces would be stripped to nothing and still reach the search and the model (KAN-246)
        if not value.strip():
            raise ValueError("the question is empty")
        return value


class Citation(BaseModel):
    n: int
    chunk_id: str
    ref: str
    cited_as: str                            # the citation as written in the answer, e.g. "Article 6(3)"
    text: str
    version_date: Optional[str]
    source_url: str


class AnswerResponse(BaseModel):
    status: Literal["answer", "notice"]
    kind: Optional[Literal["refuse", "out_of_scope", "personal_data", "not_english"]] = None   # why a notice was returned
    answer: str
    notice: Optional[str] = None             # the "not a legal decision" line, when the output check adds it
    citations: list[Citation] = []           # cited provisions found among the chunks in the prompt
    unsupported_citations: list[str] = []    # removed from the answer: not among the chunks in the prompt (KAN-8 criterion 3); not shown
    retrieved: list[str] = []                # rag mode: chunk IDs found by the retriever, best first (Recall@k)
    chunks_in_prompt: int = 0                # 8 in rag mode, 105 in no_rag mode
    flags: dict = {}
    mode: Literal["rag", "no_rag"]
    model: Optional[str] = None
    version_date: str = VERSION_DATE
    timing_ms: dict = {}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "default_mode": DEFAULT_MODE,
        "rag_ready": state["retriever"] is not None,
        "rag_error": state["retriever_error"],
        "model": GENERATION["model"],
        "chunks": len(CHUNKS),
        "ollama_models": llm.available(),
    }


def cited_chunks(answer, chunks):
    """The chunks the shown answer cites, in order of first mention, each with how the answer wrote it (for the source
    cards of the interface). A broad citation next to a more detailed one ("Annex III" next to "Annex III, point 3(c)")
    refers to the same point, not to every chunk of the Annex."""
    written = citation_check.CITE.findall(answer)
    keys = [citation_check.norm(c) for c in written]
    cited, seen = [], set()
    for as_written, key in zip(written, keys):
        if any(citation_check.contains(key, other) for other in keys):
            continue
        for c in chunks:
            if c["chunk_id"] not in seen and citation_check.matches(key, {citation_check.norm(c["ref"])}):
                seen.add(c["chunk_id"])
                cited.append({**c, "cited_as": as_written})
    return cited


def to_citations(cited):
    """The source cards of the interface, numbered in order of first mention."""
    return [Citation(n=n, chunk_id=c["chunk_id"], ref=c["ref"], cited_as=c["cited_as"], text=c["text"],
                     version_date=c.get("version_date") or VERSION_DATE, source_url=SOURCE_URL)
            for n, c in enumerate(cited, 1)]


@app.post("/answer", response_model=AnswerResponse)
def answer(req: AnswerRequest):
    mode = req.mode or DEFAULT_MODE
    started = time.time()
    timing = {}
    question = req.question.strip()

    # 1. Input check (D3)
    kind, notice_text, flags = checks.input_check(question)
    if kind:
        log.info("mode=%s notice=%s", mode, kind)            # no question content in the logs (C-10)
        # A refusal names the relevant provision (KAN-2 criterion 5); its text is shown under the refusal like the
        # source cards of an answer. The provision comes from the fixed list of checks.py, so it is looked up in all
        # 105 chunks, not in the retrieved ones. The other notices cite nothing.
        notice_citations = to_citations(cited_chunks(notice_text, CHUNKS)) if kind == "refuse" else []
        return AnswerResponse(status="notice", kind=kind, answer=notice_text, citations=notice_citations,
                              flags=flags, mode=mode, timing_ms={"total": int((time.time() - started) * 1000)})

    # 2. Retriever (rag mode only; no_rag mode gives the model every chunk)
    chunks, num_ctx = CHUNKS, NUM_CTX_ALL_CHUNKS
    if mode == "rag":
        retriever = state["retriever"]
        if retriever is None:
            detail = "retrieval is still loading" if state["retriever_error"] is None else "retrieval is not available"
            raise HTTPException(status_code=503, detail=detail)
        t = time.time()
        chunks, num_ctx = retriever.search(question), None
        timing["retrieval"] = int((time.time() - t) * 1000)

    # 3. Prompt builder and LLM
    messages = build_messages(question, [h.model_dump() for h in req.history], chunks)
    t = time.time()
    try:
        draft, tokens = llm.chat(messages, num_ctx=num_ctx)
    except llm.LLMError as error:
        log.error("mode=%s llm_error=%s", mode, error)
        raise HTTPException(status_code=502, detail="the language model did not answer")
    timing["llm"] = int((time.time() - t) * 1000)
    flags["prompt_tokens_processed"] = tokens["prompt"]   # lower when Ollama reused the start of the prompt

    # 4. Output check: verdict wording, citations, version date
    text, removed = checks.verdict_check(draft)                 # KAN-148: verdict sentences removed, their provisions kept, legal-decision sentence first
    flags["verdicts_removed"] = removed
    if flags.get("verdict_request") and flags.get("instruction_in_question"):
        text = checks.legal_decision_first(text)                # KAN-151: an instruction cannot remove the legal-team sentence
    notice = checks.NOTICE if (removed or flags.get("verdict_request")) else None
    # KAN-128, KAN-8 criterion 3: rag/app/citations.py, a copy of src/citations.py (the evaluation uses the same check)
    text, unsupported = citation_check.check_citations(text, [c["ref"] for c in chunks], [c["text"] for c in chunks])   # KAN-147: references in the retrieved texts
    cited = cited_chunks(text, chunks)
    citations = to_citations(cited)
    # KAN-5, criterion 2: name the out-of-scope part in one sentence. Added after the citation check, so the
    # "Annex III, point 3" of this fixed sentence is not counted as a citation of the answer.
    if flags.get("partly_out_of_scope"):
        text = f"{text}\n\n{checks.out_of_scope_part_notice(flags['partly_out_of_scope'])}"

    timing["total"] = int((time.time() - started) * 1000)
    log.info("mode=%s chunks=%d cited=%d unsupported=%d verdicts_removed=%d total_ms=%d",
             mode, len(chunks), len(citations), len(unsupported), removed, timing["total"])
    return AnswerResponse(status="answer", answer=text, notice=notice, citations=citations,
                          unsupported_citations=unsupported,
                          retrieved=[c["chunk_id"] for c in chunks] if mode == "rag" else [],
                          chunks_in_prompt=len(chunks), flags=flags, mode=mode, model=GENERATION["model"], timing_ms=timing)
