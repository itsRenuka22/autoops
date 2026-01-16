# Complete Retool Dashboard Setup Guide

This guide provides step-by-step instructions to build the AutoOps dashboard in Retool.

---

## 🎯 Overview

We'll build a 3-panel dashboard that displays:
1. **Live Incident Overview** - Active incident status, severity, metrics
2. **Timeline** - Auto-scrolling event feed
3. **Intelligence Panel** - Learning progress and action scores

---

## Step 1: Create Retool App

1. **Sign up/Login to Retool**
   - Go to [retool.com](https://retool.com)
   - Create free account or login

2. **Create New App**
   - Click **"Create new"** → **"Create new app"**
   - Name: `AutoOps Dashboard`
   - Template: **"Blank app"**
   - Click **"Create"**

---

## Step 2: Configure API Resource

1. **Go to Resources**
   - Click **"Resources"** in left sidebar
   - Or: Settings → Resources

2. **Create REST API Resource**
   - Click **"Create new"** → **"REST API"**
   - Configure:
     ```
     Name: autoops_backend
     Base URL: http://localhost:8000
     Authentication: None
     Headers: (leave empty)
     ```
   - Click **"Create resource"**

3. **Test Connection**
   - Click **"Test"** button
   - Should see: `200 OK` response
   - If error: Ensure backend is running on port 8000

---

## Step 3: Create Queries

Go to **Queries** panel (bottom of screen) and create these queries:

### Query 1: Dashboard Data
```
Name: dashboard
Resource: autoops_backend
Method: GET
Path: /api/dashboard
Run query automatically: ✅ Checked
Refresh interval: 2000 (2 seconds)
```

**Test**: Click **"Run"** → Should see JSON with `active_incident`, `timeline`, `intelligence`

### Query 2: Timeline
```
Name: timeline
Resource: autoops_backend
Method: GET
Path: /api/timeline/{{ dashboard.data?.active_incident?.id || 1 }}/latest?limit=50
Run query automatically: ✅ Checked
Refresh interval: 2000
Transform: {{ data.reverse() }}
```

**Note**: Uses JavaScript template `{{ }}` to get incident ID dynamically

### Query 3: Learning Progress
```
Name: learningProgress
Resource: autoops_backend
Method: GET
Path: /api/intelligence/learning-progress
Run query automatically: ✅ Checked
Refresh interval: 5000 (5 seconds)
```

### Query 4: Top Actions
```
Name: topActions
Resource: autoops_backend
Method: GET
Path: /api/intelligence/top-actions?limit=10
Run query automatically: ✅ Checked
Refresh interval: 5000
```

### Query 5: List Scenarios (Optional)
```
Name: scenarios
Resource: autoops_backend
Method: GET
Path: /api/scenarios
Run query automatically: ✅ Checked (on page load only)
```

### Query 6: Start Scenario (Manual)
```
Name: startScenario
Resource: autoops_backend
Method: POST
Path: /api/scenarios/{{ scenarioSelector.value }}/start
Run query automatically: ❌ Unchecked (manual trigger)
```

---

## Step 4: Build Dashboard Layout

### 4.1 Create Main Container

1. **Add Container**
   - Click **"+"** → **"Container"**
   - Name: `mainContainer`
   - Set properties:
     ```
     Layout: Horizontal
     Gap: 16px
     Padding: 16px
     Background: #f5f5f5
     ```

### 4.2 Create 3 Panel Containers

Inside `mainContainer`, add **3 Containers**:

**Panel 1: Incident Overview**
- Name: `panelIncident`
- Width: `33%` (or flex: 1)
- Background: `#ffffff`
- Padding: `16px`
- Border radius: `8px`
- Box shadow: `0 2px 4px rgba(0,0,0,0.1)`

**Panel 2: Timeline**
- Name: `panelTimeline`
- Width: `33%`
- Background: `#ffffff`
- Padding: `16px`
- Border radius: `8px`

**Panel 3: Intelligence**
- Name: `panelIntelligence`
- Width: `33%`
- Background: `#ffffff`
- Padding: `16px`
- Border radius: `8px`

---

## Step 5: Build Panel 1 - Live Incident Overview

Inside `panelIncident`:

### 5.1 Add Title
- Component: **Text**
- Text: `Live Incident Overview`
- Font size: `18px`
- Font weight: `Bold`
- Margin bottom: `12px`

### 5.2 Add Status Display
- Component: **Text**
- Text: 
  ```javascript
  {{ dashboard.data?.active_incident?.status?.toUpperCase() || "NO ACTIVE INCIDENT" }}
  ```
- Font size: `16px`
- Color: 
  ```javascript
  {{
    dashboard.data?.active_incident?.status === "active" ? "#ff4444" :
    dashboard.data?.active_incident?.status === "resolved" ? "#44ff44" :
    "#868e96"
  }}
  ```

### 5.3 Add Severity Badge
- Component: **Badge**
- Text: 
  ```javascript
  {{ dashboard.data?.active_incident?.severity?.toUpperCase() || "N/A" }}
  ```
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

### 5.4 Add Service Name
- Component: **Text**
- Text: 
  ```javascript
  Service: {{ dashboard.data?.active_incident?.service || "N/A" }}
  ```
- Font size: `14px`
- Color: `#495057`

### 5.5 Add Telemetry Metrics Table
- Component: **Table**
- Data source: 
  ```javascript
  {{ dashboard.data?.latest_telemetry?.signals || [] }}
  ```
- Columns:
  - `metric_name` (Text)
  - `value` (Number, format: `{{ currentCell.toFixed(2) }}`)
  - `unit` (Text)
- Show header: Yes
- Pagination: Disabled
- Row height: `40px`

---

## Step 6: Build Panel 2 - Timeline

Inside `panelTimeline`:

### 6.1 Add Title
- Component: **Text**
- Text: `Timeline`
- Font size: `18px`
- Font weight: `Bold`

### 6.2 Add Scrollable Container
- Component: **Container**
- Name: `timelineScroll`
- Height: `500px`
- Overflow: `scroll`
- Background: `#f8f9fa`
- Padding: `12px`
- Border radius: `4px`

### 6.3 Add Repeater
- Inside `timelineScroll`
- Component: **Repeater**
- Data source: 
  ```javascript
  {{ timeline.data || [] }}
  ```
- Direction: `Vertical`
- Gap: `8px`

### 6.4 Design Timeline Event Item

Inside the Repeater, add:

**Container** (for each event):
- Background: `#ffffff`
- Padding: `12px`
- Border radius: `4px`
- Border left: 
  ```javascript
  4px solid {{
    currentItem.event_type === "telemetry" ? "#74b9ff" :
    currentItem.event_type === "analysis" ? "#a29bfe" :
    currentItem.event_type === "decision" ? "#fd79a8" :
    currentItem.event_type === "action" ? "#00b894" :
    currentItem.event_type === "outcome" ? "#fdcb6e" :
    "#95a5a6"
  }}
  ```
- Box shadow: `0 1px 2px rgba(0,0,0,0.1)`

**Event Type Badge**:
- Component: **Badge**
- Text: 
  ```javascript
  {{ currentItem.event_type?.toUpperCase() }}
  ```
- Color: Same as border color above

**Timestamp**:
- Component: **Text**
- Text: 
  ```javascript
  {{ new Date(currentItem.timestamp).toLocaleTimeString() }}
  ```
- Font size: `12px`
- Color: `#868e96`

**Content**:
- Component: **Text**
- Text: 
  ```javascript
  {{ currentItem.content }}
  ```
- Font size: `14px`
- Margin top: `4px`

**Reasoning** (conditional):
- Component: **Text**
- Text: 
  ```javascript
  {{ currentItem.reasoning || "" }}
  ```
- Font size: `12px`
- Color: `#495057`
- Font style: `Italic`
- Margin top: `4px`
- Show when: 
  ```javascript
  {{ currentItem.reasoning ? true : false }}
  ```

**Action Taken** (conditional):
- Component: **Badge**
- Text: 
  ```javascript
  {{ currentItem.action_taken || "" }}
  ```
- Color: `blue`
- Show when: 
  ```javascript
  {{ currentItem.action_taken ? true : false }}
  ```

### 6.5 Auto-Scroll Setup

Add **Event Handler** to `timelineScroll`:
- Event: `onMount` and `onDataChange`
- Action: JavaScript
- Code:
  ```javascript
  // Auto-scroll to bottom when new events arrive
  setTimeout(() => {
    const container = document.querySelector('[data-testid="timelineScroll"]');
    if (container) {
      container.scrollTop = container.scrollHeight;
    }
  }, 100);
  ```

---

## Step 7: Build Panel 3 - Intelligence

Inside `panelIntelligence`:

### 7.1 Add Title
- Component: **Text**
- Text: `Intelligence & Learning`
- Font size: `18px`
- Font weight: `Bold`

### 7.2 Add Stat Cards (Horizontal Layout)

Add **Container** with horizontal layout:
- Layout: `Horizontal`
- Gap: `12px`

**Card 1: Total Attempts**
- Component: **Container**
- Background: `#f8f9fa`
- Padding: `16px`
- Border radius: `8px`
- Add **Text**: 
  ```javascript
  {{ learningProgress.data?.total_attempts || 0 }}
  ```
  - Font size: `24px`
  - Font weight: `Bold`
  - Color: `#4a9eff`
- Add **Text**: `Total Attempts`
  - Font size: `12px`
  - Color: `#666`

**Card 2: Success Rate**
- Same structure as Card 1
- Value: 
  ```javascript
  {{ ((learningProgress.data?.average_success_rate || 0) * 100).toFixed(1) }}%
  ```

**Card 3: Patterns Learned**
- Same structure as Card 1
- Value: 
  ```javascript
  {{ learningProgress.data?.unique_patterns_learned || 0 }}
  ```

### 7.3 Add Learning Confidence Bar
- Component: **Progress Bar**
- Value: 
  ```javascript
  {{ (learningProgress.data?.learning_confidence || 0) * 100 }}
  ```
- Max: `100`
- Label: `Learning Confidence`
- Color: `#00b894`

### 7.4 Add Top Actions Table
- Component: **Table**
- Data source: 
  ```javascript
  {{ topActions.data || [] }}
  ```
- Columns:
  - `signature` (Text, truncate to 30 chars)
  - `action` (Badge)
  - `success_rate` (Number, format: 
    ```javascript
    {{ (currentCell * 100).toFixed(1) }}%
    ```
  - `attempts` (Number)
  - `successes` (Number)
- Show header: Yes
- Pagination: Disabled
- Row height: `40px`

---

## Step 8: Add Header & Footer

### 8.1 Add Header (at top of app)

- Component: **Container**
- Background: `#212529`
- Padding: `16px`
- Add **Text**: `AutoOps - Autonomous Incident Response`
- Font color: `#ffffff`
- Font size: `24px`
- Font weight: `Bold`
- Text align: `Center`

### 8.2 Add Footer (at bottom)

- Component: **Text**
- Text: 
  ```javascript
  Last updated: {{ new Date().toLocaleTimeString() }}
  ```
- Font size: `12px`
- Color: `#868e96`
- Text align: `Center`

---

## Step 9: Add Scenario Controls (Optional)

### 9.1 Add Control Panel

- Component: **Container**
- Position: Top right (or separate section)
- Background: `#ffffff`
- Padding: `16px`
- Border radius: `8px`

### 9.2 Add Scenario Selector

- Component: **Select**
- Options: 
  ```javascript
  {{ scenarios.data?.map(s => ({ label: s.name, value: s.id })) || [] }}
  ```
- Default value: `payment_timeout`
- Name: `scenarioSelector`

### 9.3 Add Start Button

- Component: **Button**
- Text: `Start Scenario`
- Action: Run query `startScenario`
- On success: Show notification
- Color: `#4a9eff`

---

## Step 10: Styling & Polish

### 10.1 Color Scheme

Go to **App Settings** → **Theme**:
- Primary: `#4dabf7` (blue)
- Success: `#51cf66` (green)
- Warning: `#ffd43b` (yellow)
- Danger: `#ff6b6b` (red)

### 10.2 Add Loading States

For each query, add loading indicator:
- Component: **Text**
- Text: `Loading...`
- Show when: 
  ```javascript
  {{ dashboard.isLoading }}
  ```

### 10.3 Add Error States

For each query, add error display:
- Component: **Text**
- Text: 
  ```javascript
  Error: {{ dashboard.error?.message || "Unknown error" }}
  ```
- Color: `#ff4444`
- Show when: 
  ```javascript
  {{ dashboard.error ? true : false }}
  ```

### 10.4 Add Empty States

When no active incident:
- Component: **Text**
- Text: `No active incident. Start a scenario to see the system in action!`
- Color: `#868e96`
- Show when: 
  ```javascript
  {{ !dashboard.data?.active_incident }}
  ```

---

## Step 11: Testing

### 11.1 Start Backend Services

```bash
# Terminal 1: Telemetry Service
cd telemetry_service
python -m uvicorn server:app --host 0.0.0.0 --port 8001

# Terminal 2: Backend
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### 11.2 Start a Scenario

In Retool, click **"Start Scenario"** button, or use curl:
```bash
curl -X POST http://localhost:8001/scenarios/payment_timeout/start
```

### 11.3 Verify Dashboard

- [ ] Panel 1 shows active incident
- [ ] Panel 2 shows timeline events
- [ ] Panel 3 shows intelligence data
- [ ] Data updates every 2 seconds
- [ ] Timeline auto-scrolls
- [ ] All queries run successfully

---

## 🎨 Component Tree Summary

```
App
├── Header (dark background)
│   └── Title: "AutoOps - Autonomous Incident Response"
│
├── Main Container (horizontal, 3 columns)
│   ├── Panel 1: Live Incident Overview
│   │   ├── Title
│   │   ├── Status Text
│   │   ├── Severity Badge
│   │   ├── Service Name
│   │   └── Telemetry Table
│   │
│   ├── Panel 2: Timeline
│   │   ├── Title
│   │   └── Scrollable Container
│   │       └── Repeater (timeline events)
│   │           └── Event Card
│   │               ├── Event Type Badge
│   │               ├── Timestamp
│   │               ├── Content
│   │               ├── Reasoning (conditional)
│   │               └── Action Taken (conditional)
│   │
│   └── Panel 3: Intelligence
│       ├── Title
│       ├── Stat Cards (3)
│       ├── Learning Confidence Bar
│       └── Top Actions Table
│
└── Footer
    └── Last updated time
```

---

## 📊 Query Configuration Summary

| Query Name | Method | Path | Refresh | Purpose |
|------------|--------|------|---------|---------|
| `dashboard` | GET | `/api/dashboard` | 2000ms | Main dashboard data |
| `timeline` | GET | `/api/timeline/{id}/latest?limit=50` | 2000ms | Timeline events |
| `learningProgress` | GET | `/api/intelligence/learning-progress` | 5000ms | Learning metrics |
| `topActions` | GET | `/api/intelligence/top-actions?limit=10` | 5000ms | Top actions |
| `scenarios` | GET | `/api/scenarios` | On load | Available scenarios |
| `startScenario` | POST | `/api/scenarios/{id}/start` | Manual | Start scenario |

---

## 🐛 Troubleshooting

### Query Not Working?
- Check backend is running: `curl http://localhost:8000/health`
- Check query path is correct
- Check resource name matches (`autoops_backend`)
- Look at query error message in Retool

### No Data Showing?
- Start a scenario first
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

## ✅ Verification Checklist

- [ ] Backend running on port 8000
- [ ] Telemetry service running on port 8001
- [ ] Retool app created
- [ ] API resource configured and tested
- [ ] All queries created and running
- [ ] Panel 1 shows incident data
- [ ] Panel 2 shows timeline (scrollable)
- [ ] Panel 3 shows intelligence data
- [ ] Data updates automatically
- [ ] Timeline auto-scrolls
- [ ] Scenario can be started
- [ ] Error states handle gracefully

---

## 🚀 Quick Start

1. **Start Services**:
   ```bash
   # Terminal 1
   cd telemetry_service && python -m uvicorn server:app --port 8001
   
   # Terminal 2
   cd backend && python -m uvicorn main:app --port 8000
   ```

2. **Open Retool Dashboard**: Go to your Retool app

3. **Start Scenario**: Click "Start Scenario" button

4. **Watch Dashboard Update**: Data refreshes every 2 seconds!

---

**You're all set! Your Retool dashboard is ready! 🎉**

