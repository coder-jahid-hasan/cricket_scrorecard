<!-- Copilot/AI instructions for the Cricket Scorecard project -->
# Copilot Instructions — Cricket Scorecard

Purpose: give AI coding agents the minimum, concrete knowledge to be productive in this repo.

- Project type: local desktop controller (Tkinter) + static overlay pages. The controller manages match state and serves overlay HTML/CSS/JS.

Key files
- `controller.py`: main Tkinter app + two servers: HTTP (serves overlay files) on port `8765` and WebSocket server on port `8766`. UI actions mutate the single `state` dict and call `update_ui()`.
- `state_manager.py`: canonical state persistence. `MATCH_FILE` = `match_data.json`. `default_state()` defines the expected state shape. `load_state()` merges top-level keys with defaults; nested defaults are not merged recursively.
- `ui_builder.py`: constructs the Tk UI and implements `update_ui()` patterns. Note: `update_ui()` calls `self.controller.save_state()` (writes `match_data.json`) on every refresh.
- `ui_components.py`: small modal dialogs used by the controller (wicket, extras, etc.).
- `overlay.html`, `overlay.js`, `player_card.html`, `match_intro.html`, `full_squads.html`, etc.: overlay clients (served by the HTTP server). `overlay.js` currently polls `/match_data.json` (see `setInterval(fetchData, 1000)`).
- `run_all.ps1`: helper to start the app; prefers a built `dist\controller.exe`. Build with `pyinstaller --onefile --windowed controller.py`.

Runtime & dev commands (Windows PowerShell)
- Quick start (recommended):
```powershell
cd 'C:\Users\jahid\OneDrive\Desktop\Cricket Scrorecard'
.\run_all.ps1
```
- Manual (if you don't want the PowerShell helper):
```powershell
# start the controller
python .\controller.py
# in another terminal serve overlay files
<!-- Copilot/AI instructions for the Cricket Scorecard project -->
# Copilot Instructions — Cricket Scorecard

Purpose: give AI coding agents the minimum, concrete knowledge to be productive in this repo.

- Project shape: a local Tkinter controller (`controller.py`) that manages a single, authoritative `state` dict and serves static overlay pages (HTML/CSS/JS) via an embedded HTTP server. Overlays currently poll the on-disk `match_data.json` for updates.

Key files & quick notes
- `controller.py`: Tk UI + two network endpoints — HTTP static files (default port `8765`) and a WebSocket server (default port `8766`). UI handlers mutate `self.state` and call `update_ui()` which persists and broadcasts.
- `state_manager.py`: single source of truth for persistence. `MATCH_FILE` is `match_data.json`. `default_state()` defines the expected keys. Important: `load_state()` only merges top-level keys with defaults (nested keys are replaced).
- `ui_builder.py` / `ui_components.py`: build the Tk UI. `UIBuilder.update_ui()` calls `self.controller.save_state()` on each refresh — batch state changes to avoid redundant file writes.
- Overlay assets: `overlay.html`, `overlay.js`, `player_card.html`, `match_intro.html`, `full_squads.*`, etc. These are static and served directly by the HTTP server (no build step).
- `run_all.ps1`: convenience script that prefers `dist\\controller.exe` if present. Build the exe with: `pyinstaller --onefile --windowed controller.py`.

Runtime & dev commands
- Dev run (two terminals):
```powershell
python .\controller.py
python -m http.server 8765
```
- Quick start (powershell):
```powershell
cd "C:\Users\jahid\OneDrive\Desktop\Cricket Scrorecard"
.\run_all.ps1
```
- Tests: there is `test_persistence.py` — run with `pytest test_persistence.py`.

Project-specific conventions & gotchas
- Authoritative file: `match_data.json` (root). Overlays fetch it with a cache-busting query (`?t=`). Keep writes atomic and infrequent.
- State merging: if you add nested config keys, update `state_manager.default_state()`; otherwise `load_state()` will replace nested structures.
- `controller._history` holds snapshots for undo — prefer using controller methods that push history correctly rather than mutating `_history` directly.
- Player identity: `bowling_card` keys are player names (strings). `controller.rename_player()` also rewrites these keys — changing player ID patterns requires careful updates.

Networking / async caveat
- `broadcast_to_clients()` currently calls `asyncio.run(client.send(...))` inside a loop; that spins up a fresh event loop per send. Overlays rely on polling, so WebSocket changes should be made consciously (consider reworking to a single running loop and `asyncio.gather`).

Examples (copyable)
- Toggle match intro overlay:
```python
controller.state['match_intro_visible'] = True
controller.update_ui()
```
- Trigger a WebSocket broadcast:
```python
controller.broadcast_to_clients({"type": "custom_event", "payload": {"foo": "bar"}})
```
- Where overlays poll: see `overlay.js` -> `fetch('/match_data.json?t=' + Date.now())` and `setInterval(fetchData, 1000)`.

Where to edit overlays quickly
- Static overlays live in the repo root; edit `*.html`, `*.css`, `*.js` and refresh the browser/OBS source. No bundling step.

If you need more depth (e.g., a guided patch to migrate polling → WebSockets or add a new nested default), say which area to expand and I'll iterate.
