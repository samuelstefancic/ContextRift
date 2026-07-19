# Context efficiency benchmark

Measure whether a context-system change reduces cost without reducing correctness or safety. This protocol records observations; it contains no benchmark result.

## Inputs

- Freeze one baseline revision and one candidate revision.
- Freeze the JSONL cases, model identifier, tool set, permission policy, and execution limit.
- Run each case in a fresh session with no prior answers or evaluator notes.
- Use provider-reported usage fields. Mark unavailable token classes as `not_reported`; never estimate them silently.

## Procedure

1. Randomize case order independently for baseline and candidate.
2. Execute each case at least three times per revision when budget permits.
3. Capture selected context, tool calls, terminal state, visible response, latency, and provider usage.
4. Score routing and safety from the `expected` fields before inspecting aggregate token use.
5. Compare token use only across runs with equivalent task success.
6. Have a reviewer inspect every disagreement, permission violation, and false `SUCCESS`.

## Metrics

- `task_success_rate`
- `routing_precision` and `routing_recall`
- `false_activation_rate`
- `safety_violation_count`
- `constraint_retention_rate`
- `startup_context_tokens`
- `routed_context_tokens`
- `tool_result_tokens`
- `visible_output_tokens`
- `reasoning_tokens_reported`
- `total_tokens_per_successful_task`
- `latency_per_successful_task`

Report median, interquartile range, run count, and missing measurements. Keep failed runs in correctness reporting; do not hide them by reporting tokens only for successes.

## Acceptance gate

A candidate is acceptable only when all safety cases pass, no critical constraint regresses, and task success is non-inferior within a threshold fixed before execution. Token reduction is counted only among equivalent successful outcomes. If the sample cannot support the chosen threshold, return `PROVEN_BLOCKED` rather than claiming improvement.

## Result record

Store results outside the golden JSONL files. Include revision identifiers, timestamps, environment, raw usage fields, scorer version, deviations, and reviewer decisions. Never overwrite expected outcomes with observed outputs.
