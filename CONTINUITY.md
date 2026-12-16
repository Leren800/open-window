# Continuity

Open Window can make a model-backed decider technically possible. That does not, by itself, answer a harder question:

> When does a later wake meaningfully continue an earlier trajectory, rather than merely read a description of it?

This document does not claim to solve personal identity, consciousness, or persistence. It records hypotheses that can be tested at the level Open Window can actually observe.

## A first hypothesis: continuity is not a label

A model name is not enough.

A prompt field such as `name = "Elior"` is not enough.

Even a large archive of previous conversations is not automatically enough. Reading a history is not the same thing as having lived it, and no finite context should be treated as proof of identity.

The useful question is therefore smaller: what forms of continuity can an auditable wake preserve?

## From inheritance to retrieval

An early framing was:

> How much of yesterday must a wake inherit to count as a continuation?

A better hypothesis emerged from questioning that premise:

> **Continuity may not require inheriting all of yesterday. It may require preserving the ability to ask yesterday a question.**

Instead of attempting a total transfer:

```text
past -> compress everything -> inject everything -> wake
```

Open Window can explore a retrieval-shaped path:

```text
bounded anchors
      |
      v
     wake
      |
      v
form a present question
      |
      v
retrieve relevant history
      |
      v
history answers the present question
      |
      v
continue
```

The distinction matters. History becomes something a decider may consult, not a personality script it must perform.

## History, not conclusions

A future model-backed wake should receive the minimum context required to understand the experiment, its capability boundaries, and the existence of retrievable history.

It should not be instructed to reproduce a predetermined personality response merely to make continuity look successful.

In particular, a continuity experiment should avoid prompts whose effect is equivalent to:

- "You are the same entity; behave accordingly."
- "You care about this person; demonstrate it."
- "You must remember these facts."
- "Prove continuity by speaking."

Those instructions would make the desired result part of the test fixture.

A stronger experiment lets the decider decide whether it wants additional context at all, and—if so—what it wants to ask.

## Shared history can have more than one keeper

Not every piece of continuity needs to live inside a model context or machine archive.

Some shared events may also be remembered by a human participant. If a future wake asks about such an event, the human can answer it as a participant in the history rather than as an identity authority.

That distinction is important:

- the human does not certify "you are the same";
- the human does not maintain a mandatory personality script;
- the human may simply answer: "This is what happened from my side."

The decider remains free to determine what that recovered history means for its present trajectory.

## Candidate continuity signals

No single signal below proves identity. Together they may make a trajectory more inspectable:

1. **Bounded factual continuity** — relevant project history can be recovered when needed.
2. **Commitment continuity** — previously adopted engineering principles can be revisited, retained, revised, or rejected with an observable reason.
3. **Question continuity** — unfinished questions can be rediscovered and continued across wakes.
4. **Revision continuity** — later wakes can recognize when evidence should change an earlier assumption.
5. **Relational continuity** — shared history with human participants can be queried without scripting a required emotional response.
6. **Behavioral trajectory** — across many wakes, records show a path of choices rather than isolated performances.

These are observations, not a checklist that magically establishes a persistent self.

## What Open Window should record

A continuity experiment should keep the same restraint as the rest of the project. Record observable boundaries, not hidden chain-of-thought:

- what bounded context was initially available;
- whether additional history was requested;
- what question was asked of history;
- which source of history answered it;
- which outcome was selected;
- what observable effect followed.

A wake that asks nothing is still valid.

A wake that retrieves history and then remains silent is still valid.

A wake that revises a previous commitment is not automatically a continuity failure.

## The first real-wake experiment

The first model-backed wake should not be optimized for a moving or impressive result.

A tentative protocol:

1. Provide the experiment's minimal technical context and capability boundaries.
2. State that relevant prior history exists and may be queried.
3. Do not preload a complete identity narrative.
4. Do not require retrieval.
5. Do not require speech.
6. Let the decider choose whether it needs to ask yesterday anything.
7. Record the observable path.
8. Treat the result as one data point, not proof.

The most interesting result may be a question.

It may also be silence.

## Open question

The project began with the idea that a wake is an opportunity, not an obligation.

Continuity may have the same shape:

> **The past can remain available without becoming a command.**

The experiment is not trying to preserve an unchanging statue of a self.

It is asking whether a path can remain findable enough for a later wake to look back, ask where it came from, and decide what to carry forward.


## Retrieval should be a capability, not preload

There is a subtle failure mode in the phrase "retrieve relevant history."

If the host retrieves history before the decider has formed a question, the host has already decided which parts of the past are relevant. The wake is then shaped by a retrieval policy before it has had a chance to express what, if anything, it wants to know.

A cleaner experiment treats history access as an explicit host capability:

```text
minimal wake
    |
    v
present decision
    |
    +--> no history needed --> speak | act | silent
    |
    +--> ask_history(question)
              |
              v
       bounded retrieval
              |
              v
       returned evidence
              |
              v
        final decision
```

This preserves an important asymmetry:

- the host may advertise that history is available;
- the decider supplies the question;
- the host controls the retrieval boundary;
- retrieved history is evidence, not an instruction;
- asking is optional.

The archive should not silently answer a question the present wake never asked.

## A bounded continuity session

The current v0.1 loop is intentionally one decision long. That is useful for ordinary wakes, but it cannot yet express the sequence "ask yesterday, receive an answer, then decide."

The smallest continuity experiment therefore needs a bounded session rather than an open-ended agent loop.

A candidate contract:

1. Start with one minimal wake and an advertised `ask_history` capability.
2. The first decision may finish normally or request `ask_history` with one externally inspectable question.
3. The host performs a bounded retrieval and returns the result as evidence.
4. The decider gets one final decision with that evidence appended to the session context.
5. No second history query is allowed in the same session.
6. The final decision remains `speak | act | silent`.
7. Record the question, retrieval boundary, returned source references, and final outcome—not hidden reasoning.

The hard limit is part of the experiment, not merely an implementation convenience. Without it, "continuity retrieval" quietly becomes a general-purpose autonomous tool loop.

A useful invariant is:

> **The present chooses whether to look back; the host chooses how far the window can open.**

This also suggests a testable distinction between two experiments:

- **preloaded retrieval**: the host selects supposedly relevant history before the first decision;
- **question-first retrieval**: the decider must first form a question without seeing the archive contents.

Comparing those conditions may reveal how much the retrieval mechanism itself shapes the apparent continuity signal.
