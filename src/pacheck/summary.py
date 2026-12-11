"""The coordinator note: approval gate, model call, validator, and template fallback.

Facts come from the engine; the model only words them (SPEC 9, D-006).
- Nothing is sent unless the user approved this exact payload (its SHA-256).
- The model's reply must pass the validator, or the template note is used instead.
- The template note is built from the same approved policy wording and also passes
  the validator, so the user always gets a correct note.
"""

import re
from dataclasses import dataclass, field

from pydantic import BaseModel, ConfigDict, ValidationError

from pacheck.llm.base import LLMClient, LLMError
from pacheck.payload import LinkId, NotePayload, Status, Wording, payload_json, payload_sha256

MAX_TOKENS = 1500
MAX_HEADLINE_WORDS = 40
MAX_ACTION_WORDS = 50
LINK_IDS = ["C1", "C2", "C3", "C4", "C5", "C6"]
STATUSES = ["met", "not_met", "missing", "needs_review", "attestation_required"]
STATUS_LABELS = {
    "met": "Met",
    "not_met": "Not met",
    "missing": "Missing",
    "needs_review": "Needs review",
    "attestation_required": "Attestation required",
}

SYSTEM_PROMPT = """\
You write a short working note for a prior authorization coordinator at an outpatient
practice. The coordinator is preparing a request to a payer and needs to know which
documentation items still need attention before submission.

The user message is a JSON payload produced by a rules engine. Every status in it is
final: you must not change, question or add to any status. Your only job is wording.

Write:
- headline: one sentence saying how many items need attention before submission.
- items: one entry for every payload item whose status is not "met", in payload order,
  and no others. Copy its link_id and status exactly. Write "action": one or two plain
  sentences telling the coordinator what is missing or must be checked, and why,
  based only on that item's requirement and explanation. For attestation_required,
  say the ordering clinician must attest to it.

Rules:
- Use only facts in the payload. Do not add numbers, dates, codes or names that are not
  in the payload.
- Do not predict or mention approval, denial or the likelihood of either.
- Do not give clinical advice or say whether care is medically necessary.
- Keep the headline under 40 words and each action under 50 words.
"""

NOTE_SCHEMA = {
    "type": "object",
    "properties": {
        "headline": {"type": "string"},
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "link_id": {"type": "string", "enum": LINK_IDS},
                    "status": {"type": "string", "enum": STATUSES},
                    "action": {"type": "string"},
                },
                "required": ["link_id", "status", "action"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["headline", "items"],
    "additionalProperties": False,
}

# Wording the note must never contain (case-insensitive), with the reason shown to the user.
BANNED_PATTERNS = {
    r"\bapprov": "mentions approval",
    r"\bden(y|ies|ied|ial)\b": "mentions denial",
    r"\blikel(y|ihood)\b": "predicts an outcome",
    r"\bguarantee": "makes a guarantee",
    r"medical(ly)?\s+necess": "judges medical necessity",
    r"\brecommend": "gives a recommendation",
    r"\bprescrib": "gives clinical advice",
}
NOT_MET_CONTRADICTIONS = {
    r"\b(is|are|was|were)\s+(fully\s+)?met\b": "says a not-met item is met",
    r"\bsatisf(y|ies|ied)\b": "says a not-met item is satisfied",
}
_NUMBER = re.compile(r"\d+(?:\.\d+)?")
# Validator v2 (D-011): counts in the headline, written as words or digits, must match the
# payload. Word boundaries keep item IDs such as C4 from being read as counts.
VALIDATOR_VERSION = "v2"
COUNT_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
}  # fmt: skip
_COUNT = r"(\d+|" + "|".join(COUNT_WORDS) + r")"
_COUNT_OF = re.compile(rf"\b{_COUNT}\s+(?:out\s+)?of\s+(?:the\s+)?{_COUNT}\b", re.IGNORECASE)
_LEADING_COUNT = re.compile(rf"^\W*{_COUNT}\b", re.IGNORECASE)
_STATUS_COUNT = re.compile(
    rf"\b{_COUNT}\s+(?:\w+\s+){{0,2}}?(missing|review|attest\w*|not\s+met|unmet)\b",
    re.IGNORECASE,
)
_STATUS_WORDS = {
    "missing": "missing",
    "review": "needs_review",
    "attest": "attestation_required",
    "not": "not_met",
    "unmet": "not_met",
}
_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b")
_LINK_ID = re.compile(r"\bC\d+\b")


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)


class NoteItem(_Strict):
    link_id: LinkId
    status: Status
    action: str


class Note(_Strict):
    headline: str
    items: tuple[NoteItem, ...]


@dataclass(frozen=True)
class NoteResult:
    note: Note
    source: str  # "model" or "template"
    model: str | None = None
    fallback_reason: str | None = None
    problems: tuple[str, ...] = ()
    input_tokens: int | None = None
    output_tokens: int | None = None


@dataclass
class _Check:
    problems: list[str] = field(default_factory=list)

    def fail(self, message: str) -> None:
        self.problems.append(message)


# ---------- validator ----------


def attention_items(payload: NotePayload) -> list:
    return [item for item in payload.items if item.status != "met"]


def allowed_numbers(payload: NotePayload) -> set[str]:
    """Numbers already in the payload, plus small counts (0 to 6) for the headline."""
    return set(_NUMBER.findall(payload_json(payload))) | {str(n) for n in range(7)}


