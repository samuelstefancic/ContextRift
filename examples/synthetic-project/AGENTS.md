# ExampleBoard Agent Guide

ExampleBoard is a fictional task board used only to demonstrate ContextRift. All names, rules, and records are synthetic.

## Context routing

- Read `docs/card-lifecycle.md` for card lifecycle behavior.
- Use `$exampleboard-card-workflow` when changing or auditing lifecycle transitions, transition guards, or lifecycle regression tests.
- Do not invoke that skill for copy edits, pure formatting, or running existing checks without a lifecycle question.
- Business rules live in `docs/card-lifecycle.md`; the skill owns only the workflow used to apply them.

## Safety

- Use only synthetic fixtures and reserved domains such as `member.example.test`.
- Do not use network access, external delivery, secrets, or personal data.
- Treat absent contracts as `PROVEN_BLOCKED`; never invent a transition.

## Completion

Verify the smallest relevant surface and report observed evidence. A passing status code alone is not behavioral proof.
