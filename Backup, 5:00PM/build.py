#!/usr/bin/env python3
"""
Build script for creating the Steam Icon Downloader GUI executable.
"""

import os
import sys
import subprocess
from pathlib import Path


def build_executable(entry_point, name, windowed=True):
    project_root = Path(__file__).parent
    os.chdir(project_root)

    print(f"Building {name}...")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        f"--name={name}",
        f"--add-data={project_root}/steam_icon_downloader;steam_icon_downloader",
        "--hidden-import=selenium",
        "--hidden-import=selenium.webdriver",
        "--hidden-import=selenium.webdriver.common",
        "--hidden-import=selenium.webdriver.support",
        "--hidden-import=webdriver_manager",
        "--hidden-import=webdriver_manager.chrome",
        "--hidden-import=webdriver_manager.microsoft",
        "--hidden-import=flask",
        "--hidden-import=flask_socketio",
        "--hidden-import=socketio",
        "--hidden-import=engineio",
        "--hidden-import=webview",
        "--hidden-import=bottle",
        "--collect-all=flask",
        "--collect-all=flask_socketio",
    ]

    if windowed:
        cmd.append("--windowed")

    cmd.append(entry_point)

    try:
        subprocess.run(cmd, check=True)
        print(f"\n✓ Build complete!")
        exe = project_root / "dist" / f"{name}.exe"
        if exe.exists():
            size_mb = exe.stat().st_size / (1024 * 1024)
            print(f"  dist/{name}.exe  ({size_mb:.1f} MB)")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Build failed: {e}")
        return False

    return True


def main():
    print("Steam Icon Downloader — Build Script\n")

    ok = build_executable("gui_main.py", "SteamIconDownloader", windowed=True)

    if ok:
        print("\nAll done! Executable is in dist/")
    else:
        print("\nBuild failed.")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())