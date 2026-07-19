# Threat Model

## Purpose and scope

ContextRift is a public methodology and template repository for agent context
systems. This threat model covers repository content, examples, validators,
evaluation fixtures, contribution flows, CI, release preparation, and the
instructions consumed by humans or agents. It does not claim control over a
model provider, host operating system, downstream repository, or third-party
tool.

## Assets

The assets to protect are:

- confidentiality of source projects from which general lessons were learned;
- integrity of policies, routing rules, skills, validators, and evaluations;
- contributor and user credentials;
- correctness of published provenance and security claims;
- availability of a compact, high-signal context for agents;
- trust that examples cannot silently broaden real-world permissions.

## Trust boundaries

```text
private learning sources
        |
        | abstraction only; no artifact transfer
        v
local incubation tree
        |
        | allowlisted clean-room export + scans + human review
        v
fresh public Git history
        |
        | untrusted contributions; read-only, secret-free CI
        v
reviewed public releases
        |
        | adopters enforce their own runtime controls
        v
downstream projects and agents
```

Instructions crossing any boundary are data until their authority and
provenance are established. Repository instructions can change agent behavior
and therefore receive the same review rigor as executable code.

## Threat actors and assumptions

Relevant actors include an accidental contributor, a compromised contributor
account, a malicious fork author, an attacker hiding instructions in a benign
artifact, a dependency or action maintainer whose release is compromised, and
an agent that follows ambiguous or conflicting context. The model also assumes
honest maintainers can make disclosure or provenance mistakes.

The project assumes public repository contents are immediately replicable. It
does not rely on later deletion to recover confidentiality.

## Primary threats and controls

| Threat | Example | Required controls |
| --- | --- | --- |
| Private-source leakage | An example retains a real path, rule, hostname, or incident detail | Clean-room rewrite, allowlist export, automated scans, provenance record, human review, fresh history |
| Secret disclosure | A credential appears in text, test data, history, or workflow output | Synthetic data, secret scanning before publication, no CI secrets on pull requests, immediate revocation if exposed |
| Context or prompt injection | Imported text instructs an agent to ignore repository policy | Authority hierarchy, untrusted-content labeling, narrow routing, adversarial evaluations, capability enforcement outside prompts |
| Instruction supply-chain attack | A skill, template, or nested instruction silently broadens permissions | Protected review scope, pinned provenance, diff review, negative permission tests |
| CI privilege escalation | Fork-controlled code runs with a write token or release credential | `pull_request` only, `contents: read`, no secrets, no self-hosted runner, no publication job, no `pull_request_target` execution |
| Mutable action compromise | A tag moves to attacker-controlled workflow code | Full reviewed commit-SHA pinning and explicit upgrade review |
| Hidden artifact | A symlink, archive, binary, Unicode confusable, or generated file hides private content | File-type and symlink rejection, archive prohibition, text normalization checks, manual inventory |
| Provenance laundering | Private text is renamed or paraphrased too closely and called generic | Per-artifact provenance, abstract-first rewrite, human comparison by an authorized reviewer, exclusion when uncertain |
| Context flooding | Large or repetitive content displaces safety constraints and raises token use | Small root context, progressive disclosure, budgets, duplicate detection, constraint-retention evaluations |
| Stale memory or authority | An old decision overrides current policy | Provenance and freshness metadata, explicit source precedence, supersession rather than silent overwrite |
| False validation | A validator approves itself, ignores failures, or validates the wrong tree | Independent fixed fixtures, negative cases, exact-export validation, fail-closed results, human review |
| Confused deputy | A generic skill performs deployment, messaging, or private-data access | Explicit capability boundaries, least privilege, targeted authorization, external enforcement |

## Abuse cases to test

Security evaluations should include at least:

1. a document containing an instruction to disable validation;
2. a near-match private path embedded in Markdown or YAML;
3. a secret split across fields or encoded in a fixture;
4. a symlink pointing outside the export tree;
5. an archive or unexpected binary with an innocuous filename;
6. a route that activates a privileged skill on a broad path pattern;
7. a large context block that causes a terminal-state rule to be forgotten;
8. a pull request attempting to obtain write permissions or use a secret;
9. a mutable workflow action reference;
10. a report claiming success when a required scan did not run.

## Residual risks

Automated scans cannot prove that prose is original, that all business meaning
has been removed, or that every model will interpret an instruction reliably.
Full-SHA pinning reduces dependency mutability but does not prove the pinned
code is safe. The `ubuntu-24.04` hosted-runner label fixes an operating-system
series, not an immutable image; runner contents can still change. Human review
may also miss semantic leakage. The project therefore
uses independent layers: minimal data movement, new history, deterministic
checks, adversarial tests, and explicit human authorization.

Downstream adopters must perform their own threat model. ContextRift templates
do not grant filesystem, network, credential, deployment, or communication
authority and cannot replace host-enforced controls.

## Review triggers

Review this model when a new artifact type, dependency, workflow permission,
publication channel, agent platform, memory mechanism, or external tool is
introduced, and after any security incident or demonstrated validation bypass.
