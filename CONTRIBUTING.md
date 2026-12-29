# Contributing

Use a focused branch and a pull request into `main`. Include a synthetic example, the expected result and any observable compatibility change. The [skill index](AGENTS.md) describes the review process for code and agent-assisted work.

## Check a change

From the repository root run `python3 -m unittest discover -s tests/foundation -v` and `git diff --check`. The Python checks use the standard library. The optional SDK probe uses a disposable project and the installed .NET SDK (8 or newer). It never pushes a package. CI requires the SDK probe to run.

| Change | Additional evidence |
| --- | --- |
| Matching or error handling | Failing regression example, passing fix, bounds tests and unchanged metadata |
| Adapter or schema | Both directions of request/response mapping, local host discovery and execution evidence |
| Package or dependencies | Dependency diff and audit, contents check, clean local-feed consumer restore and startup |
| Host configuration | Clean restart and rollback with a synthetic workflow. List the exact versions tested |

As the connector projects land, document their build and test commands here and add those checks to CI. A check that could not run remains unverified. Keep the repo and logs safe to share publicly.

## Versioning

Use `Directory.Build.props` as the development version source. Keep the numeric project version. Only the extension package adds the reviewed `-preview.1` suffix. See [preview checks](docs/preview.md). The first target is `0.1.0`. Advance the patch for fixes (for example `0.1.1`) or the minor for features or contract changes (for example `0.2.0`). Explain and test any migration, including during early development. Routine documentation and tooling changes need no release. Never reuse a published version.

Projects default to non-packable. When packaging is ready, opt in the extension project explicitly and review every included file. A tag or a publication requires a separate decision. See [the package review steps](.agents/skills/nuget-packaging/SKILL.md).
