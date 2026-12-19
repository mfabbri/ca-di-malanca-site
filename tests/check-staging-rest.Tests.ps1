$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '../scripts/agent-tools/check-staging-rest.ps1') -FunctionsOnly
$password = ConvertTo-SecureString ('A' * 24) -AsPlainText -Force
$credential = [pscredential]::new('fixture', $password)
$site = 'https://staging.example.test/staging'
$requests = [System.Collections.Generic.List[uri]]::new()
$transport = {
    param([uri]$Uri, [string]$Authorization)
    if (!$Authorization -or $Uri.Host -ne 'staging.example.test' -or $Uri.AbsolutePath -ne '/staging/') { throw 'BAD_REQUEST' }
    $requests.Add($Uri)
    if ($Uri.Query -match 'users') { return @{ Status = 200; Body = '{"id":1,"username":"fixture"}' } }
    return @{ Status = 200; Body = '{"url":"https://staging.example.test/staging","home":"https://staging.example.test/staging"}' }
}.GetNewClosure()
$result = Invoke-VerifiedStagingProbe -ExpectedSite $site -Credential $credential -Transport $transport
if (!$result.AccountIdentityVerified -or $requests.Count -ne 2) { throw 'SUCCESS_CASE_FAILED' }
$bad = { param($Uri, $Authorization) @{ Status = 200; Body = '{"url":"https://example.test","home":"https://example.test"}' } }
try { $null = Invoke-VerifiedStagingProbe $site $credential $bad; throw 'EXPECTED_MISMATCH' }
catch { if ($_.Exception.Message -ne 'STAGING_IDENTITY_MISMATCH') { throw } }
$denied = { param($Uri, $Authorization) @{ Status = 401; Body = '{}' } }
try { $null = Invoke-VerifiedStagingProbe $site $credential $denied; throw 'EXPECTED_401' }
catch { if ($_.Exception.Message -ne 'INDEX_HTTP_401') { throw } }
try { $null = Invoke-VerifiedStagingProbe 'http://staging.example.test/staging' $credential $transport; throw 'EXPECTED_BASE_REJECTION' }
catch { if ($_.Exception.Message -ne 'INVALID_STAGING_BASE') { throw } }
'4 simulated checks passed.'
