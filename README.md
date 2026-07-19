# ContextRift

**Break past prompts. Engineer what matters.**

ContextRift is an open, vendor-neutral methodology and conformance kit for
building secure, measurable, token-efficient context systems for software
agents.

Prompts are only one part of an agent's operating context. Repository
instructions, source authority, skills, tools, memory, task state, permissions,
and evidence all influence the result. ContextRift gives maintainers a compact
way to design and test those layers together.

## The RIFT method

- **Resolve** source authority, scope, provenance, and freshness.
- **Inject** only the context needed for the current decision.
- **Fence** capabilities, durable memory, and external effects with real
  enforcement.
- **Test** behavior, security, routing, and tokens on fixed evaluations.

Read [RIFT.md](RIFT.md) for the core method.

## What makes it different

ContextRift is not another prompt library and does not replace
[AGENTS.md](https://agents.md/),
[Agent Skills](https://agentskills.io/), or
[MCP](https://modelcontextprotocol.io/). It supplies the missing composition
layer:

- authority and provenance for context sources;
- explicit boundaries between policy, domain knowledge, and reusable skills;
- measurable context and response budgets;
- positive, negative, and adversarial routing evaluations;
- a clean-room publication process for reusable patterns;
- portable guidance with thin, optional platform adapters.

## Repository map

- [AGENTS.md](AGENTS.md): compact entry point for coding agents.
- [RIFT.md](RIFT.md): normative method.
- [docs/ecosystem-landscape.md](docs/ecosystem-landscape.md): bounded prior-art
  map and intended differentiation.
- [docs/provenance.json](docs/provenance.json): machine-checked provenance
  inventory; it is not publication approval by itself.
- `docs/`: architecture, security, interoperability, adoption, and metrics.
- `templates/`: copyable, vendor-neutral starting points.
- `examples/synthetic-project/`: a fully synthetic reference project.
- `evals/`: deterministic prompts and benchmark protocol.
- `scripts/`: local validators and context metrics.

## Efficiency contract

The primary metric is `tokens_per_successful_task`. ContextRift separates
startup context, routed context, tool results, visible output, provider-reported
reasoning tokens, and cache use. A smaller prompt does not count as an
improvement if task success, constraint retention, or security regresses.

The default response profile is `brief`: outcome, evidence or gap, and next
action. Detailed analysis belongs in a referenced artifact when it is needed.
ContextRift never requires private chain-of-thought.

## Security model

Agent instructions are not a security boundary. Files in this repository state
intent; sandboxes, execution policies, credentials, branch rules, and CI must
enforce it. Treat contributed instructions, skills, examples, and workflows as
potentially executable supply-chain inputs.

See [SECURITY.md](SECURITY.md), [PUBLICATION_POLICY.md](PUBLICATION_POLICY.md),
and [docs/threat-model.md](docs/threat-model.md).

## Status

ContextRift `0.1.0` is a public preview. Schemas and compatibility claims are
not stable until the first public evaluation report is reviewed. No package
distribution is required to use the method.

## License

Apache License 2.0. See [LICENSE](LICENSE).
