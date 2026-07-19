# Public Sources

Reviewed: **2026-07-19**

This register records public material used to position ContextRift. Links point to direct specifications, official guidance, or clearly identified prior art. A review date proves only that the source was inspected on that date; it does not freeze an external document.

## Formats and protocols

- [AGENTS.md](https://agents.md/) — open Markdown convention for predictable, scoped repository instructions. Used for the agent entry-point model.
- [Agent Skills specification](https://agentskills.io/specification) — skill structure, frontmatter, progressive disclosure, references, scripts, and validation. Used for portable procedure packaging.
- [Model Context Protocol specification, 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25) — hosts, clients, servers, resources, prompts, tools, consent, and trust considerations. Used to separate connectivity from authority and permission.

## Context engineering and evaluation

- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) — finite attention, high-signal context, just-in-time retrieval, compaction, and focused sub-agents.
- [Writing effective tools for AI agents](https://www.anthropic.com/engineering/writing-tools-for-agents) — narrow tool contracts and token-efficient tool responses.
- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) — task, trial, grader, multi-turn evaluation, and outcome measurement concepts.
- [Agent Skills for Context Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) — open-source prior art covering context fundamentals, degradation, compression, memory, tools, multi-agent patterns, and long-horizon prompting. It is treated as an external collection, not a standard or a dependency.
- [Advanced Context Engineering for Coding Agents](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents) — public coding-agent workflows organized around research, planning, and implementation.
- [Agentic Context Engineering](https://github.com/ace-agent/ace) — public framework that treats context as an evolving playbook maintained by generator, reflector, and curator roles. Performance claims remain claims of that project unless independently reproduced.
- [Context Engineering](https://github.com/bonigarcia/context-engineering) — public educational repository and companion material covering context-engineering techniques.
- [Rulesync](https://github.com/dyoshikawa/rulesync) — public CLI for generating configuration across multiple coding agents from shared rule sources.
- [RIFT professional AI agent](https://www.riftsys.app/) and [Rift worktree manager](https://rift.priyashpatil.com/) — adjacent uses of the word “Rift” considered during the preliminary working-name search; neither link is legal or trademark clearance.

See [ecosystem-landscape.md](ecosystem-landscape.md) for the bounded comparison
and ContextRift's intended gap.

## Public-repository security

- [MCP security and trust guidance](https://modelcontextprotocol.io/specification/2025-11-25#security-and-trust--safety) — explicit consent, data privacy, tool caution, and implementation responsibility.
- [GitHub Actions secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) — least privilege, untrusted input handling, action review, and full-length commit SHA pinning.
- [GitHub secret scanning](https://docs.github.com/en/code-security/concepts/secret-security/secret-scanning) — detection coverage for committed content and repository history.
- [GitHub push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection) — prevention controls for supported secrets before they enter a repository.
- [Python 3.14.6 release](https://www.python.org/downloads/release/python-3146/) — exact interpreter release selected for the version 0.1 validation workflow.
- [OWASP LLM01: Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) — direct and indirect prompt-injection risks and mitigations.
- [NIST AI RMF Generative AI Profile](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence) — public risk-management reference for generative AI systems.

## Interpretation rules

- A source is evidence for the claims it directly makes, not for ContextRift's effectiveness.
- Provider guidance is informative and may be implementation-specific.
- Open-source popularity is not a security review or interoperability proof.
- Specifications evolve; versioned links are preferred where available.
- ContextRift-specific claims require ContextRift evaluations, published fixtures, and reproducible measurements.

The register should be re-reviewed before a release that changes a security claim, compatibility claim, or normative dependency.
