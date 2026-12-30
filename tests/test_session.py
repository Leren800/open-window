import json

from open_window.core import Decision, Outcome, WakeEvent
from open_window.session import SessionLimits, run_session


def test_session_can_explore_more_than_one_step_then_choose_silence():
    wake = WakeEvent.create(context={"place": "garden"})
    visited = []

    def read_garden(payload):
        visited.append("garden")
        return {"title": "A discussion about whales", "replies": 12}

    def read_book(payload):
        visited.append("book")
        return {"title": "The Blue Whale", "chapter": "Deep ocean"}

    def decider(event):
        session = event.context["leisure_session"]
        observations = session["observations"]
        if not observations:
            return Decision.act(
                event,
                {"name": "read_garden", "input": {}},
                "A public discussion looks interesting.",
            )
        if len(observations) == 1:
            assert observations[0]["trust"] == "untrusted_tool_output"
            assert "whales" in observations[0]["content"]
            return Decision.act(
                event,
                {"name": "read_book", "input": {"topic": "whales"}},
                "The discussion suggests a related book to inspect.",
            )
        return Decision.silent(event, "Nothing else needs exploring right now.")

    result = run_session(
        wake,
        decider,
        actions={"read_garden": read_garden, "read_book": read_book},
    )

    assert visited == ["garden", "book"]
    assert result["session"]["status"] == "closed"
    assert result["session"]["stop_reason"] == "decider_silent"
    assert result["session"]["decision_count"] == 3
    assert result["session"]["tool_call_count"] == 2
    assert result["final"]["outcome"] == Outcome.SILENT.value
    assert len(result["observations"]) == 2


def test_session_can_end_immediately_without_tools_or_message():
    wake = WakeEvent.create()
    called = []

    result = run_session(
        wake,
        lambda event: Decision.silent(event, "No exploration is needed."),
        actions={"never": lambda payload: called.append(payload)},
    )

    assert called == []
    assert result["session"]["decision_count"] == 1
    assert result["session"]["tool_call_count"] == 0
    assert result["session"]["stop_reason"] == "decider_silent"
    assert result["final"]["execution"]["performed"] is False


def test_session_can_stop_after_one_observation():
    wake = WakeEvent.create()

    def decider(event):
        if not event.context["leisure_session"]["observations"]:
            return Decision.act(event, {"name": "read_one"}, "Read one item.")
        return Decision.silent(event, "That was enough.")

    result = run_session(
        wake,
        decider,
        actions={"read_one": lambda payload: {"page": 1}},
    )

    assert result["session"]["decision_count"] == 2
    assert result["session"]["tool_call_count"] == 1
    assert result["session"]["stop_reason"] == "decider_silent"


def test_unknown_action_is_denied_without_invoking_any_tool():
    wake = WakeEvent.create()
    invoked = []

    result = run_session(
        wake,
        lambda event: Decision.act(
            event, {"name": "delete_everything", "input": {}}, "Try an action."
        ),
        actions={"safe_read": lambda payload: invoked.append(payload)},
    )

    assert invoked == []
    assert result["session"]["stop_reason"] == "action_denied"
    assert result["session"]["tool_call_count"] == 0
    assert result["final"]["execution"] == {
        "performed": False,
        "error": "action_not_allowlisted",
    }


def test_action_error_is_not_retried():
    wake = WakeEvent.create()
    attempts = []

    def flaky_action(payload):
        attempts.append(payload)
        raise TimeoutError("possibly completed remotely")

    result = run_session(
        wake,
        lambda event: Decision.act(
            event, {"name": "read_remote", "input": {}}, "Read a remote item."
        ),
        actions={"read_remote": flaky_action},
    )

    assert len(attempts) == 1
    assert result["session"]["tool_call_count"] == 1
    assert result["session"]["stop_reason"] == "action_error"
    assert result["final"]["execution"]["error_type"] == "TimeoutError"


def test_decision_budget_stops_without_an_extra_model_call():
    wake = WakeEvent.create()
    calls = []

    def decider(event):
        calls.append(event.context["leisure_session"]["step"])
        return Decision.act(event, {"name": "read"}, "Continue one step.")

    result = run_session(
        wake,
        decider,
        actions={"read": lambda payload: {"ok": True}},
        limits=SessionLimits(max_decisions=2, max_tool_calls=5),
    )

    assert calls == [1, 2]
    assert result["session"]["decision_count"] == 2
    assert result["session"]["tool_call_count"] == 2
    assert result["session"]["stop_reason"] == "decision_limit"
    assert result["final"]["outcome"] == "stopped"


def test_tool_budget_blocks_the_next_tool_call():
    wake = WakeEvent.create()
    attempts = []

    def decider(event):
        return Decision.act(event, {"name": "read"}, "Read another item.")

    result = run_session(
        wake,
        decider,
        actions={"read": lambda payload: attempts.append(payload) or {"ok": True}},
        limits=SessionLimits(max_decisions=5, max_tool_calls=1),
    )

    assert len(attempts) == 1
    assert result["session"]["tool_call_count"] == 1
    assert result["session"]["stop_reason"] == "tool_limit"
    assert result["final"]["execution"]["error"] == "tool_limit_reached"


def test_observations_are_bounded_and_marked_as_untrusted():
    wake = WakeEvent.create()

    def decider(event):
        observations = event.context["leisure_session"]["observations"]
        if not observations:
            return Decision.act(event, {"name": "read"}, "Read an item.")
        assert observations[0]["truncated"] is True
        assert len(observations[0]["content"]) == 20
        assert observations[0]["trust"] == "untrusted_tool_output"
        return Decision.silent(event, "Stop after inspecting the bounded result.")

    result = run_session(
        wake,
        decider,
        actions={"read": lambda payload: {"text": "x" * 200}},
        limits=SessionLimits(max_output_chars=20),
    )

    assert result["observations"][0]["truncated"] is True
    assert len(result["observations"][0]["content"]) == 20


def test_speaker_is_called_at_most_once_and_session_closes():
    wake = WakeEvent.create()
    delivered = []

    result = run_session(
        wake,
        lambda event: Decision.speak(event, "A small discovery.", "Worth sharing."),
        speaker=lambda message: delivered.append(message) or "sent",
    )

    assert delivered == ["A small discovery."]
    assert result["session"]["stop_reason"] == "message_sent"
    assert result["final"]["execution"]["performed"] is True
    assert result["final"]["outcome"] == Outcome.SPEAK.value


def test_timeout_closes_before_the_first_decision():
    wake = WakeEvent.create()
    times = iter([0.0, 1.0])
    calls = []

    result = run_session(
        wake,
        lambda event: calls.append(event) or Decision.silent(event, "No-op."),
        limits=SessionLimits(max_wall_seconds=1.0),
        clock=lambda: next(times),
    )

    assert calls == []
    assert result["session"]["stop_reason"] == "time_limit"
    assert result["session"]["decision_count"] == 0


def test_audit_record_does_not_include_hidden_reasoning_or_action_payloads():
    wake = WakeEvent.create()
    secret = "do-not-log-this-input"

    result = run_session(
        wake,
        lambda event: Decision.act(
            event,
            {"name": "read", "input": {"private": secret}},
            "A short public rationale.",
        ),
        actions={"read": lambda payload: {"ok": True}},
        limits=SessionLimits(max_decisions=1),
    )

    serialized = json.dumps(result)
    assert secret not in serialized
    assert "chain_of_thought" not in serialized
    assert result["decisions"][0]["reason"] == "A short public rationale."
