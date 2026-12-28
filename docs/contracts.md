# Proposed action contracts

These names describe the intended action body. Verify the host envelope and dynamic outputs in the designer before treating the schema as stable.

## Single string

`matchRegex` accepts `text`, a non-empty `pattern` and optional `caseSensitive` (default true). Return `{"isMatch": true}` or `{"isMatch": false}`. Use .NET search semantics and invariant culture. An empty text is valid. Use anchors for a whole filename and consider `\z` for strict .NET end-of-string matching.

## Filter an array

`filterArray` requires an `items` array, a non-empty `propertyName` and a non-empty `pattern`. The optional `caseSensitive` flag defaults to true. It checks an exact, case-sensitive, top-level string property on every object. The matching option only affects the value. Use the actual field name returned by the source connector.

```json
{
  "items": [
    {"name": "REPORT_20261228.csv", "id": "a", "metadata": {"size": 42}},
    {"name": "summary.txt", "id": "b"}
  ],
  "propertyName": "name",
  "pattern": "^REPORT_[0-9]{8}\\.csv$",
  "caseSensitive": true
}
```

Expected body

```json
{
  "matchedItems": [{"name": "REPORT_20261228.csv", "id": "a", "metadata": {"size": 42}}],
  "unmatchedItems": [{"name": "summary.txt", "id": "b"}],
  "matchedCount": 1,
  "unmatchedCount": 1,
  "totalCount": 2
}
```

Preserve input order within each partition, duplicate entries and all metadata. Never download files, infer folder semantics or mutate inputs. An empty array succeeds with empty partitions and zero counts after validating the other parameters.

## Safety and test cases

Use **trusted workflow patterns** with untrusted input strings. The [.NET regex guidance](https://learn.microsoft.com/en-us/dotnet/standard/base-types/best-practices-regex) warns that matching timeouts do not protect against arbitrary hostile patterns. Review source configuration as part of integration.

The following are proposed connector budgets to validate on a shared host.

| Resource | Starting ceiling |
| --- | --- |
| Pattern / property name | 1,024 / 256 UTF-16 code units |
| Single text / selected property value | 65,536 / 4,096 UTF-16 code units |
| Array | 5,000 objects |
| Compact UTF-8 JSON input / output | 4 MiB / 8 MiB |
| Per match / whole action | 250 ms / 2 seconds, cooperative |

Test at each boundary and one unit beyond. Measure elapsed time including validation and serialization. Ensure a per-match timeout cannot silently reset the action budget. Check cancellation and exhausted budgets even after the final match.

| Scenario | Expected behavior |
| --- | --- |
| Valid pattern with no match | Successful false or empty matched partition |
| Duplicate values and nested metadata | Every occurrence retained exactly once in its correct partition |
| Empty pattern, invalid syntax or invalid final item | Fail the whole action with a safe error |
| Missing, null or non-string property | Fail without coercion or silent exclusion |
| Oversize, cancellation or timeout | Fail without partial results or internal retries |
| Concurrent calls with different patterns | No shared per-request state |

Proposed error codes are `InvalidInput`, `InvalidPattern`, `LimitExceeded`, `MatchTimeout`, `OperationNotSupported` and `InternalError`. Check real failed-action behavior, including what survives host error mapping. Respect host cancellation.

Before replacing JavaScript, compare synthetic fixtures against the previous matching semantics. Include Unicode digits, escaped characters, final newlines, case folding and stateful flags. Record any differences and a rollback plan.
