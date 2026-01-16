# AutoOps Retool Dashboard - Setup Steps

## 🎯 Quick Setup Guide

Follow these steps to build your Retool dashboard.

---

## 📋 Prerequisites Checklist

Before starting, ensure you have:

- [ ] Retool account (sign up at [retool.com](https://retool.com))
- [ ] AutoOps backend running on `http://localhost:8000`
- [ ] Telemetry service running on `http://localhost:8001`
- [ ] Browser with Retool access

---

## 🚀 Step-by-Step Setup

### STEP 1: Start Backend Services

**Terminal 1 - Start Telemetry Service:**
```bash
cd telemetry_service
python -m uvicorn server:app --host 0.0.0.0 --port 8001
```

**Terminal 2 - Start Backend:**
```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**Verify Services:**
```bash
# Test backend
curl http://localhost:8000/health

# Test telemetry service
curl http://localhost:8001/health
```

Both should return `{"status": "healthy"}`

---

### STEP 2: Create Retool App

1. **Log into Retool**
   - Go to [retool.com](https://retool.com)
   - Sign in (or create free account)

2. **Create New App**
   - Click **"Create new"** button (top right)
   - Select **"Create new app"**
   - Name: `AutoOps Dashboard`
   - Template: **"Blank app"**
   - Click **"Create"**

---

### STEP 3: Configure API Resource

1. **Open Resources**
   - Click **"Resources"** in left sidebar
   - Or go to: Settings → Resources

2. **Create REST API Resource**
   - Click **"Create new"** → **"REST API"**
   - Fill in:
     ```
     Name: autoops_backend
     Base URL: http://localhost:8000
     Authentication: None
     ```
   - Click **"Create resource"**

3. **Test Connection**
   - Click **"Test"** button
   - Should see: `200 OK` response
   - If error: Check backend is running

---

### STEP 4: Create Dashboard Layout

1. **Add Main Container**
   - In your Retool app canvas
   - Click **"+"** → **"Container"**
   - Name: `main_container`
   - Set properties:
     ```
     Layout: Horizontal
     Gap: 16px
     Padding: 16px
     Background: #f5f5f5
     ```

2. **Add 3 Panel Containers**
   - Inside `main_container`, add **3 Containers**
   - Name them:
     - `panel_incident` (Panel 1)
     - `panel_timeline` (Panel 2)
     - `panel_intelligence` (Panel 3)
   - Set each panel:
     ```
     Width: 33% (or flex: 1)
     Background: #ffffff
     Padding: 16px
     Border radius: 8px
     Box shadow: 0 2px 4px rgba(0,0,0,0.1)
     ```

---

### STEP 5: Create Queries

Go to **Queries** panel (bottom of screen) and create:

#### Query 1: Dashboard Data
```
Name: dashboard
Resource: autoops_backend
Method: GET
Path: /api/dashboard
Run query automatically: ✅ Checked
Refresh interval: 2000 (2 seconds)
```

**Test**: Click **"Run"** → Should see JSON response

#### Query 2: Timeline
```
Name: timeline
Resource: autoops_backend
Method: GET
Path: /api/timeline/{{ dashboard.data?.active_incident?.id || 1 }}/latest?limit=50
Run query automatically: ✅ Checked
Refresh interval: 2000
Transform: {{ data.reverse() }}
```

**Note**: This uses JavaScript template syntax `{{ }}` to get incident ID

#### Query 3: Learning Progress
```
Name: learningProgress
Resource: autoops_backend
Method: GET
Path: /api/intelligence/learning-progress
Run query automatically: ✅ Checked
Refresh interval: 5000 (5 seconds)
```

#### Query 4: Top Actions
```
Name: topActions
Resource: autoops_backend
Method: GET
Path: /api/intelligence/top-actions?limit=10
Run query automatically: ✅ Checked
Refresh interval: 5000
```

---

### STEP 6: Build Panel 1 - Live Incident Overview

Inside `panel_incident` container:

1. **Add Title**
   - Component: **Text**
   - Text: `Live Incident Overview`
   - Font size: `18px`
   - Font weight: `Bold`

2. **Add Status**
   - Component: **Text**
   - Text: `{{ dashboard.data?.active_incident?.status || "No active incident" }}`
   - Font size: `16px`

3. **Add Severity Badge**
   - Component: **Badge**
   - Text: `{{ dashboard.data?.active_incident?.severity?.toUpperCase() || "N/A" }}`
   - Color: 
     ```javascript
     {{
       dashboard.data?.active_incident?.severity === "critical" ? "red" :
       dashboard.data?.active_incident?.severity === "high" ? "orange" :
       dashboard.data?.active_incident?.severity === "medium" ? "yellow" :
       dashboard.data?.active_incident?.severity === "low" ? "green" :
       "gray"
     }}
     ```

4. **Add Service Name**
   - Component: **Text**
   - Text: `Service: {{ dashboard.data?.active_incident?.service || "N/A" }}`

5. **Add Metrics Table**
   - Component: **Table**
   - Data source: `{{ dashboard.data?.latest_telemetry?.signals || [] }}`
   - Columns: `metric_name`, `value`, `unit`
   - Show header: Yes

---

### STEP 7: Build Panel 2 - Timeline

Inside `panel_timeline` container:

1. **Add Title**
   - Component: **Text**
   - Text: `Timeline`
   - Font size: `18px`
   - Font weight: `Bold`

2. **Add Scrollable Container**
   - Component: **Container**
   - Name: `timeline_scroll`
   - Height: `500px`
   - Overflow: `scroll`
   - Background: `#f8f9fa`

3. **Add Repeater**
   - Inside `timeline_scroll`
   - Component: **Repeater**
   - Data source: `{{ timeline.data || [] }}`
   - Direction: `Vertical`

4. **Design Event Item** (inside Repeater)
   - Add **Container**:
     - Background: `#ffffff`
     - Padding: `12px`
     - Border left: `4px solid #74b9ff`
   - Add **Text** components:
     - Event type: `{{ currentItem.event_type?.toUpperCase() }}`
     - Timestamp: `{{ new Date(currentItem.timestamp).toLocaleTimeString() }}`
     - Content: `{{ currentItem.content }}`
     - Reasoning: `{{ currentItem.reasoning }}` (if exists)

---

### STEP 8: Build Panel 3 - Intelligence

Inside `panel_intelligence` container:

1. **Add Title**
   - Component: **Text**
   - Text: `Intelligence & Learning`
   - Font size: `18px`
   - Font weight: `Bold`

2. **Add Stat Cards** (horizontal layout)
   - **Card 1**: Total Attempts
     - Value: `{{ learningProgress.data?.total_attempts || 0 }}`
   - **Card 2**: Success Rate
     - Value: `{{ ((learningProgress.data?.average_success_rate || 0) * 100).toFixed(1) }}%`
   - **Card 3**: Patterns Learned
     - Value: `{{ learningProgress.data?.unique_patterns_learned || 0 }}`

3. **Add Progress Bar**
   - Component: **Progress Bar**
   - Value: `{{ (learningProgress.data?.learning_confidence || 0) * 100 }}`
   - Max: `100`
   - Label: `Learning Confidence`

4. **Add Top Actions Table**
   - Component: **Table**
   - Data source: `{{ topActions.data || [] }}`
   - Columns: `signature`, `action`, `success_rate`, `attempts`

---

### STEP 9: Add Header & Footer

1. **Add Header** (at top of app)
   - Component: **Container**
   - Background: `#212529`
   - Padding: `16px`
   - Add **Text**: `AutoOps - Autonomous Incident Response`
   - Font color: `#ffffff`
   - Font size: `24px`

2. **Add Footer** (at bottom)
   - Component: **Text**
   - Text: `Last updated: {{ new Date().toLocaleTimeString() }}`
   - Font size: `12px`
   - Color: `#868e96`

---

### STEP 10: Test the Dashboard

1. **Start a Scenario**
   ```bash
   curl -X POST http://localhost:8001/scenarios/payment_timeout/start
   ```

2. **Watch Dashboard Update**
   - Panel 1 should show active incident
   - Panel 2 should show timeline events (auto-scrolling)
   - Panel 3 should show learning metrics

3. **Verify Auto-Refresh**
   - Wait 2 seconds
   - Data should update automatically
   - Timeline should show new events

---

## ✅ Verification Checklist

- [ ] Backend running on port 8000
- [ ] Telemetry service running on port 8001
- [ ] Retool app created
- [ ] API resource configured and tested
- [ ] All 4 queries created and running
- [ ] Panel 1 shows incident data
- [ ] Panel 2 shows timeline (scrollable)
- [ ] Panel 3 shows intelligence data
- [ ] Data updates automatically
- [ ] Scenario can be started
- [ ] Timeline auto-scrolls

---

## 🐛 Troubleshooting

### Query Not Working?
- Check backend is running: `curl http://localhost:8000/health`
- Check query path is correct
- Check resource name matches (`autoops_backend`)
- Look at query error message in Retool

### No Data Showing?
- Start a scenario first: `curl -X POST http://localhost:8001/scenarios/payment_timeout/start`
- Check query is running automatically
- Check data path in components (e.g., `dashboard.data?.active_incident`)

### Timeline Not Scrolling?
- Check container has `overflow: scroll`
- Check height is set (e.g., `500px`)
- Verify repeater data source is correct

### CORS Errors?
- Backend already has CORS configured
- If issues, check backend logs
- Ensure backend is on `localhost:8000`

---

## 🎯 Quick Reference

**API Endpoints:**
- Dashboard: `GET /api/dashboard`
- Timeline: `GET /api/timeline/{id}/latest?limit=50`
- Learning: `GET /api/intelligence/learning-progress`
- Top Actions: `GET /api/intelligence/top-actions?limit=10`

**Query Refresh Intervals:**
- Dashboard: 2000ms (2 seconds)
- Timeline: 2000ms (2 seconds)
- Learning Progress: 5000ms (5 seconds)
- Top Actions: 5000ms (5 seconds)

**Component Data Bindings:**
- Incident: `{{ dashboard.data?.active_incident }}`
- Telemetry: `{{ dashboard.data?.latest_telemetry?.signals }}`
- Timeline: `{{ timeline.data }}`
- Learning: `{{ learningProgress.data }}`
- Actions: `{{ topActions.data }}`

---

## 🚀 Next Steps After Setup

1. **Style the Dashboard**
   - Add colors matching severity levels
   - Improve spacing and layout
   - Add icons

2. **Add Scenario Controls**
   - Dropdown to select scenario
   - Button to start scenario
   - Show active instances

3. **Enhance Timeline**
   - Color-code by event type
   - Add icons for actions
   - Show confidence scores

4. **Add Charts**
   - Success rate over time
   - Action frequency chart
   - Pattern learning visualization

---

**You're all set! Start building your dashboard! 🎉**

