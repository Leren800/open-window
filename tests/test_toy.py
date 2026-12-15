from open_window.core import Outcome, WakeEvent, run_window
from open_window.toy import toy_decider


def test_same_decider_can_choose_speak():
    wake = WakeEvent.create(context={"message": "window open"})
    heard = []

    result = run_window(
        wake,
        toy_decider,
        speaker=lambda message: heard.append(message) or "delivered",
    )

    assert result["decision"]["outcome"] == Outcome.SPEAK
    assert heard == ["window open"]


def test_same_decider_can_choose_act():
    wake = WakeEvent.create(
        context={"action": {"name": "remember", "input": {"value": "blue"}}}
    )

    result = run_window(
        wake,
        toy_decider,
        actions={"remember": lambda payload: payload["value"]},
    )

    assert result["decision"]["outcome"] == Outcome.ACT
    assert result["execution"]["result"] == "blue"


def test_same_decider_can_choose_silence():
    wake = WakeEvent.create(context={"weather": "quiet"})

    result = run_window(wake, toy_decider)

    assert result["decision"]["outcome"] == Outcome.SILENT
    assert result["execution"]["performed"] is False
