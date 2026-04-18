import sys
import threading
import customtkinter


class TextboxRedirector:
    def __init__(self, textbox: customtkinter.CTkTextbox, file_path: str):
        self.textbox = textbox
        self.file_path = file_path
        self.original_stdout = sys.stdout

    def write(self, string):
        if self.original_stdout is not None:
            self.original_stdout.write(string)
        self.textbox.after(0, lambda s=string: self._insert(s))
        with open(self.file_path, "a", encoding="utf-8") as f:
            f.write(string)

    def _insert(self, string):
        self.textbox.configure(state="normal")
        self.textbox.insert("end", string)
        self.textbox.see("end")
        self.textbox.configure(state="disabled")

    def flush(self):
        if self.original_stdout is not None:
            self.original_stdout.flush()


class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()
        self.title("Steam Icon Downloader")
        self.geometry("900x680")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── Top controls bar ──────────────────────────────────────────────
        self.top_frame = customtkinter.CTkFrame(self, fg_color="transparent")
        self.top_frame.grid(row=0, column=0, padx=20, pady=15, sticky="ew")
        self.top_frame.grid_columnconfigure((0, 1, 2), weight=1)
        self.top_frame.grid_columnconfigure(3, weight=0)

        self.btn_start = customtkinter.CTkButton(
            self.top_frame, height=40, font=("Helvetica", 14, "bold"),
            text="Launch Downloader", command=self.start_download
        )
        self.btn_start.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        self.btn_pause = customtkinter.CTkButton(
            self.top_frame, height=40, font=("Helvetica", 14, "bold"),
            text="Pause", command=self.toggle_pause, state="disabled", fg_color="gray"
        )
        self.btn_pause.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # Browser dropdown
        self.browser_var = customtkinter.StringVar(value="Auto-detect")
        self.browser_dropdown = customtkinter.CTkOptionMenu(
            self.top_frame,
            variable=self.browser_var,
            values=["Auto-detect", "chrome", "brave", "edge",
                    "opera", "opera_gx", "vivaldi", "thorium", "chromium", "yandex"],
            height=40, font=("Helvetica", 13)
        )
        self.browser_dropdown.grid(row=0, column=2, padx=10, pady=10, sticky="ew")

        self.switch_theme = customtkinter.CTkSwitch(
            self.top_frame, text="Dark Theme", command=self.change_theme
        )
        self.switch_theme.grid(row=0, column=3, padx=20, pady=10)
        self.switch_theme.select()

        # ── Statistics ribbon ─────────────────────────────────────────────
        self.stat_frame = customtkinter.CTkFrame(self, corner_radius=10)
        self.stat_frame.grid(row=1, column=0, padx=20, pady=(0, 15), sticky="ew")
        self.stat_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.lbl_downloaded = customtkinter.CTkLabel(
            self.stat_frame, text="Downloaded: 0",
            font=("Helvetica", 15, "bold"), text_color="#2ba34d"
        )
        self.lbl_downloaded.grid(row=0, column=0, pady=10)

        self.lbl_left = customtkinter.CTkLabel(
            self.stat_frame, text="Left: 0", font=("Helvetica", 15, "bold")
        )
        self.lbl_left.grid(row=0, column=1, pady=10)

        self.lbl_retrying = customtkinter.CTkLabel(
            self.stat_frame, text="Retrying: 0",
            font=("Helvetica", 15, "bold"), text_color="#d69224"
        )
        self.lbl_retrying.grid(row=0, column=2, pady=10)

        self.lbl_errors = customtkinter.CTkLabel(
            self.stat_frame, text="Errors: 0",
            font=("Helvetica", 15, "bold"), text_color="#c2571a"
        )
        self.lbl_errors.grid(row=0, column=3, pady=10)

        # ── Live log ──────────────────────────────────────────────────────
        self.log_box = customtkinter.CTkTextbox(self, font=("Consolas", 13), wrap="word")
        self.log_box.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.log_box.configure(state="disabled")

        sys.stdout = TextboxRedirector(self.log_box, "downloader_run.log")
        sys.stderr = sys.stdout

        self.downloader = None
        self.thread = None

        print("--- Steam Icon Downloader Initialized ---")
        print("Ready to start.\n")

    # ── Helpers ───────────────────────────────────────────────────────────

    def update_stats_ui(self, downloaded, left, retrying, errors):
        self.lbl_downloaded.configure(text=f"Downloaded: {downloaded}")
        self.lbl_left.configure(text=f"Left: {left}")
        self.lbl_retrying.configure(text=f"Retrying: {retrying}")
        self.lbl_errors.configure(text=f"Errors: {errors}")

    def change_theme(self):
        mode = "dark" if self.switch_theme.get() == 1 else "light"
        customtkinter.set_appearance_mode(mode)

    def toggle_pause(self):
        if not self.downloader:
            return
        if self.downloader.paused:
            self.downloader.paused = False
            self.btn_pause.configure(text="Pause", fg_color="#1f538d")
            print("\n[PROGRAM RESUMED]\n")
        else:
            self.downloader.paused = True
            self.btn_pause.configure(text="Resume", fg_color="#c2571a")
            print("\n[PROGRAM PAUSED]\n")

    # ── Download lifecycle ────────────────────────────────────────────────

    def start_download(self):
        self.btn_start.configure(state="disabled")
        self.btn_pause.configure(state="normal", text="Pause", fg_color="#1f538d")
        self.thread = threading.Thread(target=self.run_downloader, daemon=True)
        self.thread.start()

    def run_downloader(self):
        try:
            from steam_icon_downloader.downloader import SteamIconDownloader
            from steam_icon_downloader.config import Config
            config = Config()
            self.downloader = SteamIconDownloader(config)
            self.downloader.stats_callback = lambda d, l, r, e: self.after(
                0, self.update_stats_ui, d, l, r, e
            )

            print("\nDetecting browser binary...")
            binary = self.downloader.detect_browser_binary()
            print(f"Detected binary: {binary}")

            print("\nScanning Steam libraries...")
            for lib in self.downloader.get_libraries():
                print(f"  Library: {lib}")

            print("\nScanning app IDs...")
            appids = self.downloader.get_appids()
            print(f"  Found {len(appids)} games")

            selected_browser = self.browser_var.get()
            self.downloader.run(force_browser_name=selected_browser)

        except Exception as e:
            import traceback
            print(f"\nCRITICAL ERROR: {e}")
            traceback.print_exc()
        finally:
            self.btn_start.configure(state="normal")
            self.btn_pause.configure(state="disabled", text="Pause", fg_color="gray")
            self.downloader = None

    def on_closing(self):
        print("Closing application...")
        if self.downloader:
            self.downloader.stop_requested = True
        self.destroy()


def main():
    customtkinter.set_appearance_mode("dark")
    customtkinter.set_default_color_theme("blue")
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()