# Reddit Media Downloader Bot 🤖

A Telegram bot that downloads images and videos from Reddit posts with captions and descriptions.

## Features ✨

- 📥 Download images and videos from Reddit posts
- 🖼️ Support for direct images, Imgur links, and various video platforms
- 📝 Automatic caption generation with post details
- 🤖 Easy-to-use Telegram bot interface
- 🖥️ Command-line interface for direct downloads

## Setup 🚀

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Credentials

The bot is already configured with your credentials in `config.py`. No additional setup needed!

### 3. Run the Bot

#### Telegram Bot Mode (Recommended)
```bash
python main.py --mode bot
```

#### Command Line Mode
```bash
python main.py --mode cli --url "https://www.reddit.com/r/pics/comments/example/"
```

## Usage 📱

### Telegram Bot
1. Start the bot by running `python main.py --mode bot`
2. Open Telegram and find your bot
3. Send `/start` to begin
4. Send any Reddit URL to download the media

### Command Line
```bash
python main.py --mode cli --url "REDDIT_URL_HERE"
```

## Supported Media Types 📹

- **Images**: JPG, PNG, GIF, WebP
- **Videos**: MP4, WebM, GIF
- **Platforms**: 
  - Direct Reddit uploads
  - Imgur images
  - YouTube videos (linked in Reddit posts)
  - v.redd.it videos

## Bot Commands 💬

- `/start` - Start the bot and see welcome message
- `/help` - Show help information
- Send any Reddit URL - Download and receive the media

## File Structure 📁

```
REDDIT SETUPIA SAVER/
├── main.py              # Main entry point
├── config.py            # Configuration with credentials
├── reddit_downloader.py # Reddit API and download logic
├── telegram_bot.py      # Telegram bot implementation
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── downloads/          # Downloaded files (auto-created)
```

## Example URLs 🔗

The bot supports these types of Reddit URLs:

- `https://www.reddit.com/r/pics/comments/abc123/example_post/`
- `https://redd.it/abc123`
- Any Reddit post URL with images or videos

## Notes 📝

- Downloaded files are temporarily stored in the `downloads/` folder
- Files are automatically cleaned up after sending via Telegram
- The bot respects Reddit's API rate limits
- Video quality is limited to 720p for faster downloads

## Troubleshooting 🔧

1. **Bot not responding**: Check your Telegram bot token
2. **Reddit API errors**: Verify your Reddit credentials
3. **Download failures**: Ensure the Reddit post contains downloadable media
4. **Permission errors**: Make sure the script can create the `downloads/` folder

Enjoy your Reddit media downloader! 🎉
