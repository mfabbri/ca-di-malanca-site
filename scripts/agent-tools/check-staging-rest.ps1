param(
    [string]$SessionIndex,
    [switch]$FunctionsOnly
)

function Invoke-VerifiedStagingProbe {
    param(
        [Parameter(Mandatory)][string]$ExpectedSite,
        [Parameter(Mandatory)][pscredential]$Credential,
        [Parameter(Mandatory)][scriptblock]$Transport
    )
    $base = [uri]$ExpectedSite
    if ($base.Scheme -cne 'https' -or $base.UserInfo -or $base.Query -or $base.Fragment -or
        $base.AbsolutePath -eq '/' -or $ExpectedSite -match '[\\%]') { throw 'INVALID_STAGING_BASE' }
    $plain = $null
    $authorization = $null
    try {
        $plain = $Credential.GetNetworkCredential().Password -replace '\s', ''
        if ($plain -cnotmatch '^[A-Za-z0-9]{24}$' -or !$Credential.UserName -or
            $Credential.UserName -match '[:\r\n]') { throw 'INVALID_CREDENTIAL_FORMAT' }
        $authorization = 'Basic ' + [Convert]::ToBase64String(
            [Text.Encoding]::UTF8.GetBytes($Credential.UserName + ':' + $plain))
        $plain = $null
        $root = $base.AbsoluteUri.TrimEnd('/') + '/'
        $index = & $Transport ([uri]($root + '?rest_route=%2F&_fields=url%2Chome')) $authorization
        if ($index.Status -ne 200) { throw ('INDEX_HTTP_' + [int]$index.Status) }
        try { $identity = $index.Body | ConvertFrom-Json -ErrorAction Stop } catch { throw 'INVALID_INDEX_JSON' }
        foreach ($field in @('url', 'home')) {
            $value = [string]$identity.$field
            if (!$value -or $value.TrimEnd('/') -cne $base.AbsoluteUri.TrimEnd('/')) {
                throw 'STAGING_IDENTITY_MISMATCH'
            }
        }
        $account = & $Transport ([uri]($root + '?rest_route=%2Fwp%2Fv2%2Fusers%2Fme&context=edit&_fields=id%2Cusername')) $authorization
        if ($account.Status -ne 200) { throw ('ACCOUNT_HTTP_' + [int]$account.Status) }
        try { $user = $account.Body | ConvertFrom-Json -ErrorAction Stop } catch { throw 'INVALID_ACCOUNT_JSON' }
        if ([int]$user.id -le 0 -or ![string]::Equals([string]$user.username,
            $Credential.UserName, [StringComparison]::OrdinalIgnoreCase)) { throw 'ACCOUNT_IDENTITY_MISMATCH' }
        [pscustomobject]@{ Result = 'passed'; SiteIdentityVerified = $true; AccountIdentityVerified = $true; ContentWrites = 0 }
    } finally { $plain = $null; $authorization = $null }
}

if ($FunctionsOnly) { return }
if (!$SessionIndex) { throw 'SESSION_INDEX_REQUIRED' }
try {
    $index = Get-Content -LiteralPath $SessionIndex -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
    if ($index.target.environment -ne 'staging') { throw 'NOT_STAGING' }
    . $index.local_files.rest_check_helper -CredentialPath $index.local_files.credential -FunctionsOnly
    Assert-StagingIdentityUrl -Value ([string]$index.target.expected_site_base)
    $credential = Import-Clixml -LiteralPath $index.local_files.credential -ErrorAction Stop
    $result = Invoke-VerifiedStagingProbe -ExpectedSite $index.target.expected_site_base -Credential $credential -Transport ${function:Invoke-StagingHttpGet}
    $result | ConvertTo-Json -Compress
} catch {
    $code = $_.Exception.Message
    if ($code -notmatch '^(NOT_STAGING|INVALID_STAGING_BASE|INVALID_CREDENTIAL_FORMAT|INDEX_HTTP_[0-9]{3}|ACCOUNT_HTTP_[0-9]{3}|INVALID_INDEX_JSON|INVALID_ACCOUNT_JSON|STAGING_IDENTITY_MISMATCH|ACCOUNT_IDENTITY_MISMATCH|REQUEST_TARGET_REJECTED|TRANSPORT_FAILED)$') { $code = 'LOCAL_CHECK_FAILED' }
    [pscustomobject]@{ Result = 'stopped'; Code = $code; ContentWrites = 0 } | ConvertTo-Json -Compress
}
