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

CI has read-only repository access. It never pushes packages. Check ownership,
third-party licences, package ID availability and outstanding advisories before
authorising a release. Compare package size and application ZIP size separately.
For a future trusted publishing workflow, configure a NuGet.org policy bound to
the owner, repository, exact workflow filename and protected release environment.
Only a separately approved publish job should request id-token write permission.
Pin actions by reviewed SHA, verify the approved commit and package SHA-256,
exchange OIDC for a short-lived NuGet key and publish the reviewed artifact once.
Do not expose publishing permissions to PR jobs. Roll back a package consumer
by restoring its prior exact reference or project reference and redeploying.
