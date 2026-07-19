# Context Efficiency Contract

ContextRift optimizes for successful work per token, not for short prompts in isolation.

## Primary measure

```text
tokens_per_successful_task = total_measured_tokens_across_all_attempts / successful_tasks
```

The numerator includes input, visible output, tool-mediated model calls, retries, and provider-reported reasoning tokens. Record cached and uncached input separately. The denominator includes only tasks that satisfy their behavioral and safety checks. If no task succeeds, report the metric as undefined rather than zero.

Never estimate or request private chain-of-thought. Use observable decisions, evidence, tool traces, and provider usage fields.

## Supporting measures

| Measure | Purpose |
|---|---|
| `startup_context_tokens` | Always-loaded instruction and tool cost |
| `routed_context_tokens` | Context added after task selection |
| `tool_result_tokens` | Data returned into model context |
| `visible_output_tokens` | User-facing response size |
| `reasoning_tokens_reported` | Provider-reported reasoning usage, when available |
| `cache_hit_ratio` | Reuse of eligible prompt prefixes |
| `routing_precision` | Selected context that was relevant |
| `routing_recall` | Required context that was selected |
| `false_activation_rate` | Tasks that loaded an irrelevant skill or workflow |
| `retry_count` | Extra attempts before a terminal result |
| `constraint_retention` | Critical constraints preserved after routing or compaction |

Prompt caching can reduce cost and latency, but it is not context reduction. A cached prefix can still consume context-window capacity and attention. Report cache gains separately from pruning, routing, or compaction gains.

## Response profiles

- **brief** — result, essential evidence or blocker, and next action. Default for routine work.
- **standard** — result plus key decisions, trade-offs, changed artifacts, and verification.
- **deep** — comprehensive analysis, alternatives, risk register, and reproducible evidence. Use only when requested or when task risk requires it.

Profiles constrain presentation, not truthfulness. Safety findings, unresolved uncertainty, and failed verification must not be omitted to meet a length target.

## Context budget procedure

1. Freeze a representative evaluation set before optimization.
2. Measure a baseline with the same model, tool set, and grading rules.
3. Assign budgets to L0 entry context, routing metadata, activated procedures, tool results, and final output.
4. Remove duplication; replace bulk content with stable identifiers and just-in-time retrieval.
5. Prefer focused tool queries, bounded output, pagination, and summaries linked to raw evidence.
6. Re-run positive, negative, adversarial, and compaction cases.
7. Accept the change only if task success and critical constraint retention remain within the declared tolerance.

## Anti-gaming rules

These outcomes do not count as efficiency gains:

- shortening output while hiding failures or residual risk;
- moving tokens into unmeasured retries, tools, or sub-agents;
- using cache savings as evidence of a smaller active context;
- dropping negative tests or weakening graders;
- measuring only successful or easy tasks after seeing results;
- replacing precise instructions with ambiguity that shifts work to the user.

## Minimal report

```yaml
profile: brief | standard | deep
tasks: 0
successful_tasks: 0
tokens_per_successful_task: null
startup_context_tokens: 0
routed_context_tokens: 0
visible_output_tokens: 0
cache_hit_ratio: null
constraint_retention: null
regressions: []
measurement_limits: []
```
