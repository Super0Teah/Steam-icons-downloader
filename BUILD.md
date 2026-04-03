# Building Steam Icon Downloader

This guide explains how to build the standalone executables from source.

## Prerequisites

1. Install Python 3.8+ from [python.org](https://python.org)
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Building Executables

### GUI Version (Recommended)

```bash
python build.py
```
# Ass GUI TBH
This creates:
- `dist/SteamIconDownloaderGUI.exe` - GUI version with user interface
- `dist/SteamIconDownloader.exe` - Console version

### Manual Build

If you prefer to build manually:

```bash
# GUI Version
pyinstaller --onefile --windowed --name SteamIconDownloaderGUI \
  --add-data "steam_icon_downloader;steam_icon_downloader" \
  --hidden-import undetected_chromedriver \
  --hidden-import selenium \
  --hidden-import pyautogui \
  --hidden-import tkinter \
  gui_main.py

# Console Version
pyinstaller --onefile --name SteamIconDownloader \
  --add-data "steam_icon_downloader;steam_icon_downloader" \
  --hidden-import undetected_chromedriver \
  --hidden-import selenium \
  --hidden-import pyautogui \
  main.py
```

## Output

Executables will be created in the `dist/` folder