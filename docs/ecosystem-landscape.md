# Ecosystem Landscape

Reviewed: **2026-07-19**

This is a bounded survey, not a claim that every context-engineering project
has been examined. It records the nearest public categories reviewed before
ContextRift's first release and explains where this project should add value.

## Existing layers

| Layer | Representative public work | Primary contribution | Boundary relevant to ContextRift |
| --- | --- | --- | --- |
| Repository instructions | [AGENTS.md](https://agents.md/) | A portable agent entry point with directory scope | Does not define a complete authority, memory, permission, budget, and evaluation model |
| Reusable procedures | [Agent Skills](https://agentskills.io/specification) | Progressive disclosure through `SKILL.md`, references, and scripts | Specifies packaging, not repository-wide governance or conformance |
| Tool connectivity | [Model Context Protocol](https://modelcontextprotocol.io/specification/2025-11-25) | A protocol for tools, resources, prompts, and host/server interaction | Connectivity does not decide which source owns a rule or authorize an external effect |
| Skills and pattern library | [Agent Skills for Context Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) | A broad collection of context-engineering skills, patterns, and evaluations | ContextRift should interoperate with collections rather than become another one |
| Coding workflow | [Advanced Context Engineering for Coding Agents](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents) | Research, planning, and implementation workflows for coding agents | A workflow does not by itself provide a portable policy and conformance layer |
| Adaptive context runtime | [Agentic Context Engineering](https://github.com/ace-agent/ace) | Generator, reflector, and curator roles that evolve agent playbooks | A learning runtime has different trust, memory, and operational boundaries |
| Educational reference | [Context Engineering](https://github.com/bonigarcia/context-engineering) | Examples and learning material for building context-aware AI systems | Educational breadth is complementary to an enforceable repository contract |
| Configuration translation | [Rulesync](https://github.com/dyoshikawa/rulesync) | Generation of multiple coding-agent rule formats from shared sources | Syntax synchronization does not prove authority, safety, routing quality, or token efficiency |

## ContextRift's intended gap

ContextRift is a **conformance and efficiency layer for agent context**, not an
agent runtime, prompt collection, or replacement for the formats above. Its
combined value proposition is:

1. resolve source authority and freshness before loading content;
2. route only the context needed for the current decision;
3. separate advisory instructions from enforced capabilities and external
   authorization;
4. govern durable memory by provenance, promotion, and supersession;
5. test positive, negative, adversarial, and false-completion behavior;
6. measure context, tool, output, reasoning-telemetry, and cache costs
   separately at constant task quality;
7. provide a clean-room path from private lessons to synthetic public
   patterns without copying private artifacts.

No single reviewed source was found to document this exact combination as a
small, vendor-neutral repository kit. That observation is deliberately narrow:
it is not a claim of uniqueness, novelty, or security certification.

## Working-name check

An exact-name web and GitHub search did not surface an obvious software project
named ContextRift on the review date. The shorter word “Rift” is already used by
multiple AI and developer products, including a [browser-based AI
agent](https://www.riftsys.app/) and a [Git worktree manager for
agents](https://rift.priyashpatil.com/). ContextRift therefore remains a working
name until maintainers complete repository, package-registry, domain, and
jurisdiction-appropriate trademark checks. This search is not legal clearance.

## Design consequences

- Use existing public formats where they fit; keep adapters thin.
- Keep the always-loaded entry point small and route detailed references on
  demand.
- Treat skills, instructions, workflows, and memory as supply-chain inputs.
- Require executable checks for claims that can be made deterministic.
- Keep model-internal reasoning outside the conformance contract; measure only
  provider-reported telemetry when it exists.
- Re-run this survey before making a major compatibility or novelty claim.
