import os
import json
import platform
import subprocess
from pathlib import Path
from typing import Optional


class Config:
    def __init__(self):
        self.platform = platform.system()
        self.config_file = Path.home() / '.steam-icon-downloader' / 'config.json'
        self.config_file.parent.mkdir(exist_ok=True)
        self.load_or_create()
    
    def detect_steam_path(self) -> Optional[str]:
        """Auto-detect Steam installation path"""
        if self.platform == 'Windows':
            paths = [
                r"C:\Program Files (x86)\Steam",
                r"C:\Program Files\Steam",
            ]
        elif self.platform == 'Linux':
            home = Path.home()
            paths = [
                str(home / '.steam' / 'steam'),
                str(home / '.local' / 'share' / 'Steam'),
            ]
        elif self.platform == 'Darwin':
            home = Path.home()
            paths = [str(home / 'Library' / 'Application Support' / 'Steam')]
        else:
            return None
        
        for path in paths:
            if os.path.exists(path):
                return path
        return None
    
    def detect_browser_binary(self) -> Optional[str]:
        """Auto-detect browser binary (Chrome or Brave)"""
        if self.platform == 'Windows':
            # Try Chrome first (more reliable with undetected_chromedriver)
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            ]
            for path in chrome_paths:
                if os.path.exists(path):
                    return path
            
            # Fallback to Brave
            brave_paths = [
                r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
                r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
            ]
            for path in brave_paths:
                if os.path.exists(path):
                    return path
        elif self.platform == 'Linux':
            try:
                result = subprocess.run(['which', 'brave-browser'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    return result.stdout.strip()
            except:
                pass
        elif self.platform == 'Darwin':
            path = '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser'
            if os.path.exists(path):
                return path
        return None
    
    def load_or_create(self):
        """Load config or create with defaults"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                self.data = json.load(f)
        else:
            steam = self.detect_steam_path()
            browser = self.detect_browser_binary()
            
            self.data = {
                'steam_path': steam or '',
                'browser_binary': browser or '',
                'output_dir': 'steam_icons',
            }
            self.save()
            
            if not steam or not browser:
                print(f"\nConfig created at {self.config_file}")
                if not steam:
                    print("  WARNING: Steam not found - please configure steam_path manually")
                if not browser:
                    print("  WARNING: Chrome/Brave not found - please configure browser_binary manually")
    
    def save(self):
        """Save config to file"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2)
    
    def get(self, key: str, default=None):
        return self.data.get(key, default)
    
    def set(self, key: str, value):
        self.data[key] = value
        self.save()
