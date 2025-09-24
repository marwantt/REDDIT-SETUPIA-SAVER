import os
from dotenv import load_dotenv

load_dotenv()

# Reddit API credentials
REDDIT_CLIENT_ID = "aEm8YZ5hz3JvppFYCksUCg"
REDDIT_CLIENT_SECRET = "GNpjLtx_GWuHjr1zISiIJvTuQ3oYNg"
REDDIT_USER_AGENT = "RedditDownloader/1.0 by YourUsername"

# Telegram Bot Token
TELEGRAM_BOT_TOKEN = "7286031287:AAFp1a4ALsA4af36WQoE33tV2GTZtyfgO10"

# Download directory
DOWNLOAD_DIR = "downloads"

# Supported file extensions
SUPPORTED_IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
SUPPORTED_VIDEO_EXTENSIONS = ['.mp4', '.webm', '.gif']
