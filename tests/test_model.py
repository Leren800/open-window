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


def test_model_continuity_decider_asks_before_receiving_history():
    from open_window.continuity import decide_with_optional_history
    from open_window.model import ModelContinuityDecider

    class SequenceProvider:
        def __init__(self):
            self.requests = []

        def decide(self, request):
            self.requests.append(request)
            if len(self.requests) == 1:
                return {
                    "outcome": "ask_history",
                    "history_query": {"question": "What did I leave unfinished?"},
                }
            return {
                "outcome": "speak",
                "reason": "The requested evidence is relevant.",
                "message": "Continue the window experiment.",
            }

    provider = SequenceProvider()
    wake = WakeEvent.create(context={"topic": "continuity"})
    seen = []

    decision, trace = decide_with_optional_history(
        wake,
        ModelContinuityDecider(provider),
        retrieve_history=lambda question: seen.append(question) or {"note": "test the bridge"},
    )

    first, second = provider.requests
    assert "history_exchange" not in first
    assert first["continuity"]["history_available"] is True
    assert "ask_history" in first["allowed_outcomes"]
    assert seen == ["What did I leave unfinished?"]
    assert second["history_exchange"] == {
        "question": "What did I leave unfinished?",
        "answer": {"note": "test the bridge"},
    }
    assert second["continuity"]["history_available"] is False
    assert "ask_history" not in second["allowed_outcomes"]
    assert decision.outcome is Outcome.SPEAK
    assert trace["history_requested"] is True


def test_model_continuity_decider_cannot_ask_history_twice():
    from open_window.continuity import decide_with_optional_history
    from open_window.model import ModelContinuityDecider

    class GreedyProvider:
        def decide(self, request):
            return {
                "outcome": "ask_history",
                "history_query": {"question": "One more thing?"},
            }

    with pytest.raises(ValueError, match="more than once"):
        decide_with_optional_history(
            WakeEvent.create(),
            ModelContinuityDecider(GreedyProvider()),
            retrieve_history=lambda question: "bounded answer",
        )


def test_model_continuity_query_fails_closed_when_malformed():
    from open_window.model import ModelContinuityDecider

    provider = FakeProvider({"outcome": "ask_history", "history_query": {}})

    with pytest.raises(ValueError, match="non-empty question"):
        ModelContinuityDecider(provider).begin(WakeEvent.create())
