# Production controls for agents

A demo agent and a production agent differ in what happens when things go wrong. The production wrapper adds input screening, PII redaction, a tool allowlist, call and time budgets, retries, a fallback answer, and a trace.

Prompt injection is checked with patterns before the model runs. Personally identifiable information is redacted before text reaches a trace or a log. Redaction counts are recorded, not the original values.

Tools are allowlisted by name and arguments are validated by the tool itself. A tool outside the allowlist raises a permission error instead of being attempted.

Every run writes JSONL spans with latency and status. The evaluation suite replays golden cases and fails the build when pass rate drops below the gate. Latency and pass rate are reported together because a fast wrong answer is still wrong.

The fallback is honest: when the model is unavailable, the agent says it cannot answer and points to a human channel. It does not fabricate a confident response.
