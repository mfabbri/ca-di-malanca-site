$ErrorActionPreference = 'Stop'
$index = Get-Content -LiteralPath $env:CDM_SESSION_INDEX -Raw | ConvertFrom-Json
. $index.local_files.rest_check_helper -CredentialPath $index.local_files.credential -FunctionsOnly
Assert-StagingIdentityUrl -Value ([string]$index.target.expected_site_base)
$previousBase = $env:CDM_VERIFIED_STAGING_BASE
$previousPythonPath = $env:PYTHONPATH
try {
    $env:CDM_VERIFIED_STAGING_BASE = [string]$index.target.expected_site_base
    $env:PYTHONPATH = Join-Path (Resolve-Path "$PSScriptRoot/../..") 'src'
    & python "$PSScriptRoot/reconcile-approved-drivehub.py"
    if ($LASTEXITCODE -ne 0) { throw 'Verifica interrotta.' }
} finally {
    $env:CDM_VERIFIED_STAGING_BASE = $previousBase
    $env:PYTHONPATH = $previousPythonPath
}
