# Testing Guide - AutoOps Dashboard

## 🧪 Step-by-Step Testing Instructions

Follow these steps to test the dashboard and verify everything is working.

---

## Step 1: Start Backend Services

### Terminal 1 - Start Telemetry Service

```bash
cd telemetry_service
python -m uvicorn server:app --host 0.0.0.0 --port 8001
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

**✅ Success**: Server running on port 8001

---

### Terminal 2 - Start Backend (Serves Dashboard)

```bash
cd backend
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

**✅ Success**: 
- Database initialized
- Telemetry service connected
- Orchestration loop started
- Dashboard available at `http://localhost:8000`

---

## Step 2: Verify Services Are Running

### Test Backend Health

```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "autoops-backend",
  "telemetry_service": "healthy",
  "timestamp": "2026-01-16T..."
}
```

**✅ Success**: Backend is healthy

---

### Test Telemetry Service Health

```bash
curl http://localhost:8001/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "telemetry-service",
  "active_instances": 0,
  "available_scenarios": ["payment_timeout", "db_pool_exhaustion", "rate_limit_breach"]
}
```

**✅ Success**: Telemetry service is healthy

---

### Test Dashboard Endpoint

```bash
curl http://localhost:8000/api/dashboard
```

**Expected Response:**
```json
{
  "active_incident": null,
  "latest_telemetry": null,
  "timeline": [],
  "intelligence": {
    "top_actions": [],
    "total_learned_patterns": 0,
    "last_updated": "..."
  },
  "timestamp": "..."
}
```

**✅ Success**: Dashboard API is working

---

## Step 3: Open Dashboard in Browser

1. **Open your browser** (Chrome, Firefox, Edge, etc.)
2. **Navigate to**: `http://localhost:8000`
3. **You should see**: The AutoOps Dashboard with dark theme

**✅ Success**: Dashboard loads

**What you should see:**
- Header: "🤖 AutoOps Dashboard"
- 3 cards: "Active Incident", "Intelligence Summary", "System Health"
- Timeline section (empty initially)
- Scenario Controls section with 3 buttons

---

## Step 4: Start a Scenario

### Option A: Use Dashboard Button

1. Click **"Start Payment Timeout"** button
2. You should see: `✓ Scenario started! Instance: payment_timeout_xxxxx`
3. Status turns green

**✅ Success**: Scenario started via dashboard

---

### Option B: Use curl Command

**Terminal 3:**
```bash
curl -X POST http://localhost:8001/scenarios/payment_timeout/start
```

**Expected Response:**
```json
{
  "instance_id": "payment_timeout_abc123",
  "scenario_id": "payment_timeout",
  "total_frames": 20
}
```

**✅ Success**: Scenario started

---

## Step 5: Watch Dashboard Update

After starting a scenario, watch the dashboard:

### What Should Happen:

1. **Within 2 seconds**: Dashboard auto-refreshes
2. **Active Incident Card** shows:
   - Service: `payment-service`
   - Status: `ACTIVE` (red badge)
   - Severity: `MEDIUM` or `HIGH` (color-coded)
   - Created timestamp

3. **System Health Card** shows:
   - Backend: ✓ Running
   - Telemetry: ✓ Connected
   - Active Incident: Yes
   - Latest Frame: Frame #0, #1, #2...

4. **Timeline** starts filling with events:
   - `TELEMETRY` events (blue)
   - `ANALYSIS` events (purple)
   - `DECISION` events (pink)
   - `ACTION` events (green)
   - `OUTCOME` events (yellow)

5. **Timeline auto-scrolls** to show newest events

6. **Intelligence Panel** updates:
   - Patterns learned increases
   - Top actions appear
   - Learning confidence grows

**✅ Success**: Dashboard is updating in real-time!

---

## Step 6: Verify Timeline Events

Watch the timeline section. You should see events like:

```
TELEMETRY
Processing frame 1 for payment_timeout
🕐 2:32:15 PM

ANALYSIS
Severity: high, Recommended: ['create_ticket', 'escalate_severity']
💭 Analysis reasoning from Claude...
🎯 Confidence: 85%

DECISION
Decision: create_ticket
💭 Reason: Creating ticket for tracking...
🎯 Confidence: 90%

ACTION
Created ticket INC-1-143215: [P2] Incident detected in payment-service
Action: create_ticket
🕐 2:32:16 PM

OUTCOME
Action result: partial (success=true)
🕐 2:32:17 PM
```

**✅ Success**: Timeline shows complete sense-decide-act-learn cycle

---

## Step 7: Check Backend Logs

Look at **Terminal 2** (backend). You should see logs like:

```
INFO: Processing frame 1 for payment_timeout
INFO: Generated signature: payment-service:latency_high_errors_elevated
INFO: Running analyzer agent...
INFO: Analysis: severity=high, confidence=0.85, actions=['create_ticket', 'escalate_severity']
INFO: Running decision agent...
INFO: Decision: action=create_ticket, confidence=0.90, reason=...
INFO: Action create_ticket executed successfully for incident 1
INFO: Incident 1 resolved
```

**✅ Success**: Backend is processing frames and making decisions

---

## Step 8: Test Multiple Scenarios

Try starting different scenarios:

```bash
# Start database pool exhaustion
curl -X POST http://localhost:8001/scenarios/db_pool_exhaustion/start

# Start rate limit breach
curl -X POST http://localhost:8001/scenarios/rate_limit_breach/start
```

**✅ Success**: Different scenarios work correctly

---

## Step 9: Verify Learning Progress

After several actions, check Intelligence Panel:

