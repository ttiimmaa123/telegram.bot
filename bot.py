import logging
import os
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
import yt_dlp
import requests
try:
    from shazamio import Shazam
except ImportError:
    Shazam = None
import asyncio

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Create downloads directory
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

class MediaDownloader:
    """Handle media downloads from various platforms"""
    
    @staticmethod
    def get_platform(url):
        """Detect platform from URL"""
        if 'youtube.com' in url or 'youtu.be' in url:
            return 'youtube'
        elif 'tiktok.com' in url:
            return 'tiktok'
        elif 'instagram.com' in url:
            return 'instagram'
        elif 'twitter.com' in url or 'x.com' in url:
            return 'twitter'
        elif 'facebook.com' in url or 'fb.watch' in url:
            return 'facebook'
        return None
    
    @staticmethod
    async def download_video(url, format_type='video'):
        """Download video using yt-dlp"""
        try:
            output_path = os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s')
            
            ydl_opts = {
                'outtmpl': output_path,
                'quiet': True,
                'no_warnings': True,
            }
            
            if format_type == 'audio':
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                })
            else:
                ydl_opts.update({
                    'format': 'best[ext=mp4]/best',
                    'merge_output_format': 'mp4',
                })
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                
                if format_type == 'audio':
                    filename = ydl.prepare_filename(info).rsplit('.', 1)[0] + '.mp3'
                else:
                    filename = ydl.prepare_filename(info)
                
                return {
                    'success': True,
                    'filename': filename,
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'thumbnail': info.get('thumbnail', None)
                }
                
        except Exception as e:
            logger.error(f"Download error: {e}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    async def extract_audio_from_video(video_path):
        """Extract audio from video file using yt-dlp"""
        try:
            audio_path = video_path.rsplit('.', 1)[0] + '.mp3'
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': audio_path.rsplit('.', 1)[0],
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'quiet': True,
            }
            
            # Extract audio from already downloaded video
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Just convert the video to audio
                import subprocess
                subprocess.run([
                    'ffmpeg', '-i', video_path, 
                    '-vn', '-acodec', 'mp3', 
                    '-ab', '192k', audio_path, '-y'
                ], capture_output=True, check=True)
            
            return audio_path
        except Exception as e:
            logger.error(f"Audio extraction error: {e}")
            return None
    
    @staticmethod
    async def identify_music(audio_path):
        """Identify music using Shazam"""
        if Shazam is None:
            return None
        try:
            shazam = Shazam()
            out = await shazam.recognize_song(audio_path)
            
            if 'track' in out:
                track = out['track']
                return {
                    'title': track.get('title', 'Unknown'),
                    'artist': track.get('subtitle', 'Unknown'),
                    'album': track.get('sections', [{}])[0].get('metadata', [{}])[0].get('text', 'Unknown'),
                    'cover': track.get('images', {}).get('coverart', None),
                    'spotify_url': next((s['actions'][0]['uri'] for s in track.get('hub', {}).get('providers', []) if 'spotify' in s.get('type', '')), None)
                }
            return None
        except Exception as e:
            logger.error(f"Music identification error: {e}")
            return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message"""
    welcome_text = """
🎥 *Media Downloader Bot*

Send me a link from:
• YouTube 📺
• TikTok 🎵
• Instagram 📸
• Twitter/X 🐦
• Facebook 📘

*Available Commands:*
/start - Show this message
/help - Get help
/stats - View statistics

*Features:*
✅ Download videos (no watermark)
✅ Extract audio/music
✅ Identify background music
✅ Multiple format support

⚠️ *Legal Notice:*
Use only for content you own or have permission to download.

