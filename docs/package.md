# LogicRegex.Extensions

![LogicRegex logo](https://raw.githubusercontent.com/AShakerQA/LogicRegex/374b301fb8b60261f9ec9a1163747dfd1ad25905/docs/images/logicregex.png)

**Match regular expression** checks a string inside an Azure Logic Apps Standard workflow. The preview connector targets .NET 8.

## Set up the action

Use the Workflows SDK to generate startup registration, configure the service provider connection and deploy the workflow. Installing the package alone leaves the Azure app unchanged. The experimental two-file layout requires a compatible Workflows bundle.

[Sample and setup](https://github.com/AShakerQA/LogicRegex/tree/main/examples/LogicApp) · [Packaging and limitations](https://github.com/AShakerQA/LogicRegex/blob/main/docs/preview.md)

In **Add an action**, search for `logicregex` and choose **Match regular expression**.

![LogicRegex appears under Built-in with the Match regular expression action](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/connector-search.png)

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

Each run uses the same filename with a different pattern.

| Match | No match | Invalid pattern |
| :--- | :--- | :--- |
| ![REPORT pattern returns true](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/match-true.png) | ![INVOICE pattern returns false](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/match-false.png) | ![Unclosed character class returns BadRequest with code InvalidPattern](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/invalid-pattern.png) |
| `^REPORT_\d{8}\.csv$` | `^INVOICE_\d{8}\.csv$` | `[A-Z` |
| `isMatch: true` | `isMatch: false` | `BadRequest` • `InvalidPattern` |

MIT. See LICENSE for terms.
