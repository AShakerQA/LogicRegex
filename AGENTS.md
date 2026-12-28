# Working on LogicRegex

Keep the connector small. Support `matchRegex` and `filterArray` in the Azure Logic Apps Standard workflow host. Preserve every metadata field and the original order. Keep file access, external matching APIs and deployment credentials out of the connector.

## Read before editing

For every change, apply [testing-quality](.agents/skills/testing-quality/SKILL.md), [security-review](.agents/skills/security-review/SKILL.md) and [release-hygiene](.agents/skills/release-hygiene/SKILL.md) in proportion to the change. Follow the applicable guides below as well.

| Changed surface | Additional skills |
| --- | --- |
| C#, build properties or dependency injection | [dotnet-engineering](.agents/skills/dotnet-engineering/SKILL.md) |
| Provider registration, manifests, example app or workflow binding | [logic-apps-extensibility](.agents/skills/logic-apps-extensibility/SKILL.md) |
| Matching, filtering, validation, limits or performance | [regex-safety](.agents/skills/regex-safety/SKILL.md) |
| Package contents, versions or distribution | [nuget-packaging](.agents/skills/nuget-packaging/SKILL.md) |
| CI, package feeds, dependencies or releases | [supply-chain-security](.agents/skills/supply-chain-security/SKILL.md) |

## Review expectations

1. Read [the contract](docs/contracts.md) and [proposed project structure](docs/registration.md) for product changes. Identify the behavior and failure mode before editing.
2. Keep changes focused. Use only synthetic examples. Never commit credentials, callback URLs, production workflows, run history or internal data.
3. Run the [relevant checks](CONTRIBUTING.md). Report commands, results, skipped checks, residual risks and the files that establish the behavior. Distinguish a unit test, a package inspection, a local workflow run and an Azure run.
4. Open a PR against `main`. Keep versions on `0.x.y` with minor and patch increments only. Keep merging, tagging, publishing and Azure deployment separate from preparing a PR. Perform those operations only when requested.
