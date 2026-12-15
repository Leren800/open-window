# Open Window

A tiny, auditable wake framework for agents.

> A wake is an opportunity, not an obligation.

Open Window separates **being scheduled to wake** from **being required to say or do something**. On every wake, an agent receives a bounded context, makes an explicit decision, and records one of three outcomes:

- `speak` — produce a message.
- `act` — perform an allowed action.
- `silent` — intentionally do nothing.

`silent` is a first-class successful outcome.

## What this is not

Open Window does not claim to create consciousness, desire, free will, or autonomous agency. It is infrastructure for scheduled opportunities, explicit decisions, constrained actions, and inspectable records.

## v0.1 loop

```text
wake
  -> gather bounded context
  -> decide
       -> speak
       -> act
       -> silent
  -> record
```

## Design principles

1. **Wake != command.** The scheduler opens a window; it does not prescribe an output.
2. **Silence is valid.** No message is required merely because a wake occurred.
3. **Bounded context.** Each wake receives only explicitly selected context.
4. **Auditable decisions.** Record what was available, what outcome was chosen, and why at a compact level.
5. **Constrained actions.** Tools and side effects must be explicitly allowed by the host.
6. **No mythology as implementation.** Anthropomorphic language can be useful in conversation, but the technical contract stays literal.

## Minimal wake event

```json
{
  "id": "wake_...",
  "triggered_at": "2026-12-15T00:00:00Z",
  "trigger": "schedule",
  "context": {},
  "allowed_outcomes": ["speak", "act", "silent"]
}
```

## Minimal decision record

```json
{
  "wake_id": "wake_...",
  "outcome": "silent",
  "reason": "Nothing worth surfacing in the available context.",
  "created_at": "2026-12-15T00:00:01Z"
}
```

## Why the name?

A window can be opened without requiring anyone to speak through it.

## Status

Early experiment. v0.1 will prioritize the smallest runnable loop over integrations or elaborate memory systems.
