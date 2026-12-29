# LogicRegex.Extensions

Preview of an in-process matchRegex action for Azure Logic Apps Standard.
The connector targets .NET 8. Use a trusted pattern and supply text as data.

```json
{"text":"REPORT_20261229.csv","pattern":"^REPORT_[0-9]{8}\\.csv$","caseSensitive":true}
```

The expected result is `{"isMatch":true}`. Text is limited to 65,536 characters
and patterns to 1,024. Matching has a 250 ms timeout.

A Standard project using the Workflows SDK must generate startup registration,
configure its service provider connection and deploy the workflow.
Package installation alone does not modify an Azure app. The experimental
two-file layout depends on an existing compatible Workflows bundle.

[Sample and setup](https://github.com/AShakerQA/LogicRegex/tree/main/examples/LogicApp)
· [Packaging and limitations](https://github.com/AShakerQA/LogicRegex/blob/main/docs/preview.md)

MIT. See LICENSE for terms.
