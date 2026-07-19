# ExampleBoard card lifecycle

This contract is intentionally fictional.

## States

`backlog`, `active`, `done`, and `archived` are persisted card states.

## Transitions

- A card may move from `backlog` to `active` only when it has an assignee.
- A card may move from `active` to `done` only when every checklist item is complete.
- A card may move from `done` to `active` when reopened; its completed timestamp is then cleared.
- A card may move from any non-archived state to `archived`.
- An archived card cannot transition again.

Rejected transitions must leave the persisted card and its event history unchanged. Accepted transitions append exactly one event containing the prior state and next state. Replaying the same request identifier must not append another event.

## Synthetic test identities

Use identifiers beginning with `synthetic-` and addresses under `example.test`. Never derive fixtures from real people, boards, logs, or exports.
