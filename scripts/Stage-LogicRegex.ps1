# Build a fresh, machine-specific candidate outside the application.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$BundleBin,
    [Parameter(Mandatory)][string]$ConnectorDll,
    [Parameter(Mandatory)][string]$Destination
)
$ErrorActionPreference = 'Stop'
$bundle = (Get-Item -LiteralPath $BundleBin).FullName
$dll = (Get-Item -LiteralPath $ConnectorDll).FullName
$identity = [Reflection.AssemblyName]::GetAssemblyName($dll)
if ($identity.Name -cne 'LogicRegex.Extensions') { throw 'Wrong connector assembly.' }
$manifest = Get-Content -LiteralPath (Join-Path $bundle 'extensions.json') -Raw | ConvertFrom-Json
if (-not ($manifest.extensions -is [array]) -or !$manifest.extensions.Count) {
    throw 'Expected a nonempty bundle manifest.'
}
foreach ($entry in $manifest.extensions) {
    $parts = ([string]$entry.typeName).Split(',')
    $name = if ($parts.Length -ge 2) { $parts[1].Trim() }
    if (!$entry.name -or $name -notmatch '^[A-Za-z0-9_][A-Za-z0-9_.-]*$' -or !$name) {
        throw 'Invalid extension registration.'
    }
    if ($entry.name -eq 'LogicRegex' -or $name -eq $identity.Name) {
        throw 'Bundle already contains LogicRegex.'
    }
    $path = Join-Path $bundle "$name.dll"
    if (![IO.File]::Exists($path)) { throw 'Missing bundle assembly.' }
    $entry | Add-Member -NotePropertyName hintPath -NotePropertyValue $path -Force
}
$manifest.extensions += [pscustomobject]@{
    name = 'LogicRegex'
    typeName = "LogicRegex.Extensions.LogicRegexStartup, $($identity.FullName)"
    hintPath = 'LogicRegex.Extensions.dll'
}
$json = $manifest | ConvertTo-Json -Depth 80
# Creation without -Force refuses an existing destination, including a live bin.
$dir = New-Item -ItemType Directory -Path $Destination
try {
    [IO.File]::Copy($dll, (Join-Path $dir.FullName 'LogicRegex.Extensions.dll'))
    [IO.File]::WriteAllText((Join-Path $dir.FullName 'extensions.json'), $json)
} catch {
    throw 'Staging failed. Discard the incomplete candidate before retrying.'
}
Write-Output "Staged $($manifest.extensions.Count) registrations. No app was restarted."
