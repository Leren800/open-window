from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Protocol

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


def _request_for(wake: WakeEvent) -> dict[str, Any]:
    return {
        "wake_id": wake.id,
        "context": wake.context,
        "allowed_outcomes": list(wake.allowed_outcomes),
        "contract": {
            "outcome": "speak | act | silent",
            "reason": "short externally suitable rationale",
            "message": "required only for speak",
            "action": {
                "name": "required only for act",
                "input": "optional object",
            },
        },
    }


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
