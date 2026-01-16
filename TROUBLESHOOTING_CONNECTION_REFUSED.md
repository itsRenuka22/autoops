# Troubleshooting: ERR_CONNECTION_REFUSED

## Problem
Getting `ERR_CONNECTION_REFUSED` when accessing `http://localhost:8000/`

This means the backend service is **not running**.

---

## ✅ Solution: Start the Backend Service

### Step 1: Open PowerShell Terminal

Open a **new PowerShell window** (keep it open - this will run the service)

### Step 2: Navigate to Backend Directory

```powershell
cd D:\Hackathons\16Jan26\autoops\backend
```

### Step 3: Check Dependencies

```powershell
# Check if Python can import required modules
python -c "import fastapi, uvicorn, anthropic; print('All dependencies OK')"
```

**If you get errors**, install dependencies:
```powershell
pip install -r requirements.txt
```

### Step 4: Check Environment Variables

```powershell
# Check if .env file exists
Test-Path .env

# If it doesn't exist, create it
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Created .env file - please add your ANTHROPIC_API_KEY"
}
```

**Important**: You need `ANTHROPIC_API_KEY` in `.env` file:
```
ANTHROPIC_API_KEY=sk-ant-api03-...
```

### Step 5: Initialize Database (if needed)

```powershell
cd ..
python -m scripts.setup_db
```

### Step 6: Start the Backend Service

```powershell
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
==================================================
AutoOps Backend Starting
==================================================
INFO:     Initializing database...
INFO:     Database initialized at: backend/data/autoops.db
INFO:     Telemetry service is healthy
INFO:     Starting orchestration loop...
INFO:     AutoOps Backend Ready!
INFO:     API available at: http://0.0.0.0:8000
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**✅ Success**: You should see "Uvicorn running on http://0.0.0.0:8000"

### Step 7: Keep Terminal Open

**IMPORTANT**: Keep this PowerShell window open! Closing it will stop the service.

### Step 8: Open Browser

Now open your browser and go to:
```
http://localhost:8000
```

**✅ Success**: Dashboard should load!

---

## 🐛 Common Issues

### Issue 1: "ModuleNotFoundError"

**Error:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```powershell
cd backend
pip install -r requirements.txt
```

---

### Issue 2: "Port 8000 already in use"

**Error:**
```
ERROR:    [Errno 48] Address already in use
```

**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual number)
taskkill /PID <PID> /F

# Or use different port
python -m uvicorn main:app --host 0.0.0.0 --port 8001
```

---

### Issue 3: "Database is locked"

**Error:**
```
Error: database is locked
```

**Solution:**
```powershell
# Close any other processes accessing the database
# Or delete and reinitialize
Remove-Item backend/data/autoops.db -ErrorAction SilentlyContinue
python -m scripts.setup_db
```

---

### Issue 4: "Telemetry service is not available"

**Warning:**
```
WARNING: Telemetry service is not available
```

**Solution:**
Start telemetry service in a **separate terminal**:

**Terminal 2:**
```powershell
cd D:\Hackathons\16Jan26\autoops\telemetry_service
python -m uvicorn server:app --host 0.0.0.0 --port 8001
```

---

### Issue 5: "Invalid API key"

**Error:**
```
Error: Invalid API key
```

**Solution:**
1. Check `.env` file exists in `backend/` directory
2. Add your Anthropic API key:
   ```
   ANTHROPIC_API_KEY=sk-ant-api03-...
   ```
3. Get API key from: https://console.anthropic.com

---

### Issue 6: Service starts but immediately stops

**Check logs for errors:**
- Look for Python errors in the terminal
- Check if dependencies are installed
- Verify `.env` file has correct API key

---

## 🔍 Verification Steps

### Check if Service is Running

```powershell
# Test health endpoint
Invoke-RestMethod -Uri "http://localhost:8000/health"

# Should return:
# {
#   "status": "healthy",
#   "service": "autoops-backend",
#   ...
# }
```

### Check Port

```powershell
# Check if port 8000 is listening
netstat -ano | findstr :8000

# Should show LISTENING
```

### Check Process

```powershell
# Check if Python process is running
Get-Process python -ErrorAction SilentlyContinue
```

---

## 📋 Complete Startup Checklist

- [ ] PowerShell terminal open
- [ ] Navigated to `backend/` directory
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file exists with `ANTHROPIC_API_KEY`
- [ ] Database initialized (`python -m scripts.setup_db`)
- [ ] Backend service started (`python -m uvicorn main:app --port 8000`)
- [ ] Terminal shows "Uvicorn running on http://0.0.0.0:8000"
- [ ] Terminal stays open (don't close it!)
- [ ] Browser can access `http://localhost:8000`

---

## 🚀 Quick Start Script

Create `start_backend.ps1`:

```powershell
# Start Backend Service
Write-Host "Starting AutoOps Backend..." -ForegroundColor Yellow

cd D:\Hackathons\16Jan26\autoops\backend

# Check dependencies
Write-Host "Checking dependencies..." -ForegroundColor Gray
python -c "import fastapi, uvicorn" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
}

# Check .env
if (-not (Test-Path .env)) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    if (Test-Path .env.example) {
        Copy-Item .env.example .env
        Write-Host "Please add ANTHROPIC_API_KEY to .env file" -ForegroundColor Red
    }
}

# Initialize database
Write-Host "Initializing database..." -ForegroundColor Gray
cd ..
python -m scripts.setup_db 2>&1 | Out-Null
cd backend

# Start service
Write-Host "Starting backend on http://localhost:8000..." -ForegroundColor Green
Write-Host "Keep this window open!" -ForegroundColor Yellow
Write-Host ""

python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Then run:
```powershell
.\start_backend.ps1
```

---

## ✅ Success Indicators

When everything is working:

1. **Terminal shows:**
   ```
   INFO:     Uvicorn running on http://0.0.0.0:8000
   ```

2. **Browser shows:**
   - AutoOps Dashboard loads
   - Dark theme displays
   - No connection errors

3. **Health check works:**
   ```powershell
   Invoke-RestMethod -Uri "http://localhost:8000/health"
   # Returns: {"status": "healthy", ...}
   ```

---

## 🎯 Next Steps After Backend Starts

1. **Start Telemetry Service** (Terminal 2):
   ```powershell
   cd D:\Hackathons\16Jan26\autoops\telemetry_service
   python -m uvicorn server:app --host 0.0.0.0 --port 8001
   ```

2. **Open Dashboard**: `http://localhost:8000`

3. **Start Scenario**: Click "Start Payment Timeout" button

4. **Watch it work!** Dashboard updates automatically

---

## 💡 Pro Tips

- **Keep terminals open**: Services run in foreground
- **Check terminal for errors**: Errors will show in the terminal
- **Use separate terminals**: One for backend, one for telemetry
- **Check firewall**: Windows Firewall might block ports
- **Try different browser**: Sometimes browser cache causes issues

---

**The key is: Keep the PowerShell terminal open where you started the service!**

If you close it, the service stops and you'll get `ERR_CONNECTION_REFUSED` again.

