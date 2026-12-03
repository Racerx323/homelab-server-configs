param([Parameter(Mandatory=$true)][string]$workspace, [Parameter(Mandatory=$true)][string]$source)
$ErrorActionPreference = 'Stop'
. ([ScriptBlock]::Create([IO.File]::ReadAllText($source)))
$inputs = Join-Path $workspace 'inputs'
Invoke-BootPair 'publish' (Join-Path $workspace 'success') $inputs (Join-Path $workspace 'success-receipt')
Invoke-BootPair 'restore' (Join-Path $workspace 'success') $inputs (Join-Path $workspace 'success-receipt')
foreach ($name in @('config.txt','cmdline.txt')) {
  if ((Get-RegularHash (Join-Path $workspace "success\$name")) -ne (Get-RegularHash (Join-Path $inputs "$name.before"))) { throw 'Restoration mismatch' }
}
$rejected = $false
try { Invoke-BootPair 'publish' (Join-Path $workspace 'success') $inputs (Join-Path $workspace 'success-receipt') } catch { $rejected = $true }
if (!$rejected) { throw 'Replay accepted' }
$script:originalWrite = ${function:Write-BootBytes}
$script:writes = 0
function Write-BootBytes([string]$Path, [byte[]]$Bytes) {
  $script:writes++
  if ($script:writes -eq 2) { throw 'Injected second-write failure' }
  & $script:originalWrite $Path $Bytes
}
$failed = $false
try { Invoke-BootPair 'publish' (Join-Path $workspace 'partial') $inputs (Join-Path $workspace 'partial-receipt') } catch { $failed = $true }
if (!$failed) { throw 'Expected injected failure' }
Set-Item Function:Write-BootBytes $script:originalWrite
$partial = Get-Content -LiteralPath (Join-Path $workspace 'partial-receipt\publish.result.json') -Raw | ConvertFrom-Json
if ($partial.verified) { throw 'Partial publication claimed verified' }
Invoke-BootPair 'restore' (Join-Path $workspace 'partial') $inputs (Join-Path $workspace 'partial-receipt')
foreach ($name in @('config.txt','cmdline.txt')) {
  if ((Get-RegularHash (Join-Path $workspace "partial\$name")) -ne (Get-RegularHash (Join-Path $inputs "$name.before"))) { throw 'Partial restoration mismatch' }
}
[IO.File]::WriteAllText((Join-Path $workspace 'drift\cmdline.txt'), 'unrelated change')
$failed = $false
try { Invoke-BootPair 'publish' (Join-Path $workspace 'drift') $inputs (Join-Path $workspace 'drift-receipt') } catch { $failed = $true }
if (!$failed -or (Test-Path -LiteralPath (Join-Path $workspace 'drift-receipt'))) { throw 'Drift was not rejected before receipt/effects' }
Invoke-BootPair 'publish' (Join-Path $workspace 'restore-drift') $inputs (Join-Path $workspace 'restore-drift-receipt')
[IO.File]::WriteAllText((Join-Path $workspace 'restore-drift\cmdline.txt'), 'unrelated change')
$failed = $false
try { Invoke-BootPair 'restore' (Join-Path $workspace 'restore-drift') $inputs (Join-Path $workspace 'restore-drift-receipt') } catch { $failed = $true }
if (!$failed -or (Test-Path -LiteralPath (Join-Path $workspace 'restore-drift-receipt\restore.started.json'))) { throw 'Restore drift not rejected before effects' }
if ((Get-RegularHash (Join-Path $workspace 'restore-drift\config.txt')) -ne (Get-RegularHash (Join-Path $inputs 'config.txt.candidate'))) { throw 'Restore changed the other file before drift rejection' }
@{publication=$true; restoration=$true; replay_rejected=$true; partial_failure_retained=$true; partial_restore=$true; drift_rejected_before_write=$true; target_card_written=$false; filesystem='disposable WSL files through Windows; not FAT media acceptance'} | ConvertTo-Json -Compress
