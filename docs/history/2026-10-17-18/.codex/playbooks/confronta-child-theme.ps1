param(
    [string]$Locale = (Join-Path $PSScriptRoot '..\..\wp-content\themes\ca-di-malanca-child'),
    [string]$Remoto = (Join-Path $PSScriptRoot '..\..\.tmp-wordpress-live-baseline\remote\ca-di-malanca-child')
)

$ErrorActionPreference = 'Stop'

function Get-FileIndex {
    param([Parameter(Mandatory = $true)][string]$Root)

    if (-not (Test-Path -LiteralPath $Root -PathType Container)) {
        throw "Cartella non trovata: $Root"
    }

    $base = [System.IO.Path]::GetFullPath($Root).TrimEnd([char[]]@([System.IO.Path]::DirectorySeparatorChar, [System.IO.Path]::AltDirectorySeparatorChar))
    $index = @{}

    foreach ($file in Get-ChildItem -LiteralPath $base -File -Recurse -Force) {
        if (($file.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Collegamento filesystem non previsto; confronto interrotto: $($file.FullName)"
        }

        $relativePath = $file.FullName.Substring($base.Length).TrimStart([char[]]@('\', '/')).Replace('\', '/')
        $index[$relativePath] = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
    }

    return $index
}

$localIndex = Get-FileIndex -Root $Locale
$remoteIndex = Get-FileIndex -Root $Remoto
$paths = @($localIndex.Keys + $remoteIndex.Keys | Sort-Object -Unique)
$results = foreach ($path in $paths) {
    if (-not $localIndex.ContainsKey($path)) {
        [pscustomobject]@{ Stato = 'Solo remoto'; Percorso = $path }
    }
    elseif (-not $remoteIndex.ContainsKey($path)) {
        [pscustomobject]@{ Stato = 'Solo locale'; Percorso = $path }
    }
    elseif ($localIndex[$path] -ne $remoteIndex[$path]) {
        [pscustomobject]@{ Stato = 'Contenuto diverso'; Percorso = $path }
    }
    else {
        [pscustomobject]@{ Stato = 'Uguale'; Percorso = $path }
    }
}

if ($results.Count -eq 0) {
    'Le due cartelle sono vuote.'
}
else {
    $results | Format-Table -AutoSize
    ''
    'Riepilogo:'
    $results | Group-Object -Property Stato | Sort-Object -Property Name | ForEach-Object {
        '{0}: {1}' -f $_.Name, $_.Count
    }
}
