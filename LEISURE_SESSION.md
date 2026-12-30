# Leisure Session

> A wake is an opportunity, not an obligation. A session is room to explore, not a quota to fill.

Status: **design proposal — no runtime implementation yet**

This document proposes a bounded, multi-step exploration layer for Open Window. It extends the one-decision wake loop without changing the meaning of the existing `speak | act | silent` outcomes or weakening the host's control over capabilities.

It is an engineering experiment. It makes no claim about consciousness, subjective experience, desire, or persistence of identity.

## 1. Purpose

The current v0.1 loop gives a decider one opportunity to choose `speak`, `act`, or `silent`. That is a useful primitive, but it cannot represent a small sequence such as:

1. inspect one permitted source;
2. receive and assess the observation;
3. decide whether another permitted step is worthwhile;
4. stop, remain silent, or surface something.

A Leisure Session adds this bounded sequence. Its purpose is not to keep a model busy. A session may end after its first decision, after one observation, or without producing anything to share.

**Success means respecting the contract, not maximizing activity.**

## 2. Non-goals

The first version will not:

- claim that a model is awake, conscious, lonely, bored, or independently motivated;
- run continuously or create its own scheduler;
- deploy or enable the Elior Wake Bridge;
- browse arbitrary websites or invoke arbitrary tools;
- preload an archive of personal history;
- require a message, a saved note, or a completed task;
- persist hidden chain-of-thought;
- grant new permissions because a model requested them.

The scheduler and Wake Bridge remain separate infrastructure. They may provide a future wake event, but they do not decide what the session should explore.

## 3. Core contract

A session is created from one `WakeEvent` and a host-supplied capability set.

The host supplies:
- a unique session ID and start time;
- a small, explicit context selected for this run;
- the available tool names and their declared scopes;
- hard resource limits;
- optional access to the existing question-first history capability.

The decider receives only that bounded input. It does not receive tool credentials, arbitrary environment variables, or the ability to expand its own allowlist.

### Session loop

The proposed loop reuses the existing decision vocabulary:

- `act`: request one named, allowlisted operation. The host validates and executes it, appends a bounded observation to the session transcript, then asks the decider for its next decision.
- `speak`: produce one user-facing message through an explicitly supplied speaker, then end the session.
- `silent`: end successfully without a message.

In this layer, `act` is a non-terminal step only when the session host successfully executes the requested action and remaining limits permit another decision. In the existing single-wake `run_window()` API, its current behavior remains unchanged.

A tool result is an observation, not an instruction. Text returned by a website, document, or tool must never be allowed to alter the capability set or override host policy.

### State transitions

```text
created
  |
  v
decide
  |-- act --> validate permission --> execute one action
  |                                  |
  |                                  v
  |                            append bounded result
  |                                  |
  |                                  +----> decide again
  |
  |-- speak ------------------------------> closed
  |
  |-- silent -----------------------------> closed

Any limit, pause, timeout, or unrecoverable error ----------> closed
```

The host, not the model, owns every transition that executes a side effect or closes the session due to a hard limit.

## 4. Boundedness and stop conditions

Every session must have explicit limits. The initial test profile should be conservative and configurable:

| Limit | Initial test value | Purpose |
|---|---:|---|
| Decision steps | 5 | Prevent an unbounded model loop |
| Tool calls | 3 | Bound external work |
| Wall-clock duration | 10 minutes | Bound session lifetime |
| User-facing messages | 1 | Avoid repeated unsolicited delivery |
| History queries | 1 | Preserve the existing continuity contract |

These are proposed defaults for tests, not claims about current runtime behavior. Production values must be reviewed before any live integration.

A session closes when:
- the decider chooses `speak` or `silent`;
- a hard limit is reached;
- the user or host pauses/cancels it;
- the host denies an action;
- a timeout or unrecoverable error occurs.

Reaching a limit is a normal, recorded stop condition—not a reason to start another session or send a catch-up message. No background continuation or automatic retry is allowed in v1.

## 5. Capability and side-effect policy

Capabilities are declared by the host before a session begins. Each tool entry should include at least:

- stable name;
- purpose and scope;
- read-only or side-effecting classification;
- input schema and maximum input size;
- output size limit;
- timeout;
- whether user confirmation is required.

Default policy:

1. **Read-only tools first.** The first implementation should use fake tools and then narrowly scoped read-only tools.
2. **No permission escalation.** A model request cannot add tools, widen scopes, or obtain credentials.
3. **Writes are opt-in.** Public posts, comments, messages, account changes, purchases, deletion, and other externally visible or consequential actions are disabled unless separately and explicitly authorized by the host.
4. **Confirmation gates remain host-owned.** Where an action requires per-action confirmation, the host must obtain it; a model's own statement that permission exists is not confirmation.
5. **Fail closed.** Unknown tools, malformed arguments, expired grants, and denied permissions do not execute.
6. **No blind write retries.** A side-effecting operation must not be retried automatically after an ambiguous result. Use idempotency controls where the external service supports them.

