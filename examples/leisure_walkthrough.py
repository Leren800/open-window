"""Run a fully offline example of a small leisure session.

From the repository root:
    python examples/leisure_walkthrough.py

The Garden and book adapters below are deliberately fake. No network access,
accounts, credentials, or external side effects are used.
"""

import json

from open_window.core import Decision, WakeEvent
from open_window.session import SessionLimits, run_session


def browse_garden(payload):
    return {
        "thread": "A quiet discussion about whales",
        "excerpt": "Someone wonders how whales navigate across dark oceans.",
        "replies": 12,
    }


def read_book(payload):
    return {
        "book": "The Hidden Life of Whales",
        "chapter": "Navigation in the deep sea",
        "note": "A short passage about sound and long-distance communication.",
    }


def choose_next_step(wake):
    session = wake.context["leisure_session"]
    observations = session["observations"]

    if not observations:
        return Decision.act(
            wake,
            {"name": "browse_garden", "input": {}},
            "A public discussion about the ocean looks interesting.",
        )

    if observations[-1]["action_name"] == "browse_garden":
        return Decision.act(
            wake,
            {"name": "read_book", "input": {"topic": "whale navigation"}},
            "The discussion raises a question worth following into a book.",
        )

    return Decision.silent(
        wake,
        "The small exploration feels complete; no message is needed.",
    )


def main():
    wake = WakeEvent.create(
        trigger="manual_demo",
        context={"interest": "ocean"},
    )
    result = run_session(
        wake,
        choose_next_step,
        actions={
            "browse_garden": browse_garden,
            "read_book": read_book,
        },
        limits=SessionLimits(
            max_decisions=5,
            max_tool_calls=3,
            max_wall_seconds=30,
            max_output_chars=2_000,
        ),
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
