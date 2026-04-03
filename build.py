#!/usr/bin/env python3
"""
Build script for creating standalone Steam Icon Downloader executables
"""

import os
import sys
import subprocess
from pathlib import Path

def build_executable(entry_point, name, description):
    """Build standalone executable using PyInstaller"""

    project_root = Path(__file__).parent
    os.chdir(project_root)

    print(f"Building {description}...")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile", 
        "--windowed",  
        f"--name", name,
        "--add-data", f"{project_root}/steam_icon_downloader;steam_icon_downloader",  
        "--hidden-import", "undetected_chromedriver",
        "--hidden-import", "selenium",
        "--hidden-import", "selenium.webdriver",
        "--hidden-import", "selenium.webdriver.common",
        "--hidden-import", "selenium.webdriver.support",
        "--hidden-import", "pyautogui",
        "--hidden-import", "pygetwindow",
        "--hidden-import", "tkinter",
        "--hidden-import", "tkinter.ttk",
        entry_point
    ]

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"{description} build completed successfully!")
        exe_path = project_root / "dist" / f"{name}.exe"
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024*1024)
            print(f"✓ Executable created: dist/{name}.exe ({size_mb:.1f} MB)")
        else:
            print("✗ Executable not found")

    except subprocess.CalledProcessError as e:
        print(f"{description} build failed: {e}")
        print(f"STDOUT: {e.stdout}")
        print(f"STDERR: {e.stderr}")
        return False

    return True

def main():
    print("Building Steam Icon Downloader executables...\n")

    gui_success = build_executable(
        "gui_main.py",
        "SteamIconDownloaderGUI",
        "Steam Icon Downloader (GUI)"
    )

    console_success = build_executable(
        "main.py",
        "SteamIconDownloader",
        "Steam Icon Downloader (Console)"
    )

    if gui_success and console_success:
        print("All builds completed successfully!")
        print("Executables created in dist/ folder:")
        print("  - SteamIconDownloaderGUI.exe (with user interface)")
        print("  - SteamIconDownloader.exe (console version)")
    else:
        print("\n✗ Some builds failed")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())