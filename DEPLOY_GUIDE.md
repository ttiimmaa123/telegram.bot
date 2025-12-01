# 🚀 Deploy Your Bot for FREE (24/7)

## Option 1: Render.com (RECOMMENDED - Easiest)

### Step 1: Create Account
1. Go to https://render.com
2. Click **Sign Up**
3. Use GitHub or email to sign up (FREE)

### Step 2: Upload Your Code to GitHub
```bash
cd /home/kali/downloader_bot
git init
git add .
git commit -m "Initial commit"
```

Then:
1. Go to https://github.com
2. Create new repository called `telegram-bot`
3. Copy the commands GitHub shows and run them

### Step 3: Deploy on Render
1. Login to Render.com
2. Click **New** → **Background Worker**
3. Connect your GitHub repository
4. Settings:
   - **Name:** telegram-downloader-bot
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
5. Click **Create Background Worker**
6. Wait 2-3 minutes - Done! ✅

Your bot is now running 24/7 for FREE!

---

## Option 2: PythonAnywhere (Alternative)

### Step 1: Create Account
1. Go to https://www.pythonanywhere.com
2. Click **Pricing & Signup**
3. Choose **Beginner (FREE)** account

### Step 2: Upload Files
1. Go to **Files** tab
2. Create folder: `telegram_bot`
3. Upload all your bot files:
   - bot.py
   - requirements.txt

### Step 3: Install Dependencies
1. Go to **Consoles** tab
2. Start a **Bash console**
3. Run:
```bash
cd telegram_bot
pip3 install --user -r requirements.txt
```

### Step 4: Keep Bot Running
1. Go to **Tasks** tab
2. Create new task:
   - Command: `python3 /home/yourusername/telegram_bot/bot.py`
   - Schedule: Daily at some time
   
**Note:** Free tier has limitations, bot might restart daily

---

## Option 3: Railway.app (Best Quality, Free Trial)

### Step 1: Sign Up
1. Go to https://railway.app
2. Sign up with GitHub (gets $5 free credit)

### Step 2: Deploy
1. Click **New Project**
2. Choose **Deploy from GitHub repo**
3. Select your bot repository
4. Railway auto-detects Python
5. Click **Deploy**

Done! Bot runs until credits run out (~1 month free).

---

## Option 4: Replit (Easiest, But Less Stable)

### Step 1: Create Account
1. Go to https://replit.com
2. Sign up (FREE)

### Step 2: Create Repl
1. Click **Create Repl**
2. Choose **Python**
3. Name it `telegram-bot`

### Step 3: Upload Code
1. Delete default main.py
2. Upload your `bot.py`
3. Upload `requirements.txt`

### Step 4: Run
1. Click **Run** button
2. Bot starts!

**Keep alive trick:**
Create `keep_alive.py`:
```python
from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()
```

Add to top of `bot.py`:
```python
from keep_alive import keep_alive
keep_alive()
```

Then use UptimeRobot.com to ping your repl every 5 minutes.

---

## 🏆 BEST RECOMMENDATION:

**Use Render.com** - It's:
- ✅ Completely FREE forever
- ✅ No credit card needed
- ✅ Runs 24/7
- ✅ Auto-restarts if crash
- ✅ Easy deployment

---

## 📝 Quick Comparison:

| Platform | Free Tier | Uptime | Ease | Best For |
|----------|-----------|--------|------|----------|
| **Render** | Forever | 24/7 | Easy | Production |
| Railway | 1 month | 24/7 | Easy | Testing |
| PythonAnywhere | Forever | Limited | Medium | Backup |
| Replit | Forever | Unstable | Very Easy | Learning |

---

## ⚠️ IMPORTANT:

Before deploying, remove your token from `bot.py` and use environment variables!

In `bot.py`, change:
```python
TOKEN = '7376367847:AAGEHBiDHzeLF3DrIN2bHH28YxnKeYuKg8g'
```

To:
```python
import os
TOKEN = os.getenv('BOT_TOKEN')
```

Then add `BOT_TOKEN` as environment variable in your hosting platform settings.

---

**Need help deploying? Let me know which platform you want to use!**
