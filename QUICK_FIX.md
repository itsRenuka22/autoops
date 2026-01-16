# Quick Fix: ERR_CONNECTION_REFUSED

## ✅ What I Just Fixed

1. ✅ Installed backend dependencies (FastAPI, Uvicorn, etc.)
2. ✅ Installed telemetry service dependencies
3. ✅ Created `.env` file (you need to add API key)
4. ✅ Initialized database

---

## 🚀 Next Steps

### Step 1: Add Your API Key

Edit `backend/.env` file and add your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-api03-YOUR_KEY_HERE
```

Get your key from: https://console.anthropic.com

### Step 2: Start the Services

**Open 2 PowerShell terminals:**

**Terminal 1 - Backend:**
```powershell
cd D:\Hackathons\16Jan26\autoops\backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**Terminal 2 - Telemetry Service:**
```powershell
cd D:\Hackathons\16Jan26\autoops\telemetry_service
python -m uvicorn server:app --host 0.0.0.0 --port 8001
```

### Step 3: Open Browser

Go to: `http://localhost:8000`

**✅ Dashboard should load!**

---

## ⚠️ Important Notes

- **Keep both terminals open** - Closing them stops the services
- **Add API key** - System needs Anthropic API key to work
- **Wait a few seconds** - Services need time to start

---

## 🐛 If Still Not Working

Check the terminal for errors. Common issues:

1. **API Key missing**: Add it to `backend/.env`
2. **Port in use**: Kill process using port 8000
3. **Dependencies**: Run `pip install -r requirements.txt` again

See `TROUBLESHOOTING_CONNECTION_REFUSED.md` for detailed help.

