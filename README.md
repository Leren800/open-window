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


## Architecture

```text
scheduler / caller
       |
       v
   WakeEvent
       |
       v
    Decider  -------- sees only bounded context
       |
       +----------+----------+
       |          |          |
     speak       act       silent
       |          |          |
   Speaker     allowlist     |
       |          |          |
       +----------+----------+
                  |
                  v
               record
```

Responsibilities stay deliberately separate:

- **Scheduler / caller** opens a window. It does not choose an outcome.
- **Decider** receives the bounded `WakeEvent` and chooses `speak`, `act`, or `silent`.
- **Host** owns capabilities. A decision to speak or act does not grant permission by itself.
- **Speaker** is an explicitly supplied output channel.
- **Action allowlist** maps explicitly permitted action names to host functions. Unlisted actions fail closed.
- **Recorder** stores the wake, compact decision, and execution result.

### Decision records are not chain-of-thought

Open Window is designed to record observable decision boundaries, not hidden reasoning. A record may contain a short, externally suitable reason supplied by the decider, but it should not request, reconstruct, or persist private chain-of-thought.

The useful audit questions are smaller:

- What bounded context was available?
- Which outcome was selected?
- Which capability, if any, was actually allowed and used?
- What observable result followed?

## Toy decider

`open_window.toy.toy_decider` is intentionally simple and inspectable. It is not an intelligent agent.

Its purpose is to prove that the core does not choose the outcome for the decider:

```text
context contains "message" -> speak
context contains "action"  -> act
otherwise                  -> silent
```

Keeping this transparent baseline makes later model integrations easier to debug: if the toy decider behaves correctly while a model-backed decider does not, the boundary between framework behavior and model behavior is easier to inspect.

## Current milestone

The minimal framework now has tested paths for all three outcomes:

- silence succeeds without side effects;
- speech requires an explicitly provided speaker;
- actions require an explicitly allowed action name;
- ungranted speech and unlisted actions fail closed.

The next experimental layer is a model-backed `Decider`. The framework will not prescribe which door that decider should choose.

## Model-backed leisure sessions

A model-backed decider can be connected through the provider-neutral `ModelDecider`.
The optional `OpenAIResponsesProvider` uses the Responses API with Structured
Outputs, so each decision is returned in a strict JSON schema. Refusals,
incomplete responses, malformed decisions, and unapproved actions fail closed.

The real-model walkthrough deliberately uses local mock tools only:

```bash
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="your-structured-output-capable-model"
python examples/openai_model_session.py
```

On PowerShell:

```powershell
$env:OPENAI_API_KEY = "your-key"
$env:OPENAI_MODEL = "your-structured-output-capable-model"
python examples/openai_model_session.py
```

Optional `OPENAI_BASE_URL` can override the API base URL. Keep credentials in
environment variables or a local secret manager; never commit them. Each
decision makes one model API request, so the session's decision and time limits
also bound the number of model calls. The example sends its bounded context to
the model provider; do not put private or sensitive material in that context
unless you have reviewed the provider and data-handling requirements.

The automated tests use fake providers and never call the network. The live
example makes model requests but its Garden and book tools remain local fixtures.
