$ErrorActionPreference='Stop'
Set-Location -LiteralPath 'C:\Users\jahid\OneDrive\Desktop\Cricket Scrorecard'
Remove-Item -LiteralPath _pack_static -Recurse -Force -ErrorAction SilentlyContinue
if (-not (Test-Path -Path _pack_static)) { New-Item -ItemType Directory -Path _pack_static | Out-Null }
robocopy . _pack_static *.html *.css *.js *.json /S /NFL /NDL /NJH /NJS /nc /ns /np | Out-Null
if (Test-Path css) { robocopy css _pack_static\css /E /NFL /NDL /NJH /NJS /nc /ns /np | Out-Null }
if (Test-Path js) { robocopy js _pack_static\js /E /NFL /NDL /NJH /NJS /nc /ns /np | Out-Null }
pyinstaller --noconfirm --onefile --windowed --add-data "_pack_static:_pack_static" controller.py
$rc = $LASTEXITCODE
Remove-Item -LiteralPath _pack_static -Recurse -Force -ErrorAction SilentlyContinue
exit $rc
