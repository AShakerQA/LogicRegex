# LogicRegex

LogicRegex adds **Match regular expression** to the Azure Logic Apps Standard designer. Check a filename or other string inside the workflow host, then use **Is match** in a Condition. The action uses .NET regular expressions and requires no external matching service.

**Preview · 0.1.0-preview.1 (unreleased)** · [Sample workflow](examples/LogicApp/MatchFile/workflow.json) · [Package and deployment guide](docs/preview.md)

## Find the action

Once the connector is registered, choose **Add an action**, search for `logicregex` and select **Match regular expression** under **LogicRegex**.

![LogicRegex appears under Built-in with the Match regular expression action](docs/images/connector-search.png)

## Compare three runs

Each run uses the same **Text** value, `REPORT_20261229.csv`. Only the **Regular expression** changes.

| Match | No match | Invalid pattern |
| :--- | :--- | :--- |
| ![REPORT pattern returns true](docs/images/match-true.png) | ![INVOICE pattern returns false](docs/images/match-false.png) | ![Unclosed character class returns BadRequest with code InvalidPattern](docs/images/invalid-pattern.png) |
| `^REPORT_\d{8}\.csv$` | `^INVOICE_\d{8}\.csv$` | `[A-Z` |
| `isMatch: true` | `isMatch: false` | `BadRequest` • `InvalidPattern` |

A valid pattern produces a Boolean even when the filename fails the check. Use the **false** branch to skip the file. If the pattern is malformed, the action fails. Handle that failure separately and correct the pattern in the workflow definition.

The eight digits check the filename format without validating a calendar date. Keep patterns in trusted workflow configuration and pass incoming filenames as data.

## Code view

This is the action object for `Match_filename` in a workflow definition. Set `connectionName` to the exact key under `serviceProviderConnections` in your `connections.json`. The sample uses `logicRegex`.

```json
{
  "type": "ServiceProvider",
  "inputs": {
    "parameters": {
      "text": "REPORT_20261229.csv",
      "pattern": "^REPORT_\\d{8}\\.csv$"
    },
    "serviceProviderConfiguration": {
      "connectionName": "logicRegex",
      "operationId": "matchRegex",
      "serviceProviderId": "/serviceProviders/logicRegex"
    }
  },
  "runAfter": {}
}
```

| Input | Type | Required | Description |
| --- | --- | --- | --- |
| `text` | String | Yes | The value to check, such as a filename. |
| `pattern` | String | Yes | A .NET regular expression. Write each backslash as two backslashes in JSON. |
| `caseSensitive` | Boolean | No | Defaults to `true`. Set to `false` to ignore case. |

## Raw action outputs

In run history, open **Match regular expression** and choose **Show raw outputs**. The example above returns this action output.

```json
{
  "statusCode": "OK",
  "body": {
    "isMatch": true
  }
}
```

A valid pattern that misses the filename still returns `"OK"` with `isMatch` set to `false`. A malformed pattern such as `[A-Z` fails the action with `BadRequest` and error code `InvalidPattern`.

After the action succeeds, use the Boolean directly in a **Condition**. Replace `Match_filename` with your action name.

```text
@body('Match_filename')?['isMatch']
```

## Try the sample

The [MatchFile sample](examples/LogicApp/MatchFile/workflow.json) references the .NET 8 connector project directly. The sample and tests target .NET 10. For a list of files, call `matchRegex` once per filename in a loop. A dedicated `filterArray` action is planned.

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
