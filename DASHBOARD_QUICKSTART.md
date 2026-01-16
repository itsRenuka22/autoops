# Dashboard Quick Start Guide

## 🚀 Two Options Available

### Option A: Simple HTML Dashboard (Ready Now!)

**Already implemented!** Just start the backend and open `http://localhost:8000`

**Features:**
- ✅ Live incident overview
- ✅ Auto-scrolling timeline
- ✅ Intelligence panel
- ✅ Scenario controls
- ✅ Auto-refresh every 2 seconds
- ✅ Beautiful dark theme

**Steps:**
```bash
# 1. Start backend (serves dashboard automatically)
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# 2. Start telemetry service
cd telemetry_service
python -m uvicorn server:app --host 0.0.0.0 --port 8001

# 3. Open browser
# Go to: http://localhost:8000
```

**That's it!** The dashboard will load automatically.

---

### Option B: Retool Dashboard (Professional)

**For a more professional, customizable dashboard**

**Steps:**
1. Sign up at [retool.com](https://retool.com)
2. Create new app: "AutoOps Dashboard"
3. Follow the guide: `RETOOL_SETUP_COMPLETE.md`

**Time**: 30-60 minutes to set up
**Benefit**: More customization, professional look

---

## 📋 Which Should You Use?

### Use HTML Dashboard (Option A) if:
- ✅ You want to see it working **right now**
- ✅ You need a quick demo
- ✅ You don't want to sign up for Retool
- ✅ Simple is better

### Use Retool Dashboard (Option B) if:
- ✅ You want professional polish
- ✅ You need customization
- ✅ You want to integrate with other tools
- ✅ You have 30-60 minutes to set up

---

## 🎯 Recommended: Start with HTML, Upgrade to Retool Later

1. **Now**: Use HTML dashboard (`http://localhost:8000`)
2. **Later**: Build Retool dashboard for production

---

## 🧪 Test the HTML Dashboard

```bash
# Terminal 1: Start backend
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# Terminal 2: Start telemetry
cd telemetry_service  
python -m uvicorn server:app --host 0.0.0.0 --port 8001

# Terminal 3: Start a scenario
curl -X POST http://localhost:8001/scenarios/payment_timeout/start

# Open browser: http://localhost:8000
# Watch the dashboard update in real-time!
```

---

## 📸 What You'll See

**HTML Dashboard Features:**
- **Header**: AutoOps branding with gradient
- **3 Cards**: Incident, Intelligence, Health
- **Timeline**: Auto-scrolling event feed
- **Controls**: Buttons to start scenarios
- **Auto-refresh**: Updates every 2 seconds
- **Dark Theme**: Professional dark UI

**Retool Dashboard Features:**
- Same functionality
- More customization options
- Professional Retool UI
- Better for production use

---

## ✅ Both Options Are Ready!

- **HTML Dashboard**: `frontend/index.html` ✅ Implemented
- **Retool Guide**: `RETOOL_SETUP_COMPLETE.md` ✅ Complete instructions

**Choose what works best for you!** 🎉

