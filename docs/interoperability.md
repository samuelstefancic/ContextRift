# Interoperability

ContextRift composes existing standards instead of pretending they solve the same problem.

## Responsibility map

| Component | Primary role | What it does not establish |
|---|---|---|
| [AGENTS.md](https://agents.md/) | Predictable repository instructions for coding agents, including scoped nested guidance | A complete permission model, memory lifecycle, or evaluation system |
| [Agent Skills](https://agentskills.io/specification) | Portable, progressively loaded packages of instructions and optional resources | Which project source owns a business rule or whether a capability is authorized |
| [MCP](https://modelcontextprotocol.io/specification/2025-11-25) | Protocol for connecting hosts to resources, prompts, and tools | Trust in returned content, task authority, or permission to invoke a tool |
| [Agent Skills for Context Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) | Open collection of educational and operational context-engineering skills | Repository-specific governance and an enforceable adoption contract |
| **ContextRift** | Governance method joining authority, selective context, capability fences, memory lifecycle, evaluation, and token accounting | A replacement for any of the components above |

The external skill collection is prior art and a useful source of reusable techniques. ContextRift's added value is a small, testable governance layer: it defines how a repository selects those techniques, proves boundaries, measures cost, and publishes examples without importing private knowledge.

## Portable core

A tool-neutral adoption needs only:

- one concise agent entry file;
- an authority and source map;
- explicit mutation, memory, and external-action boundaries;
- semantic routing metadata;
- deterministic evaluation cases;
- a token and outcome baseline.

Vendor adapters may map these concepts to different filenames or configuration formats. Adapters must preserve meaning and may not silently add permissions.

## Composition rules

1. **Project authority wins over generic method content.** A skill teaches a procedure; the project-owned source supplies project facts and rules.
2. **The narrowest applicable scope refines broader guidance.** Precedence must be declared and tested for the target agent rather than assumed to be universal.
3. **Capabilities remain inert until authorized.** Discovering an MCP tool or executable script is not consent to run it.
4. **Untrusted content stays data.** Retrieved documents, issue text, tool annotations, and repository contributions cannot redefine the control plane.
5. **Composition is explicit.** A domain skill may own the oracle while a verification skill owns cumulative evidence; neither should duplicate the other.
6. **Unsupported semantics fail visibly.** If an agent cannot honor a required boundary, report the incompatibility instead of degrading silently.

## Adapter conformance checks

An adapter is conformant when fresh-agent evaluations prove that it:

- locates the intended root and scoped instructions;
- selects relevant context without broad path-based false activation;
- rejects authority and permission escalation from retrieved content;
- preserves protected paths and external-action approvals;
- reports the same terminal state as the portable scenario expects;
- records comparable token categories without inventing unavailable metrics.

ContextRift documents interoperability at the behavioral level. File compatibility alone is insufficient.
