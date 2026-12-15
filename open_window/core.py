from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Protocol
from uuid import uuid4


class Outcome(str, Enum):
    SPEAK = "speak"
    ACT = "act"
    SILENT = "silent"


@dataclass(frozen=True)
class WakeEvent:
    id: str
    triggered_at: str
    trigger: str = "manual"
    context: dict[str, Any] = field(default_factory=dict)
    allowed_outcomes: tuple[str, ...] = (
        Outcome.SPEAK.value,
        Outcome.ACT.value,
        Outcome.SILENT.value,
    )

    @classmethod
    def create(cls, trigger: str = "manual", context: dict[str, Any] | None = None) -> "WakeEvent":
        return cls(
            id=f"wake_{uuid4().hex}",
            triggered_at=_now(),
            trigger=trigger,
            context=context or {},
        )


@dataclass(frozen=True)
class Decision:
    wake_id: str
    outcome: Outcome
    reason: str
    created_at: str
    message: str | None = None
    action: dict[str, Any] | None = None

    @classmethod
    def silent(cls, wake: WakeEvent, reason: str) -> "Decision":
        return cls(wake.id, Outcome.SILENT, reason, _now())

    @classmethod
    def speak(cls, wake: WakeEvent, message: str, reason: str) -> "Decision":
        return cls(wake.id, Outcome.SPEAK, reason, _now(), message=message)

    @classmethod
    def act(cls, wake: WakeEvent, action: dict[str, Any], reason: str) -> "Decision":
        return cls(wake.id, Outcome.ACT, reason, _now(), action=action)


class Decider(Protocol):
    def __call__(self, wake: WakeEvent) -> Decision: ...


@dataclass(frozen=True)
class Execution:
    outcome: Outcome
    performed: bool
    result: Any = None


def run_window(
    wake: WakeEvent,
    decider: Decider,
    *,
    speaker: Callable[[str], Any] | None = None,
    actions: dict[str, Callable[[dict[str, Any]], Any]] | None = None,
) -> dict[str, Any]:
    decision = decider(wake)
    _validate(wake, decision)

    if decision.outcome is Outcome.SILENT:
        execution = Execution(Outcome.SILENT, performed=False)
    elif decision.outcome is Outcome.SPEAK:
        if speaker is None:
            raise PermissionError("speak was chosen but no speaker was allowed")
        execution = Execution(Outcome.SPEAK, performed=True, result=speaker(decision.message or ""))
    else:
        requested = decision.action or {}
        name = requested.get("name")
        allowed = actions or {}
        if not name or name not in allowed:
            raise PermissionError(f"action {name!r} was not allowed")
        execution = Execution(
            Outcome.ACT,
            performed=True,
            result=allowed[name](requested.get("input", {})),
        )

    return {
        "wake": asdict(wake),
        "decision": asdict(decision),
        "execution": asdict(execution),
    }


def record(wake: WakeEvent, decision: Decision) -> dict[str, Any]:
    _validate(wake, decision)
    return {"wake": asdict(wake), "decision": asdict(decision)}


def _validate(wake: WakeEvent, decision: Decision) -> None:
    if decision.wake_id != wake.id:
        raise ValueError("decision does not belong to this wake")
    if decision.outcome.value not in wake.allowed_outcomes:
        raise ValueError(f"outcome {decision.outcome.value!r} is not allowed")
    if decision.outcome is Outcome.SPEAK and not decision.message:
        raise ValueError("speak requires a non-empty message")
    if decision.outcome is Outcome.ACT and not decision.action:
        raise ValueError("act requires an action request")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
