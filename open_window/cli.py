from __future__ import annotations

import argparse
import json

from .core import Decision, WakeEvent, record


def main() -> None:
    parser = argparse.ArgumentParser(description="Open one auditable wake window.")
    parser.add_argument("--trigger", default="manual")
    parser.add_argument("--reason", default="No context requested an output.")
    args = parser.parse_args()

    wake = WakeEvent.create(trigger=args.trigger)
    decision = Decision.silent(wake, args.reason)
    print(json.dumps(record(wake, decision), indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
