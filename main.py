#!/usr/bin/env python3
"""
Reddit Media Downloader Bot
A simple bot that downloads images and videos from Reddit posts and sends them via Telegram.
"""

import sys
import argparse
from reddit_downloader import RedditDownloader
from telegram_bot import TelegramRedditBot

def main():
    parser = argparse.ArgumentParser(description='Reddit Media Downloader')
    parser.add_argument('--mode', choices=['bot', 'cli'], default='bot',
                        help='Run as Telegram bot or command line interface')
    parser.add_argument('--url', type=str, help='Reddit URL to download (CLI mode only)')
    
    args = parser.parse_args()
    
    if args.mode == 'bot':
        print("🚀 Starting Telegram bot...")
        bot = TelegramRedditBot()
        bot.run()
    
    elif args.mode == 'cli':
        if not args.url:
            print("❌ Please provide a Reddit URL with --url parameter")
            sys.exit(1)
        
        print(f"📥 Downloading from: {args.url}")
        downloader = RedditDownloader()
        filepath, media_info = downloader.download_from_url(args.url)
        
        if filepath:
            print(f"✅ Downloaded: {filepath}")
            print(f"📝 Title: {media_info['title']}")
            print(f"👤 Author: u/{media_info['author']}")
            print(f"📍 Subreddit: r/{media_info['subreddit']}")
        else:
            print(f"❌ Failed to download: {media_info}")

if __name__ == "__main__":
    main()