1. **Total Attempts** should increase
2. **Success Rate** should show percentage
3. **Patterns Learned** should show number of unique signatures
4. **Top Actions Table** should show:
   - Action names
   - Success rates
   - Number of attempts

**✅ Success**: Learning system is tracking outcomes

---

## Step 10: Test Auto-Refresh

1. **Watch "Last updated"** timestamp in header
2. **Should update every 2 seconds**
3. **Timeline should add new events** automatically
4. **No need to refresh page**

**✅ Success**: Auto-refresh is working

---

## Step 11: Test Timeline Auto-Scroll

1. **Scroll up** in timeline
2. **New events arrive** - should NOT auto-scroll (you scrolled up)
3. **Scroll back to bottom**
4. **New events arrive** - should auto-scroll to bottom

**✅ Success**: Smart auto-scroll works correctly

---

## 🐛 Troubleshooting

### Problem: Dashboard shows "Loading..." forever

**Check:**
```bash
# Is backend running?
curl http://localhost:8000/health

# Check browser console (F12) for errors
# Common issue: CORS errors
```

**Fix:**
- Ensure backend is running on port 8000
- Check CORS is configured (already done in code)
- Try hard refresh (Ctrl+F5)

---

### Problem: No data showing

**Check:**
```bash
# Is telemetry service running?
curl http://localhost:8001/health

# Did you start a scenario?
curl http://localhost:8001/instances
```

**Fix:**
- Start telemetry service
- Start a scenario first
- Wait 2-3 seconds for first update

---

### Problem: Timeline not updating

**Check:**
- Backend logs show processing frames?
- Dashboard API returns data?
```bash
curl http://localhost:8000/api/dashboard | jq
```

**Fix:**
- Ensure orchestration loop is running
- Check backend logs for errors
- Verify scenario is active

---

### Problem: "Telemetry service is not available"

**Check:**
```bash
# Is telemetry service running?
curl http://localhost:8001/health
```

**Fix:**
- Start telemetry service on port 8001
- Check firewall isn't blocking
- Verify port 8001 is not in use

---

### Problem: CORS errors in browser console

**Check:**
- Backend CORS configuration (already set to allow all)
- Browser console shows CORS error?

**Fix:**
- Backend already has CORS configured
- If still issues, check backend logs
- Try different browser

---

## ✅ Success Checklist

- [ ] Backend starts without errors
- [ ] Telemetry service starts without errors
- [ ] Dashboard loads at `http://localhost:8000`
- [ ] Health endpoints return 200 OK
- [ ] Scenario can be started
- [ ] Dashboard shows active incident
- [ ] Timeline displays events
- [ ] Timeline auto-scrolls
- [ ] Data updates every 2 seconds
- [ ] Intelligence panel shows learning data
- [ ] Backend logs show processing
- [ ] Multiple scenarios work

---

## 🎯 Expected Behavior Summary

### Initial State (No Scenario)
- Dashboard shows "No active incident"
- Timeline shows "No events yet"
- Intelligence shows "No learning data yet"
- Health shows services running

### After Starting Scenario
- **Within 2 seconds**: Incident appears
- **Every 2 seconds**: New events appear in timeline
- **Timeline auto-scrolls**: Shows newest events
- **Intelligence updates**: Shows learning progress
- **Backend processes**: Logs show sense-decide-act-learn cycle

### After 20-30 seconds
- Multiple events in timeline
- Learning data accumulating
- Success rates calculated
- Patterns learned increasing

---

## 🚀 Quick Test Script

Run this to test everything at once:

```bash
#!/bin/bash

echo "Testing AutoOps Dashboard..."

# Test backend
echo "1. Testing backend..."
curl -s http://localhost:8000/health | grep -q "healthy" && echo "✅ Backend OK" || echo "❌ Backend FAILED"

# Test telemetry
echo "2. Testing telemetry..."
curl -s http://localhost:8001/health | grep -q "healthy" && echo "✅ Telemetry OK" || echo "❌ Telemetry FAILED"

# Test dashboard API
echo "3. Testing dashboard API..."
curl -s http://localhost:8000/api/dashboard | grep -q "timestamp" && echo "✅ Dashboard API OK" || echo "❌ Dashboard API FAILED"

# Start scenario
echo "4. Starting scenario..."
SCENARIO=$(curl -s -X POST http://localhost:8001/scenarios/payment_timeout/start | grep -o '"instance_id":"[^"]*"' | cut -d'"' -f4)
echo "✅ Scenario started: $SCENARIO"

# Wait and check
echo "5. Waiting 5 seconds..."
sleep 5

# Check dashboard has data
echo "6. Checking dashboard data..."
curl -s http://localhost:8000/api/dashboard | grep -q "active_incident" && echo "✅ Dashboard has data" || echo "❌ No data yet"

echo ""
echo "Test complete! Open http://localhost:8000 to see the dashboard"
```

---

## 📊 What Success Looks Like

**Dashboard:**
- ✅ Beautiful dark theme loads
- ✅ All 3 panels display correctly
- ✅ Timeline fills with color-coded events
- ✅ Data updates automatically
- ✅ Scenario buttons work
- ✅ No console errors

**Backend:**
- ✅ Processes frames continuously
- ✅ Makes decisions using Claude
- ✅ Executes actions
- ✅ Learns from outcomes
- ✅ Logs show complete cycle

**System:**
- ✅ Autonomous operation
- ✅ No human intervention needed
- ✅ Visible learning over time
- ✅ Complete sense-decide-act-learn cycle

---

## 🎉 You're Done!

If all checks pass, your dashboard is working perfectly! 

**Next Steps:**
- Try different scenarios
- Watch the learning progress
- Show it off in your demo!

**Questions?** Check the logs or browser console for detailed error messages.

