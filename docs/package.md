# LogicRegex.Extensions

**Match regular expression** checks a string inside an Azure Logic Apps Standard workflow. The preview connector targets .NET 8.

## Set up the action

Use the Workflows SDK to generate startup registration, configure the service provider connection and deploy the workflow. Installing the package alone leaves the Azure app unchanged. The experimental two-file layout requires a compatible Workflows bundle.

[Sample and setup](https://github.com/AShakerQA/LogicRegex/tree/main/examples/LogicApp) · [Packaging and limitations](https://github.com/AShakerQA/LogicRegex/blob/main/docs/preview.md)

In **Add an action**, search for `logicregex` and choose **Match regular expression**.

![LogicRegex appears under Built-in with the Match regular expression action](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/connector-search.png)

## Action parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `text` | String | Yes | Text to check. An empty string is valid. The connection’s `maxTextLength` sets the limit, up to 65,536 characters. |
| `pattern` | String | Yes | A non-empty .NET regular expression of up to 1,024 characters. Keep it in trusted workflow configuration. |
| `caseSensitive` | Boolean | No | Defaults to `true`. Use `false` to ignore case. |

## Code view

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

## Raw action inputs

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

## Raw action outputs

Choose **Show raw outputs** to see the action status and response body.

```json
{
  "statusCode": "OK",
  "body": {
    "isMatch": true
  }
}
```

| Field | Type | Meaning |
| --- | --- | --- |
| `statusCode` | String | `OK` for both a match and a non-match. |
| `body.isMatch` | Boolean | `true` when the pattern matches and `false` otherwise. Present on success. |
| `body.error.code` | String | Error identifier on failure. For example, `[A-Z` produces `InvalidPattern` with status `BadRequest`. |
| `body.error.message` | String | Guidance on correcting the error. |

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

Matching has a 250 ms timeout.

MIT. See LICENSE for terms.
