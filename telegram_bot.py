import os
import asyncio
import concurrent.futures
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode
import config
from reddit_downloader import RedditDownloader

class TelegramRedditBot:
    def __init__(self):
        self.reddit_downloader = RedditDownloader()
        self.bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
        
    def escape_markdown(self, text):
        """Escape special characters for Markdown"""
        # Characters that need to be escaped in Telegram Markdown
        escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
        for char in escape_chars:
            text = text.replace(char, f'\\{char}')
        return text
    
    def create_caption(self, media_info):
        """Create a caption for the media"""
        # Escape special characters in all text fields
        title = self.escape_markdown(media_info['title'])
        author = self.escape_markdown(str(media_info['author']))
        subreddit = self.escape_markdown(str(media_info['subreddit']))
        
        caption = f"📝 **{title}**\n\n"
        caption += f"👤 **Author:** u/{author}\n"
        caption += f"📍 **Subreddit:** r/{subreddit}\n"
        caption += f"⬆️ **Score:** {media_info['score']}\n"
        
        if media_info['description'] and media_info['description'] != media_info['title']:
            # Limit description length and escape special characters
            desc = media_info['description'][:300] + "..." if len(media_info['description']) > 300 else media_info['description']
            desc = self.escape_markdown(desc)
            caption += f"\n📄 **Description:**\n{desc}"
        
        return caption
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_message = """
🤖 **Reddit Media Downloader**

Just send me any Reddit URL and I'll download the image or video for you!

📱 Works with all Reddit links:
• Regular posts
• Gallery posts  
• iOS app share links
• Short redd.it links

Ready? Send me a Reddit URL! 🚀
        """
        await update.message.reply_text(welcome_message, parse_mode=ParseMode.MARKDOWN)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_message = """
📥 **Super simple to use:**

1. Copy any Reddit post URL
2. Send it to me  
3. Get your image or video instantly!

**I support:**
• All Reddit posts with images/videos
• Gallery posts (first image)
• iOS Reddit app share links
• Desktop and mobile URLs

Just paste and go! 🚀
        """
        await update.message.reply_text(help_message, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle incoming messages"""
        message_text = update.message.text
        print(f"Received message: {message_text}")
        
        # Check if the message contains a Reddit URL
        reddit_patterns = [
            'reddit.com',
            'redd.it',
            'www.reddit.com'
        ]
        
        # Also check for specific Reddit URL patterns
        reddit_url_patterns = [
            '/comments/',
            '/gallery/',
            '/s/',
            'redd.it/'
        ]
        
        # Check if it's a Reddit URL with proper patterns
        is_reddit_url = (any(pattern in message_text.lower() for pattern in reddit_patterns) and 
                        any(url_pattern in message_text.lower() for url_pattern in reddit_url_patterns))
        
        if not is_reddit_url:
            await update.message.reply_text(
                "❌ Please send a valid Reddit URL!\n\n"
                "Examples:\n"
                "• https://www.reddit.com/r/pics/comments/...\n"
                "• https://redd.it/abc123\n"
                "• https://www.reddit.com/r/sub/s/shareID (iOS app links)\n"
                "• https://www.reddit.com/gallery/..."
            )
            return
        
        # Send "processing" message
        processing_msg = await update.message.reply_text("🔄 Processing your request...")
        
        try:
            # Download media from Reddit in a separate thread to avoid async issues
            loop = asyncio.get_event_loop()
            with concurrent.futures.ThreadPoolExecutor() as executor:
                filepath, media_info = await loop.run_in_executor(
                    executor, self.reddit_downloader.download_from_url, message_text
                )
            
            print(f"Download result: filepath={filepath}, media_info={media_info}")
            
            if not filepath:
                error_msg = media_info if isinstance(media_info, str) else "Unknown error"
                await processing_msg.edit_text(f"❌ Error: {error_msg}")
                return
            
            # Check file size (Telegram limits: 50MB for videos, 10MB for photos)
            file_size = os.path.getsize(filepath)
            file_size_mb = file_size / (1024 * 1024)
            
            print(f"File size: {file_size_mb:.2f} MB")
            
            # Create caption
            caption = self.create_caption(media_info)
            
            # Check Telegram file size limits
            if media_info['media_type'] in ['video', 'reddit_video'] and file_size_mb > 50:
                await processing_msg.edit_text(f"❌ Video too large ({file_size_mb:.1f}MB). Telegram limit is 50MB.")
                return
            elif media_info['media_type'] in ['image', 'gallery'] and file_size_mb > 10:
                await processing_msg.edit_text(f"❌ Image too large ({file_size_mb:.1f}MB). Telegram limit is 10MB.")
                return
            
            # Send media based on type
            try:
                if media_info['media_type'] == 'image' or media_info['media_type'] == 'gallery':
                    with open(filepath, 'rb') as photo:
                        await update.message.reply_photo(
                            photo=photo,
                            caption=caption,
                            parse_mode=ParseMode.MARKDOWN
                        )
                elif media_info['media_type'] == 'video' or media_info['media_type'] == 'reddit_video':
                    with open(filepath, 'rb') as video:
                        await update.message.reply_video(
                            video=video,
                            caption=caption,
                            parse_mode=ParseMode.MARKDOWN,
                            supports_streaming=True
                        )
            except Exception as send_error:
                print(f"Error sending file: {send_error}")
                await processing_msg.edit_text(f"❌ Error sending file: {str(send_error)}")
                return
            
            # Delete the processing message
            await processing_msg.delete()
            
            # Clean up downloaded file
            try:
                os.remove(filepath)
            except:
                pass
                
        except Exception as e:
            await processing_msg.edit_text(f"❌ Error downloading media: {str(e)}")
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors"""
        print(f"Error occurred: {context.error}")
        if update and update.message:
            await update.message.reply_text(
                "❌ An error occurred while processing your request. Please try again."
            )
    
    def run(self):
        """Run the bot"""
        application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
        
        # Add handlers
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Add error handler
        application.add_error_handler(self.error_handler)
        
        print("🤖 Bot is starting...")
        print("Send /start to begin!")
        
        # Run the bot
        application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    bot = TelegramRedditBot()
    bot.run()
