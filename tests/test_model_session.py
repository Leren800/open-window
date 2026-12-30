from open_window.core import Outcome, WakeEvent
from open_window.model import ModelDecider
from open_window.session import run_session


class ExploringProvider:
    """A deterministic fake model: each choice depends on the latest observation."""

    def __init__(self):
        self.requests = []

    def decide(self, request):
        self.requests.append(request)
        session = request["context"]["leisure_session"]
        observations = session["observations"]

        if not observations:
            return {
                "outcome": "act",
                "reason": "The Garden thread is a promising starting point.",
                "message": None,
                "action": {"name": "browse_garden", "input": {}},
            }

        if observations[-1]["action_name"] == "browse_garden":
            return {
                "outcome": "act",
                "reason": "The thread raised a question worth following.",
                "message": None,
                "action": {"name": "read_book", "input": {"topic": "whale navigation"}},
            }

        return {
            "outcome": "silent",
            "reason": "The small exploration is complete.",
            "message": None,
            "action": None,
        }


def test_model_decider_controls_a_multi_step_session_from_observations():
    provider = ExploringProvider()
    wake = WakeEvent.create(context={"interest": "ocean"})
    visited = []

    result = run_session(
        wake,
        ModelDecider(provider),
        actions={
            "browse_garden": lambda payload: visited.append("garden") or {
                "title": "A discussion about whales"
            },
            "read_book": lambda payload: visited.append("book") or {
                "title": "The Hidden Life of Whales"
            },
        },
    )

    assert visited == ["garden", "book"]
    assert len(provider.requests) == 3
    assert provider.requests[0]["context"]["leisure_session"]["observations"] == []
    assert provider.requests[1]["context"]["leisure_session"]["observations"][0]["action_name"] == "browse_garden"
    assert provider.requests[2]["context"]["leisure_session"]["observations"][1]["action_name"] == "read_book"
    assert result["final"]["outcome"] == Outcome.SILENT.value
    assert result["session"]["stop_reason"] == "decider_silent"


def test_model_cannot_expand_host_action_allowlist():
    provider = ExploringProvider()
    provider.decide = lambda request: {
        "outcome": "act",
        "reason": "Try an unlisted capability.",
        "message": None,
        "action": {"name": "send_email", "input": {"to": "nobody"}},
    }
    invoked = []
    result = run_session(
        WakeEvent.create(),
        ModelDecider(provider),
        actions={"browse_garden": lambda payload: invoked.append(payload)},
    )
    assert invoked == []
    assert result["session"]["stop_reason"] == "action_denied"
