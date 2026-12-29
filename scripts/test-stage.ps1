param([string]$Dll, [string]$Work)
$ErrorActionPreference = 'Stop'
$stage = "$PSScriptRoot/Stage-LogicRegex.ps1"
$bundle = (New-Item -ItemType Directory "$Work/synthetic bundle").FullName
$dest = "$Work/candidate"
function Assert-Rejected($Registration, $Expected) {
    $Registration | Set-Content "$bundle/extensions.json"
    try { & $stage $bundle $Dll $dest } catch {
        if ($_.Exception.Message -ne $Expected) { throw }
        if (Test-Path $dest) { throw 'Partial output.' }
        return
    }
    throw 'Unexpected success.'
}
Assert-Rejected '{"extensions":[]}' 'Expected a nonempty bundle manifest.'
Assert-Rejected '{"extensions":[{"name":"Test","typeName":"A, ../B"}]}' 'Invalid extension registration.'
Assert-Rejected '{"extensions":[{"name":"LogicRegex","typeName":"A, B"}]}' 'Bundle already contains LogicRegex.'
Assert-Rejected '{"extensions":[{"name":"Test","typeName":"A, Example, Version=1.0.0.0"}]}' 'Missing bundle assembly.'
# Only metadata and file presence are exercised by this synthetic bundle.
New-Item -ItemType File "$bundle/Example.dll" | Out-Null
& $stage $bundle $Dll $dest
$j = Get-Content "$dest/extensions.json" -Raw | ConvertFrom-Json
if ($j.extensions.Count -ne 2 -or $j.extensions[0].hintPath -ne (Join-Path $bundle 'Example.dll') -or
    $j.extensions[1].hintPath -ne 'LogicRegex.Extensions.dll' -or
    (Get-FileHash "$dest/LogicRegex.Extensions.dll").Hash -ne (Get-FileHash $Dll).Hash) {
    throw 'Invalid candidate.'
}
try { & $stage $bundle $Dll $dest } catch [System.IO.IOException] { return }
throw 'Expected existing destination rejection.'
