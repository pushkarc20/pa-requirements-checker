"""Provider-neutral interface, so tests can use a fake client and never call the network.

Copied from Project A (github.com/pushkarc20/eob-explainer, tag v0.2.0, commit 935cf4d,
src/healthcore/llm/base.py, MIT License, same author). Changes for Project B (D-005):
the optional json_schema argument on complete(); the docstrings.
"""

from dataclasses import dataclass
from typing import Protocol


class LLMError(RuntimeError):
    """A model call failed. Messages must never contain payload content."""


@dataclass(frozen=True)
class LLMResult:
    text: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None


class LLMClient(Protocol):
    name: str  # shown in the UI

    def complete(
        self, system: str, user: str, max_tokens: int, json_schema: dict | None = None
    ) -> LLMResult: ...
