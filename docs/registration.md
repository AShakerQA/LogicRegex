# Proposed LogicRegex project structure

```text
LogicRegex/
├── .agents/skills/
├── .github/workflows/
├── docs/
│   ├── contracts.md
│   └── registration.md
├── examples/LogicApp/
│   ├── LogicApp.csproj
│   ├── connections.json
│   ├── host.json
│   └── FilterFiles/
│       └── workflow.json
├── scripts/
│   └── check_package.py
├── src/LogicRegex.Extensions/
│   ├── LogicRegex.Extensions.csproj
│   ├── LogicRegexStartup.cs
│   ├── LogicRegexServiceOperationsProvider.cs
│   └── Core/
├── tests/
│   ├── foundation/
│   └── LogicRegex.Extensions.Tests/
├── AGENTS.md
├── CONTRIBUTING.md
├── Directory.Build.props
├── Directory.Build.targets
├── README.md
└── SECURITY.md
```
