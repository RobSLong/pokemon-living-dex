# update_dex.ps1
# Regenerates living_dex_data.json / living_dex_regular_data.json from
# living_dex.xlsx, then rebuilds living_dex_viewer.html from that JSON.
# Run this any time you edit living_dex.xlsx.

$ErrorActionPreference = "Stop"

# Make sure we're running from the script's own folder so relative paths
# (living_dex.xlsx, the JSON files, sprite folders) resolve correctly.
Set-Location -Path $PSScriptRoot

Write-Host "==> Syncing JSON from living_dex.xlsx..." -ForegroundColor Cyan
python .\sync_from_xlsx.py living_dex.xlsx .
if ($LASTEXITCODE -ne 0) {
    Write-Host "sync_from_xlsx.py failed. Stopping." -ForegroundColor Red
    exit 1
}

Write-Host "==> Rebuilding living_dex_viewer.html..." -ForegroundColor Cyan
python .\build_html2.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "build_html2.py failed. Stopping." -ForegroundColor Red
    exit 1
}

Write-Host "==> Done. living_dex_viewer.html is up to date." -ForegroundColor Green
