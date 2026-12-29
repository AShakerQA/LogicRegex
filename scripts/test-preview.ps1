# Run from repository root on a disposable Windows runner with Azurite settings.
$ErrorActionPreference = 'Stop'
$work = (New-Item -ItemType Directory "artifacts/preview").FullName
$feed = (New-Item -ItemType Directory "$work/feed").FullName
$sample = 'examples/LogicApp'
$id = 'LogicRegex.Extensions'
$version = ([xml](Get-Content Directory.Build.props -Raw)).Project.PropertyGroup.VersionPrefix + '-preview.1'
$package = "$feed/$id.$version.nupkg"
dotnet pack "src/$id/$id.csproj" -c Release -o $feed --verbosity quiet
if ($LASTEXITCODE) { throw 'Pack failed.' }
python scripts/check_package.py $package --tfm net8.0 --preview
if ($LASTEXITCODE) { throw 'Package policy failed.' }
Get-FileHash $package -Algorithm SHA256 | Select-Object Hash
dotnet list "src/$id/$id.csproj" package --vulnerable --include-transitive
if ($LASTEXITCODE) { throw 'Audit command failed.' }

# Only the local source can provide our exact ID. Start with an empty package cache.
$env:NUGET_PACKAGES = "$work/cache"
$env:NUGET_HTTP_CACHE_PATH = "$work/http"
@'
<configuration>
  <packageSources>
    <clear />
    <add key="candidate" value="./feed" />
    <add key="public" value="https://api.nuget.org/v3/index.json" />
  </packageSources>
  <packageSourceMapping>
    <packageSource key="candidate"><package pattern="LogicRegex.Extensions" /></packageSource>
    <packageSource key="public"><package pattern="*" /></packageSource>
  </packageSourceMapping>
</configuration>
'@ | Set-Content "$work/NuGet.Config"
$app = (New-Item -ItemType Directory "$work/consumer").FullName
foreach ($file in 'host.json','connections.json','local.settings.json','MatchFile') {
    Copy-Item "$sample/$file" $app -Recurse
}
[xml]$project = Get-Content "$sample/LogicApp.csproj" -Raw
$ref = $project.SelectSingleNode('//ProjectReference')
$pkg = $project.CreateElement('PackageReference')
$pkg.SetAttribute('Include', $id)
$pkg.SetAttribute('Version', "[$version]")
[void]$ref.ParentNode.ReplaceChild($pkg, $ref)
$project.Save("$app/LogicApp.csproj")
dotnet restore "$app/LogicApp.csproj" --configfile "$work/NuGet.Config" --verbosity quiet
if ($LASTEXITCODE) { throw 'Consumer restore failed.' }
dotnet build "$app/LogicApp.csproj" --no-restore --verbosity quiet
if ($LASTEXITCODE) { throw 'Consumer build failed.' }
$outputDir = "$app/bin/Debug/net10.0"
$dll = "$outputDir/bin/$id.dll"
$restored = "$work/cache/logicregex.extensions/$version/lib/net8.0/$id.dll"
if ((Get-FileHash $restored).Hash -ne (Get-FileHash $dll).Hash) { throw 'Wrong consumer DLL.' }
$metadata = Get-Content "$outputDir/bin/extensions.json" -Raw | ConvertFrom-Json
if (@($metadata.extensions.Where({ $_.typeName -like 'LogicRegex.Extensions.LogicRegexStartup,*' })).Count -ne 1) {
    throw 'Expected one LogicRegex startup.'
}
& "$PSScriptRoot/test-stage.ps1" -Dll $dll -Work $work
& "$PSScriptRoot/test-local-host.ps1" -HostDirectory $outputDir
