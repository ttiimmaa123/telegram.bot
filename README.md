# 🎥 Media Downloader Telegram Bot

Advanced Telegram bot for downloading videos and music from multiple platforms with music identification feature.

## ✨ Features

- 📹 **Video Download** - Download videos from multiple platforms without watermarks
- 🎵 **Audio Extraction** - Extract audio from videos in MP3 format
- 🎼 **Music Identification** - Identify background music using Shazam API
- 🌐 **Multi-Platform Support**:
  - YouTube (videos & shorts)
  - TikTok (no watermark)
  - Instagram (posts, reels, stories)
  - Twitter/X
  - Facebook

## 🚀 Installation

### Prerequisites

Make sure you have Python 3.8+ and ffmpeg installed:

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip ffmpeg
```

**macOS:**
```bash
brew install python3 ffmpeg
```

**Windows:**
- Download Python from python.org
- Download ffmpeg from ffmpeg.org and add to PATH

### Install Dependencies

```bash
cd downloader_bot
pip install -r requirements.txt
```

## ⚙️ Configuration

1. **Get Bot Token:**
   - Open Telegram and find [@BotFather](https://t.me/botfather)
   - Send `/newbot` and follow instructions
   - Copy your bot token

2. **Add Token:**
   - Open `bot.py`
   - Replace `'YOUR_BOT_TOKEN_HERE'` with your actual token:
   ```python
   TOKEN = '1234567890:ABCdefGHIjklMNOpqrsTUVwxyz-1234567'
   ```

## 🎯 Usage

### Start the Bot

```bash
python bot.py
```

### Using the Bot in Telegram

1. Start conversation with your bot
2. Send `/start` to see welcome message
3. Send any supported URL
4. Choose format:
   - **Video** - Download full video
   - **Audio** - Extract audio only
   - **Identify Music** - Find song information

### Supported URL Formats

**YouTube:**
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`

**TikTok:**
- `https://www.tiktok.com/@user/video/ID`
- `https://vm.tiktok.com/SHORT_ID`

**Instagram:**
- `https://www.instagram.com/p/POST_ID/`
- `https://www.instagram.com/reel/REEL_ID/`

**Twitter/X:**
- `https://twitter.com/user/status/ID`
- `https://x.com/user/status/ID`

**Facebook:**
- `https://www.facebook.com/watch/?v=VIDEO_ID`

## 📋 Commands

| Command | Description |
|---------|-------------|
| `/start` | Show welcome message |
| `/help` | Display help information |
| `/stats` | View bot statistics |

## 🛠️ Technical Details

### File Structure
```
downloader_bot/
├── bot.py              # Main bot code
├── requirements.txt    # Python dependencies
├── downloads/          # Temporary download folder (auto-created)
└── README.md          # This file
```

### How It Works

1. **URL Detection**: Bot identifies platform from URL
2. **Format Selection**: User chooses video/audio/identify
3. **Download**: Uses yt-dlp to download media
4. **Processing**: 
   - Video: Sends as MP4
   - Audio: Extracts and sends as MP3
   - Identify: Uses Shazam to identify music
5. **Cleanup**: Automatically deletes temporary files

### Libraries Used

- **python-telegram-bot** - Telegram Bot API wrapper
- **yt-dlp** - Universal video downloader
- **moviepy** - Video/audio processing
- **shazamio** - Music identification
- **ffmpeg** - Media processing backend

## ⚠️ Important Notes

### Legal Disclaimer

This bot is for **educational purposes only**. Users must:
- Only download content they own or have permission to download
- Respect copyright laws and platform Terms of Service
- Not use for commercial redistribution
- Comply with local laws regarding content downloading

### Limitations

- **File Size**: Maximum 50MB (Telegram bot limit)
- **Duration**: Very long videos may timeout
- **Quality**: Best available quality, platform-dependent
- **Rate Limits**: May be rate-limited by platforms

## 🔧 Troubleshooting

### Common Issues

**1. "Module not found" error:**
```bash
pip install -r requirements.txt --upgrade
```

**2. "ffmpeg not found":**
- Install ffmpeg (see Prerequisites above)
- Make sure it's in your system PATH

**3. Download fails:**
- Check if URL is valid and accessible
- Some private/restricted content cannot be downloaded
- Platform may have changed their API

**4. Bot not responding:**
- Verify bot token is correct
- Check internet connection
- Ensure bot is running (`python bot.py`)

**5. Music identification not working:**
- Audio quality may be too low
- Background music too quiet
- Try with a different video

## 💡 Advanced Configuration

### Change Download Quality

Edit `bot.py` and modify `ydl_opts`:

```python
# For lower quality (smaller files):
'format': 'worst[ext=mp4]/worst'

# For specific resolution:
'format': 'bestvideo[height<=720]+bestaudio/best[height<=720]'
```

### Add Custom Platform

Add to `get_platform()` method:

```python
elif 'yourplatform.com' in url:
    return 'yourplatform'
```

## 📊 Performance

- Average download time: 10-30 seconds
- Music identification: 5-15 seconds
- Concurrent users: Depends on server resources

## 🚀 Deployment

### Run 24/7 on Server

**Using screen:**
```bash
screen -S telebot
python bot.py
# Press Ctrl+A then D to detach
```

**Using systemd (Linux):**
Create `/etc/systemd/system/telebot.service`:
```ini
[Unit]
Description=Telegram Media Downloader Bot

[Service]
ExecStart=/usr/bin/python3 /path/to/bot.py
Restart=always
User=youruser

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable telebot
sudo systemctl start telebot
```

## 🔐 Security

- Never share your bot token publicly
- Don't commit token to Git repositories
- Use environment variables for production:
  ```python
  import os
  TOKEN = os.getenv('BOT_TOKEN')
  ```

## 📈 Future Enhancements

- [ ] User statistics database
- [ ] Download history
- [ ] Multiple language support
- [ ] Playlist download support
- [ ] Custom watermark removal
- [ ] Cloud storage integration
- [ ] Premium features

## 🤝 Contributing

Feel free to enhance this bot! Some ideas:
- Add more platforms
- Improve error handling
- Add download queue system
- Implement caching

## 📄 License

Free to use and modify for personal/educational purposes.

## 💰 Monetization Ideas

- Premium subscription for unlimited downloads
- Ad-supported free tier
- Charge per download ($0.10-0.50)
- White-label for businesses
- API access for developers

---

**Need help?** Open an issue or contact the developer.

**Enjoy downloading!** 🎉
