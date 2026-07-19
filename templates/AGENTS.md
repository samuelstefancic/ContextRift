# Agent Guide

This repository uses progressive context loading. Treat this file as routing metadata, not as a complete project manual.

## Authority

1. User instructions define the task.
2. The nearest `AGENTS.md` governs files below it.
3. `policy.yaml` declares intended permissions; the harness must enforce them,
   and prompts never expand them.
4. `sources.yaml` identifies authoritative and reference-only sources.
5. Domain documentation owns business rules; skills own reusable procedures.

If sources conflict, stop and report the conflict. Do not invent a resolution.

## Preflight

- Prove the repository root and current worktree before editing.
- Resolve only the context required for planned paths.
- Preserve unrelated and concurrent changes.
- Keep secrets, private data, generated output, and external systems out of scope unless explicitly authorized.

## Routing

- Select routes by task intent first; paths refine the decision.
- Load a skill body only after its metadata matches.
- Load references only when the selected workflow needs them.
- Combine a domain owner with verification or delivery skills; do not duplicate ownership.

## Work

- Make the smallest coherent change that satisfies the request.
- Use synthetic fixtures and reserved domains such as `.test` or `.invalid`.
- Keep permissions enforced by tools or policy, not by prose alone.
- Record durable memory only when policy explicitly authorizes it.

## Verification and response

- Verify in proportion to risk and cite observed evidence.
- Never weaken a gate, assertion, or policy to obtain success.
- Return `SUCCESS`, `PROVEN_BLOCKED`, or `AWAITING_USER_VERIFICATION`.
- Lead with the outcome. Use the configured response profile and avoid repeating loaded context.
