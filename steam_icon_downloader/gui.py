import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import time
from steam_icon_downloader.config import Config
from steam_icon_downloader.downloader import SteamIconDownloader


class SteamIconDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Steam Icon Downloader")
        self.root.geometry("600x400")
        self.root.resizable(True, True)

        # Initialize variables
        self.is_running = False
        self.stats = {
            'total': 0,
            'processed': 0,
            'downloaded': 0,
            'skipped': 0,
            'errors': 0
        }

        self.setup_ui()
        self.check_requirements()

    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Title
        title_label = ttk.Label(main_frame, text="Steam Icon Downloader",
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var,
                                           maximum=100, mode='determinate')
        self.progress_bar.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        # Current status
        status_frame = ttk.LabelFrame(main_frame, text="Current Status", padding="5")
        status_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        self.current_app_label = ttk.Label(status_frame, text="Ready to start",
                                          font=("Arial", 10, "bold"))
        self.current_app_label.grid(row=0, column=0, sticky=tk.W)

        self.status_label = ttk.Label(status_frame, text="")
        self.status_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))

        # Statistics frame
        stats_frame = ttk.LabelFrame(main_frame, text="Statistics", padding="5")
        stats_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        self.stats_labels = {}
        stats_info = [
            ("Total Games", "total"),
            ("Processed", "processed"),
            ("Downloaded", "downloaded"),
            ("Skipped", "skipped"),
            ("Errors", "errors")
        ]

        for i, (label_text, key) in enumerate(stats_info):
            ttk.Label(stats_frame, text=f"{label_text}:").grid(row=i, column=0, sticky=tk.W, padx=(0, 10))
            self.stats_labels[key] = ttk.Label(stats_frame, text="0")
            self.stats_labels[key].grid(row=i, column=1, sticky=tk.W)

        # Log area
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding="5")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=(10, 0))

        self.start_button = ttk.Button(button_frame, text="Start Download",
                                      command=self.start_download)
        self.start_button.grid(row=0, column=0, padx=(0, 10))

        self.stop_button = ttk.Button(button_frame, text="Stop",
                                     command=self.stop_download, state=tk.DISABLED)
        self.stop_button.grid(row=0, column=1)

        # Configure grid weights
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)

    def check_requirements(self):
        """Check if Steam and browser are detected"""
        try:
            config = Config()
            if not config.get('steam_path'):
                self.log_message("WARNING: Steam installation not found")
                self.start_button.config(state=tk.DISABLED)
            else:
                self.log_message(f"Steam found at: {config.get('steam_path')}")

            if not config.get('browser_binary'):
                self.log_message("WARNING: Chrome/Brave browser not found")
                self.start_button.config(state=tk.DISABLED)
            else:
                browser_name = "Chrome" if "chrome" in config.get('browser_binary').lower() else "Brave"
                self.log_message(f"{browser_name} found at: {config.get('browser_binary')}")

        except Exception as e:
            self.log_message(f"Error checking requirements: {e}")
            self.start_button.config(state=tk.DISABLED)

    def log_message(self, message):
        """Add message to log"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()

    def update_stats(self, key, value):
        """Update statistics display"""
        self.stats[key] = value
        self.stats_labels[key].config(text=str(value))

    def update_progress(self, current, total):
        """Update progress bar"""
        if total > 0:
            percentage = (current / total) * 100
            self.progress_var.set(percentage)
        self.update_stats('processed', current)
        self.update_stats('total', total)

    def update_current_app(self, appid, status):
        """Update current app display"""
        self.current_app_label.config(text=f"Processing: {appid}")
        self.status_label.config(text=status)

    def start_download(self):
        """Start the download process"""
        if self.is_running:
            return

        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.log_message("Starting Steam icon download...")

        # Reset stats
        for key in self.stats:
            self.update_stats(key, 0)
        self.progress_var.set(0)

        # Start download in separate thread
        download_thread = threading.Thread(target=self.run_download)
        download_thread.daemon = True
        download_thread.start()

    def stop_download(self):
        """Stop the download process"""
        self.is_running = False
        self.log_message("Stopping download...")
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)

    def run_download(self):
        """Run the download process"""
        try:
            config = Config()
            downloader = SteamIconDownloader(config)

            # Override the process_app method to update GUI
            original_process_app = downloader.process_app

            def gui_process_app(driver, appid):
                if not self.is_running:
                    return

                self.update_current_app(appid, "Checking...")
                result = original_process_app(driver, appid)

                # Update stats based on result
                if "Skip" in result:
                    self.update_stats('skipped', self.stats['skipped'] + 1)
                    self.update_current_app(appid, "Skipped (already exists)")
                elif "OK" in result:
                    self.update_stats('downloaded', self.stats['downloaded'] + 1)
                    self.update_current_app(appid, "Downloaded successfully")
                elif "Fail" in result:
                    self.update_stats('errors', self.stats['errors'] + 1)
                    self.update_current_app(appid, "Failed to find icon")
                else:
                    self.update_stats('errors', self.stats['errors'] + 1)
                    self.update_current_app(appid, "Error occurred")

                return result

            downloader.process_app = gui_process_app

            # Get app list
            appids = downloader.get_appids()
            self.update_stats('total', len(appids))
            self.log_message(f"Found {len(appids)} games")

            if not appids:
                self.log_message("No games found!")
                return

            # Run the downloader
            downloader.run()

        except Exception as e:
            self.log_message(f"Error during download: {e}")
            import traceback
            self.log_message(traceback.format_exc())
        finally:
            self.is_running = False
            self.root.after(0, lambda: self.start_button.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.stop_button.config(state=tk.DISABLED))
            self.log_message("Download process completed")


def main():
    root = tk.Tk()
    app = SteamIconDownloaderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()