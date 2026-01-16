# How to Start Services for Testing

## 🚀 Quick Start Guide

The services need to be started manually in separate terminals. Here's how:

---

## Option 1: PowerShell (Recommended for Windows)

### Terminal 1 - Telemetry Service

Open PowerShell and run:
```powershell
cd D:\Hackathons\16Jan26\autoops\telemetry_service
python -m uvicorn server:app --host 0.0.0.0 --port 8001
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

**✅ Keep this terminal open!**

---

### Terminal 2 - Backend (Serves Dashboard)

Open a **NEW** PowerShell window and run:
```powershell
cd D:\Hackathons\16Jan26\autoops\backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Initializing database...
INFO:     Database initialized at: ...
INFO:     Telemetry service is healthy
INFO:     Starting orchestration loop...
INFO:     AutoOps Backend Ready!
INFO:     API available at: http://0.0.0.0:8000
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**✅ Keep this terminal open!**

---

## Option 2: Using the Test Script

After starting both services manually, run:

```powershell
cd D:\Hackathons\16Jan26\autoops
.\test_dashboard.ps1
```

Or run the tests manually:

```powershell
# Test backend
Invoke-RestMethod -Uri "http://localhost:8000/health"

# Test telemetry
Invoke-RestMethod -Uri "http://localhost:8001/health"

# Start scenario
Invoke-RestMethod -Uri "http://localhost:8001/scenarios/payment_timeout/start" -Method Post

# Check dashboard
Invoke-RestMethod -Uri "http://localhost:8000/api/dashboard"
```

---

## Option 3: Batch Script (Alternative)

Create `start_services.bat`:

```batch
@echo off
echo Starting AutoOps Services...

start "Telemetry Service" cmd /k "cd /d D:\Hackathons\16Jan26\autoops\telemetry_service && python -m uvicorn server:app --host 0.0.0.0 --port 8001"
timeout /t 2 /nobreak >nul

start "Backend Service" cmd /k "cd /d D:\Hackathons\16Jan26\autoops\backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000"
timeout /t 2 /nobreak >nul

echo.
echo Services started! Open http://localhost:8000 in your browser
echo Press any key to exit...
pause >nul
```

Then double-click `start_services.bat`

---

## ✅ Verification Steps

After starting both services:

1. **Open browser**: Go to `http://localhost:8000`
2. **You should see**: AutoOps Dashboard with dark theme
3. **Click**: "Start Payment Timeout" button
4. **Watch**: Dashboard updates automatically every 2 seconds

---

## 🐛 Troubleshooting

### "Port already in use"
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

### "Module not found"
```powershell
# Install dependencies
cd backend
pip install -r requirements.txt

cd ../telemetry_service
pip install -r requirements.txt
```

### "Database error"
```powershell
# Initialize database
cd backend
python -m scripts.setup_db
```

---

## 📊 What Success Looks Like

**Terminal 1 (Telemetry):**
- Shows "Uvicorn running on http://0.0.0.0:8001"
- No errors

**Terminal 2 (Backend):**
- Shows "AutoOps Backend Ready!"
- Shows "Orchestration loop started"
- Shows "Telemetry service is healthy"

**Browser:**
- Dashboard loads at `http://localhost:8000`
- Dark theme displays
- All panels visible

---

## 🎯 Next Steps After Starting

1. ✅ Both services running
2. ✅ Dashboard opens in browser
3. ✅ Start a scenario
4. ✅ Watch dashboard update
5. ✅ Verify timeline fills with events

**You're ready to test!** 🚀

