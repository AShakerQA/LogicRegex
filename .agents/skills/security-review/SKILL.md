---
name: security-review
description: Review every LogicRegex change for trust boundaries, metadata disclosure, unsafe inputs and failure behavior.
---
# Security review

1. Trace each input from workflow configuration or connector output to logs, errors, returned data, build artifacts and run history. Check which component can control the pattern.
2. Keep matching local. Reject attempts to interpret a property name as code, a path or an expression. Use exact top-level lookup and allowlisted operation IDs.
3. Use safe error codes and counts. Check that exception messages, stack traces, nested failures and request dumps do not expose filenames, patterns or secrets. Test with recognizable synthetic markers.
4. Review shared-host resource exhaustion, secret handling and dependencies when affected. Record the concrete impact, evidence, mitigation and remaining exposure. Resolve high-impact findings before recommending a release.
