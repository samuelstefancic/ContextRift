# Contributing to ContextRift

Thank you for improving ContextRift. Contributions should make agent context
safer, smaller, more portable, or easier to evaluate without importing private
knowledge from another project.

## Before contributing

Read `AGENTS.md`, `SECURITY.md`, `PUBLICATION_POLICY.md`, and the documentation
relevant to your change. Report vulnerabilities privately as described in
`SECURITY.md`; do not demonstrate them in a public issue.

Open an issue before a large or compatibility-breaking change. Small fixes and
focused examples may go directly to a pull request.

## Clean-room requirement

Every contribution must be safe for a public repository. Submit only material
that you have the right to license and disclose. Do not adapt content by merely
renaming identifiers.

Do not contribute:

- private source code, prompts, skills, memory, schemas, incidents, or logs;
- real credentials, tokens, email addresses, hostnames, repository paths, or
  business data;
- output copied from a private agent session when its provenance is unclear;
- links, symlinks, archives, generated files, or binaries that conceal their
  actual source;
- examples whose expected result encodes a confidential business rule.

Use invented organizations, deterministic synthetic data, and reserved domains
such as `.test` and `.invalid`. Abstract a reusable principle first, then write
the public explanation and example from scratch.

## Design principles

- Keep the always-loaded context small; route detailed guidance on demand.
- State authority, permissions, and non-goals explicitly.
- Prefer deterministic checks over prompt-only promises.
- Keep methods separate from project-specific business rules.
- Add both positive and near-negative evaluation cases for routing behavior.
- Measure token savings against task success and constraint retention.
- Prefer concise evidence over hidden reasoning traces or verbose transcripts.

## Change process

1. Define the behavior or documentation gap.
2. Make the smallest coherent change.
3. Add or update deterministic tests when behavior changes.
4. Run:

   ```sh
   python3 scripts/validate_repo.py
   python3 -m unittest discover -s tests -p 'test_*.py'
   ```

5. Review the entire diff for private provenance, secrets, absolute paths,
   stale references, and unnecessary context growth.
6. Explain the user-visible effect, validation evidence, and residual risk in
   the pull request.

Do not weaken a validator, delete a negative test, add a skip, or broaden a
permission merely to make a check pass.

## Pull request checklist

- [ ] The change is original or compatible with the repository license.
- [ ] No private or identifying material was used as an example.
- [ ] New context is necessary, routed at the narrowest useful level, and
      measured when it affects the context budget.
- [ ] Security-sensitive changes include adversarial or negative coverage.
- [ ] Local validation passes without network access or secrets.
- [ ] Documentation links and referenced paths resolve.
- [ ] The diff contains no unexpected binary, archive, symlink, or generated
      artifact.
- [ ] The pull request states any use of generative tools that materially
      shaped the contribution.

Contributors remain responsible for reviewing generated material. Do not
publish chain-of-thought, private transcripts, or unfiltered tool output as
evidence.

## Review and acceptance

Maintainers may request a smaller scope, clearer provenance, token-budget
evidence, or additional adversarial cases. Acceptance requires correctness,
public-safe provenance, and consistency with the project's security model; a
passing automated check alone is not sufficient.
