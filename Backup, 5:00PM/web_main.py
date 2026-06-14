#!/usr/bin/env python3
"""
Steam Icon Downloader - Web Server Only
Use this to run the server without PyWebView (for headless environments)
"""

from steam_icon_downloader.web_server import run_web_server

if __name__ == "__main__":
    run_web_server(host="0.0.0.0", port=5000, debug=False)
