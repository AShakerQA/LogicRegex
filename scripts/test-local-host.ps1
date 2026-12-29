param([string]$HostDirectory)
# Run inside an isolated Windows CI runner. Logs can include callback URLs, so keep them private.
$ErrorActionPreference = 'Stop'
$root = Join-Path $PSScriptRoot '..'
$output = Join-Path $root 'examples/LogicApp/bin/Debug/net10.0'
if ($HostDirectory) { $output = $HostDirectory }
$temp = New-Item -ItemType Directory -Path (Join-Path $env:RUNNER_TEMP 'logicregex-smoke')
$emulator = "$env:ProgramFiles\Microsoft Visual Studio\2022\Enterprise\Common7\IDE\Extensions\Microsoft\Azure Storage Emulator\azurite.exe"
$arguments = @('--silent', '--disableTelemetry', '--queuePort', '11001')
if (-not (Test-Path $emulator)) {
    $emulator = 'node.exe'
    $arguments = @("$env:RUNNER_TEMP/emulator/node_modules/azurite/dist/src/azurite.js") + $arguments
}
$storage = Start-Process -FilePath $emulator -ArgumentList $arguments -WorkingDirectory $temp.FullName -PassThru -NoNewWindow
try {
    for ($i = 0; $i -lt 30; $i++) {
        if ($storage.HasExited) { throw "The local storage emulator stopped." }
        if (@(Get-NetTCPConnection -State Listen -LocalPort 10000,11001,10002 -ErrorAction SilentlyContinue).Count -ge 3) { break }
        Start-Sleep -Seconds 1
    }
    func.exe --version
    foreach ($attempt in 1, 2) {
        Write-Host "Local host start $attempt"
        $stdout = Join-Path $temp.FullName "host-$attempt.log"
        $stderr = Join-Path $temp.FullName "errors-$attempt.log"
        $runtime = Start-Process -FilePath func.exe -WorkingDirectory $output -PassThru -NoNewWindow `
            -ArgumentList @('host','start','--address','127.0.0.1','--port','7071') `
            -RedirectStandardOutput $stdout -RedirectStandardError $stderr
        try {
            python "$PSScriptRoot/verify_host.py" --wait-seconds 90
            if ($LASTEXITCODE) {
                # Limit failure diagnostics to known startup errors without run payloads.
                Get-Content $stdout,$stderr | Where-Object {
                    $_ -match 'Could not load file or assembly|Error indexing|invalid service provider|is not valid|Host startup operation|Failed to start|exception:' -and
                    $_ -notmatch 'https?://|sig=|token|secret|key=|connectionstring'
                } | Select-Object -First 12
                throw "Local workflow check failed."
            }
        } finally {
            if (-not $runtime.HasExited) { $runtime.Kill($true); $runtime.WaitForExit() }
        }
    }
} finally {
    if (-not $storage.HasExited) { $storage.Kill($true); $storage.WaitForExit() }
    Remove-Item $temp.FullName -Recurse -Force
}
