#!/usr/bin/env python3
"""Entry point for Steam Icon Downloader"""

from steam_icon_downloader.config import Config
from steam_icon_downloader.downloader import SteamIconDownloader


def main():
    try:
        config = Config()
        downloader = SteamIconDownloader(config)
        downloader.run()
    except KeyboardInterrupt:
        print("\nInterrupted")
    except Exception as e:
        print(f"Error: {e}")
        raise


if __name__ == "__main__":
    main()
