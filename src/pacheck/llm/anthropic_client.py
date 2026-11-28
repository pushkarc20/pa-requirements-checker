"""Claude through the Anthropic API.

Copied from Project A (github.com/pushkarc20/eob-explainer, tag v0.2.0, commit 935cf4d,
src/healthcore/llm/anthropic_client.py, MIT License, same author). Changes for Project B
(D-005): a thinking setting, structured JSON output, per-model settings, line lengths.

The key is read from the ANTHROPIC_API_KEY environment variable by the SDK; it is never
stored in code or logged. Only text blocks are read from the reply (the model may also
return thinking blocks).
"""

from typing import Any

import anthropic

from pacheck.llm.base import LLMError, LLMResult

DEFAULT_TIMEOUT_SECONDS = 90.0

# D-005. Verified against the Claude API docs on 2026-11-28:
# - Sonnet 5.5 rejects thinking "disabled"; its lowest setting is "between_tools" (effort <= high).
# - Haiku 5.5 accepts thinking "disabled" at effort <= high.
# - Both reject temperature, top_p and top_k, so none of them is ever sent.
MODEL_SETTINGS: dict[str, dict[str, Any]] = {
    "claude-sonnet-5-5": {"effort": "low", "thinking": {"type": "between_tools"}},
    "claude-haiku-5-5": {"effort": "low", "thinking": {"type": "disabled"}},
}


class AnthropicClient:
    name = "cloud"

    def __init__(
        self,
        model: str,
        effort: str | None = "medium",
        thinking: dict[str, Any] | None = None,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        sdk: Any = None,
    ) -> None:
        self._model = model
        self._effort = effort
        self._thinking = thinking
        self._sdk = sdk if sdk is not None else anthropic.Anthropic(timeout=timeout, max_retries=2)

    @classmethod
    def for_model(cls, model: str, sdk: Any = None) -> "AnthropicClient":
        """A client with the D-005 settings for one of the supported models."""
        if model not in MODEL_SETTINGS:
            raise LLMError(f"No settings recorded for model {model!r} (see D-005).")
        return cls(model=model, sdk=sdk, **MODEL_SETTINGS[model])

    def complete(
        self, system: str, user: str, max_tokens: int, json_schema: dict | None = None
    ) -> LLMResult:
        # Never pass temperature, top_p or top_k: current models reject them with a 400 error.
        params: dict[str, Any] = {
            "model": self._model,
            "max_tokens": max_tokens,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        output_config: dict[str, Any] = {}
        if self._effort:
            output_config["effort"] = self._effort
        if json_schema is not None:
            output_config["format"] = {"type": "json_schema", "schema": json_schema}
        if output_config:
            params["output_config"] = output_config
        if self._thinking is not None:
            params["thinking"] = self._thinking
        try:
            response = self._sdk.messages.create(**params)
        except anthropic.APIStatusError as error:
            raise LLMError(
                f"Claude API returned HTTP {error.status_code}: {str(error.message)[:200]}"
            ) from None
        except anthropic.APIConnectionError:
            raise LLMError("Could not reach the Claude API (network error or timeout).") from None
        except anthropic.APIError as error:
            raise LLMError(f"Claude API error: {type(error).__name__}") from None

        if response.stop_reason not in ("end_turn", "stop_sequence"):
            raise LLMError(
                f"The reply was cut off or declined (stop reason: {response.stop_reason})."
            )
        text = "".join(block.text for block in response.content if block.type == "text")
        usage = response.usage
        return LLMResult(
            text=text,
            model=getattr(response, "model", self._model),
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
        )
