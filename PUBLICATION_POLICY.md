# Public Publication Policy

This policy governs every public release of ContextRift. Publication is a
separate, explicitly authorized action. Creating documentation or passing local
checks does not authorize creating a remote, pushing, opening a pull request,
or publishing a package.

## Core rule

The public repository is created from a reviewed allowlist export into an empty
directory. It is never made public by changing the visibility of an incubation
repository or by copying its `.git` directory. The export receives a new Git
history only after all automated and human gates pass.

## Allowed source material

Public artifacts may contain:

- original, generic methodology written for ContextRift;
- templates that contain no project-specific facts;
- deterministic synthetic examples using reserved names and domains;
- properly attributed material whose license permits redistribution;
- aggregate measurements that cannot identify a private project or recover its
  contents.

Private code, prompts, skills, memory, data, identifiers, paths, incidents,
credentials, private URLs, and lightly disguised derivatives are forbidden.
When provenance is uncertain, the artifact is excluded until reviewed.

## Required publication artifacts

Each release candidate must have:

- an explicit allowlist of files included in the export;
- a provenance record for every non-trivial source or adaptation;
- the exact validation and disclosure-scan results;
- a human-review record identifying the reviewed export digest or commit;
- a list of licenses and external attributions;
- a separate policy outcome (`approved`, `denied`, or `pending_review`) and
  task terminal state (`SUCCESS`, `PROVEN_BLOCKED`, or
  `AWAITING_USER_VERIFICATION`).

These records may be concise, but they must be reproducible and must not embed
the private material they are designed to detect.

## Mandatory gates

All of the following must be true for the exact export that will be published:

```yaml
source_allowlist_reviewed: true
unproven_artifacts: 0
secret_findings: 0
private_identifier_findings: 0
absolute_private_paths: 0
private_contact_findings: 0
unexpected_binary_or_archive_findings: 0
unsafe_symlink_findings: 0
broken_reference_findings: 0
validation_failures: 0
license_blockers: 0
human_security_review: approved
publication_authorization: explicit
```

Warnings must be resolved or documented and accepted by the designated human
reviewer. A scan that did not run is not a passing scan. A clean working-tree
diff is not evidence that earlier Git history is safe.

## Export and history requirements

1. Freeze the candidate source tree for review.
2. Create a new, empty export directory outside that tree.
3. Copy only allowlisted regular files; never copy `.git`, caches, editor state,
   local configuration, runtime data, archives, or symlinks.
4. Validate and scan the export, not only the source tree.
5. Perform a human content and provenance review.
6. After approval, initialize a new Git repository in the export and create the
   initial public commit.
7. Re-run validation and scans against the committed tree and its complete new
   history.
8. Create a public remote or push only after explicit authorization for that
   exact destination and candidate.

If any content changes after approval, its digest changes and the affected
gates must be repeated.

## CI policy

Public CI is defense in depth, not the publication boundary. Workflows must:

- use least-privilege permissions, with `contents: read` by default;
- run pull-request validation without repository or environment secrets;
- avoid `pull_request_target` for executing contributor-controlled content;
- pin third-party and official actions to reviewed full commit SHAs;
- avoid self-hosted runners for untrusted pull requests;
- install no dependency unless it is declared, reviewed, and integrity-pinned;
- never publish, deploy, mutate releases, or write to the repository from the
  validation workflow.

The v0.1 workflow, validator, expected workflow fingerprint, and tests are all
stored in the repository. They cannot establish their own trust if one pull
request changes them together. Before accepting contributions, protect those
paths with host-enforced ownership and a ruleset that requires non-author
review and passing checks. Direct pushes to the default branch must be blocked;
the pull-request-only workflow is not a push gate by itself.

Forked pull requests are untrusted. Passing CI does not make their content safe
to execute with credentials.

## Failure handling

- Policy outcome `approved` plus targeted authorization produces `SUCCESS` for
  the publication-preparation task.
- A failed mandatory gate or unprovable provenance produces `PROVEN_BLOCKED`.
- Passing automation with missing human review or publication authorization
  produces `AWAITING_USER_VERIFICATION`.

Never suppress, redact in place, or rewrite a finding merely to obtain an
approved outcome. Remove the affected artifact from the export or correct it at
the source, then repeat the relevant checks.
