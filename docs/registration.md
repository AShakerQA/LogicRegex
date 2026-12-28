# From a class library to a designer action

## Read an existing connector

[TextTools](https://github.com/wsilveiranz/custom-connector-migration-net10/tree/f03e1368a47a6ecaff89bf4a62dee2edb6cee526) is a small action-only connector linked from [Microsoft's .NET 10 walkthrough](https://techcommunity.microsoft.com/blog/IntegrationsonAzureBlog/migrate-nuget-based-logic-apps-standard-apps-and-custom-built-in-connectors-to-n/4573057). Its sample app consumes the connector through a project reference. These are the relevant paths at the linked revision.

```text
TextToolsConnector/
  TextToolsConnector.csproj
  TextToolsStartup.cs
  TextToolsServiceOperationsProvider.cs
TextToolsConnector.Tests/
  TextToolsProviderTests.cs
LogicApp/
  LogicApp.csproj
  connections.json
  host.json
  AnalyzeText/
    workflow.json
```

Follow the example in this order.

1. [LogicApp.csproj](https://github.com/wsilveiranz/custom-connector-migration-net10/blob/f03e1368a47a6ecaff89bf4a62dee2edb6cee526/LogicApp/LogicApp.csproj) references the connector project and Functions SDK. The app build produces discovery metadata.
2. [TextToolsStartup.cs](https://github.com/wsilveiranz/custom-connector-migration-net10/blob/f03e1368a47a6ecaff89bf4a62dee2edb6cee526/TextToolsConnector/TextToolsStartup.cs) adds the extension and registers a service operations provider. This associates an ID with an object the host can call.
3. [TextToolsServiceOperationsProvider.cs](https://github.com/wsilveiranz/custom-connector-migration-net10/blob/f03e1368a47a6ecaff89bf4a62dee2edb6cee526/TextToolsConnector/TextToolsServiceOperationsProvider.cs) describes the service and action, then handles invocation.
4. [workflow.json](https://github.com/wsilveiranz/custom-connector-migration-net10/blob/f03e1368a47a6ecaff89bf4a62dee2edb6cee526/LogicApp/AnalyzeText/workflow.json) selects the registered provider, connection and operation. The workflow engine can now dispatch a request. The workflow itself never downloads a NuGet package.

The sample reports dependency advisories. Review and audit a fresh dependency graph before adopting any versions.

## Proposed LogicRegex layout

This is the intended split once the first local prototype exists. The initial PR contains guides and packaging checks. The future adapter can keep matching logic in a separate namespace inside one assembly until there is a reason to publish a second package.

```text
.agents/skills/                    contributor guidance
src/LogicRegex.Extensions/         intended NuGet project
  LogicRegex.Extensions.csproj
  LogicRegexStartup.cs
  LogicRegexServiceOperationsProvider.cs
  Core/                           host-independent matching logic
tests/
  foundation/                     repository and packaging checks
  LogicRegex.Extensions.Tests/    matching and adapter tests
examples/LogicApp/                separate Standard workflow host
  LogicApp.csproj
  connections.json
  host.json
  FilterFiles/workflow.json
```

The source repository, NuGet package and published app ZIP have different contents. Package the connector from its project. The consuming app restores the package and builds its own deployment artifacts. Keep tests, skills, repository automation and local settings out of both deliverables.

## First experiment

**Unverified candidate** — Test a .NET 10 host in a disposable [NuGet-based Standard project](https://learn.microsoft.com/en-us/azure/logic-apps/create-standard-workflows-visual-studio-code#enable-built-in-connector-authoring). Record the selected SDK, Core Tools, VS Code extension, Functions SDK and Workflows package. The older [registration tutorial](https://learn.microsoft.com/en-us/azure/logic-apps/create-custom-built-in-connector-standard#register-your-connector) illustrates a trigger. Our provider only needs actions.

1. Build the smallest `matchRegex` action with synthetic input, a reviewed pattern and a finite timeout. Keep the test app separate. Use a project reference first to isolate discovery from packaging.
2. Trace `WebJobsStartup` → `IWebJobsStartup.Configure` → `IExtensionConfigProvider` → `RegisterService`. Inspect the generated `bin/extensions.json` and confirm the provider assembly is in the app build. Check for a conflicting extension bundle. Never hand-edit generated discovery files.
3. Follow the current host instructions for local settings and build output. Microsoft's .NET 10 example uses Core Tools 4.16.0+ with `dotnet-isolated` locally to select the .NET 10 host. Azure settings differ. Keep local settings out of source control and deployment.
4. Inspect `GetService` and `GetOperations` through the local designer. Select `/serviceProviders/LogicRegex`, save the action and inspect the generated workflow and connection configuration. Test a credential-free connection. The reference sample needed a non-secret parameter, so verify whether an empty configuration is supported.
5. Run a local Request → Match → Response workflow with a match, a non-match and an invalid pattern. Verify `InvokeOperation` dispatch, a real boolean token and sanitized failure. Restart cold and repeat. Confirm a clean host without the extension cannot resolve the action.
6. Only after proving discovery, add `filterArray` and verify both partitions, then repeat against a fresh consumer restoring the packed extension from an isolated local feed. Keep the deployment ZIP and NuGet size measurements separate.

Record tested versions, reproducible commands, sanitized screenshots or outputs and outstanding issues. Local execution, portal discovery and cloud deployment are separate milestones. No Azure changes are needed for this experiment.