Just send me a link to get started! 🚀
"""
    await update.message.reply_text(welcome_text, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show help message"""
    help_text = """
📖 *How to Use:*

1️⃣ *Send a link* from any supported platform
2️⃣ *Choose format:*
   • Video (MP4)
   • Audio only (MP3)
   • Identify music
3️⃣ *Download and receive your file!*

*Supported Platforms:*
• YouTube (videos, shorts)
• TikTok (no watermark)
• Instagram (posts, reels, stories)
• Twitter/X
• Facebook

*Tips:*
💡 For best quality, use original links
💡 Videos longer than 50MB may be sent as files
💡 Music identification works best with clear audio

*Commands:*
/start - Restart bot
/help - Show this message
/stats - View your stats
"""
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def handle_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle URL messages"""
    url = update.message.text.strip()
    
    # Validate URL
    url_pattern = re.compile(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+')
    if not url_pattern.match(url):
        await update.message.reply_text("❌ Please send a valid URL!")
        return
    
    # Detect platform
    platform = MediaDownloader.get_platform(url)
    if not platform:
        await update.message.reply_text("❌ Unsupported platform! Please use YouTube, TikTok, Instagram, Twitter, or Facebook links.")
        return
    
    # Store URL in context for this user
    user_id = update.effective_user.id
    context.user_data['current_url'] = url
    
    # Create inline keyboard for format selection
    keyboard = [
        [
            InlineKeyboardButton("📹 Video", callback_data='video'),
            InlineKeyboardButton("🎵 Audio", callback_data='audio'),
        ],
        [
            InlineKeyboardButton("🎼 Identify Music", callback_data='identify'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    platform_emoji = {
        'youtube': '📺',
        'tiktok': '🎵',
        'instagram': '📸',
        'twitter': '🐦',
        'facebook': '📘'
    }
    
    await update.message.reply_text(
        f"{platform_emoji.get(platform, '🔗')} *{platform.title()} detected!*\n\nChoose download format:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    await query.answer()
    
    action = query.data
    
    # Get URL from user context
    url = context.user_data.get('current_url')
    
    if not url:
        await query.message.reply_text("❌ Error: URL not found. Please send the link again.")
        return
    
    # Send processing message
    processing_msg = await query.message.reply_text("⏳ Processing your request...")
    
    try:
        if action == 'video':
            await download_and_send_video(query, url, processing_msg, 'video')
        elif action == 'audio':
            await download_and_send_video(query, url, processing_msg, 'audio')
        elif action == 'identify':
            await identify_and_send_music(query, url, processing_msg)
    except Exception as e:
        await processing_msg.edit_text(f"❌ Error: {str(e)}\n\nPlease try again or use a different link.")
        logger.error(f"Callback error: {e}")

async def download_and_send_video(query, url, processing_msg, format_type):
    """Download and send video/audio"""
    try:
        await processing_msg.edit_text(f"⬇️ Downloading {format_type}...")
        
        result = await MediaDownloader.download_video(url, format_type)
        
        if not result['success']:
            await processing_msg.edit_text(f"❌ Download failed: {result['error']}")
            return
        
        file_path = result['filename']
        
        if not os.path.exists(file_path):
            await processing_msg.edit_text("❌ File not found after download!")
            return
        
        file_size = os.path.getsize(file_path)
        
        # Telegram has 50MB limit for bots
        if file_size > 50 * 1024 * 1024:
            await processing_msg.edit_text("❌ File too large (>50MB). Try audio format or a shorter video.")
            os.remove(file_path)
            return
        
        await processing_msg.edit_text(f"⬆️ Uploading {format_type}...")
        
        caption = f"🎬 *{result['title']}*\n\n"
        if result.get('duration'):
            minutes = int(result['duration']) // 60
            seconds = int(result['duration']) % 60
            caption += f"⏱️ Duration: {minutes}:{seconds:02d}\n"
        caption += f"📦 Size: {file_size / (1024*1024):.1f} MB"
        
        # Send file
        if format_type == 'audio':
            with open(file_path, 'rb') as audio:
                await query.message.reply_audio(
                    audio=audio,
                    caption=caption,
                    parse_mode='Markdown'
                )
        else:
            with open(file_path, 'rb') as video:
                await query.message.reply_video(
                    video=video,
                    caption=caption,
                    parse_mode='Markdown',
                    supports_streaming=True
                )
        
        await processing_msg.delete()
        
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)
            
    except Exception as e:
        await processing_msg.edit_text(f"❌ Error: {str(e)}")
        logger.error(f"Send error: {e}")

async def identify_and_send_music(query, url, processing_msg):
    """Identify music from video"""
    try:
        await processing_msg.edit_text("🎵 Downloading video for music identification...")
        
        # Download video
        result = await MediaDownloader.download_video(url, 'video')
        
        if not result['success']:
            await processing_msg.edit_text(f"❌ Download failed: {result['error']}")
            return
        
        video_path = result['filename']
        
        await processing_msg.edit_text("🎼 Extracting audio...")
        
        # Extract audio
        audio_path = await MediaDownloader.extract_audio_from_video(video_path)
        
        if not audio_path:
            await processing_msg.edit_text("❌ Failed to extract audio!")
            if os.path.exists(video_path):
                os.remove(video_path)
            return
        
        await processing_msg.edit_text("🔍 Identifying music...")
        
        # Identify music
        music_info = await MediaDownloader.identify_music(audio_path)
        
        if music_info:
            response = f"""
🎵 *Music Identified!*

🎤 *Title:* {music_info['title']}
👤 *Artist:* {music_info['artist']}
💿 *Album:* {music_info['album']}
"""
            if music_info['spotify_url']:
                response += f"\n🎧 [Listen on Spotify]({music_info['spotify_url']})"
            
            if music_info['cover']:
                await query.message.reply_photo(
                    photo=music_info['cover'],
                    caption=response,
                    parse_mode='Markdown'
                )
            else:
                await query.message.reply_text(response, parse_mode='Markdown')
            
            await processing_msg.delete()
        else:
            await processing_msg.edit_text("❌ Could not identify the music. Try with a clearer audio or different video.")
        
        # Cleanup
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(audio_path):
            os.remove(audio_path)
            
    except Exception as e:
        await processing_msg.edit_text(f"❌ Error: {str(e)}")
        logger.error(f"Music ID error: {e}")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show bot statistics"""
    stats_text = """
📊 *Bot Statistics*

✅ Bot is running
🌐 Supported platforms: 5
⚡ Status: Online

*Your Activity:*
This feature will track your downloads in future updates!
"""
    await update.message.reply_text(stats_text, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle non-URL messages"""
    await update.message.reply_text(
        "Please send me a valid URL from YouTube, TikTok, Instagram, Twitter, or Facebook!\n\n"
        "Use /help for more information."
    )

def main():
    """Start the bot"""
    # Get token from environment variable for security
    import os
    TOKEN = os.getenv('BOT_TOKEN', '7376367847:AAGEHBiDHzeLF3DrIN2bHH28YxnKeYuKg8g')
    
    # Create application
    application = Application.builder().token(TOKEN).build()
    
    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("stats", stats_command))
    
    # URL handler
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    application.add_handler(MessageHandler(filters.Regex(url_pattern) & ~filters.COMMAND, handle_url))
    
    # Callback query handler
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Other messages
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start bot
    print("🤖 Media Downloader Bot is running...")
    print("📥 Ready to download from YouTube, TikTok, Instagram, and more!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
