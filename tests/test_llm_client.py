"""The Anthropic client, tested with a fake SDK: no network calls, no API key needed."""

from types import SimpleNamespace

import anthropic
import httpx2
import pytest

from pacheck.llm.anthropic_client import MODEL_SETTINGS, AnthropicClient
from pacheck.llm.base import LLMError

SECRET_PAYLOAD = "PAYLOAD-CANARY-91c2"


class FakeMessages:
    def __init__(self, response=None, error: Exception | None = None) -> None:
        self.calls: list[dict] = []
        self._response = response
        self._error = error

    def create(self, **params):
        self.calls.append(params)
        if self._error is not None:
            raise self._error
        return self._response


def fake_sdk(response=None, error=None) -> SimpleNamespace:
    return SimpleNamespace(messages=FakeMessages(response, error))


def reply(text: str = '{"ok": true}', stop_reason: str = "end_turn") -> SimpleNamespace:
    return SimpleNamespace(
        content=[
            SimpleNamespace(type="thinking", thinking="hidden reasoning"),
            SimpleNamespace(type="text", text=text),
        ],
        stop_reason=stop_reason,
        model="claude-haiku-5-5",
        usage=SimpleNamespace(input_tokens=120, output_tokens=40),
    )


def request() -> httpx2.Request:
    return httpx2.Request("POST", "https://api.anthropic.com/v1/messages")


def test_settings_cover_exactly_the_two_compared_models() -> None:
    assert set(MODEL_SETTINGS) == {"claude-sonnet-5-5", "claude-haiku-5-5"}
    assert MODEL_SETTINGS["claude-sonnet-5-5"]["thinking"] == {"type": "between_tools"}
    assert MODEL_SETTINGS["claude-haiku-5-5"]["thinking"] == {"type": "disabled"}


@pytest.mark.parametrize("model", sorted(MODEL_SETTINGS))
def test_request_parameters_follow_d005(model: str) -> None:
    sdk = fake_sdk(reply())
    schema = {"type": "object", "properties": {}, "additionalProperties": False}
    AnthropicClient.for_model(model, sdk=sdk).complete("sys", "user", 800, json_schema=schema)
    (params,) = sdk.messages.calls
    assert params["model"] == model
    assert params["max_tokens"] == 800
    assert params["thinking"] == MODEL_SETTINGS[model]["thinking"]
    assert params["output_config"] == {
        "effort": "low",
        "format": {"type": "json_schema", "schema": schema},
    }
    for forbidden in ("temperature", "top_p", "top_k"):
        assert forbidden not in params


def test_unknown_model_is_refused() -> None:
    with pytest.raises(LLMError):
        AnthropicClient.for_model("claude-fable-5-2", sdk=fake_sdk(reply()))


def test_only_text_blocks_are_returned_with_usage() -> None:
    result = AnthropicClient.for_model("claude-haiku-5-5", sdk=fake_sdk(reply())).complete(
        "sys", "user", 800
    )
    assert result.text == '{"ok": true}'
    assert (result.input_tokens, result.output_tokens) == (120, 40)


@pytest.mark.parametrize("stop_reason", ["max_tokens", "refusal", "pause_turn"])
def test_cut_off_or_declined_replies_raise(stop_reason: str) -> None:
    sdk = fake_sdk(reply(stop_reason=stop_reason))
    with pytest.raises(LLMError, match=stop_reason):
        AnthropicClient.for_model("claude-haiku-5-5", sdk=sdk).complete("sys", "user", 800)


@pytest.mark.parametrize(
    "error",
    [
        anthropic.BadRequestError(
            "bad request", response=httpx2.Response(400, request=request()), body=None
        ),
        anthropic.APIConnectionError(request=request()),
        anthropic.APITimeoutError(request=request()),
    ],
    ids=["http-400", "connection", "timeout"],
)
def test_sdk_errors_become_llm_errors_without_payload(error: Exception) -> None:
    client = AnthropicClient.for_model("claude-sonnet-5-5", sdk=fake_sdk(error=error))
    with pytest.raises(LLMError) as raised:
        client.complete("sys", SECRET_PAYLOAD, 800)
    assert SECRET_PAYLOAD not in str(raised.value)
    assert raised.value.__cause__ is None  # 'from None': the SDK error is not chained
