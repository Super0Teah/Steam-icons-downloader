import os
import re
import time
import subprocess
import urllib.request
import zipfile
import json
import random
from typing import Optional, Tuple

import pyautogui
import pygetwindow as gw
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from .config import Config


class SteamIconDownloader:
    def __init__(self, config: Config):
        self.config = config
        self.steam_path = config.get('steam_path')
        self.browser_binary = config.get('browser_binary')
        self.output_dir = os.path.join(self.steam_path, "steam", "games") if self.steam_path else "steam_icons"
        
        os.makedirs(self.output_dir, exist_ok=True)
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.4
    
    def kill_brave(self):
        """Kill Brave browser"""
        subprocess.run(["taskkill", "/F", "/IM", "brave.exe"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(2)
    
    def get_browser_version(self) -> str:
        """Get browser version (Chrome or Brave)"""
        try:
            output = subprocess.check_output(
                f'wmic datafile where name="{self.browser_binary.replace(chr(92), chr(92)*2)}" get Version /value',
                shell=True
            ).decode()
            version = re.search(r"Version=([\d.]+)", output).group(1)
            return version
        except:
            return "1.0.0"
    
    def get_chromedriver(self, version: str) -> str:
        """Download matching ChromeDriver"""
        major = version.split(".")[0]
        dest_dir = os.path.join(os.environ["TEMP"], f"chromedriver_{major}")
        driver_path = os.path.join(dest_dir, "chromedriver.exe")
        
        if os.path.exists(driver_path):
            print("  ChromeDriver cached")
            return driver_path
        
        os.makedirs(dest_dir, exist_ok=True)
        
        url = "https://googlechromelabs.github.io/chrome-for-testing/known-good-versions-with-downloads.json"
        print("  Fetching ChromeDriver...")
        with urllib.request.urlopen(url) as r:
            data = json.load(r)
        
        match_url = None
        for entry in reversed(data["versions"]):
            if entry["version"].startswith(f"{major}."):
                for dl in entry.get("downloads", {}).get("chromedriver", []):
                    if dl["platform"] == "win64":
                        match_url = dl["url"]
                        break
            if match_url:
                break
        
        if not match_url:
            raise RuntimeError(f"No ChromeDriver for version {version}")
        
        zip_path = os.path.join(dest_dir, "chromedriver.zip")
        print("  Downloading ChromeDriver...")
        urllib.request.urlretrieve(match_url, zip_path)
        
        with zipfile.ZipFile(zip_path, "r") as z:
            for member in z.namelist():
                if member.endswith("chromedriver.exe"):
                    with z.open(member) as src, open(driver_path, "wb") as dst:
                        dst.write(src.read())
                    break
        
        return driver_path
    
    def get_libraries(self) -> list:
        """Get Steam library paths"""
        libs = [os.path.join(self.steam_path, "steamapps")]
        lib_file = os.path.join(self.steam_path, "steamapps", "libraryfolders.vdf")
        
        try:
            if os.path.exists(lib_file):
                with open(lib_file, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                for path in re.findall(r'"path"\s+"(.+?)"', content):
                    steamapps = os.path.join(path.replace("\\\\", "\\"), "steamapps")
                    if os.path.exists(steamapps):
                        libs.append(steamapps)
        except Exception as e:
            print(f"Warning: Error reading Steam libraries: {e}")
        
        return list(set(libs))
    
    def get_appids(self) -> list:
        """Get all Steam app IDs"""
        appids = []
        for lib in self.get_libraries():
            try:
                for file in os.listdir(lib):
                    if file.startswith("appmanifest_") and file.endswith(".acf"):
                        appid = file[len("appmanifest_"):-len(".acf")]
                        appids.append(appid)
            except:
                pass
        return list(set(appids))
    
    def find_and_click_icon(self, driver: uc.Chrome) -> Tuple[bool, Optional[str]]:
        """Find clienticon URL"""
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1.2)
        
        for i in range(80):
            try:
                # Look for the specific clienticon row
                rows = driver.find_elements(By.CSS_SELECTOR, "tr")
                for row in rows:
                    cells = row.find_elements(By.TAG_NAME, "td")
                    for cell in cells:
                        if cell.text.strip().lower() == "clienticon":
                            # Found the clienticon label, now get the link in the same row
                            links = row.find_elements(By.TAG_NAME, "a")
                            if links:
                                href = links[0].get_attribute("href")
                                # Make sure it's actually an icon URL
                                if href and href.endswith('.ico'):
                                    print(f"  Found clienticon: {href}")
                                    return True, href
                
                # If we can't find the specific row, try a more targeted search
                # Look for table cells containing "clienticon" and then find links nearby
                clienticon_cells = driver.find_elements(By.XPATH, "//td[contains(text(), 'clienticon')]")
                for cell in clienticon_cells:
                    # Get the parent row
                    row = cell.find_element(By.XPATH, "..")
                    links = row.find_elements(By.TAG_NAME, "a")
                    for link in links:
                        href = link.get_attribute("href")
                        if href and href.endswith('.ico'):
                            print(f"  Found clienticon (xpath): {href}")
                            return True, href
            
            except Exception as e:
                print(f"  Warning during search: {e}")
            
            current_scroll = driver.execute_script("return window.scrollY;")
            max_scroll = driver.execute_script("return document.body.scrollHeight - window.innerHeight;")
            
            if current_scroll >= max_scroll:
                break
            
            driver.execute_script("window.scrollBy(0, 300);")
            time.sleep(random.uniform(0.4, 0.8))
        
        print("  No clienticon found on page")
        return False, None
    
    def process_app(self, driver: uc.Chrome, appid: str) -> str:
        """Download icon for app"""
        try:
            driver.get(f"https://steamdb.info/app/{appid}/info/")
            WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "table")))
            time.sleep(random.uniform(2.5, 4.0))
            
            found, icon_url = self.find_and_click_icon(driver)
            
            if not found or not icon_url:
                return f"Fail {appid} - icon not found"
            
            # Extract filename from URL instead of using appid.ico
            filename = icon_url.split('/')[-1]
            dest_file = os.path.join(self.output_dir, filename)
            
            if os.path.exists(dest_file):
                return f"Skip {appid}"
            
            # Debug: show what URL we're downloading
            print(f"  URL: {icon_url[:60]}...")
            
            # Download and save with original filename
            urllib.request.urlretrieve(icon_url, dest_file)
            
            # Verify file was created
            if os.path.exists(dest_file):
                return f"OK   {appid}"
            else:
                return f"Err  {appid} - file not saved"
            
            time.sleep(30)
        
        except Exception as e:
            return f"Err  {appid}: {e}"
    
    def run(self) -> None:
        """Main execution"""
        if not self.steam_path:
            print("ERROR: Steam installation not found")
            return
        
        if not self.browser_binary:
            print("ERROR: Chrome/Brave browser not found")
            return
        
        print("Starting Steam icon downloader...\n")
        self.kill_brave()
        
        appids = self.get_appids()
        print(f"Found {len(appids)} games across all Steam libraries\n")
        
        if not appids:
            print("ERROR: No games found!")
            return
        
        browser_version = self.get_browser_version()
        driver_path = self.get_chromedriver(browser_version)
        
        options = uc.ChromeOptions()
        options.add_argument("--no-first-run")
        options.add_argument("--disable-extensions")
        options.add_argument("--window-position=0,0")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-dev-shm-usage")
        
        # Add Brave profile settings if using Brave
        if "brave" in self.browser_binary.lower():
            brave_userdata = r"C:\Users\Jeremi\AppData\Local\BraveSoftware\Brave-Browser\User Data"
            options.add_argument(f"--user-data-dir={brave_userdata}")
            options.add_argument("--profile-directory=Default")
        
        print("Initializing browser...")
        try:
            driver = uc.Chrome(options=options, browser_executable_path=self.browser_binary, driver_executable_path=driver_path)
        except Exception as e:
            print(f"ERROR: Failed to create browser driver: {e}")
            import traceback
            traceback.print_exc()
            return
        
        time.sleep(2)
        
        try:
            for i, appid in enumerate(appids, 1):
                print(f"[{i}/{len(appids)}]", end=" ")
                self.process_app(driver, appid)
        except Exception as e:
            print(f"ERROR during processing: {e}")
            import traceback
            traceback.print_exc()
        finally:
            print("Closing browser...")
            driver.quit()
        
        print("\nComplete!")
