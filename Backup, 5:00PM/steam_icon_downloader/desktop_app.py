#!/usr/bin/env python3
"""
Steam Icon Downloader - Desktop App Wrapper
Embeds the web UI in a native window using PyWebView
"""

import threading
import time

import webview

from .web_server import WebServerApp


class DesktopApp:
    def __init__(self):
        self.server = None
        self.server_thread = None
        self.server_ready = False
        self.window = None
        
    def start_server(self):
        """Start the Flask server in a background thread"""
        self.server = WebServerApp(host="127.0.0.1", port=5000)
        
        def run_server():
            try:
                # Run the socketio server in the background
                self.server_ready = True
                self.server.socketio.run(
                    self.server.app,
                    host="127.0.0.1",
                    port=5000,
                    debug=False,
                    allow_unsafe_werkzeug=True,
                    use_reloader=False,
                    use_debugger=False
                )
            except Exception as e:
                print(f"Server error: {e}")
        
        self.server_thread = threading.Thread(target=run_server, daemon=True)
        self.server_thread.start()
        
        # Wait for server to be ready
        timeout = 5
        start_time = time.time()
        while not self.server_ready and (time.time() - start_time) < timeout:
            time.sleep(0.1)
        
        # Additional wait to ensure port is listening
        time.sleep(1)
        
        if not self.server_ready:
            print("⚠️  Warning: Server may not be ready yet")
    
    def on_window_close(self):
        """Handle window close event"""
        print("\nClosing Steam Icon Downloader...")
        if self.server:
            self.server.downloader = None
        return True
    
    def run(self):
        """Run the desktop app"""
        print("🎮 Starting Steam Icon Downloader Desktop App...\n")
        
        # Start the backend server
        self.start_server()
        
        # Wait a moment for server to start
        time.sleep(1)
        
        # Create and show the window
        self.window = webview.create_window(
            title='Steam Icon Downloader',
            url='http://127.0.0.1:5000',
            width=1400,
            height=900,
            min_size=(800, 600),
            background_color='#1a1a2e',
            js_api=None,
        )
        
        self.window.events.closed += self.on_window_close
        
        # Show the window
        webview.start(debug=False)


def main():
    """Entry point for the desktop app"""
    app = DesktopApp()
    app.run()


if __name__ == "__main__":
    main()
