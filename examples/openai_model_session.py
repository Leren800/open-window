"""Run Open Window with a real OpenAI model and offline mock tools.

Set OPENAI_API_KEY and OPENAI_MODEL in your shell, then run:
    python examples/openai_model_session.py

Only the model request uses the network. The Garden and book actions are local
fixtures; no real browsing, accounts, posting, or external side effects occur.
"""

import json

from open_window.core import WakeEvent
from open_window.model import ModelDecider
from open_window.openai_provider import OpenAIResponsesProvider
from open_window.session import SessionLimits, run_session


def browse_garden(payload):
    return {
        "thread": "A quiet discussion about whales",
        "excerpt": "How do whales navigate across dark oceans?",
        "replies": 12,
    }


def read_book(payload):
    return {
        "book": "The Hidden Life of Whales",
        "chapter": "Navigation in the deep sea",
        "note": "A passage about sound and long-distance communication.",
    }


def main():
    provider = OpenAIResponsesProvider.from_env()
    wake = WakeEvent.create(
        trigger="manual_model_demo",
        context={
            "goal": (
                "You have a little unstructured leisure time. You may explore "
                "the sample Garden thread and, if genuinely curious, follow one "
                "question into the sample book. You may stop at any point. "
                "Do not force both actions; silence is a good ending."
            ),
            "interest": "ocean",
        },
    )
    result = run_session(
        wake,
        ModelDecider(provider),
        actions={
            "browse_garden": browse_garden,
            "read_book": read_book,
        },
        limits=SessionLimits(
            max_decisions=4,
            max_tool_calls=2,
            max_wall_seconds=90,
            max_output_chars=2_000,
        ),
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
