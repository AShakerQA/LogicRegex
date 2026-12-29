# Verify the LogicRegex preview

The project version stays at 0.1.0. The connector alone packs as
`LogicRegex.Extensions` version `0.1.0-preview.1`. The library targets net8.0.
The example consumer and test runner target net10.0. Verify each actual host
before adopting the package. A successful designer lookup alone is insufficient.

## Build and inspect

From the repository root with the SDK selected by global.json and Python 3, run

```sh
dotnet pack src/LogicRegex.Extensions -c Release -o artifacts/feed
python3 scripts/check_package.py artifacts/feed/LogicRegex.Extensions.0.1.0-preview.1.nupkg --tfm net8.0 --preview
dotnet list src/LogicRegex.Extensions package --vulnerable --include-transitive
```

Inspect restore warnings and audit results. Review the Workflows 1.194.31 dependency
graph and its licences before distribution. The package keeps the public dependency
references and the embedded matching core. ICU4N.Resources stays private as in the
sample. A small package can still restore a large application.

For a clean SDK consumer, replace the sample ProjectReference with

```xml
<PackageReference Include="LogicRegex.Extensions" Version="[0.1.0-preview.1]" />
```

Keep the existing Workflows SDK and connection settings. Use the local feed mapping
in scripts/test-preview.ps1. The Registration job builds a fresh sample, checks
the restored assembly and startup metadata, then probes discovery, positive and
negative matches and invalid input across two host starts. Use a disposable
Windows runner with the same Core Tools and Azurite setup as that job.

## Optional lightweight candidate

Use a trusted, extracted lib/net8.0/LogicRegex.Extensions.dll from the inspected
package. On the intended Windows host select the **bin** directory of the exact
compatible Workflows bundle. Use a new staging path outside the live application.

```powershell
./scripts/Stage-LogicRegex.ps1 -BundleBin $bundleBin -ConnectorDll $dll -Destination $newBin
```

The script preserves bundle registrations, points them at absolute on-host DLLs
and adds a relative path for LogicRegex. It creates two files and never switches
the running app. Reject incomplete output. Never reuse a machine-specific manifest
on a different OS or assume all workers have the same bundle. The synthetic CI
fixture checks layout only. Platform updates can remove version directories.
This experiment carries no guarantee of support, upgrade safety or scale-out.

Before a dev cutover compare existing registration names and types, check for
extra dependencies and back up the complete deployment. Keep connections and
workflow definitions unchanged. During downtime preserve the old bin outside
wwwroot and install the candidate as a whole. Check designer discovery, execute
the sample, test an existing connector and repeat after restart. On failure stop
the app, move the candidate aside, restore the original bin and recheck startup.

## Release boundary

The [NuGet preview workflow](../.github/workflows/publish.yml) builds the existing
`v0.1.0-preview.1` tag at `faaf77fe2b36a79839bb01bc23fdc0baa5b56cc2`.
The tag predates the workflow. Dispatch from `main`. Pushing a tag or merging a
PR cannot publish. A PR changing the workflow exercises the verification job.

1. In Actions, select **NuGet preview** and run it on **main** with publication
   unchecked. Review the package layout, dependency audit, cold starts and
   SHA-256 summary. Download the artifact and hash the extracted .nupkg.
2. Confirm package name availability, distribution rights and dependency
   licences. Inspect the tagged package README and its rendered examples.
3. To request a release, dispatch again with publication checked. Review
   **this run's** package and digest before approving the nuget deployment.
   Each run builds its own candidate. Reject the deployment on any mismatch.
4. The protected job downloads that run's artifact by ID, compares SHA-256,
   exchanges GitHub OIDC for a short-lived NuGet key and pushes once. The
   policy binds AShakerQA/LogicRegex, publish.yml, nuget and LogicRegex.Extensions.
   Only main can deploy and AShakerQA must approve. Self-review is enabled.
5. Verify the indexed package from an empty cache using its exact version.
   On failure check NuGet before retrying. Never overwrite an existing version.
   Restore the previous exact reference or project reference and redeploy
   affected consumers if needed.

For a later release update the tag, reviewed commit, package filename and
version checks together. Keep credentials out of verification jobs.
