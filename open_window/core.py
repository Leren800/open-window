from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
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


def record(wake: WakeEvent, decision: Decision) -> dict[str, Any]:
    if decision.wake_id != wake.id:
        raise ValueError("decision does not belong to this wake")
    if decision.outcome.value not in wake.allowed_outcomes:
        raise ValueError(f"outcome {decision.outcome.value!r} is not allowed")
    return {"wake": asdict(wake), "decision": asdict(decision)}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
