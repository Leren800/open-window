import pytest

from open_window.continuity import (
    HistoryExchange,
    HistoryQuery,
    decide_with_optional_history,
)
from open_window.core import Decision, Outcome, WakeEvent


class NoHistoryNeeded:
    def begin(self, wake):
        return Decision.silent(wake, "Nothing worth retrieving.")

    def resume(self, wake, exchange):
        raise AssertionError("resume should not be called")


class AskYesterday:
    def begin(self, wake):
        return HistoryQuery("What principle did the previous wake leave unfinished?")

    def resume(self, wake, exchange: HistoryExchange):
        return Decision.speak(
            wake,
            f"Recovered: {exchange.answer}",
            "Relevant history was requested before deciding.",
        )


def test_history_is_optional():
    wake = WakeEvent.create()
    decision, trace = decide_with_optional_history(wake, NoHistoryNeeded())

    assert decision.outcome is Outcome.SILENT
    assert trace == {
        "history_requested": False,
        "history_question": None,
        "history_answered": False,
    }


def test_decider_can_ask_one_bounded_question_of_history():
    wake = WakeEvent.create()
    seen = []

    decision, trace = decide_with_optional_history(
        wake,
        AskYesterday(),
        retrieve_history=lambda question: seen.append(question) or "Silence is valid.",
    )

    assert seen == ["What principle did the previous wake leave unfinished?"]
    assert decision.message == "Recovered: Silence is valid."
    assert trace["history_requested"] is True
    assert trace["history_question"] == seen[0]
    assert trace["history_answered"] is True


def test_history_query_is_blocked_without_host_capability():
    wake = WakeEvent.create()

    with pytest.raises(PermissionError):
        decide_with_optional_history(wake, AskYesterday())


def test_history_query_must_be_non_empty():
    with pytest.raises(ValueError):
        HistoryQuery("   ")
