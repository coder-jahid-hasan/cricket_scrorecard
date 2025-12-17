Set-Location -LiteralPath 'C:\Users\jahid\OneDrive\Desktop\Cricket Scrorecard'
$p = Start-Process -FilePath '.\dist\controller.exe' -PassThru
Start-Sleep -Seconds 4
if ($p -and -not $p.HasExited) {
  Write-Output "Running: Id=$($p.Id) Name=$($p.ProcessName)"
  try { $p.Kill(); Write-Output "Killed process" } catch { Write-Output "Could not kill process" }
} else {
  Write-Output "Process exited or not started"
}
