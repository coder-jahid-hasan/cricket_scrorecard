# Build folder-based distribution (more reliable for static files)
# Usage: run from project root in PowerShell
$ErrorActionPreference = 'Continue'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptDir

Write-Host "Running PyInstaller (folder build) for controller.py"
python -m PyInstaller --noconfirm --windowed controller.py
$rc = $LASTEXITCODE
if ($rc -ne 0) {
    Write-Host "PyInstaller failed with exit code $rc" -ForegroundColor Red
    exit $rc
}

$dest = Join-Path $scriptDir "dist\controller"
if (-not (Test-Path $dest)) {
    Write-Host "Expected dist\controller not found. Build may have failed." -ForegroundColor Yellow
    exit 1
}

Write-Host "`nCopying static overlay files to: $dest"

# Copy HTML template files
@('overlay.html', 'player_card.html') | ForEach-Object {
    if (Test-Path $_) {
        Copy-Item $_ "$dest\" -Force
        Write-Host "  [OK] Copied $_"
    }
}

# Copy JSON data file
if (Test-Path 'match_data.json') {
    Copy-Item 'match_data.json' "$dest\" -Force
    Write-Host "  [OK] Copied match_data.json"
}

# Copy CSS and JS directories (only overlay and player_card assets)
@('css', 'js') | ForEach-Object {
    if (Test-Path $_) {
        Copy-Item $_ "$dest\" -Recurse -Force
        Write-Host "  [OK] Copied $_ directory"
    }
}

Write-Host "`nBuild complete! Files ready at: $dest"
Write-Host "To run: cd $dest; .\controller.exe"
exit 0
