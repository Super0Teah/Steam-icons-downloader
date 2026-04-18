# Building Steam Icon Downloader

## Prerequisites

1. **Python 3.10+** — [python.org](https://python.org)
2. Install all dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Build

```bash
python build.py
```

This produces `dist/SteamIconDownloader.exe` — a fully self-contained GUI executable. No Python installation or extra setup required on the target machine.

## Manual Build (PyInstaller)

```bash
pyinstaller --onefile --windowed \
  --name SteamIconDownloader \
  --add-data "steam_icon_downloader;steam_icon_downloader" \
  --hidden-import selenium \
  --hidden-import webdriver_manager \
  --hidden-import webdriver_manager.chrome \
  --hidden-import webdriver_manager.microsoft \
  --hidden-import customtkinter \
  --collect-all customtkinter \
  gui_main.py
```

> **Note:** `--collect-all customtkinter` is required because CustomTkinter ships with data assets (images, themes) that PyInstaller won't discover on its own.

## Output

- `dist/SteamIconDownloader.exe` — the standalone GUI app

## Notes

- The first time the executable runs on a new machine it will automatically download the correct WebDriver for the detected browser via `webdriver-manager`. An internet connection is required for this one-time step.
- Subsequent runs are instant — the driver is cached locally.