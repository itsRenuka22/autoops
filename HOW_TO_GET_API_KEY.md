# How to Get Your Anthropic API Key

## 🎯 Quick Steps

1. **Go to Anthropic Console**: https://console.anthropic.com
2. **Sign up or Log in**
3. **Navigate to API Keys**
4. **Create a new API key**
5. **Copy the key** (starts with `sk-ant-api03-`)
6. **Add it to `backend/.env` file**

---

## 📋 Detailed Step-by-Step Guide

### Step 1: Visit Anthropic Console

Open your browser and go to:
```
https://console.anthropic.com
```

### Step 2: Sign Up or Log In

- **If you don't have an account:**
  - Click "Sign Up"
  - Create account with email
  - Verify your email
  - Complete setup

- **If you already have an account:**
  - Click "Log In"
  - Enter your credentials

### Step 3: Navigate to API Keys

Once logged in:

1. Look for **"API Keys"** in the navigation menu (usually top right or sidebar)
2. Or go directly to: https://console.anthropic.com/settings/keys
3. You'll see a page titled "API Keys" or "API Access"

### Step 4: Create a New API Key

1. Click **"Create Key"** or **"New Key"** button
2. Give it a name (e.g., "AutoOps Project")
3. Click **"Create"** or **"Generate"**
4. **⚠️ IMPORTANT**: Copy the key immediately! It will look like:
   ```
   sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
5. **⚠️ WARNING**: You won't be able to see this key again after closing the dialog!

### Step 5: Add Key to Your Project

1. **Open** `backend/.env` file in a text editor
2. **Find** the line:
   ```
   ANTHROPIC_API_KEY=
   ```
3. **Paste** your API key after the `=`:
   ```
   ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
4. **Save** the file

---

## 🔍 Visual Guide

### What the Console Looks Like

```
┌─────────────────────────────────────────┐
│  Anthropic Console                      │
├─────────────────────────────────────────┤
│                                         │
│  [Dashboard] [API Keys] [Settings]     │
│                                         │
│  API Keys                               │
│  ────────────────────────────────────   │
│                                         │
│  [Create Key] button                   │
│                                         │
│  Existing Keys:                         │
│  • AutoOps Project (sk-ant-api03-...)  │
│  • Test Key (sk-ant-api03-...)         │
│                                         │
└─────────────────────────────────────────┘
```

### What the .env File Should Look Like

```
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
API_HOST=0.0.0.0
API_PORT=8000
TELEMETRY_URL=http://localhost:8001
POLL_INTERVAL_SECONDS=5.0
CLAUDE_MODEL=claude-sonnet-4-20250514
```

---

## ⚠️ Important Security Notes

1. **Never commit `.env` to Git** - It's already in `.gitignore`
2. **Don't share your API key** - Keep it private
3. **Don't paste it in chat/email** - Treat it like a password
4. **Rotate keys if exposed** - Delete old key, create new one

---

## 💰 Pricing Information

- **Free Tier**: Anthropic offers free credits for new accounts
- **Pay-as-you-go**: After free credits, pay per API call
- **Check usage**: Monitor usage in the console dashboard
- **Set limits**: You can set spending limits in account settings

**Note**: AutoOps uses Claude Sonnet 4, which is a paid model. Check current pricing at: https://www.anthropic.com/pricing

---

## 🧪 Test Your API Key

After adding the key, test it:

```powershell
# Test if key works
cd D:\Hackathons\16Jan26\autoops\backend
python -c "from anthropic import Anthropic; import os; from dotenv import load_dotenv; load_dotenv(); client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY')); print('✅ API Key is valid!')"
```

**Expected Output:**
```
✅ API Key is valid!
```

**If you get an error:**
- Check key is correct (no extra spaces)
- Check key starts with `sk-ant-api03-`
- Verify key is active in console

---

## 🐛 Troubleshooting

### "Invalid API key" Error

**Possible causes:**
1. Key copied incorrectly (extra spaces, missing characters)
2. Key not saved in `.env` file
3. Wrong file location (should be `backend/.env`)

**Fix:**
1. Re-copy key from console
2. Check `.env` file location: `D:\Hackathons\16Jan26\autoops\backend\.env`
3. Verify no extra spaces before/after key
4. Restart backend service after saving

### "API key not found" Error

**Possible causes:**
1. `.env` file doesn't exist
2. Key not in `.env` file
3. Wrong variable name

**Fix:**
1. Check `.env` file exists: `Test-Path backend\.env`
2. Open `.env` and verify `ANTHROPIC_API_KEY=` line exists
3. Ensure variable name is exactly `ANTHROPIC_API_KEY`

### "Rate limit exceeded" Error

**Possible causes:**
1. Free tier credits exhausted
2. Too many requests

**Fix:**
1. Check usage in console
2. Wait for rate limit reset
3. Upgrade account if needed

---

## 📞 Need Help?

- **Anthropic Documentation**: https://docs.anthropic.com
- **Anthropic Support**: Check console for support options
- **API Status**: https://status.anthropic.com

---

## ✅ Quick Checklist

- [ ] Account created at console.anthropic.com
- [ ] Logged into console
- [ ] Navigated to API Keys section
- [ ] Created new API key
- [ ] Copied key (starts with `sk-ant-api03-`)
- [ ] Added key to `backend/.env` file
- [ ] Saved `.env` file
- [ ] Verified key format is correct
- [ ] Ready to start backend!

---

## 🚀 After Adding API Key

Once you've added the key:

1. **Start Backend:**
   ```powershell
   cd D:\Hackathons\16Jan26\autoops\backend
   python -m uvicorn main:app --host 0.0.0.0 --port 8000
   ```

2. **Check logs** - Should see:
   ```
   INFO: AutoOps Backend Ready!
   ```

3. **Open browser**: `http://localhost:8000`

4. **Dashboard should load!** 🎉

---

**You're all set!** Once you have your API key, add it to `backend/.env` and start the services.

