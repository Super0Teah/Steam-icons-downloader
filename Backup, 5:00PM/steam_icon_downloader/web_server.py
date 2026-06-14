import os
import sys
import threading
import json
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
from pathlib import Path
from typing import Optional

from .downloader import SteamIconDownloader
from .config import Config, BROWSER_REGISTRY


class WebServerApp:
    def __init__(self, host="127.0.0.1", port=5000):
        self.host = host
        self.port = port
        self.app = Flask(__name__, template_folder="templates", static_folder="static")
        self.app.config["SECRET_KEY"] = "steam-icons-downloader-secret"
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        self.downloader = None
        self.download_thread = None
        self.log_file = "downloader_run.log"
        
        # Clear old log file
        if os.path.exists(self.log_file):
            os.remove(self.log_file)
        
        self._setup_routes()
        self._setup_websocket_handlers()
        
    def _setup_routes(self):
        @self.app.route("/")
        def index():
            return render_template("index.html")
        
        @self.app.route("/api/browsers")
        def get_browsers():
            """Get available browsers"""
            return jsonify({
                "browsers": [
                    "Auto-detect", "chrome", "brave", "edge",
                    "opera", "opera_gx", "vivaldi", "thorium", "chromium", "yandex"
                ]
            })
        
        @self.app.route("/api/status")
        def get_status():
            """Get current downloader status"""
            if self.downloader:
                return jsonify({
                    "running": True,
                    "paused": self.downloader.paused,
                    "stats": {
                        "downloaded": getattr(self.downloader, "_stats_downloaded", 0),
                        "left": getattr(self.downloader, "_stats_left", 0),
                        "retrying": getattr(self.downloader, "_stats_retrying", 0),
                        "errors": getattr(self.downloader, "_stats_errors", 0),
                    }
                })
            return jsonify({
                "running": False,
                "paused": False,
                "stats": {"downloaded": 0, "left": 0, "retrying": 0, "errors": 0}
            })
        
        @self.app.route("/api/logs")
        def get_logs():
            """Get recent log entries"""
            try:
                if os.path.exists(self.log_file):
                    with open(self.log_file, "r", encoding="utf-8") as f:
                        logs = f.read()[-5000:]  # Last 5000 chars
                    return jsonify({"logs": logs})
            except:
                pass
            return jsonify({"logs": ""})
    
    def _setup_websocket_handlers(self):
        @self.socketio.on("connect")
        def handle_connect():
            emit("status", {"data": "Connected to server"})
        
        @self.socketio.on("start_download")
        def handle_start_download(data):
            """Start the download process"""
            if self.downloader is not None:
                emit("error", {"message": "Download already in progress"})
                return
            
            selected_browser = data.get("browser", "Auto-detect")
            self.download_thread = threading.Thread(
                target=self._run_downloader,
                args=(selected_browser,),
                daemon=True
            )
            self.download_thread.start()
            emit("download_started", {})
        
        @self.socketio.on("pause_download")
        def handle_pause_download():
            """Toggle pause state"""
            if self.downloader:
                self.downloader.paused = not self.downloader.paused
                state = "paused" if self.downloader.paused else "resumed"
                self.socketio.emit("download_" + state, {})
        
        @self.socketio.on("stop_download")
        def handle_stop_download():
            """Stop the download"""
            if self.downloader:
                self.downloader.stop_requested = True
    
    def _log_to_websocket(self, message):
        """Emit log message to all connected clients"""
        try:
            self.socketio.emit("log", {"message": message})
        except:
            pass
        
        # Also write to file
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(message)
        except:
            pass
    
    def _run_downloader(self, selected_browser: str):
        """Run the downloader in a separate thread"""
        try:
            config = Config()
            self.downloader = SteamIconDownloader(config)
            
            # Create stats callback
            def stats_callback(downloaded, left, retrying, errors):
                self.downloader._stats_downloaded = downloaded
                self.downloader._stats_left = left
                self.downloader._stats_retrying = retrying
                self.downloader._stats_errors = errors
                self.socketio.emit("stats_update", {
                    "downloaded": downloaded,
                    "left": left,
                    "retrying": retrying,
                    "errors": errors
                })
            
            self.downloader.stats_callback = stats_callback
            
            # Log output
            self._log_to_websocket("\n--- Steam Icon Downloader Started ---\n")
            self._log_to_websocket("Detecting browser binary...\n")
            
            binary = self.downloader.detect_browser_binary()
            self._log_to_websocket(f"Detected binary: {binary}\n")
            
            self._log_to_websocket("Scanning Steam libraries...\n")
            for lib in self.downloader.get_libraries():
                self._log_to_websocket(f"  Library: {lib}\n")
            
            self._log_to_websocket("Scanning app IDs...\n")
            appids = self.downloader.get_appids()
            self._log_to_websocket(f"  Found {len(appids)} games\n\n")
            
            # Run the downloader
            self.downloader.run(force_browser_name=selected_browser)
            
            self._log_to_websocket("\n--- Download Complete ---\n")
            self.socketio.emit("download_complete", {})
            
        except Exception as e:
            import traceback
            self._log_to_websocket(f"\nCRITICAL ERROR: {e}\n")
            self._log_to_websocket(traceback.format_exc())
            self.socketio.emit("error", {"message": str(e)})
        finally:
            self.downloader = None
            self.socketio.emit("download_stopped", {})
    
    def run(self, debug=False):
        """Run the Flask web server"""
        print(f"\n🎮 Steam Icon Downloader Web UI")
        print(f"📍 Open your browser at: http://{self.host}:{self.port}")
        print(f"🛑 Press Ctrl+C to stop\n")
        self.socketio.run(self.app, host=self.host, port=self.port, debug=debug, allow_unsafe_werkzeug=True)
    
    def get_app(self):
        """Get the Flask app (for embedded server use)"""
        return self.app


def run_web_server(host="127.0.0.1", port=5000, debug=False):
    """Entry point for the web server"""
    app = WebServerApp(host=host, port=port)
    app.run(debug=debug)


if __name__ == "__main__":
    run_web_server(debug=True)
