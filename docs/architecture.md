# ContextRift Architecture

ContextRift is a method for governing what an agent sees, trusts, may do, and must prove. It is not an agent runtime, a prompt library, or a replacement for project documentation.

## The RIFT loop

Every task follows four gates:

1. **Resolve authority** — establish the working root, applicable instructions, source owners, freshness, and conflicts before acting.
2. **Inject only what matters** — load the smallest task-relevant context, progressively and on demand.
3. **Fence capabilities and memory** — constrain mutations, tools, external effects, sensitive data, and durable memory with enforceable controls.
4. **Test behavior, security, and tokens** — verify the outcome, forbidden effects, routing quality, and context cost against a stable baseline.

A gate may end in `SUCCESS`, `PROVEN_BLOCKED`, or `AWAITING_USER_VERIFICATION`. Absence of evidence is never success.

## Context layers

| Layer | Typical content | Load policy |
|---|---|---|
| L0: entry | Root instructions, authority map, safety boundaries | Always, but kept small |
| L1: routing | Skill names, descriptions, task and path signals | At selection time |
| L2: procedure | Activated skill or workflow instructions | Only for a matching task |
| L3: evidence | Domain references, tool results, test output | Just in time; discard or summarize when no longer needed |

Moving detail downward reduces default context. A lower layer may refine a rule within its declared scope but must not silently broaden permissions or contradict a higher-authority source.

## Source records

Every consequential source should expose or inherit:

- identity and stable location;
- scope and owner;
- authority relative to competing sources;
- freshness or review condition;
- sensitivity and allowed consumers;
- replacement or retirement path.

If the project cannot determine which source owns a decision, the task is blocked rather than resolved by invention.

## Control plane and task plane

The **control plane** holds routing, permission, memory, evaluation, and publication rules. The **task plane** holds the selected domain material and current evidence. Agents may inspect both, but task work must not rewrite control-plane rules merely to pass a gate.

Permission controls belong in the execution harness where possible. Prompt text can explain a boundary; it cannot reliably enforce filesystem, network, credential, or approval restrictions by itself.

## Core invariants

- Discovery does not imply authority.
- Tool availability does not imply permission.
- Retrieval does not imply trust.
- A cached token still occupies logical context when sent to the model.
- Memory promotion requires provenance, purpose, and lifecycle metadata.
- Tests must cover expected behavior and prohibited side effects.
- Token reduction is accepted only when outcome and constraint retention do not regress.
- Private material is never transformed into a public example; public examples are created synthetically.

## Non-goals

ContextRift does not standardize business rules, choose a model vendor, expose hidden reasoning, guarantee safety through prompts alone, or require a heavyweight orchestration framework. Its portable core is intentionally small; adopters add only the controls their evidence justifies.
