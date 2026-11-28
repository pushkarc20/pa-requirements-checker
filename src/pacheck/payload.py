"""The exact payload that may be sent to the model, built from the gap report.

Privacy by construction (D-001): the payload schema has fields only for item IDs,
requirement text, statuses, reason codes and policy wording. Patient values, dates,
resource ids (evidence), answers, names and identifiers have no field, and the models
reject extra fields. The user approves the payload's SHA-256 before any call (SPEC 9).
"""

import hashlib
import json
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError

from pacheck.rules import POLICY_DIR, Policy

LinkId = Literal["C1", "C2", "C3", "C4", "C5", "C6"]
Status = Literal["met", "not_met", "missing", "needs_review", "attestation_required"]


class PayloadError(ValueError):
    """The gap report cannot be turned into a valid payload; nothing may be sent."""


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)


class PayloadItem(_Strict):
    link_id: LinkId
    requirement: str
    status: Status
    reason: str
    explanation: str


class NotePayload(_Strict):
    policy: str
    items: tuple[PayloadItem, ...]


class Wording(_Strict):
    requirements: dict[str, str]
    reasons: dict[str, str]


def load_wording(policy_dir: Path = POLICY_DIR) -> Wording:
    data = yaml.safe_load((policy_dir / "wording.yaml").read_text(encoding="utf-8"))
    return Wording(requirements=data["requirements"], reasons=data["reasons"])


def build_payload(report: dict, policy: Policy, wording: Wording) -> NotePayload:
    """Copy only status facts from the gap report; add approved policy wording."""
    expected = list(policy.items)
    if [item["link_id"] for item in report["items"]] != expected:
        raise PayloadError("gap report items do not match the questionnaire")
    items = []
    for item in report["items"]:
        link_id, reason = item["link_id"], item["reason"]
        if reason not in wording.reasons or link_id not in wording.requirements:
            raise PayloadError(f"{link_id}: no approved wording for reason {reason!r}")
        try:
            items.append(
                PayloadItem(
                    link_id=link_id,
                    requirement=wording.requirements[link_id],
                    status=item["status"],
                    reason=reason,
                    explanation=wording.reasons[reason],
                )
            )
        except ValidationError as exc:
            raise PayloadError(f"{link_id}: invalid status facts") from exc
    return NotePayload(policy=report["policy"], items=tuple(items))


def payload_json(payload: NotePayload) -> str:
    """Canonical text of the payload: exactly what is shown to the user and sent."""
    return json.dumps(payload.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\n"


def payload_sha256(payload: NotePayload) -> str:
    return hashlib.sha256(payload_json(payload).encode("utf-8")).hexdigest()