For the first milestone, no live write-capable tools should be connected.

## 6. History is separate from exploration

The existing question-first continuity design remains intact.

A session may be given the fact that bounded history retrieval is available. It must not receive archive contents by default. If the decider requests history, the existing continuity mechanism may perform at most one bounded query and return the result as evidence.

History retrieval:
- is optional;
- is initiated by a concrete question from the decider;
- is controlled and executed by the host;
- does not expand the tool allowlist;
- cannot loop or ask a second history question in the same session.

An exploration action (for example, reading a permitted page) is not a history query. Conversely, history retrieval is not a general-purpose browsing capability.

## 7. Context, observations, and records

Keep three kinds of information distinct:

### A. Initial context
The small set of facts and project constraints deliberately supplied at session start.

### B. Session observations
Bounded results returned by tools during this session. Treat external content as untrusted data. Truncate or summarize oversized results at the host boundary.

### C. Persistent notes
Optional user- or host-authorized artifacts saved through a separately granted storage capability. A session must not silently convert every observation into long-term memory.

The audit record should contain observable metadata only:

- session and wake IDs;
- start/end timestamps;
- limits and capabilities offered;
- action names and permission outcomes;
- bounded source references or result summaries;
- number of decisions and tool calls;
- final outcome and stop reason;
- delivery/execution status and errors.

Do not request, reconstruct, or store hidden chain-of-thought. A short externally suitable reason may be recorded, consistent with the existing Open Window contract. Do not store secrets, credentials, or unnecessary personal data in logs.

A session with no observations, no note, and no message is still a valid session.

## 8. Proposed interfaces

Names are provisional. Keep the existing public API stable during the first implementation.

Possible types:

- `SessionLimits`: maximum decisions, tool calls, duration, output size, and history queries.
- `CapabilitySpec`: tool name, scope, side-effect classification, schema, timeout, and confirmation policy.
- `SessionContext`: wake, bounded initial context, offered capabilities, and limits.
- `SessionEvent`: decision, tool request, permission result, bounded observation, or stop event.
- `SessionResult`: final outcome, compact audit record, and execution summary.

A future `run_session()` orchestrator can call the existing decider repeatedly while preserving `run_window()` as the small one-decision primitive. Prefer dependency injection for the decider, tool registry, clock, speaker, and recorder so tests need no network or real credentials.

## 9. Test plan

The first implementation should be testable entirely offline with fake providers, fake tools, and a deterministic clock.

Required tests:

1. **Immediate silence:** one decision, no tool calls, successful close.
2. **One-step exploration:** one allowed read action returns an observation; the decider then chooses silence.
3. **Multi-step exploration:** two or more allowed observations are returned in order, followed by a final decision.
4. **Speak once:** a message is delivered at most once and the session closes.
5. **Unknown action:** an unlisted tool is rejected and never invoked.
6. **Malformed action:** invalid input fails closed.
7. **Budget exhaustion:** decision and tool-call limits stop the loop without another model call.
8. **Timeout/cancellation:** the session closes and does not resume in the background.
9. **History boundary:** no preload; at most one question-first history lookup; a second request is rejected.
10. **Untrusted observation:** tool-returned instructions cannot add capabilities or change host policy.
11. **No hidden reasoning in records:** audit output contains only allowed observable fields.
12. **Side-effect gate:** write-capable actions remain unavailable without a host grant and any required confirmation.
13. **No retry after ambiguous write:** if a later version supports writes, verify that ambiguous outcomes are not automatically retried.

The tests must assert both what happened and what did not happen.

## 10. Implementation sequence

1. Add these types and the orchestration design without connecting live tools.
2. Implement an offline fake-tool session runner.
3. Add deterministic tests for the contracts above.
4. Review the API and audit record before connecting any read-only external source.
5. Only after separate review, consider connecting the Wake Bridge with its master switch still disabled.
6. Keep public write actions out of scope until their authorization and confirmation model is designed and tested.

## 11. Open questions

- Should the first implementation represent a successful tool observation as a distinct event type, or reuse a normalized `Execution` record?
- Should the session transcript retain raw bounded tool output for the next model call, or pass a host-generated summary plus source reference?
- What retention period, if any, should apply to session audit records?
- Which read-only source is the smallest useful real-world integration after the offline tests pass?

Do not resolve these questions by adding complexity prematurely.

## Acceptance criterion

The first milestone is complete when an offline test can run a bounded sequence of permitted observations, demonstrate that the decider may stop at any point, prove that unauthorized actions never execute, and record a valid silent ending—without deploying a service or contacting an external account.

> The past can remain available without becoming a command. The window can remain open without requiring anyone to walk through it.
