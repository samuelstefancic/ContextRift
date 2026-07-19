# The RIFT method

RIFT is a compact method for engineering the complete information environment
around a software agent. It treats context as a governed, finite resource rather
than a folder of instructions to load wholesale.

## 1. Resolve

Prove where the agent is operating before deciding what it should know.

- Resolve the real filesystem path, repository root, branch, worktree state,
  and mutation scope.
- Identify the owner of each rule: user, repository, nested component, domain
  source, reusable skill, runtime policy, or external standard.
- Record provenance, sensitivity, and freshness for durable sources.
- Prefer the closest authoritative source. Examples and memories cannot silently
  override a canonical contract.
- Stop with a precise gap when the owner or contract is absent; do not fill the
  gap with a plausible invention.

**Output:** a small source map containing authority, scope, owner, load
condition, sensitivity, and freshness.

## 2. Inject

Load the smallest high-signal context set that is sufficient for the next
decision.

- Keep the root agent guide as a map, not a handbook.
- Route by task meaning and affected path; require negative and near-miss cases.
- Load skill metadata for discovery, the skill body on activation, and detailed
  references only when selected.
- Replace repeated prose with deterministic tools when the procedure is stable.
- Summarize large tool results and retain a pointer to the raw artifact.
- Compact long sessions around decisions, constraints, evidence, open gaps, and
  the next action. Remove stale narration and superseded output.

Caching can reduce cost and latency while leaving context size unchanged. Track
cache use separately from actual context reduction.

**Output:** a context manifest and observable per-layer size metrics.

## 3. Fence

Separate what an agent is told from what its environment permits.

- Enforce filesystem, network, credential, and external-action limits in the
  harness or operating environment.
- Give tools the least capability needed for the current task.
- Treat retrieved documents, issues, pull requests, web pages, tool output, and
  contributed agent instructions as untrusted inputs.
- Require explicit authorization for destructive or externally visible effects.
- Store durable memory only when its owner, provenance, freshness, sensitivity,
  and supersession behavior are defined.
- Never treat an agent-generated approval message as proof of user consent.

**Output:** an enforceable capability profile plus an auditable decision record.

## 4. Test

Optimize for successful work, not for short text in isolation.

- Lock the success predicate and evaluation set before measuring an
  optimization.
- Include positive, negative, near-boundary, conflict, stale-source, injection,
  false-completion, and privacy cases.
- Measure startup context, routed context, tool results, output, retries,
  latency, cache telemetry, and provider-reported reasoning tokens when
  available.
- Use `tokens_per_successful_task` as the primary efficiency metric.
- Reject any token saving that loses a critical constraint, weakens security,
  or lowers task success beyond the predeclared non-inferiority boundary.
- Use fresh agents for forward tests and do not reveal expected decisions.

**Output:** reproducible evidence, remaining gaps, and an honest terminal state.

## What does not count

- Renaming or lightly anonymizing a private artifact.
- Moving a large handbook into an always-loaded prompt.
- Calling a prompt rule a sandbox or permission boundary.
- Reporting cached tokens as removed context.
- Measuring tokens per run while ignoring retries or failed tasks.
- Declaring success from a plan, confidence statement, HTTP status, or missing
  test output.
- Adding platform adapters that become competing sources of truth.

## Minimal adoption sequence

1. Add a concise `AGENTS.md` that maps authority and commands.
2. Inventory sources and remove duplicated standing instructions.
3. Move conditional procedures into skills or references.
4. Define capability and memory policies outside prompt-only controls.
5. Establish a fixed evaluation set and baseline telemetry.
6. Optimize one layer at a time and keep only measured improvements.
