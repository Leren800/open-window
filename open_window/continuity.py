from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Mapping, Protocol

from .core import Decision, WakeEvent


class ContinuityDecider(Protocol):
    """A decider that may ask one bounded question of history before deciding."""

    def begin(self, wake: WakeEvent) -> Decision | "HistoryQuery": ...

    def resume(self, wake: WakeEvent, exchange: "HistoryExchange") -> Decision: ...


@dataclass(frozen=True)
class HistoryQuery:
    question: str

    def __post_init__(self) -> None:
        if not self.question.strip():
            raise ValueError("history query requires a non-empty question")


@dataclass(frozen=True)
class HistoryExchange:
    question: str
    answer: Any


HistoryRetriever = Callable[[str], Any]


def decide_with_optional_history(
    wake: WakeEvent,
    decider: ContinuityDecider,
    *,
    retrieve_history: HistoryRetriever | None = None,
) -> tuple[Decision, dict[str, Any]]:
    """Resolve one optional history lookup without making retrieval mandatory.

    The host owns retrieval capability. The decider may ask one question, but it
    cannot inspect history directly or enter an unbounded retrieval loop.
    """

    first = decider.begin(wake)

    if isinstance(first, Decision):
        return first, {
            "history_requested": False,
            "history_question": None,
            "history_answered": False,
        }

    if not isinstance(first, HistoryQuery):
        raise TypeError("continuity decider returned an unsupported first step")

    if retrieve_history is None:
        raise PermissionError("history was requested but no retriever was allowed")

    answer = retrieve_history(first.question)
    exchange = HistoryExchange(question=first.question, answer=answer)
    decision = decider.resume(wake, exchange)

    if not isinstance(decision, Decision):
        raise TypeError("continuity decider must return a Decision after retrieval")

    return decision, {
        "history_requested": True,
        "history_question": first.question,
        "history_answered": True,
    }
