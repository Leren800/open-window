import pytest

from open_window.core import Outcome, WakeEvent, run_window
from open_window.model import ModelDecider


class FakeProvider:
    def __init__(self, response):
        self.response = response
        self.requests = []

    def decide(self, request):
        self.requests.append(request)
        return self.response


def test_model_decider_exposes_only_bounded_wake_contract():
    provider = FakeProvider({"outcome": "silent", "reason": "Nothing to surface."})
    wake = WakeEvent.create(context={"topic": "window"})

    result = run_window(wake, ModelDecider(provider))

    request = provider.requests[0]
    assert request["wake_id"] == wake.id
    assert request["context"] == {"topic": "window"}
    assert request["allowed_outcomes"] == ["speak", "act", "silent"]
    assert "chain_of_thought" not in request
    assert result["decision"]["outcome"] == Outcome.SILENT


def test_model_decider_can_choose_speak():
    provider = FakeProvider(
        {"outcome": "speak", "reason": "Worth saying.", "message": "hello"}
    )
    heard = []

    result = run_window(
        WakeEvent.create(),
        ModelDecider(provider),
        speaker=lambda message: heard.append(message) or "delivered",
    )

    assert result["decision"]["outcome"] == Outcome.SPEAK
    assert heard == ["hello"]


def test_model_decider_can_choose_allowed_action():
    provider = FakeProvider(
        {
            "outcome": "act",
            "reason": "A permitted update is useful.",
            "action": {"name": "remember", "input": {"value": "blue"}},
        }
    )

    result = run_window(
        WakeEvent.create(),
        ModelDecider(provider),
        actions={"remember": lambda payload: payload["value"]},
    )

    assert result["decision"]["outcome"] == Outcome.ACT
    assert result["execution"]["result"] == "blue"


@pytest.mark.parametrize(
    "response",
    [
        {"outcome": "dance"},
        {"outcome": "speak", "message": ""},
        {"outcome": "act", "action": {}},
    ],
)
def test_malformed_model_decisions_fail_closed(response):
    provider = FakeProvider(response)

    with pytest.raises(ValueError):
        run_window(WakeEvent.create(), ModelDecider(provider))
