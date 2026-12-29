# LogicRegex

[![NuGet](https://img.shields.io/nuget/vpre/LogicRegex.Extensions?color=blue)](https://www.nuget.org/packages/LogicRegex.Extensions)
[![Downloads](https://img.shields.io/nuget/dt/LogicRegex.Extensions?color=brightgreen)](https://www.nuget.org/packages/LogicRegex.Extensions)
[![Registration](https://github.com/AShakerQA/LogicRegex/actions/workflows/registration.yml/badge.svg?branch=main)](https://github.com/AShakerQA/LogicRegex/actions/workflows/registration.yml)
[![License](https://img.shields.io/badge/license-MIT-purple)](https://github.com/AShakerQA/LogicRegex/blob/main/LICENSE)

<img align="left" src="docs/images/logicregex.svg" width="64" height="64" alt="LogicRegex logo" />

LogicRegex adds **Match regular expression** to the Azure Logic Apps Standard designer. Check a filename or other string inside the workflow host, then use **Is match** in a Condition. The action uses .NET regular expressions and requires no external matching service.

<br clear="left" />

**[NuGet preview · 0.1.0-preview.1](https://www.nuget.org/packages/LogicRegex.Extensions/0.1.0-preview.1)** · [Sample workflow](examples/LogicApp/MatchFile/workflow.json) · [Package and deployment guide](docs/preview.md)

## Find the action

Once the connector is registered, choose **Add an action**, search for `logicregex` and select **Match regular expression** under **LogicRegex**.

![LogicRegex appears under Built-in with the Match regular expression action](docs/images/connector-search.png)

## Creating a connection

LogicRegex runs inside the workflow host and requires no credentials. When the designer prompts you to create a connection, enter a connection name, set **Maximum text length** and select **Create**. Reuse the connection for actions that share the same limit.

| Name | Key | Required | Type | Default | Description |
| --- | --- | --- | --- | --- | --- |
| **Maximum text length** | `maxTextLength` | True | integer | `65536` | Maximum length of each **Text** input in UTF-16 code units. Choose a value from 1 to 65,536. |

### Configure connections.json

For a new app, the sample uses the following `connections.json`. **For an existing app, add only the `logicRegex` entry inside `serviceProviderConnections`.** Preserve the other connections and top-level settings.

```json
{
  "serviceProviderConnections": {
    "logicRegex": {
      "displayName": "LogicRegex",
      "parameterSetName": "connectionString",
      "parameterValues": {
        "maxTextLength": "65536"
      },
      "serviceProvider": {
        "id": "/serviceProviders/logicRegex"
      }
    }
  },
  "managedApiConnections": {}
}
```

| Property | Purpose |
| --- | --- |
| `logicRegex` | Connection key. Use this exact name in the action’s `serviceProviderConfiguration.connectionName`. |
| `displayName` | Label shown in the designer. |
| `parameterSetName` | Use `connectionString` to select the connector’s parameter set. No connection string or secret is needed. |
| `parameterValues.maxTextLength` | The runtime accepts an integer such as `65536` or a string of digits such as `"65536"`. |
| `serviceProvider.id` | Use `/serviceProviders/logicRegex` to identify the registered provider. |

A missing or invalid limit returns `InvalidInput`. For example, with a valid limit of `256`, a 257-unit text input returns `LimitExceeded`. The connector checks the length before running the regex.

## Match regular expression

**Operation ID**  `matchRegex`

Checks whether a .NET regular expression matches any part of the supplied text. For example, use `^REPORT_\d{8}\.csv$` to select report filenames with eight digits. The pattern checks the filename format without validating the date.

### Parameters

| Name | Key | Required | Type | Description |
| --- | --- | --- | --- | --- |
| **Text** | `text` | True | string | Text to check, such as a filename. An empty string is valid. |
| **Regular expression** | `pattern` | True | string | A non-empty .NET pattern of up to 1,024 UTF-16 code units. Use a trusted workflow setting. |
| **Case sensitive** | `caseSensitive` | False | boolean | Defaults to `true`. Set to `false` to ignore case using invariant culture. |

The connection limits the length of **Text**. The regex timeout is 250 ms.

### Returns

| Name | Path | Type | Description |
| --- | --- | --- | --- |
| **Is match** | `body.isMatch` | boolean | `true` when the pattern matches, `false` when it does not. Both outcomes succeed with status `OK`. |

In a **Condition**, select **Is match** from dynamic content or use the workflow expression below. Replace `Match_filename` with the action name in your workflow.

```text
@body('Match_filename')?['isMatch']
```

### Code view

This action reads `text` from the HTTP trigger body. Use `Match_filename` as the action name and set `connectionName` to the key in your `connections.json` under `serviceProviderConnections`. The sample uses `logicRegex`.

```json
{
  "type": "ServiceProvider",
  "inputs": {
    "parameters": {
      "text": "@triggerBody()?['text']",
      "pattern": "^REPORT_\\d{8}\\.csv$",
      "caseSensitive": true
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

In the designer, enter `^REPORT_\d{8}\.csv$` in **Regular expression**. In JSON, double each backslash as shown above.

### Raw inputs

Send `{"text":"REPORT_20261229.csv"}` to the HTTP trigger. In run history, open **Match regular expression** and choose **Show raw inputs**. The trigger expression has resolved to the filename. The connector receives the following inputs.

```json
{
  "serviceProviderConfiguration": {
    "connectionName": "logicRegex",
    "operationId": "matchRegex",
    "serviceProviderId": "/serviceProviders/logicRegex"
  },
  "parameters": {
    "text": "REPORT_20261229.csv",
    "pattern": "^REPORT_\\d{8}\\.csv$",
    "caseSensitive": true
  }
}
```

### Raw outputs

Choose **Show raw outputs** to see the action status and response body.

```json
{
  "statusCode": "OK",
  "body": {
    "isMatch": true
  }
}
```

Changing the prefix in the pattern to `INVOICE_` produces this output for the same filename.

```json
{
  "statusCode": "OK",
  "body": {
    "isMatch": false
  }
}
```

### Errors

An invalid pattern fails the action. For example, `[A-Z` leaves a character class open. Handle the failure separately from the **false** branch.

```json
{
  "statusCode": "BadRequest",
  "body": {
    "error": {
      "code": "InvalidPattern",
      "message": "Correct the regular expression syntax."
    }
  }
}
```

| Status | Error code (`body.error.code`) | Cause |
| --- | --- | --- |
| `BadRequest` | `InvalidInput` | A required value is missing, a parameter has the wrong type, the pattern is empty or the connection limit is invalid. |
| `BadRequest` | `LimitExceeded` | The text or pattern exceeds its length limit. |
| `BadRequest` | `InvalidPattern` | The regular expression has a syntax error. |
| `BadRequest` | `MatchTimeout` | Matching exceeded the time limit. |
| `BadRequest` | `OperationNotSupported` | The operation ID is unknown. |
| `InternalServerError` | `InternalError` | An unexpected error interrupted matching. |

## Compare three runs

Each run checks `REPORT_20261229.csv` with a different pattern.

![Three Azure runs side by side showing a match, a non-match and an invalid pattern](docs/images/run-comparison.png)

Open any run at full size.

- [Match](docs/images/match-true.png) — `^REPORT_\d{8}\.csv$` returns `isMatch: true`.
- [No match](docs/images/match-false.png) — `^INVOICE_\d{8}\.csv$` returns `isMatch: false`.
- [Invalid pattern](docs/images/invalid-pattern.png) — `[A-Z` returns `BadRequest` with error code `InvalidPattern`.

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
