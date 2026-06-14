import os
import re
import time
import random
import platform
import subprocess
import shutil
import urllib.request
from pathlib import Path
from typing import Optional

from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException

from .config import Config, BROWSER_REGISTRY, EXCLUDED_BROWSERS


STEALTH_ARGS = [
    "--no-first-run",
    "--disable-extensions",
    "--no-sandbox",
    "--disable-gpu",
    "--disable-dev-shm-usage",
    "--disable-blink-features=AutomationControlled",
    "--disable-infobars",
    "--disable-popup-blocking",
    "--window-position=0,0",
    "--window-size=1920,1080",
    "--lang=en-US,en;q=0.9",
]

HUMAN_DELAYS = {
    "page_load": (2.5, 4.5),
    "scroll": (0.3, 0.8),
    "between_apps": (1.5, 3.5),
}


class BrowserNotFoundError(Exception):
    pass


class SteamIconDownloader:
    def __init__(self, config: Config):
        self.config = config
        self.steam_path = config.get("steam_path")
        self.browser_binary = config.get("browser_binary")
        self.platform = platform.system()
        self.output_dir = (
            Path(self.steam_path) / "steam" / "games"
            if self.steam_path
            else Path("steam_icons")
        )
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.history_file = self.output_dir / "steam_icon_downloader_history.txt"
        self.downloaded_appids = set()
        if self.history_file.exists():
            self.downloaded_appids = set(self.history_file.read_text("utf-8").splitlines())

        self.paused = False
        self.stop_requested = False
        self.stats_callback = None

    def _active_browser_name(self) -> Optional[str]:
        if not self.browser_binary:
            return None
        lower_bin = self.browser_binary.lower()
        for name in ("thorium", "vivaldi", "opera", "brave", "edge", "yandex", "chromium", "chrome"):
            if name in lower_bin:
                return name
        return "chrome"

    def get_browser_path(self, browser_name: str) -> Optional[str]:
        sys_os = platform.system()
        paths = BROWSER_REGISTRY.get(sys_os, {}).get(browser_name, [])
        for path in paths:
            if os.path.exists(path):
                return str(path)
        return None

    def detect_browser_binary(self) -> Optional[str]:
        platform_browsers = BROWSER_REGISTRY.get(self.platform, {})

        for browser_name in ("chrome", "brave", "edge", "opera", "opera_gx", "vivaldi", "thorium", "chromium", "yandex"):
            if browser_name in EXCLUDED_BROWSERS:
                continue
            for candidate in platform_browsers.get(browser_name, []):
                candidate = str(candidate)
                if self.platform == "Linux":
                    resolved = shutil.which(candidate)
                    if resolved:
                        return resolved
                else:
                    if Path(candidate).exists():
                        return candidate

        return None

    def _kill_browser_process(self, process_name: str) -> None:
        if self.platform == "Windows":
            subprocess.run(
                ["taskkill", "/F", "/IM", process_name],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            subprocess.run(
                ["pkill", "-f", process_name],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        time.sleep(2)

    def kill_browser(self) -> None:
        process_map = {
            "brave": "brave.exe" if self.platform == "Windows" else "brave",
            "chrome": "chrome.exe" if self.platform == "Windows" else "google-chrome",
            "edge": "msedge.exe" if self.platform == "Windows" else "microsoft-edge",
            "opera": "opera.exe" if self.platform == "Windows" else "opera",
            "vivaldi": "vivaldi.exe" if self.platform == "Windows" else "vivaldi",
            "thorium": "thorium.exe" if self.platform == "Windows" else "thorium",
            "chromium": "chrome.exe" if self.platform == "Windows" else "chromium",
            "yandex": "browser.exe" if self.platform == "Windows" else "yandex-browser",
        }
        name = self._active_browser_name()
        if name and name in process_map:
            self._kill_browser_process(process_map[name])

    def _build_driver(self) -> webdriver.Remote:
        browser_name = self._active_browser_name()

        try:
            from webdriver_manager.chrome import ChromeDriverManager
            from webdriver_manager.microsoft import EdgeChromiumDriverManager
            from webdriver_manager.core.os_manager import ChromeType
            use_webdriver_manager = True
        except ImportError:
            use_webdriver_manager = False

        if browser_name == "edge":
            options = EdgeOptions()
            for arg in STEALTH_ARGS:
                options.add_argument(arg)
            options.add_argument("--inprivate")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            if self.browser_binary:
                options.binary_location = self.browser_binary

            if use_webdriver_manager:
                try:
                    edge_url = "https://msedgedriver.microsoft.com"
                    latest_url = f"{edge_url}/LATEST_RELEASE"
                    service = EdgeService(EdgeChromiumDriverManager(url=edge_url, latest_release_url=latest_url).install())
                    driver = webdriver.Edge(service=service, options=options)
                except Exception as e:
                    print(f"  Warning: webdriver-manager failed ({e}), relying on native Selenium Manager...")
                    driver = webdriver.Edge(options=options)
            else:
                driver = webdriver.Edge(options=options)

        else:
            options = ChromeOptions()
            for arg in STEALTH_ARGS:
                options.add_argument(arg)
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            if self.browser_binary:
                options.binary_location = self.browser_binary

            if use_webdriver_manager:
                try:
                    if browser_name == "brave":
                        service = ChromeService(ChromeDriverManager(chrome_type=ChromeType.BRAVE).install())
                    elif browser_name == "chromium":
                        service = ChromeService(ChromeDriverManager(chrome_type=ChromeType.CHROMIUM).install())
                    else:
                        service = ChromeService(ChromeDriverManager().install())
                    driver = webdriver.Chrome(service=service, options=options)
                except Exception as e:
                    print(f"  Warning: webdriver-manager failed ({e}), relying on native Selenium Manager...")
                    driver = webdriver.Chrome(options=options)
            else:
                driver = webdriver.Chrome(options=options)

        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        })

        return driver

    def get_libraries(self) -> list:
        base = Path(self.steam_path) / "steamapps"
        libs = {str(base)}
        lib_file = base / "libraryfolders.vdf"

        try:
            content = lib_file.read_text(encoding="utf-8", errors="ignore")
            for raw_path in re.findall(r'"path"\s+"(.+?)"', content):
                candidate = Path(raw_path.replace("\\\\", "\\")) / "steamapps"
                if candidate.exists():
                    libs.add(str(candidate))
        except Exception as e:
            print(f"Warning: Could not read Steam libraries: {e}")

        return list(libs)

    def get_appids(self) -> list:
        seen = set()
        for lib in self.get_libraries():
            try:
                for file_name in os.listdir(lib):
                    if file_name.startswith("appmanifest_") and file_name.endswith(".acf"):
                        appid = file_name[len("appmanifest_"):-len(".acf")]
                        seen.add(appid)
            except OSError:
                pass
        return list(seen)

    def _human_delay(self, category: str = "generic") -> None:
        low, high = HUMAN_DELAYS.get(category, (1.0, 2.0))
        time.sleep(random.uniform(low, high))

    def _handle_cloudflare(self, driver: webdriver.Remote) -> None:
        try:
            if "Just a moment" in driver.title or len(driver.find_elements(By.ID, "challenge-stage")) > 0:
                print("    [CF] Cloudflare detected, attempting to click Turnstile...")
                self._human_delay("page_load")
                self._human_delay()

                iframes = driver.find_elements(By.TAG_NAME, "iframe")
                for iframe in iframes:
                    src = iframe.get_attribute("src")
                    if src and "cloudflare" in src.lower():
                        driver.switch_to.frame(iframe)
                        self._human_delay()

                        try:
                            challenge = driver.find_elements(By.XPATH, "//*[@id='challenge-stage'] | //input[@type='checkbox']")
                            if challenge:
                                time.sleep(random.uniform(0.5, 1.2))
                                challenge[0].click()
                                time.sleep(random.uniform(0.3, 0.8))
                            else:
                                body = driver.find_element(By.TAG_NAME, "body")
                                body.click()
                        except Exception:
                            pass

                        driver.switch_to.default_content()
                        self._human_delay("page_load")
                        break
        except Exception:
            try:
                driver.switch_to.default_content()
            except Exception:
                pass

    def _random_scroll(self, driver: webdriver.Remote) -> None:
        amount = random.randint(200, 450)
        driver.execute_script(f"window.scrollBy(0, {amount});")
        self._human_delay("scroll")

    def find_icon_url(self, driver: webdriver.Remote) -> Optional[str]:
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1.2)

        for _ in range(80):
            try:
                rows = driver.find_elements(By.CSS_SELECTOR, "tr")
                for row in rows:
                    cells = row.find_elements(By.TAG_NAME, "td")
                    for cell in cells:
                        if cell.text.strip().lower() == "clienticon":
                            for link in row.find_elements(By.TAG_NAME, "a"):
                                href = link.get_attribute("href")
                                if href and href.endswith(".ico"):
                                    return href

                for cell in driver.find_elements(By.XPATH, "//td[contains(text(), 'clienticon')]"):
                    row = cell.find_element(By.XPATH, "..")
                    for link in row.find_elements(By.TAG_NAME, "a"):
                        href = link.get_attribute("href")
                        if href and href.endswith(".ico"):
                            return href

            except WebDriverException:
                pass

            current = driver.execute_script("return window.scrollY;")
            maximum = driver.execute_script("return document.body.scrollHeight - window.innerHeight;")

            if current >= maximum:
                break

            self._random_scroll(driver)

        return None

    def process_app(self, driver: webdriver.Remote, appid: str) -> str:
        try:
            driver.get(f"https://steamdb.info/app/{appid}/info/")
            self._human_delay("page_load")

            self._handle_cloudflare(driver)

            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "table"))
            )
            self._human_delay("page_load")

            icon_url = self.find_icon_url(driver)

            if not icon_url:
                return f"Fail {appid} - icon not found"

            filename = icon_url.split("/")[-1]
            dest_file = self.output_dir / filename

            if dest_file.exists():
                return f"Skip {appid}"

            urllib.request.urlretrieve(icon_url, str(dest_file))

            return f"OK   {appid}" if dest_file.exists() else f"Err  {appid} - file not saved"

        except Exception as e:
            err_msg = str(e).lower()
            if "disconnected" in err_msg or "no such window" in err_msg or "cannot determine loading status" in err_msg or "target window already closed" in err_msg or "refused" in err_msg:
                print("\n[!] Browser window forcibly closed by user. Terminating...")
                raise e
            return f"Err  {appid}: {e}"

    def run(self, force_browser_name=None) -> None:
        if not self.steam_path:
            print("ERROR: Steam installation not found")
            return

        if force_browser_name and force_browser_name != "Auto-detect":
            path = self.get_browser_path(force_browser_name)
            if path:
                self.browser_binary = path
                print(f"[*] Overriding config: Forcing browser engine to '{force_browser_name}'")
            else:
                print(f"ERROR: Could not locate the '{force_browser_name}' browser on your computer. Make sure it's installed or select auto-detect.")
                return
        elif not self.browser_binary:
            self.browser_binary = self.detect_browser_binary()

        if not self.browser_binary:
            print("ERROR: No supported browser found in the registry. Install a Chromium-based browser.")
            return

        print("Starting Steam icon downloader...\n")
        self.kill_browser()

        appids = self.get_appids()
        print(f"Found {len(appids)} games across all Steam libraries\n")

        if not appids:
            print("ERROR: No games found")
            return

        print("Initializing browser...")
        try:
            driver = self._build_driver()
        except FileNotFoundError as e:
            print(f"ERROR: {e}")
            return
        except Exception as e:
            print(f"ERROR: Failed to initialize browser: {e}")
            return

        time.sleep(2)

        try:
            pending = [appid for appid in appids if appid not in self.downloaded_appids]
            already_skipped_count = len(appids) - len(pending)
            if already_skipped_count > 0:
                print(f"Skipping {already_skipped_count} games already downloaded (loaded from history).")

            max_retries = 3
            attempts = {appid: 0 for appid in pending}

            stats = {
                "downloaded": already_skipped_count,
                "left": len(pending),
                "retrying": 0,
                "errors": 0
            }
            active_retries = set()

            def push_stats():
                if self.stats_callback:
                    self.stats_callback(stats["downloaded"], stats["left"], stats["retrying"], stats["errors"])

            push_stats()

            i = 1
            total = len(pending)

            while pending:
                if self.stop_requested:
                    print("Execution aborted by user.")
                    break

                while self.paused:
                    if self.stop_requested:
                        break
                    time.sleep(0.5)

                if self.stop_requested:
                    break

                appid = pending.pop(0)
                attempts[appid] += 1

                try:
                    result = self.process_app(driver, appid)
                except Exception as fatal_e:
                    self.stop_requested = True
                    break

                print(f"[{i}/{total}] [Attempt {attempts[appid]}] {result}")

                if result.startswith("OK") or result.startswith("Skip"):
                    stats["downloaded"] += 1
                    active_retries.discard(appid)
                    self.downloaded_appids.add(appid)
                    with open(self.history_file, "a", encoding="utf-8") as f:
                        f.write(f"{appid}\n")
                    i += 1
                else:
                    if attempts[appid] < max_retries:
                        print(f"    -> Queued {appid} for retry.")
                        pending.append(appid)
                        active_retries.add(appid)
                    else:
                        print(f"    -> {appid} failed after {max_retries} attempts, giving up.")
                        active_retries.discard(appid)
                        stats["errors"] += 1
                        i += 1

                stats["left"] = len(pending)
                stats["retrying"] = len(active_retries)
                push_stats()

                if pending:
                    self._human_delay("between_apps")
                    time.sleep(random.uniform(1.0, 3.5))

        except Exception as e:
            print(f"ERROR during processing: {e}")
        finally:
            print("Closing browser...")
            driver.quit()

        print("\nComplete!")
