import praw
import requests
import os
import re
import yt_dlp
from urllib.parse import urlparse
from pathlib import Path
import config

class RedditDownloader:
    def __init__(self):
        self.reddit = praw.Reddit(
            client_id=config.REDDIT_CLIENT_ID,
            client_secret=config.REDDIT_CLIENT_SECRET,
            user_agent=config.REDDIT_USER_AGENT
        )
        
        # Create downloads directory
        os.makedirs(config.DOWNLOAD_DIR, exist_ok=True)
    
    def extract_media_info(self, submission):
        """Extract media information from a Reddit submission"""
        media_info = {
            'title': submission.title,
            'url': submission.url,
            'author': str(submission.author),
            'subreddit': str(submission.subreddit),
            'score': submission.score,
            'created_utc': submission.created_utc,
            'description': submission.selftext if submission.selftext else submission.title,
            'media_type': None,
            'download_url': None
        }
        
        # Check if it's a direct image/video link
        if any(submission.url.lower().endswith(ext) for ext in config.SUPPORTED_IMAGE_EXTENSIONS):
            media_info['media_type'] = 'image'
            media_info['download_url'] = submission.url
        elif any(submission.url.lower().endswith(ext) for ext in config.SUPPORTED_VIDEO_EXTENSIONS):
            media_info['media_type'] = 'video'
            media_info['download_url'] = submission.url
        
        # Check for Reddit video
        elif hasattr(submission, 'media') and submission.media:
            if 'reddit_video' in submission.media:
                media_info['media_type'] = 'reddit_video'
                media_info['download_url'] = submission.media['reddit_video']['fallback_url']
        
        # Check for imgur links
        elif 'imgur.com' in submission.url:
            media_info['media_type'] = 'image'
            # Convert imgur links to direct image links
            if '/a/' not in submission.url and '/gallery/' not in submission.url:
                imgur_id = submission.url.split('/')[-1].split('.')[0]
                media_info['download_url'] = f"https://i.imgur.com/{imgur_id}.jpg"
        
        # Check for Reddit gallery
        elif 'reddit.com/gallery/' in submission.url:
            media_info['media_type'] = 'gallery'
            media_info['gallery_urls'] = self.extract_gallery_urls(submission)
            if media_info['gallery_urls']:
                media_info['download_url'] = media_info['gallery_urls'][0]  # First image as primary
        
        # Check for other video platforms (YouTube, etc.)
        elif any(domain in submission.url for domain in ['youtube.com', 'youtu.be', 'v.redd.it', 'streamable.com']):
            media_info['media_type'] = 'video'
            media_info['download_url'] = submission.url
        
        return media_info
    
    def extract_gallery_urls(self, submission):
        """Extract image URLs from Reddit gallery"""
        gallery_urls = []
        
        try:
            # Check for gallery by URL or is_gallery attribute
            is_gallery = (hasattr(submission, 'is_gallery') and submission.is_gallery) or 'reddit.com/gallery/' in submission.url
            
            if is_gallery and hasattr(submission, 'media_metadata'):
                # Try to get gallery_data first
                if hasattr(submission, 'gallery_data') and submission.gallery_data:
                    for item in submission.gallery_data['items']:
                        media_id = item['media_id']
                        if media_id in submission.media_metadata:
                            media_item = submission.media_metadata[media_id]
                            if 's' in media_item and 'u' in media_item['s']:
                                # Get the highest resolution image
                                image_url = media_item['s']['u']
                                # Replace preview URL with direct image URL
                                image_url = image_url.replace('preview.redd.it', 'i.redd.it')
                                # Remove HTML encoding
                                image_url = image_url.replace('&amp;', '&')
                                gallery_urls.append(image_url)
                else:
                    # Fallback: try to extract from media_metadata directly
                    for media_id, media_item in submission.media_metadata.items():
                        if 's' in media_item and 'u' in media_item['s']:
                            image_url = media_item['s']['u']
                            image_url = image_url.replace('preview.redd.it', 'i.redd.it')
                            image_url = image_url.replace('&amp;', '&')
                            gallery_urls.append(image_url)
        except Exception as e:
            print(f"Error extracting gallery URLs: {e}")
        
        return gallery_urls
    
    def download_image(self, url, filename):
        """Download an image from URL"""
        try:
            response = requests.get(url, headers={'User-Agent': config.REDDIT_USER_AGENT})
            response.raise_for_status()
            
            filepath = os.path.join(config.DOWNLOAD_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            return filepath
        except Exception as e:
            print(f"Error downloading image: {e}")
            return None
    
    def download_video(self, url, filename_base):
        """Download a video using yt-dlp or direct download for Reddit videos"""
        try:
            # For Reddit videos, try direct download first
            if 'v.redd.it' in url and url.endswith('.mp4'):
                return self.download_video_direct(url, filename_base)
            
            # For other videos, use yt-dlp
            ydl_opts = {
                'outtmpl': os.path.join(config.DOWNLOAD_DIR, f"{filename_base}.%(ext)s"),
                'format': 'best[height<=720]',  # Limit quality for faster downloads
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Find the downloaded file
            for file in os.listdir(config.DOWNLOAD_DIR):
                if file.startswith(filename_base):
                    return os.path.join(config.DOWNLOAD_DIR, file)
            
            return None
        except Exception as e:
            print(f"Error downloading video: {e}")
            return None
    
    def download_video_direct(self, url, filename_base):
        """Download a video directly from URL (for Reddit videos)"""
        try:
            response = requests.get(url, headers={'User-Agent': config.REDDIT_USER_AGENT}, stream=True)
            response.raise_for_status()
            
            filename = f"{filename_base}.mp4"
            filepath = os.path.join(config.DOWNLOAD_DIR, filename)
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            return filepath
        except Exception as e:
            print(f"Error downloading video directly: {e}")
            return None
    
    def sanitize_filename(self, filename):
        """Remove invalid characters from filename"""
        # Remove invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        # Replace spaces with underscores
        filename = filename.replace(' ', '_')
        # Limit length
        return filename[:50] if len(filename) > 50 else filename
    
    def download_from_url(self, reddit_url):
        """Download media from a Reddit URL"""
        try:
            # Handle Reddit share links (/s/) by following redirects
            if '/s/' in reddit_url:
                import requests
                response = requests.get(reddit_url, allow_redirects=True)
                if response.status_code == 200:
                    reddit_url = response.url
                    print(f"Share link resolved to: {reddit_url}")
                else:
                    return None, "Failed to resolve share link"
            
            # Extract submission ID from URL
            submission_id = None
            if '/comments/' in reddit_url:
                submission_id = reddit_url.split('/comments/')[1].split('/')[0]
            elif '/gallery/' in reddit_url:
                submission_id = reddit_url.split('/gallery/')[1].split('?')[0].split('/')[0]
            elif 'redd.it/' in reddit_url:
                submission_id = reddit_url.split('redd.it/')[1].split('?')[0]
            
            if not submission_id:
                return None, "Invalid Reddit URL"
            
            # Get submission
            submission = self.reddit.submission(id=submission_id)
            
            # Handle URL redirects (some URLs redirect to different submission IDs)
            if submission.url != reddit_url and 'reddit.com/gallery/' in submission.url:
                # Extract the real submission ID from the redirected URL
                real_id = submission.url.split('/gallery/')[1].split('?')[0].split('/')[0]
                if real_id != submission_id:
                    print(f"URL redirected from {submission_id} to {real_id}")
                    submission = self.reddit.submission(id=real_id)
            
            media_info = self.extract_media_info(submission)
            
            if not media_info['download_url']:
                return None, "No downloadable media found"
            
            # Create filename
            safe_title = self.sanitize_filename(media_info['title'])
            
            # Download based on media type
            if media_info['media_type'] == 'image':
                # Get file extension from URL
                parsed_url = urlparse(media_info['download_url'])
                ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
                filename = f"{safe_title}{ext}"
                
                filepath = self.download_image(media_info['download_url'], filename)
            elif media_info['media_type'] == 'gallery':
                # Download first image from gallery
                if media_info.get('gallery_urls'):
                    parsed_url = urlparse(media_info['gallery_urls'][0])
                    ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
                    filename = f"{safe_title}_1{ext}"
                    
                    filepath = self.download_image(media_info['gallery_urls'][0], filename)
                else:
                    return None, "Gallery has no downloadable images"
            elif media_info['media_type'] == 'video':
                filepath = self.download_video(media_info['download_url'], safe_title)
            elif media_info['media_type'] == 'reddit_video':
                filepath = self.download_video_direct(media_info['download_url'], safe_title)
            else:
                return None, "Unsupported media type"
            
            if filepath:
                return filepath, media_info
            else:
                return None, "Download failed"
                
        except Exception as e:
            return None, f"Error: {str(e)}"
    
    def search_and_download(self, subreddit_name, query=None, limit=5):
        """Search a subreddit and download media"""
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            
            if query:
                submissions = subreddit.search(query, limit=limit)
            else:
                submissions = subreddit.hot(limit=limit)
            
            downloaded_files = []
            
            for submission in submissions:
                media_info = self.extract_media_info(submission)
                
                if media_info['download_url']:
                    safe_title = self.sanitize_filename(media_info['title'])
                    
                    if media_info['media_type'] == 'image':
                        parsed_url = urlparse(media_info['download_url'])
                        ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
                        filename = f"{safe_title}{ext}"
                        filepath = self.download_image(media_info['download_url'], filename)
                    elif media_info['media_type'] == 'video':
                        filepath = self.download_video(media_info['download_url'], safe_title)
                    
                    if filepath:
                        downloaded_files.append((filepath, media_info))
            
            return downloaded_files
            
        except Exception as e:
            print(f"Error searching subreddit: {e}")
            return []
