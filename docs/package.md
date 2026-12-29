# LogicRegex.Extensions

**Match regular expression** checks a string inside an Azure Logic Apps Standard workflow. The preview connector targets .NET 8.

## Set up the action

Use the Workflows SDK to generate startup registration, configure the service provider connection and deploy the workflow. Installing the package alone leaves the Azure app unchanged. The experimental two-file layout requires a compatible Workflows bundle.

[Sample and setup](https://github.com/AShakerQA/LogicRegex/tree/main/examples/LogicApp) · [Packaging and limitations](https://github.com/AShakerQA/LogicRegex/blob/main/docs/preview.md)

In **Add an action**, search for `logicregex` and choose **Match regular expression**.

![LogicRegex appears under Built-in with the Match regular expression action](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/connector-search.png)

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

## Read the result

Each run uses the same filename with a different pattern.

| Match | No match | Invalid pattern |
| :--- | :--- | :--- |
| ![REPORT pattern returns true](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/match-true.png) | ![INVOICE pattern returns false](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/match-false.png) | ![Unclosed character class returns BadRequest with code InvalidPattern](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/invalid-pattern.png) |
| `^REPORT_\d{8}\.csv$` | `^INVOICE_\d{8}\.csv$` | `[A-Z` |
| `isMatch: true` | `isMatch: false` | `BadRequest` • `InvalidPattern` |

Text is limited to 65,536 characters and patterns to 1,024. Matching has a 250 ms timeout.

MIT. See LICENSE for terms.
