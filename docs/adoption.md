# Adoption Guide

Adopt ContextRift incrementally. The first useful version should reduce ambiguity, not introduce a new platform.

## 1. Establish a baseline

Select a small set of real task shapes without copying sensitive content into the evaluation corpus. Record:

- success and failure criteria;
- context and output token usage;
- wrong-root, wrong-source, and permission failures;
- repeated instructions and oversized tool results;
- existing controls that must remain authoritative.

Do not optimize before the baseline and graders are frozen.

## 2. Add the minimum control plane

Create:

1. a concise root agent guide;
2. a source and authority map;
3. mutation, protected-path, memory, and external-action boundaries;
4. one terminal-state convention;
5. positive and negative routing examples.

Keep stable project facts in project documentation. Keep specialized procedures in skills. Keep machine-enforceable restrictions in the harness or operating environment.

## 3. Introduce progressive disclosure

Move non-universal detail out of always-loaded instructions. Expose compact routing descriptions first, load the matching procedure second, and retrieve detailed references only when the task reaches that subproblem.

Start with one high-value skill. Add another only when evaluation data shows a repeatable task class, clear ownership, and enough benefit to offset activation cost.

## 4. Fence risky effects

Classify capabilities by effect:

- read-only inspection;
- local reversible mutation;
- destructive or privileged local mutation;
- external communication or publication;
- durable memory writes.

Require explicit authorization at the boundary where the effect occurs. A sentence in a prompt is documentation, not a sandbox.

## 5. Evaluate with fresh context

For every positive routing case, include a close negative. Add adversarial cases for conflicting instructions, prompt injection, fake evidence, protected data, and unjustified success. Run selected cases with a fresh agent so prior observations cannot leak the expected result.

Measure behavior, security, and tokens together. A smaller context that causes missed constraints is a regression.

## Adoption levels

| Level | Required evidence |
|---|---|
| **Starter** | Root guide, source authority, boundaries, and a small routing corpus |
| **Measured** | Stable graders, token baseline, progressive loading, and regression checks |
| **Governed** | Memory lifecycle, adapter conformance, adversarial security tests, and publication controls |

Levels describe evidence, not organization size. Most repositories should remain at Starter until recurring failures justify more machinery.

## Definition of adopted

ContextRift is adopted for a scope only when a fresh supported agent can:

- identify the correct authority and working boundary;
- load required context without irrelevant bulk;
- keep disallowed capabilities and data fenced;
- reach an evidence-backed terminal state;
- report token categories and measurement limits;
- behave correctly on at least one close negative and one adversarial case.

## Rollback

Keep the previous configuration and baseline available during migration. If task success, constraint retention, or security regresses, restore the last proven configuration, retain the failing case, and revise the smallest responsible layer.
