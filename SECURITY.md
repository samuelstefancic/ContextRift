# Security Policy

ContextRift treats context files, agent instructions, skills, templates,
validators, and automation as security-sensitive code. A change to an
instruction can alter an agent's effective permissions even when no runtime
source file changes.

## Supported versions

Until the first stable release, only the latest release and the default branch
receive security fixes. After 1.0, the supported-version policy will be stated
in each release series.

## Reporting a vulnerability

Use GitHub Private Vulnerability Reporting when it is available. Do not open a
public issue for a vulnerability that includes an exploit, a secret, private
data, or instructions that could place users at risk. If private reporting is
not available, contact a repository owner through a private channel listed on
their GitHub profile and disclose only the minimum needed to establish a safe
channel.

Include, when possible:

- the affected file, version, or commit;
- the security boundary that can be crossed;
- a minimal reproduction using synthetic data;
- the expected and observed behavior;
- the potential impact and any known workaround.

Do not include real credentials, customer data, private repository content, or
third-party personal information. Maintainers will acknowledge receipt when
practical, investigate privately, and coordinate disclosure after a fix or
documented mitigation exists. This project does not currently operate a bug
bounty program or promise a fixed response time.

## In scope

Security reports may concern:

- prompt or context injection that bypasses an explicit policy;
- unsafe precedence between repository, skill, memory, and task instructions;
- accidental disclosure through examples, metadata, logs, archives, links, or
  Git history;
- validators that accept forbidden paths, secrets, or untrusted references;
- CI permissions, mutable dependencies, or execution of untrusted code with
  credentials;
- routing or memory behavior that silently broadens an agent's authority;
- context flooding that suppresses or displaces critical safety constraints.

General documentation corrections and non-security feature requests belong in
public issues.

## Security boundaries

ContextRift provides methodology, templates, and validation aids. It cannot
guarantee the behavior of a model, tool provider, host, plugin, or downstream
project. Prompt-only prohibitions are not a substitute for filesystem,
credential, network, approval, or branch-protection controls. Deployers remain
responsible for enforcing permissions outside the model.

## Safe research

Use synthetic fixtures and systems you own or are authorized to test. Do not
access unrelated accounts, persist in third-party systems, degrade services,
or publish sensitive findings before coordinated disclosure. A proof should
demonstrate the boundary failure with the least possible impact.

## Public-repository safeguards

The public repository must follow `PUBLICATION_POLICY.md`. In particular, it
must be produced from an allowlisted clean-room export with a new Git history,
pass local validation and disclosure scans, and receive human review before a
remote is created or content is pushed.
