import pytest

from open_window.core import Decision, Outcome, WakeEvent, record, run_window


def test_silence_is_a_valid_successful_outcome():
    wake = WakeEvent.create()
    decision = Decision.silent(wake, "Nothing worth surfacing.")
    result = record(wake, decision)

    assert result["decision"]["outcome"] == Outcome.SILENT
    assert result["decision"]["reason"] == "Nothing worth surfacing."


def test_decider_can_choose_silence_without_side_effects():
    wake = WakeEvent.create(context={"note": "ordinary"})
    result = run_window(wake, lambda event: Decision.silent(event, "No output needed."))

    assert result["execution"]["performed"] is False
    assert result["decision"]["outcome"] == Outcome.SILENT


def test_decider_can_choose_speak_when_speaker_is_allowed():
    wake = WakeEvent.create()
    heard = []

    result = run_window(
        wake,
        lambda event: Decision.speak(event, "hello", "Worth surfacing."),
        speaker=lambda message: heard.append(message) or "delivered",
    )

    assert heard == ["hello"]
    assert result["execution"]["result"] == "delivered"


def test_speak_is_blocked_without_an_allowed_speaker():
    wake = WakeEvent.create()

    with pytest.raises(PermissionError):
        run_window(wake, lambda event: Decision.speak(event, "hello", "Worth surfacing."))


def test_decider_can_choose_only_an_explicitly_allowed_action():
    wake = WakeEvent.create()

    result = run_window(
        wake,
        lambda event: Decision.act(
            event,
            {"name": "remember", "input": {"value": "window"}},
            "A permitted state update is useful.",
        ),
        actions={"remember": lambda payload: payload["value"]},
    )

    assert result["execution"]["result"] == "window"


def test_unlisted_action_is_blocked():
    wake = WakeEvent.create()

    with pytest.raises(PermissionError):
        run_window(
            wake,
            lambda event: Decision.act(event, {"name": "unknown"}, "Trying a tool."),
            actions={},
        )
