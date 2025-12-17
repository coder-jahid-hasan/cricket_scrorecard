<#
  run_all.ps1
  Helper script to start the controller and a simple HTTP server to serve the overlay files.

  Usage: Right-click and "Run with PowerShell", or run from PowerShell:
    .\run_all.ps1
#>

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptDir

$controllerExeFolder = Join-Path $scriptDir "dist\controller\controller.exe"
$controllerExeRoot = Join-Path $scriptDir "dist\controller.exe"

# Prefer folder-based dist where static files sit next to the exe.
if (Test-Path $controllerExeFolder) {
  $controllerExe = $controllerExeFolder
} elseif (Test-Path $controllerExeRoot) {
  $controllerExe = $controllerExeRoot
} else {
  $controllerExe = $null
}

if ($controllerExe) {
  Write-Host "Starting controller executable: $controllerExe"
  Start-Process -FilePath $controllerExe -WindowStyle Normal
} else {
  Write-Host "Controller executable not found in dist." -ForegroundColor Yellow
  Write-Host "Attempting to start the Python controller (fallback)." -ForegroundColor Yellow
  Write-Host "If this fails, build the exe with: pyinstaller --onefile --windowed controller.py" -ForegroundColor Yellow
  Start-Process -FilePath "python" -ArgumentList '.\controller.py' -WindowStyle Normal
}

Write-Host "Controller started."
Write-Host "The controller application also includes the HTTP server for overlays."
Write-Host "- Controller window should be visible." 
Write-Host "- Overlays are available at http://localhost:8765 (e.g., http://localhost:8765/match_intro.html)"

  # If packaging was done with the folder-based dist (no --onefile), ensure static files
  # are copied into the dist folder so the embedded HTTP server can serve them.
  function Copy-StaticToDist {
    $dest = Join-Path $scriptDir "dist\controller"
    if (-not (Test-Path $dest)) { return }
    Write-Host "Copying static overlay files to: $dest"
    try {
      # Copy top-level static asset files
      Get-ChildItem -Path $scriptDir -Include *.html,*.css,*.js,*.json -File | ForEach-Object {
        Copy-Item -Path $_.FullName -Destination $dest -Force
      }
      # Copy css and js directories if present
      foreach ($d in @('css','js')) {
        $src = Join-Path $scriptDir $d
        if (Test-Path $src) {
          $tgt = Join-Path $dest $d
          Copy-Item -Path $src -Destination $tgt -Recurse -Force -ErrorAction SilentlyContinue
        }
      }
      Write-Host "Static files copied to dist." -ForegroundColor Green
    } catch {
      Write-Host "Failed to copy static files: $_" -ForegroundColor Yellow
    }
  }

  # Attempt to copy static files if a folder-based dist exists (helpful after builds)
  Copy-StaticToDist
