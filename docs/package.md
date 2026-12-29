# LogicRegex.Extensions

**Match regular expression** checks a string inside an Azure Logic Apps Standard workflow. The preview connector targets .NET 8.

## Set up the action

Use the Workflows SDK to generate startup registration, configure the service provider connection and deploy the workflow. Installing the package alone leaves the Azure app unchanged. The experimental two-file layout requires a compatible Workflows bundle.

[Sample and setup](https://github.com/AShakerQA/LogicRegex/tree/main/examples/LogicApp) · [Packaging and limitations](https://github.com/AShakerQA/LogicRegex/blob/main/docs/preview.md)

In **Add an action**, search for `logicregex` and choose **Match regular expression**.

![LogicRegex appears under Built-in with the Match regular expression action](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/connector-search.png)

## Match a filename

Use a trusted pattern and pass incoming text as data. This JSON example escapes each backslash. In the designer, enter `^REPORT_\d{8}\.csv$` directly.

```json
{"text":"REPORT_20261229.csv","pattern":"^REPORT_\\d{8}\\.csv$","caseSensitive":true}
```

## Read the result

These runs use the same filename. Branch on **Is match** for either successful result. A malformed pattern fails the action with code `InvalidPattern`.

| Match | No match | Invalid pattern |
| :--- | :--- | :--- |
| ![REPORT pattern returns true](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/match-true.png) | ![INVOICE pattern returns false](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/match-false.png) | ![Unclosed character class returns BadRequest with code InvalidPattern](https://raw.githubusercontent.com/AShakerQA/LogicRegex/ab32771b48cab5d9629195f6889cdf6f10a65ee3/docs/images/invalid-pattern.png) |
| `^REPORT_\d{8}\.csv$` | `^INVOICE_\d{8}\.csv$` | `[A-Z` |
| `isMatch: true` | `isMatch: false` | `BadRequest` • `InvalidPattern` |

Text is limited to 65,536 characters and patterns to 1,024. Matching has a 250 ms timeout.

MIT. See LICENSE for terms.
