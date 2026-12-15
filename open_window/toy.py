from __future__ import annotations

from .core import Decision, WakeEvent


def toy_decider(wake: WakeEvent) -> Decision:
    """A deliberately transparent decider used to test the boundary.

    Context contract:
    - {"message": "..."} -> speak
    - {"action": {"name": "...", "input": {...}}} -> act
    - anything else -> silent

    This is not an intelligent agent. Its value is that every choice is
    inspectable, so the Open Window core can be tested independently.
    """
    if message := wake.context.get("message"):
        return Decision.speak(
            wake,
            str(message),
            "The bounded context explicitly contains a message worth surfacing.",
        )

    if action := wake.context.get("action"):
        return Decision.act(
            wake,
            dict(action),
            "The bounded context explicitly requests an action.",
        )

    return Decision.silent(
        wake,
        "The bounded context contains no reason to speak or act.",
    )
