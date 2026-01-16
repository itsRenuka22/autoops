# Retool Dashboard Implementation Guide

## 🎯 Overview

Build a 3-panel dashboard in Retool that visualizes the AutoOps autonomous system in real-time.

**What We're Building**:
- **Panel 1**: Live Incident Overview (status, severity, metrics)
- **Panel 2**: Timeline (auto-scrolling event feed)
- **Panel 3**: Intelligence Panel (learning progress, action scores)

---

## 📋 Prerequisites

1. **Retool Account**
   - Sign up at [retool.com](https://retool.com) (free tier works)
   - Or use self-hosted Retool

2. **Backend Running**
   - AutoOps backend on `http://localhost:8000`
   - Telemetry service on `http://localhost:8001`
   - CORS already configured in backend

---

## 🚀 Step-by-Step Implementation

### Step 1: Create New Retool App

1. Log into Retool
2. Click **"Create new"** → **"Create new app"**
3. Name it: `AutoOps Dashboard`
4. Choose blank template

---

### Step 2: Configure API Resource

1. Go to **Resources** (left sidebar)
2. Click **"Create new"** → **"REST API"**
3. Configure:
   - **Name**: `autoops_backend`
   - **Base URL**: `http://localhost:8000`
   - **Authentication**: None (CORS already configured)
   - **Headers**: Leave empty
4. Click **"Create resource"**
5. Test connection: Click **"Test"** button (should return 200)

---

### Step 3: Set Up Dashboard Layout

1. In your Retool app, add a **Container** component
2. Set container properties:
   - **Layout**: `Horizontal`
   - **Gap**: `16px`
   - **Padding**: `16px`
   - **Background**: `#f5f5f5` (light gray)

3. Inside container, add **3 more Containers** (one for each panel):
   - **Container 1**: Name `panel_incident`
   - **Container 2**: Name `panel_timeline`
   - **Container 3**: Name `panel_intelligence`

4. Set each panel container:
   - **Width**: `33%` (or use flex: 1)
   - **Background**: `#ffffff` (white)
   - **Padding**: `16px`
   - **Border radius**: `8px`
   - **Box shadow**: `0 2px 4px rgba(0,0,0,0.1)`

---

### Step 4: Panel 1 - Live Incident Overview

#### 4.1 Add Title
- Add **Text** component
- **Text**: `Live Incident Overview`
- **Font size**: `18px`
- **Font weight**: `Bold`
- **Margin bottom**: `12px`

#### 4.2 Add Status Display
- Add **Text** component
- **Text**: `{{ dashboard.data?.active_incident?.status || "No active incident" }}`
- **Font size**: `16px`
- **Color**: Dynamic based on status:
  ```javascript
  {{ 
    dashboard.data?.active_incident?.status === "active" ? "#ff6b6b" :
    dashboard.data?.active_incident?.status === "resolved" ? "#51cf66" :
    "#868e96"
  }}
  ```

#### 4.3 Add Severity Badge
- Add **Badge** component
- **Text**: `{{ dashboard.data?.active_incident?.severity?.toUpperCase() || "N/A" }}`
- **Color**: Dynamic:
  ```javascript
  {{
    dashboard.data?.active_incident?.severity === "critical" ? "red" :
    dashboard.data?.active_incident?.severity === "high" ? "orange" :
    dashboard.data?.active_incident?.severity === "medium" ? "yellow" :
    dashboard.data?.active_incident?.severity === "low" ? "green" :
    "gray"
  }}
  ```

#### 4.4 Add Service Name
- Add **Text** component
- **Text**: `Service: {{ dashboard.data?.active_incident?.service || "N/A" }}`
- **Font size**: `14px`
- **Color**: `#495057`

#### 4.5 Add Telemetry Metrics Table
- Add **Table** component
- **Data source**: `{{ dashboard.data?.latest_telemetry?.signals || [] }}`
- **Columns**:
  - `metric_name` (Text)
  - `value` (Number, format: `{{ currentCell.toFixed(2) }}`)
  - `unit` (Text)
- **Show header**: Yes
- **Pagination**: Disabled

#### 4.6 Create Dashboard Query
- Go to **Queries** (bottom panel)
- Click **"+"** → **"REST API Query"**
- Configure:
  - **Name**: `dashboard`
  - **Resource**: `autoops_backend`
  - **Method**: `GET`
  - **Path**: `/api/dashboard`
  - **Run query automatically**: ✅ Checked
  - **Refresh interval**: `2000` (2 seconds)
- Click **"Run"** to test

---

### Step 5: Panel 2 - Timeline (Auto-Scroll)

#### 5.1 Add Title
- Add **Text** component
- **Text**: `Timeline`
- **Font size**: `18px`
- **Font weight**: `Bold`
- **Margin bottom**: `12px`

#### 5.2 Add Scrollable Container
- Add **Container** component
- **Name**: `timeline_container`
- **Height**: `500px` (or use `calc(100vh - 200px)`)
- **Overflow**: `scroll`
- **Background**: `#f8f9fa`
- **Padding**: `12px`
- **Border radius**: `4px`

#### 5.3 Add Timeline Events
- Inside `timeline_container`, add **Repeater** component
- **Data source**: `{{ timeline.data || [] }}`
- **Direction**: `Vertical`
- **Gap**: `8px`

#### 5.4 Design Timeline Event Item
Inside the Repeater, add:

**Container** (for each event):
- **Background**: `#ffffff`
- **Padding**: `12px`
- **Border radius**: `4px`
- **Border left**: `4px solid {{ getEventColor(currentItem.event_type) }}`
- **Box shadow**: `0 1px 2px rgba(0,0,0,0.1)`

**Event Type Badge**:
- **Text**: `{{ currentItem.event_type?.toUpperCase() }}`
- **Color**: Dynamic based on event_type

**Timestamp**:
- **Text**: `{{ new Date(currentItem.timestamp).toLocaleTimeString() }}`
- **Font size**: `12px`
- **Color**: `#868e96`

**Content**:
- **Text**: `{{ currentItem.content }}`
- **Font size**: `14px`
- **Margin top**: `4px`

**Reasoning** (if exists):
- **Text**: `{{ currentItem.reasoning }}`
- **Font size**: `12px`
- **Color**: `#495057`
- **Font style**: `Italic`
- **Margin top**: `4px`

**Action Taken** (if exists):
- **Badge**: `{{ currentItem.action_taken }}`
- **Color**: `blue`

#### 5.5 Add Helper Function for Event Colors
- Go to **Settings** → **JavaScript** → **Helper Functions**
- Add:
  ```javascript
  function getEventColor(eventType) {
    const colors = {
      'telemetry': '#74b9ff',
      'analysis': '#a29bfe',
      'decision': '#fd79a8',
      'action': '#00b894',
      'outcome': '#fdcb6e',
      'status_change': '#e17055',
      'severity_change': '#d63031'
    };
    return colors[eventType] || '#95a5a6';
  }
  ```

#### 5.6 Create Timeline Query
- Add **REST API Query**
- **Name**: `timeline`
- **Resource**: `autoops_backend`
- **Method**: `GET`
- **Path**: `/api/timeline/{{ dashboard.data?.active_incident?.id || 1 }}/latest?limit=50`
- **Run query automatically**: ✅ Checked
- **Refresh interval**: `2000`
- **Transform**:
  ```javascript
  {{ data.reverse() }} // Show newest first, scroll to bottom
  ```

#### 5.7 Auto-Scroll JavaScript
- Add **Event Handler** to `timeline_container`
- **Event**: `onMount` and `onDataChange`
- **Action**: JavaScript
- **Code**:
  ```javascript
  // Auto-scroll to bottom when new events arrive
  setTimeout(() => {
    const container = document.querySelector('[data-testid="timeline_container"]');
    if (container) {
      container.scrollTop = container.scrollHeight;
    }
  }, 100);
  ```

---

### Step 6: Panel 3 - Intelligence Panel

#### 6.1 Add Title
- Add **Text** component
- **Text**: `Intelligence & Learning`
- **Font size**: `18px`
- **Font weight**: `Bold`
- **Margin bottom**: `12px`

#### 6.2 Add Learning Progress Stats
Add **3 Stat Cards** (horizontal layout):

**Card 1: Total Attempts**
- **Label**: `Total Attempts`
- **Value**: `{{ learningProgress.data?.total_attempts || 0 }}`
- **Icon**: `📊`

**Card 2: Success Rate**
- **Label**: `Success Rate`
- **Value**: `{{ ((learningProgress.data?.average_success_rate || 0) * 100).toFixed(1) }}%`
- **Icon**: `✅`

**Card 3: Patterns Learned**
- **Label**: `Patterns Learned`
- **Value**: `{{ learningProgress.data?.unique_patterns_learned || 0 }}`
- **Icon**: `🧠`

#### 6.3 Add Learning Confidence
- Add **Progress Bar** component
- **Value**: `{{ (learningProgress.data?.learning_confidence || 0) * 100 }}`
- **Max**: `100`
- **Label**: `Learning Confidence`
- **Color**: `#00b894`

#### 6.4 Add Top Actions Table
- Add **Table** component
- **Data source**: `{{ topActions.data || [] }}`
- **Columns**:
  - `signature` (Text, truncate)
  - `action` (Badge)
  - `success_rate` (Number, format: `{{ (currentCell * 100).toFixed(1) }}%`)
  - `attempts` (Number)
  - `successes` (Number)
- **Show header**: Yes
- **Pagination**: Disabled
- **Row height**: `40px`

#### 6.5 Create Intelligence Queries

**Query 1: Learning Progress**
- **Name**: `learningProgress`
- **Resource**: `autoops_backend`
- **Method**: `GET`
- **Path**: `/api/intelligence/learning-progress`
- **Run automatically**: ✅
- **Refresh interval**: `5000` (5 seconds)

**Query 2: Top Actions**
- **Name**: `topActions`
- **Resource**: `autoops_backend`
- **Method**: `GET`
- **Path**: `/api/intelligence/top-actions?limit=10`
- **Run automatically**: ✅
- **Refresh interval**: `5000`

---

### Step 7: Styling & Polish

#### 7.1 Color Scheme
Add to **App Settings** → **Theme**:
- **Primary**: `#4dabf7` (blue)
- **Success**: `#51cf66` (green)
- **Warning**: `#ffd43b` (yellow)
- **Danger**: `#ff6b6b` (red)

#### 7.2 Add Loading States
For each query, add:
- **Loading state**: Show spinner
- **Error state**: Show error message

**Example**:
```javascript
{{ dashboard.isLoading ? "Loading..." : dashboard.data }}
```

#### 7.3 Add Empty States
When no active incident:
- Show message: `"No active incident. Start a scenario to see the system in action!"`
- Add button: `Start Scenario` (links to scenario management)

#### 7.4 Add Header
- Add **Container** at top
- **Background**: `#212529` (dark)
- **Padding**: `16px`
- **Text**: `AutoOps - Autonomous Incident Response`
- **Font color**: `#ffffff`
- **Font size**: `24px`
- **Font weight**: `Bold`

#### 7.5 Add Footer
- Add **Container** at bottom
- **Text**: `Last updated: {{ new Date().toLocaleTimeString() }}`
- **Font size**: `12px`
- **Color**: `#868e96`
- **Auto-update**: Every second

---

### Step 8: Add Scenario Control Panel (Optional)

#### 8.1 Add Control Panel Container
- **Position**: Top right
- **Background**: `#ffffff`
- **Padding**: `16px`
- **Border radius**: `8px`

#### 8.2 Add Scenario Selector
- **Dropdown** component
- **Options**: 
  ```javascript
  {{ scenarios.data?.map(s => ({ label: s.name, value: s.id })) || [] }}
  ```
- **Default value**: `payment_timeout`

#### 8.3 Add Start Button
- **Button** component
- **Text**: `Start Scenario`
- **Action**: Run query
- **Query**: `startScenario`
- **On success**: Show notification

#### 8.4 Create Scenario Queries

**List Scenarios**:
- **Name**: `scenarios`
- **Path**: `/api/scenarios`
- **Run on page load**: Yes

**Start Scenario**:
- **Name**: `startScenario`
- **Method**: `POST`
- **Path**: `/api/scenarios/{{ scenarioSelector.value }}/start`
- **Run manually**: Yes (on button click)

---

## 🎨 Complete Component Tree

```
App
├── Header (dark background)
├── Main Container (horizontal)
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
│   │               ├── Reasoning (if exists)
│   │               └── Action Taken (if exists)
│   │
│   └── Panel 3: Intelligence
│       ├── Title
│       ├── Stat Cards (3)
│       ├── Learning Confidence Bar
│       └── Top Actions Table
│
└── Footer (last updated time)
```

---

## 🔧 Query Configuration Summary

| Query Name | Method | Path | Refresh | Purpose |
|------------|--------|------|---------|---------|
| `dashboard` | GET | `/api/dashboard` | 2000ms | Main dashboard data |
| `timeline` | GET | `/api/timeline/{id}/latest?limit=50` | 2000ms | Timeline events |
| `learningProgress` | GET | `/api/intelligence/learning-progress` | 5000ms | Learning metrics |
| `topActions` | GET | `/api/intelligence/top-actions?limit=10` | 5000ms | Top actions |
| `scenarios` | GET | `/api/scenarios` | On load | Available scenarios |
| `startScenario` | POST | `/api/scenarios/{id}/start` | Manual | Start scenario |

---

## 🧪 Testing Checklist

- [ ] Dashboard loads without errors
- [ ] All queries run successfully
- [ ] Timeline auto-scrolls to bottom
- [ ] Data updates every 2 seconds
- [ ] Empty states display correctly
- [ ] Error states handle gracefully
- [ ] Colors match severity levels
- [ ] Scenario can be started from dashboard
- [ ] Timeline shows all event types
- [ ] Intelligence panel shows learning progress

---

## 🚀 Quick Start Script

Once dashboard is built, test with:

```bash
# Terminal 1: Start backend
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000

# Terminal 2: Start telemetry service
cd telemetry_service
uvicorn server:app --host 0.0.0.0 --port 8001

# Terminal 3: Start a scenario
curl -X POST http://localhost:8001/scenarios/payment_timeout/start

# Open Retool dashboard and watch it update!
```

---

## 💡 Pro Tips

1. **Performance**: Use `limit` parameters to avoid loading too much data
2. **Auto-refresh**: Set refresh intervals based on update frequency needs
3. **Error Handling**: Always check `isLoading` and `error` states
4. **Styling**: Use Retool's theme system for consistent colors
5. **Mobile**: Make layout responsive for mobile viewing
6. **Debugging**: Use Retool's query inspector to debug API calls

---

## 🎯 Expected Result

A beautiful, real-time dashboard showing:
- ✅ Live incident status and metrics
- ✅ Auto-scrolling timeline of all events
- ✅ Learning progress and action scores
- ✅ Visual indicators for severity and status
- ✅ Smooth updates every 2 seconds

**This completes the AutoOps vision!** 🎉

