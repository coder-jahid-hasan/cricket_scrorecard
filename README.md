# Cricket Scorecard — Quick Start (Windows)

Prerequisites
- Python 3.8+ installed and on PATH
- OBS Studio (for using the overlay)

Quick verification
Open PowerShell and run:

```powershell
python --version
python -c "import tkinter; print('tkinter OK')"
```

If you see `tkinter OK`, GUI support is present.

Run everything (controller + local HTTP server)
1. Open PowerShell and go to the project folder:

```powershell
cd 'C:\Users\jahid\OneDrive\Desktop\Cricket Scrorecard'
```

2. Run the helper script (starts the controller and a small HTTP server):

```powershell
.\run_all.ps1
```

3. In OBS, add a Browser Source and point it to:

```
http://localhost:8765/overlay.html
```

Notes
- If OBS allows loading local files, you can instead add `overlay.html` directly as a Local File Browser Source.
- The controller writes `match_data.json` in the same folder; the overlay polls it every 500ms.
- If you need the processes to run in the same terminal instead of opening windows, run the commands manually:

```powershell
# start controller in foreground
python .\controller.py
# in a separate terminal start server
python -m http.server 8765
```

Drag & Drop (optional)
- For drag-and-drop support in the controller (drag image files from Explorer into a team list), install `tkinterdnd2`:

```powershell
pip install tkinterdnd2
```

If `tkinterdnd2` is not installed, you can still add player images via the `Add Image` button in the GUI.
