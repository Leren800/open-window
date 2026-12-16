from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Protocol

from .continuity import HistoryExchange, HistoryQuery
from .core import Decision, Outcome, WakeEvent


class ModelProvider(Protocol):
    """Provider-neutral boundary for a model-backed decider."""

    def decide(self, request: Mapping[str, Any]) -> Mapping[str, Any]: ...


@dataclass(frozen=True)
class ModelDecider:
    provider: ModelProvider

    def __call__(self, wake: WakeEvent) -> Decision:
        response = self.provider.decide(_request_for(wake))
        return _decision_from(wake, response)


@dataclass(frozen=True)
class ModelContinuityDecider:
    """A model-backed decider with one explicit, question-first history lookup."""

    provider: ModelProvider

    def begin(self, wake: WakeEvent) -> Decision | HistoryQuery:
        response = self.provider.decide(_continuity_request_for(wake))
        if response.get("outcome") == "ask_history":
            return _history_query_from(response)
        return _decision_from(wake, response)

    def resume(self, wake: WakeEvent, exchange: HistoryExchange) -> Decision:
        response = self.provider.decide(_continuity_request_for(wake, exchange=exchange))
        if response.get("outcome") == "ask_history":
            raise ValueError("model requested history more than once")
        return _decision_from(wake, response)


def _request_for(wake: WakeEvent) -> dict[str, Any]:
    return {
        "wake_id": wake.id,
        "context": wake.context,
        "allowed_outcomes": list(wake.allowed_outcomes),
        "contract": _decision_contract(),
    }


def _continuity_request_for(
    wake: WakeEvent,
    *,
    exchange: HistoryExchange | None = None,
) -> dict[str, Any]:
    allowed = list(wake.allowed_outcomes)
    request: dict[str, Any] = {
        "wake_id": wake.id,
        "context": wake.context,
        "allowed_outcomes": allowed,
        "contract": _decision_contract(),
        "continuity": {
            "history_available": exchange is None,
            "history_query_limit": 1,
        },
    }

    if exchange is None:
        request["allowed_outcomes"] = [*allowed, "ask_history"]
        request["contract"]["history_query"] = {
            "question": "required only for ask_history",
        }
    else:
        request["history_exchange"] = {
            "question": exchange.question,
            "answer": exchange.answer,
        }

    return request


def _decision_contract() -> dict[str, Any]:
    return {
        "outcome": "speak | act | silent",
        "reason": "short externally suitable rationale",
        "message": "required only for speak",
        "action": {
            "name": "required only for act",
            "input": "optional object",
        },
    }


def _history_query_from(response: Mapping[str, Any]) -> HistoryQuery:
    query = response.get("history_query")
    if not isinstance(query, Mapping):
        raise ValueError("model chose ask_history without a valid history query")
    question = query.get("question")
    if not isinstance(question, str) or not question.strip():
        raise ValueError("model chose ask_history without a non-empty question")
    return HistoryQuery(question.strip())


def _decision_from(wake: WakeEvent, response: Mapping[str, Any]) -> Decision:
    try:
        outcome = Outcome(str(response["outcome"]))
    except (KeyError, ValueError) as exc:
        raise ValueError("model returned an invalid outcome") from exc

    reason = str(response.get("reason") or "No public rationale supplied.")

    if outcome is Outcome.SILENT:
        return Decision.silent(wake, reason)

    if outcome is Outcome.SPEAK:
        message = response.get("message")
        if not isinstance(message, str) or not message:
            raise ValueError("model chose speak without a non-empty message")
        return Decision.speak(wake, message, reason)

    action = response.get("action")
    if not isinstance(action, dict) or not action.get("name"):
        raise ValueError("model chose act without a valid action request")
    return Decision.act(wake, action, reason)