def _count_value(word: str) -> int:
    return int(word) if word.isdigit() else COUNT_WORDS[word.lower()]


def _status_of(phrase: str) -> str:
    phrase = phrase.lower()
    return next(status for start, status in _STATUS_WORDS.items() if phrase.startswith(start))


def check_headline_counts(headline: str, payload: NotePayload) -> list[str]:
    """Validator v2 (D-011): every count the headline states must match the payload."""
    problems = []
    attention = attention_items(payload)
    total = len(payload.items)
    of = _COUNT_OF.search(headline)
    if of:
        stated, out_of = _count_value(of.group(1)), _count_value(of.group(2))
        if stated != len(attention):
            problems.append(
                f"headline: says {stated} items need attention, but {len(attention)} do"
            )
        if out_of != total:
            problems.append(f"headline: says {out_of} items in total, but there are {total}")
    else:
        leading = _LEADING_COUNT.match(headline)
        if leading and _count_value(leading.group(1)) != len(attention):
            problems.append(
                f"headline: says {_count_value(leading.group(1))} items need attention,"
                f" but {len(attention)} do"
            )
    for match in _STATUS_COUNT.finditer(headline):
        stated, status = _count_value(match.group(1)), _status_of(match.group(2))
        actual = sum(item.status == status for item in attention)
        if stated != actual:
            problems.append(f"headline: says {stated} {status}, but the payload has {actual}")
    return problems


def _check_text(text: str, where: str, payload: NotePayload, check: _Check) -> None:
    allowed = allowed_numbers(payload)
    for number in _NUMBER.findall(text):
        if number not in allowed:
            check.fail(f"{where}: number {number} is not in the payload")
    if _DATE.search(text):
        check.fail(f"{where}: contains a date")
    for link_id in _LINK_ID.findall(text):
        if link_id not in LINK_IDS:
            check.fail(f"{where}: unknown item {link_id}")
    for pattern, reason in BANNED_PATTERNS.items():
        if re.search(pattern, text, flags=re.IGNORECASE):
            check.fail(f"{where}: {reason}")


def validate_note_text(raw: str, payload: NotePayload) -> tuple[Note | None, list[str]]:
    """Parse the model's JSON reply and check every rule in D-006; return problems."""
    check = _Check()
    try:
        note = Note.model_validate_json(raw)  # JSON mode: arrays map to tuples
    except (ValidationError, TypeError, ValueError):
        return None, ["reply is not a note in the required JSON shape"]
    validate_note(note, payload, check)
    return note, check.problems


def validate_note(note: Note, payload: NotePayload, check: _Check | None = None) -> list[str]:
    check = check or _Check()
    expected = [(item.link_id, item.status) for item in attention_items(payload)]
    got = [(item.link_id, item.status) for item in note.items]
    if got != expected:
        check.fail(f"items {got} do not match the items needing attention {expected}")
    if len(note.headline.split()) > MAX_HEADLINE_WORDS:
        check.fail("headline is too long")
    _check_text(note.headline, "headline", payload, check)
    for problem in check_headline_counts(note.headline, payload):
        check.fail(problem)
    for item in note.items:
        where = f"{item.link_id} action"
        if len(item.action.split()) > MAX_ACTION_WORDS:
            check.fail(f"{where}: too long")
        _check_text(item.action, where, payload, check)
        for other in set(_LINK_ID.findall(item.action)) - {item.link_id}:
            check.fail(f"{where}: refers to another item ({other})")
        for pattern, reason in NOT_MET_CONTRADICTIONS.items():
            if re.search(pattern, item.action, flags=re.IGNORECASE):
                check.fail(f"{where}: {reason}")
    return check.problems


# ---------- template fallback ----------


def template_note(payload: NotePayload, wording: Wording) -> Note:
    items = attention_items(payload)
    noun = "item needs" if len(items) == 1 else "items need"
    return Note(
        headline=f"{len(items)} {noun} attention before this request is submitted.",
        items=tuple(
            NoteItem(link_id=item.link_id, status=item.status, action=item.explanation)
            for item in items
        ),
    )


def render_note(note: Note) -> str:
    lines = [note.headline, ""]
    for item in note.items:
        lines.append(f"- {item.link_id} ({STATUS_LABELS[item.status]}): {item.action}")
    return "\n".join(lines) + "\n"


# ---------- approval gate and model call ----------


def generate_note(
    payload: NotePayload,
    wording: Wording,
    client: LLMClient | None = None,
    approved_sha256: str | None = None,
) -> NoteResult:
    """The model is called only if the user approved this exact payload."""

    def fallback(reason: str, problems: list[str] | None = None, model=None) -> NoteResult:
        return NoteResult(
            note=template_note(payload, wording),
            source="template",
            model=model,
            fallback_reason=reason,
            problems=tuple(problems or ()),
        )

    if client is None:
        return fallback("no model selected")
    if approved_sha256 is None:
        return fallback("payload not approved")
    if approved_sha256 != payload_sha256(payload):
        return fallback("approval does not match this payload; nothing was sent")
    try:
        result = client.complete(
            SYSTEM_PROMPT, payload_json(payload), MAX_TOKENS, json_schema=NOTE_SCHEMA
        )
    except LLMError as error:
        return fallback(f"model call failed: {error}")
    note, problems = validate_note_text(result.text, payload)
    if note is None or problems:
        return fallback("model note failed validation", problems, model=result.model)
    return NoteResult(
        note=note,
        source="model",
        model=result.model,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
    )
