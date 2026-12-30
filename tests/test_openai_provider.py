import json
from urllib.request import Request

import pytest

from open_window.openai_provider import OpenAIResponsesProvider


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def completed(output_text):
    return {
        "status": "completed",
        "output": [
            {
                "type": "message",
                "content": [{"type": "output_text", "text": json.dumps(output_text)}],
            }
        ],
    }


def test_provider_posts_structured_request_and_parses_decision():
    calls = []
    decision = {
        "outcome": "act",
        "reason": "A short public rationale.",
        "message": None,
        "action": {"name": "read_garden", "input": {"topic": "whales"}},
    }

    def opener(request, timeout):
        calls.append((request, timeout))
        return FakeResponse(completed(decision))

    provider = OpenAIResponsesProvider(
        api_key="test-secret",
        model="test-model",
        opener=opener,
        timeout=7,
    )
    result = provider.decide({"context": {"topic": "ocean"}})

    request, timeout = calls[0]
    assert isinstance(request, Request)
    assert request.full_url == "https://api.openai.com/v1/responses"
    assert request.get_header("Authorization") == "Bearer test-secret"
    assert timeout == 7
    body = json.loads(request.data)
    assert body["model"] == "test-model"
    assert body["text"]["format"]["type"] == "json_schema"
    assert body["text"]["format"]["strict"] is True
    assert result == decision


def test_provider_rejects_refusal():
    def opener(request, timeout):
        return FakeResponse({
            "status": "completed",
            "output": [{
                "type": "message",
                "content": [{"type": "refusal", "refusal": "not available"}],
            }],
        })

    provider = OpenAIResponsesProvider("key", "model", opener=opener)
    with pytest.raises(PermissionError, match="refused"):
        provider.decide({})


def test_provider_rejects_incomplete_response():
    provider = OpenAIResponsesProvider(
        "key", "model", opener=lambda request, timeout: FakeResponse({
            "status": "incomplete",
            "output": [],
        })
    )
    with pytest.raises(RuntimeError, match="did not complete"):
        provider.decide({})


def test_provider_requires_runtime_credentials(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        OpenAIResponsesProvider.from_env()


def test_provider_does_not_put_api_key_in_request_body():
    captured = []
    provider = OpenAIResponsesProvider(
        "do-not-leak-this-key",
        "model",
        opener=lambda request, timeout: (
            captured.append(request) or FakeResponse(completed({
                "outcome": "silent",
                "reason": "Nothing useful.",
                "message": None,
                "action": None,
            }))
        ),
    )
    provider.decide({"topic": "ocean"})
    request = captured[0]
    assert request.get_header("Authorization") == "Bearer do-not-leak-this-key"
    assert b"do-not-leak-this-key" not in request.data
