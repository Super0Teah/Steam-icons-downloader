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

    add_data = f"{project_root}/steam_icon_downloader{os.pathsep}steam_icon_downloader"

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        f"--name={name}",
        f"--add-data={add_data}",
        "--hidden-import=selenium",
        "--hidden-import=selenium.webdriver",
        "--hidden-import=selenium.webdriver.common",
        "--hidden-import=selenium.webdriver.support",
        "--hidden-import=webdriver_manager",
        "--hidden-import=webdriver_manager.chrome",
        "--hidden-import=webdriver_manager.microsoft",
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

    # Build the CLI entrypoint `main.py` as a console application
    ok = build_executable("main.py", "SteamIconDownloader", windowed=False)

    if ok:
        print("\nAll done! Executable is in dist/")
    else:
        print("\nBuild failed.")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())