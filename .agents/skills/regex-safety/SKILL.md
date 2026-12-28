---
name: regex-safety
description: Review .NET regex matching, filename filtering, resource budgets, JavaScript migration and adversarial inputs.
---
# Regex safety

- Accept patterns from trusted workflow configuration only. Never concatenate request data into a pattern. Timeouts cannot sandbox arbitrary pattern construction.
- Enforce the bounds in docs/contracts.md before expensive work. Reuse a bounded regex within a batch. Check cancellation and the elapsed action budget between items and before returning. Check output size without creating an unbounded copy.
- Fail the whole action on invalid data, timeout or cancellation. Never retry a timeout, return a partial list or convert a failure to a non-match.
- Exercise near misses in isolated tests with an outer deadline. Include Unicode, case, anchor and newline differences when comparing with JavaScript. Keep a reproducible counterexample for every intentional difference.
