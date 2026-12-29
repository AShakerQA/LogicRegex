# LogicRegex

A custom built-in connector in development for Azure Logic Apps Standard. The goal is to match strings and filter lists of file metadata in the workflow host using .NET regular expressions. No external matching service or file downloads are needed.

**Development version 0.1.0** is unreleased. The [MatchFile sample](examples/LogicApp/MatchFile/workflow.json) references the connector project directly. See [preview packaging and staging](docs/preview.md) for the .NET 8 connector, clean NuGet consumer and experimental lightweight layout. The example and tests still target .NET 10.

## What a workflow will do

List files on SFTP, filter the list by its filename field, then pass each matched object to the existing file transfer actions. For example, `^REPORT_[0-9]{8}\.csv$` selects `REPORT_20261228.csv` and skips `REPORT_20261228.txt`. The digits encode a naming convention, with no calendar validation.

| Action | Result |
| --- | --- |
| `matchRegex` | A boolean `isMatch` for a single string |
| `filterArray` (planned) | Matched and unmatched objects in source order, with counts |

Configure patterns from a trusted workflow definition. Treat filenames and metadata as untrusted. A timeout or malformed item must fail the action without returning a partial selection.

## Test the local runtime

Use the SDK selected by `global.json`, Functions Core Tools 4.16.0 or later, Python 3.10+ and a running Azurite instance. Run these commands from the repository root in a fresh checkout. Substitute the Queue port you actually started. Blob and Table use 10000 and 10002.

```sh
python3 scripts/azurite.py 10001
dotnet build examples/LogicApp/LogicApp.csproj
cd examples/LogicApp/bin/Debug/net10.0
func host start --address 127.0.0.1 --port 7072
```

In a second terminal at the repository root, run `python3 scripts/verify_host.py --port 7072`. This checks registration and sends three synthetic requests. Both a match and a case mismatch return HTTP 200. Missing text returns HTTP 400. Keep callback URLs private.

The sample loads the Workflows SDK from NuGet. Leave `extensionBundle` out of [the app host](examples/LogicApp/host.json). Keep the generated `workflow-designtime/host.json` separate. The `dotnet-isolated` setting in the example is for local Core Tools.

## Check VS Code discovery independently

Open `examples/LogicApp` with Azure Logic Apps (Standard). Right-click `MatchFile/workflow.json` and choose **Open Designer**. In **Output → Azure Logic Apps (Standard)** find the latest **Launching design-time host** line for this project. Use its actual port below, replacing the example 8123.

```sh
python3 ../../scripts/verify_host.py --designer-port 8123 --wait-seconds 5
```

Run this from `examples/LogicApp`. It reads the provider catalog and the expanded action definition without running the workflow. The design-time port can change after a restart.

- **Missing provider** means that host has a catalog but does not list LogicRegex.
- **Timeout** means the catalog could not be confirmed. Recheck the port and startup output.
- **Manifest verified** means the endpoint supplies the expected fields. Check the action picker and rendering separately. Look for **LogicRegex → Match regular expression** under **Built-in**, then confirm the **Is match** output in a subsequent action.

## Where to start

- [View the LogicRegex project structure](docs/registration.md).
- [Read the action contracts and test cases](docs/contracts.md).
- [Contribute](CONTRIBUTING.md) or [report a security issue](SECURITY.md). [Agent instructions](AGENTS.md) link to the repository skills.

Run the repository checks with Python 3.10+ from the root.

```sh
python3 -m unittest discover -s tests/foundation -v
```

These checks cover the project conventions and package policy. An additional disposable .NET SDK probe runs when `dotnet` is installed. A successful probe only demonstrates the build rules. Verify provider discovery and workflow execution separately in a Logic Apps Standard host.
