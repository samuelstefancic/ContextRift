# Publication Runbook

This runbook turns an approved incubation candidate into a public repository
without carrying private files or Git history forward. It is intentionally
manual at the authorization boundaries.

## Roles

- **Preparer:** builds the candidate export and records evidence.
- **Security reviewer:** checks disclosure, provenance, workflow safety, and
  scan results. This should be someone other than the preparer when possible.
- **Publisher:** creates the public destination and pushes only after explicit
  authorization. A person may hold multiple roles for an early release, but
  each decision must remain explicit.

## Preconditions

- The candidate scope and version are frozen.
- `PUBLICATION_POLICY.md` has been reviewed.
- Every included file has known public-safe provenance and compatible licensing.
- The preparer has an explicit file allowlist.
- No public remote or public-history mutation is required to complete the
  preparation and review stages.

Use neutral local variables in recorded commands; never place a private path or
credential in a publication log:

```sh
SOURCE_TREE="<incubation-tree>"
EXPORT_TREE="<empty-export-tree>"
```

## 1. Inventory the frozen source

Record the candidate identifier and enumerate regular files, symlinks, archives,
binaries, generated artifacts, and ignored files. Compare that inventory to the
allowlist. Reject ambiguous provenance before copying anything.

The allowlist should name individual files or tightly bounded public
directories. Patterns that could include caches, runtime data, editor state, or
another repository are not acceptable.

## 2. Create a fresh export

Create an empty directory outside the source tree. Copy only allowlisted regular
files. Do not recursively copy the incubation root. In particular, exclude:

- `.git` and every other version-control directory;
- environment files, caches, logs, temporary data, editor settings, and local
  machine metadata;
- symlinks, sockets, device files, archives, and unexpected binaries;
- generated output that can be reproduced from public inputs.

After copying, regenerate the inventory from the export and compare it with the
allowlist. Validate resolved paths so no exported entry escapes the export root.

## 3. Validate the export

Run from the export root, without secrets and with network access disabled:

```sh
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -p 'test_*.py'
```

Record command, exit status, tool version, and the digest of the export being
tested. A missing tool or skipped check is a failure, not a warning.

## 4. Perform disclosure and integrity scans

At minimum, inspect the exact export for:

- credentials, tokens, high-entropy strings, private keys, and authorization
  headers;
- private names, contact details, URLs, hostnames, paths, identifiers, and
  business vocabulary;
- broken links and references to files outside the export;
- archives, binaries, symlinks, control characters, and Unicode confusables;
- copied license headers or text with unclear redistribution rights;
- workflow permissions, mutable action references, network installs, secrets,
  self-hosted runners, publication steps, and `pull_request_target`;
- unnecessary repetition or always-loaded context that increases token use.

Run more than one secret-detection method when practical because pattern and
entropy scanners have different blind spots. Never paste a detected secret into
the evidence report. Record its location and classification, revoke it if real,
remove the affected artifact, rebuild the export, and scan again.

## 5. Human review

The reviewer reads every exported instruction, template, example, workflow, and
provenance entry. They verify that:

- the material was written for this public project rather than sanitized by
  renaming a private artifact;
- examples are deterministic, synthetic, and non-identifying;
- stated permissions match enforceable controls;
- failure and uncertainty states are honest;
- no automated check approves its own expected result;
- the mandatory gates in `PUBLICATION_POLICY.md` are satisfied.

The reviewer records a policy outcome (`approved`, `denied`, or
`pending_review`) for the exact export digest. The task separately returns
`SUCCESS`, `PROVEN_BLOCKED`, or `AWAITING_USER_VERIFICATION`.

## 6. Create the public history

Only after approval, initialize a new Git repository inside the export. Stage
only the reviewed inventory, inspect the staged diff, create the initial commit,
and re-run all validation and disclosure scans over both the committed tree and
the complete new history.

The initial commit must not contain a remote URL, publishing credential, private
author contact, or reference to the incubation repository. Record its commit ID
as the release candidate.

Any edit after approval invalidates the digest. Re-run the relevant gates and
obtain a new human decision.

## 7. Configure the public host

Remote creation and push require separate, destination-specific authorization.
Before accepting contributions, configure:

- default workflow permissions as read-only;
- branch protection and required review for security-sensitive paths;
- secret scanning, push protection, and private vulnerability reporting when
  supported;
- pull-request CI without secrets or self-hosted runners;
- dependency and workflow update review.

Protect `.github/`, `AGENTS.md`, `RIFT.md`, `PUBLICATION_POLICY.md`,
`scripts/validate_repo.py`, `tests/`, and `docs/provenance.json` with CODEOWNERS
and a host ruleset. Require a non-author approval, dismiss approval after new
changes, block direct/force pushes, and restrict bypass. This host control is
the trust anchor for repository-owned validation: a pull request must not be
able to approve coordinated changes to its workflow, validator fingerprint,
and tests by itself.

Do not enable automated publication in the validation workflow.

## 8. Final verification and release

After the first authorized push, compare the remote commit with the approved
local commit. Run host-side security checks, inspect rendered documentation and
links, then create a release only if that action was separately authorized.

The publication report should contain:

- approved export digest and public commit ID;
- allowlist and provenance record locations;
- commands, versions, exit statuses, and summarized scan results;
- reviewer decision and publication authorization;
- residual risks and rollback owner.

## Failure and rollback

Stop immediately on a secret, private identifier, provenance gap, unexpected
file, validation failure, or commit mismatch. If disclosure occurred, preserve
minimal evidence privately, revoke affected credentials, remove public access
when authorized, notify maintainers, and follow the host's sensitive-data
removal process. Rewriting history does not make a previously exposed secret
safe; rotation is mandatory.

Resume only from a rebuilt empty export with new scans and human approval.
