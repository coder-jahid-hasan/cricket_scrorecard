# Build & Run Notes

## Quick Start

### Development (recommended)
```powershell
python .\controller.py
```
This starts the Tkinter app with HTTP server on `localhost:8765` serving overlay files.

### Packaged Executable
```powershell
cd dist\controller
.\controller.exe
```

## Building the Executable

Run the build script from the project root:
```powershell
.\build_folder.ps1
```

This does the following:
1. Runs `PyInstaller` to package `controller.py` into `dist\controller\`
2. Copies overlay HTML files (`overlay.html`, `match_intro.html`, `player_card.html`, `full_squads.html`)
3. Copies `match_data.json` (the canonical state file)
4. Copies `css/` and `js/` directories
5. Verifies files are present

## How It Works

- **controller.py**: Main Tkinter application with embedded:
  - HTTP server on port `8765` (serves overlay HTML/CSS/JS)
  - WebSocket server on port `8766` (broadcasts state changes)
  
- **Overlay Pages**: Static HTML/CSS/JS served from the same directory as the exe
  - `overlay.html` — main scorecard display
  - `match_intro.html` — match introduction
  - `player_card.html` — player details
  - `full_squads.html` — team rosters

- **State Persistence**: All match state stored in `match_data.json`
  - Overlays poll this file at 1-second intervals
  - Tkinter UI reads/writes state and calls `update_ui()`

## Troubleshooting

### Exe doesn't serve overlays
- Ensure `build_folder.ps1` ran successfully and files exist in `dist\controller\`
- Check the HTTP log: `dist\controller\controller_http.log`
- If using OBS, refresh the browser source

### Port already in use
- The HTTP server uses port `8765`. If something else is using it:
  - Change `PORT = 8765` in `controller.py` line ~107
  - Or stop the conflicting process: `Get-Process | Where-Object {$_.Port -eq 8765}`

### State not persisting
- Ensure `match_data.json` is writable and in the correct location
- Check file permissions on the directory containing the exe

## Architecture Notes

- **Folder Build (Recommended)**: Static files copied next to exe — simple and reliable
- **Onefile Build**: Would require `--add-data` to bundle static files (not currently used)
- **HTTP Server Path**: Automatically detects exe directory for folder builds
- **Logging**: HTTP requests logged to `controller_http.log` in the serve directory
