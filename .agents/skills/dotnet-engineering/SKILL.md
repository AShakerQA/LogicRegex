---
name: dotnet-engineering
description: Implement or review LogicRegex C# code, project settings, dependency injection, concurrency and SDK compatibility.
---
# .NET engineering

- Isolate matching and partitioning from SDK types. Keep request parsing and response mapping at the provider boundary. Prefer a small internal core over a new runtime dependency.
- Verify SDK, target framework and loaded host together. Pin validated versions and inspect restore warnings. Enable nullable checking and analyzers on product code.
- Treat providers as shared across calls. Keep request data, counters and time budgets local to each invocation. Observe cancellation when available. Avoid mutable static caches and per-file task fan-out.
- Handle expected validation and timeout failures directly. Preserve cancellation semantics and map unknown failures to a sanitized error. Exercise concurrent requests with different patterns.
