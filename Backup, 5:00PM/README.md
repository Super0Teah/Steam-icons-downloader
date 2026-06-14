# Steam Icon Downloader

Automated tool to download Steam game icons from SteamDB, with a modern dark-mode GUI.

**Just for clarification this is MADE WITH AI**

## Features

- **Broad browser support** — auto-detects Chrome, Edge, Opera, Opera GX, Vivaldi, Thorium, Chromium, and Yandex. Choose manually from the GUI dropdown.
- **Cloudflare bypass** — automatically handles Turnstile challenges with randomized human-like delays.
- **Skip logic** — reads a local history cache on startup and skips games already downloaded, so resuming a run is instant.
- **Adaptive retry queue** — failed downloads are automatically re-queued up to 3 times before being marked as an error.
- **Live statistics** — real-time counters for Downloaded, Left, Retrying, and Errors shown directly in the GUI.
- **Pause / Resume** — pause the scraper mid-run without losing progress; the current game finishes before sleeping.
- **Graceful disconnect** — closing the browser window mid-run cleanly stops the session and re-enables the Start button.
- **Dark / Light theme** — toggle with a single switch; defaults to dark.
- **Cross-platform** — Windows, Linux, and macOS paths are all handled. (In theory)

## Quick Start

### Option 1: Pre-built Executable (Windows)

Download `SteamIconDownloader.exe` from the [Releases](../../releases) page and double-click to run.

### Option 2: From Source

```bash
# Clone the repository
git clone https://github.com/super0teah/steam-icons-downloader.git
cd steam-icon-downloader

# Install dependencies
pip install -r requirements.txt

# Launch GUI
python gui_main.py
```

## Building the Executable

See [BUILD.md](BUILD.md) for full instructions.

```bash
pip install -r requirements.txt
python build.py
# → dist/SteamIconDownloader.exe
```

## Configuration

Config is created automatically on first run at:

- **Windows:** `%USERPROFILE%\.steam-icon-downloader\config.json`
- **Linux / macOS:** `~/.steam-icon-downloader/config.json`

You can edit it manually to override `steam_path` or `browser_binary` if auto-detection misses your setup.

## Output

Icons are saved directly to your Steam games icon folder:

- **Windows:** `C:\Program Files (x86)\Steam\steam\games\`

## Requirements

- Python 3.10+
- A Chromium-based browser (Chrome, Edge, Opera, etc.)
- Internet connection

## Troubleshooting

| Problem | Fix |
|---|---|
| Browser not found | Select a specific browser from the dropdown or check that it's installed |
| Steam not found | Edit `steam_path` in `config.json` manually |
| WebDriver error | The app downloads drivers automatically; make sure you're online on first run |
| Icons saving to wrong folder | Run the executable as Administrator if Steam is installed in Program Files |

## License

MIT License
