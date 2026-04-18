import json
import platform
import shutil
from pathlib import Path
from typing import Optional


STEAM_PATHS = {
    "Windows": [
        Path(r"C:\Program Files (x86)\Steam"),
        Path(r"C:\Program Files\Steam"),
    ],
    "Linux": [
        Path.home() / ".steam" / "steam",
        Path.home() / ".local" / "share" / "Steam",
    ],
    "Darwin": [
        Path.home() / "Library" / "Application Support" / "Steam",
    ],
}

BROWSER_REGISTRY = {
    "Windows": {
        "chrome": [
            Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
            Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe",
        ],
        "brave": [
            Path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"),
            Path(r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe"),
            Path.home() / "AppData/Local/BraveSoftware/Brave-Browser/Application/brave.exe",
        ],
        "edge": [
            Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
            Path.home() / "AppData/Local/Microsoft/Edge/Application/msedge.exe",
        ],
        "opera": [
            Path.home() / "AppData/Local/Programs/Opera/launcher.exe",
            Path.home() / "AppData/Local/Programs/Opera/opera.exe",
            Path(r"C:\Program Files\Opera\launcher.exe"),
            Path(r"C:\Program Files\Opera\opera.exe"),
        ],
        "opera_gx": [
            Path.home() / "AppData/Local/Programs/Opera GX/launcher.exe",
            Path.home() / "AppData/Local/Programs/Opera GX/opera.exe",
        ],
        "vivaldi": [
            Path.home() / "AppData/Local/Vivaldi/Application/vivaldi.exe",
            Path(r"C:\Program Files\Vivaldi\Application\vivaldi.exe"),
        ],
        "thorium": [
            Path.home() / "AppData/Local/Thorium/Application/thorium.exe",
            Path(r"C:\Program Files\Thorium\Application\thorium.exe"),
        ],
        "chromium": [
            Path(r"C:\Program Files\Chromium\Application\chrome.exe"),
            Path.home() / "AppData/Local/Chromium/Application/chrome.exe",
        ],
        "yandex": [
            Path.home() / "AppData/Local/Yandex/YandexBrowser/Application/browser.exe",
            Path(r"C:\Program Files\Yandex\YandexBrowser\Application\browser.exe"),
        ],
    },
    "Linux": {
        "chrome": ["google-chrome", "google-chrome-stable"],
        "chromium": ["chromium", "chromium-browser"],
        "brave": ["brave-browser", "brave"],
        "edge": ["microsoft-edge", "microsoft-edge-stable"],
        "opera": ["opera"],
        "vivaldi": ["vivaldi", "vivaldi-stable"],
        "thorium": ["thorium-browser"],
        "yandex": ["yandex-browser", "yandex-browser-beta"],
    },
    "Darwin": {
        "chrome": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"],
        "chromium": ["/Applications/Chromium.app/Contents/MacOS/Chromium"],
        "brave": ["/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"],
        "edge": ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"],
        "opera": ["/Applications/Opera.app/Contents/MacOS/Opera"],
        "opera_gx": ["/Applications/Opera GX.app/Contents/MacOS/Opera"],
        "vivaldi": ["/Applications/Vivaldi.app/Contents/MacOS/Vivaldi"],
        "thorium": ["/Applications/Thorium.app/Contents/MacOS/Thorium"],
        "yandex": ["/Applications/Yandex.app/Contents/MacOS/Yandex"],
    },
}

BROWSER_PRIORITY = ("chrome", "brave", "edge", "opera", "opera_gx", "vivaldi", "thorium", "chromium", "yandex")
EXCLUDED_BROWSERS: set[str] = {"brave"}

CONFIG_WARNINGS = {
    "steam_path": "Steam not found — set steam_path manually in config",
    "browser_binary": "No supported browser found — set browser_binary manually in config",
}


class Config:
    def __init__(self):
        self.platform = platform.system()
        self.config_file = Path.home() / ".steam-icon-downloader" / "config.json"
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.data: dict = {}
        self._load_or_create()

    def _detect_steam_path(self) -> Optional[str]:
        for candidate in STEAM_PATHS.get(self.platform, []):
            if candidate.exists():
                return str(candidate)
        return None

    def _detect_browser_binary(self) -> Optional[str]:
        platform_browsers = BROWSER_REGISTRY.get(self.platform, {})

        for browser_name in BROWSER_PRIORITY:
            if browser_name in EXCLUDED_BROWSERS:
                continue
            for candidate in platform_browsers.get(browser_name, []):
                candidate = str(candidate)
                resolved = shutil.which(candidate) if self.platform == "Linux" else candidate
                if resolved and Path(resolved).exists():
                    return resolved

        return None

    def _load_or_create(self) -> None:
        if self.config_file.exists():
            self.data = json.loads(self.config_file.read_text(encoding="utf-8"))

            browser = self.data.get("browser_binary", "")
            browser_name = next(
                (b for b in BROWSER_PRIORITY if b in browser.lower()),
                None,
            )
            if browser_name in EXCLUDED_BROWSERS:
                self.data["browser_binary"] = self._detect_browser_binary() or ""
                self._save()
            return

        steam = self._detect_steam_path()
        browser = self._detect_browser_binary()

        self.data = {
            "steam_path": steam or "",
            "browser_binary": browser or "",
            "output_dir": "steam_icons",
        }
        self._save()
        self._warn_missing(steam=steam, browser=browser)

    def _warn_missing(self, steam: Optional[str], browser: Optional[str]) -> None:
        missing = []
        if not steam:
            missing.append(CONFIG_WARNINGS["steam_path"])
        if not browser:
            missing.append(CONFIG_WARNINGS["browser_binary"])

        if missing:
            print(f"\nConfig created at {self.config_file}")
            for warning in missing:
                print(f"  WARNING: {warning}")

    def _save(self) -> None:
        self.config_file.write_text(
            json.dumps(self.data, indent=2),
            encoding="utf-8",
        )

    def get(self, key: str, default=None):
        return self.data.get(key, default)

    def set(self, key: str, value) -> None:
        self.data[key] = value
        self._save()
