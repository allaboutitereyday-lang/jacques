# Copies the exported character files from this repo into the Rivals workshop folder the game loads.
$repo = Split-Path $PSScriptRoot -Parent
$game = Join-Path $env:LOCALAPPDATA 'RivalsofAether\workshop\Jacques'
if (-not (Test-Path $game)) { New-Item -ItemType Directory -Force $game | Out-Null }
foreach ($d in 'sprites','scripts','sounds') {
    if (Test-Path (Join-Path $repo $d)) { robocopy (Join-Path $repo $d) (Join-Path $game $d) /MIR /NFL /NDL /NJH /NP | Out-Host }
}
Get-ChildItem -Path "$repo\*" -File -Include *.png,*.ini | ForEach-Object { Copy-Item $_.FullName $game -Force }
Write-Host "Synced repo to $game"
