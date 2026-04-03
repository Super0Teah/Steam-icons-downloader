# Steam Icon Downloader

Automated tool to download Steam game icons from SteamDB.

## Features

Automatically finds Steam installation and browser
Works on Windows (I don't know if it works on linux yet because i haven't tested)
It is supposed to adapt to any PC without manual setup
Skips already downloaded icons

## Quick Start

### Option 1: GUI Version (Recommended)

Download `SteamIconDownloaderGUI.exe` and double-click to run. Features a user-friendly interface showing:
- Real-time progress with progress bar
- Current game being processed
- Live statistics (downloaded, skipped, errors)
- Detailed activity log
- Start/Stop controls

### Option 2: Console Version

Download `SteamIconDownloader.exe` for command-line usage with text output.

### Option 3: From Source

```bash
# Clone repository
git clone https://github.com/yourusername/steam-icon-downloader.git
cd steam-icon-downloader

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

## Building Standalone Executable

See [BUILD.md](BUILD.md) for detailed build instructions.

### Quick Build

```bash
pip install -r requirements.txt
python build.py
```

This creates both GUI and console executables in the `dist/` folder.

### Manual Build

```bash
# Install build dependencies
pip install -r requirements.txt

# Build executable
python build.py

# Or use PyInstaller directly
pyinstaller --onefile --name SteamIconDownloader main.py
```

The executable will be created in the `dist/` folder.

## Configuration

Configuration is automatically created at:
- Windows: `%USERPROFILE%\.steam-icon-downloader\config.json`


## Output

Icons are saved to your Steam games directory:
- Windows: `C:\Program Files (x86)\Steam\steam\games\`

## Requirements

- Windows 10+
- Internet connection
- Chrome or Brave browser installed (The way it's coded it's only compatible with an specific version of brave or chrome lmao i have to change that)

## Troubleshooting

**Browser not found** Install Chrome or Brave browser
Also ensure Steam is installed in default location because i didn't know any way of locating steam folder so i just used the default one
And run as administrator if saving to Program Files

## License

MIT License
