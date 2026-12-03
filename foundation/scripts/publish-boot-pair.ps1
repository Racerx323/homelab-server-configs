param(
    [ValidateSet('publish', 'restore')][string]$Phase,
    [string]$CardRoot,
    [string]$Inputs,
    [string]$Receipt,
    [string]$VolumeSerial
)

$ErrorActionPreference = 'Stop'

function Get-RegularHash([string]$Path) {
    $item = Get-Item -LiteralPath $Path
    if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $item.Length -gt 16384) {
        throw "Not a bounded regular boot file: $Path"
    }
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLower()
}

function Write-BootBytes([string]$Path, [byte[]]$Bytes) {
    $stream = [IO.File]::Open($Path, [IO.FileMode]::Create, [IO.FileAccess]::Write, [IO.FileShare]::None)
    try { $stream.Write($Bytes, 0, $Bytes.Length); $stream.Flush($true) }
    finally { $stream.Dispose() }
}

function Invoke-BootPair([string]$Mode, [string]$Root, [string]$Source, [string]$Record) {
    $names = @('config.txt', 'cmdline.txt')
    $manifest = Get-Content -LiteralPath (Join-Path $Source 'media-record.json') -Raw | ConvertFrom-Json
    foreach ($name in $names) {
        $entry = $manifest.boot_files.$name
        if ((Get-RegularHash (Join-Path $Source "$name.before")) -ne $entry.before_sha256 -or
            (Get-RegularHash (Join-Path $Source "$name.candidate")) -ne $entry.candidate_sha256) { throw "Input drift: $name" }
        $current = Get-RegularHash (Join-Path $Root $name)
        if ($Mode -eq 'publish' -and $current -ne $entry.before_sha256) { throw "Card drift: $name" }
        if ($Mode -eq 'restore' -and $current -notin @($entry.before_sha256, $entry.candidate_sha256)) {
            throw "Unowned card drift prevents restoration: $name"
        }
    }
    if ($Mode -eq 'publish') {
        if (Test-Path -LiteralPath $Record) { throw 'Receipt already exists; do not replay' }
        [IO.Directory]::CreateDirectory($Record) | Out-Null
        foreach ($name in $names) {
            [IO.File]::Copy((Join-Path $Source "$name.before"), (Join-Path $Record "$name.before"), $false)
        }
    } else {
        if (!(Test-Path -LiteralPath (Join-Path $Record 'publish.started.json'))) { throw 'No owned publication receipt' }
        foreach ($name in $names) {
            if ((Get-RegularHash (Join-Path $Record "$name.before")) -ne $manifest.boot_files.$name.before_sha256) {
                throw "Recovery backup drift: $name"
            }
        }
    }
    $start = Join-Path $Record "$Mode.started.json"
    $stream = [IO.File]::Open($start, [IO.FileMode]::CreateNew)
    try {
        $raw = [Text.Encoding]::UTF8.GetBytes((@{phase=$Mode; utc=[DateTime]::UtcNow.ToString('o'); root=$Root} | ConvertTo-Json))
        $stream.Write($raw, 0, $raw.Length); $stream.Flush($true)
    } finally { $stream.Dispose() }
    try {
        foreach ($name in $names) {
            $suffix = if ($Mode -eq 'publish') { 'candidate' } else { 'before' }
            $raw = [IO.File]::ReadAllBytes((Join-Path $Source "$name.$suffix"))
            $expected = if ($Mode -eq 'publish') { $manifest.boot_files.$name.candidate_sha256 } else { $manifest.boot_files.$name.before_sha256 }
            $sha = [Security.Cryptography.SHA256]::Create()
            try { $actual = [BitConverter]::ToString($sha.ComputeHash($raw)).Replace('-', '').ToLower() }
            finally { $sha.Dispose() }
            if ($actual -ne $expected) { throw "Input changed before publication: $name" }
            if ($Mode -eq 'publish' -and (Get-RegularHash (Join-Path $Root $name)) -ne $manifest.boot_files.$name.before_sha256) {
                throw "Card changed before publication: $name"
            }
            if ($Mode -eq 'restore' -and (Get-RegularHash (Join-Path $Root $name)) -notin @(
                $manifest.boot_files.$name.before_sha256, $manifest.boot_files.$name.candidate_sha256)) {
                throw "Unowned card drift before restoration: $name"
            }
            Write-BootBytes (Join-Path $Root $name) $raw
            if ((Get-RegularHash (Join-Path $Root $name)) -ne $expected) { throw "Readback failed: $name" }
        }
        @{phase=$Mode; verified=$true; utc=[DateTime]::UtcNow.ToString('o')} |
            ConvertTo-Json | Set-Content -LiteralPath (Join-Path $Record "$Mode.result.json") -Encoding UTF8
    } catch {
        @{phase=$Mode; verified=$false; error=$_.Exception.Message; utc=[DateTime]::UtcNow.ToString('o')} |
            ConvertTo-Json | Set-Content -LiteralPath (Join-Path $Record "$Mode.result.json") -Encoding UTF8
        throw
    }
}

if ($MyInvocation.InvocationName -ne '.') {
    if ($CardRoot -notmatch '^[A-Z]:\\$' -or $VolumeSerial -notmatch '^[0-9A-F]{4}-[0-9A-F]{4}$') {
        throw 'Explicit drive root and volume serial required'
    }
    $volume = & $env:ComSpec /d /c "vol $($CardRoot.Substring(0,2))" 2>&1
    if ($LASTEXITCODE -ne 0 -or ($volume -join "`n") -notmatch [regex]::Escape($VolumeSerial)) {
        throw 'Wrong card volume'
    }
    if ($Phase -notin @('publish', 'restore') -or !$Inputs -or !$Receipt) { throw 'All operation inputs required' }
    Invoke-BootPair $Phase $CardRoot $Inputs $Receipt
}
