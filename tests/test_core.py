from open_window.core import Decision, Outcome, WakeEvent, record


def test_silence_is_a_valid_successful_outcome():
    wake = WakeEvent.create()
    decision = Decision.silent(wake, "Nothing worth surfacing.")
    result = record(wake, decision)

    assert result["decision"]["outcome"] == Outcome.SILENT
    assert result["decision"]["reason"] == "Nothing worth surfacing."
