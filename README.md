# LogicRegex

A custom built-in connector in development for Azure Logic Apps Standard. The goal is to match strings and filter lists of file metadata in the workflow host using .NET regular expressions. No external matching service or file downloads are needed.

**Status** — Engineering foundation. The first planned package is `LogicRegex.Extensions` at `0.1.0`. No connector build, supported host or release is available yet.

## What a workflow will do

List files on SFTP, filter the list by its filename field, then pass each matched object to the existing file transfer actions. For example, `^REPORT_[0-9]{8}\.csv$` selects `REPORT_20261228.csv` and skips `REPORT_20261228.txt`. The digits encode a naming convention, with no calendar validation.

| Planned action | Result |
| --- | --- |
| `matchRegex` | A boolean `isMatch` for a single string |
| `filterArray` | Matched and unmatched objects in source order, with counts |

Configure patterns from a trusted workflow definition. Treat filenames and metadata as untrusted. A timeout or malformed item must fail the action without returning a partial selection.

## Where to start

- [See a working reference and the proposed folder layout](docs/registration.md). Follow one action from host startup through the local designer to the workflow.
- [Read the action contracts and test cases](docs/contracts.md).
- [Contribute](CONTRIBUTING.md) or [report a security issue](SECURITY.md). [Agent instructions](AGENTS.md) link to the repository skills.

Run the repository checks with Python 3.10+ from the root.

```sh
python3 -m unittest discover -s tests/foundation -v
```

These checks cover the project conventions and package policy. An additional disposable .NET SDK probe runs when `dotnet` is installed. A successful probe only demonstrates the build rules. Actual provider discovery and workflow execution require the separate host checks above.
