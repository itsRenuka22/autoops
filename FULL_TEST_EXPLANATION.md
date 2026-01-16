# Full Test Run - Step-by-Step Explanation

This document explains what happens at each step when testing the AutoOps dashboard.

---

## 🎯 Overview

The AutoOps system consists of:
1. **Telemetry Service** (Port 8001) - Provides scenario data frames
2. **Backend Service** (Port 8000) - Runs autonomous system + serves dashboard
3. **Dashboard** (Browser) - Visualizes the system in action

---

## Step 1: Start Telemetry Service

**Command:**
```powershell
cd telemetry_service
python -m uvicorn server:app --host 0.0.0.0 --port 8001
```

**What Happens:**
- FastAPI server starts on port 8001
- Loads 3 scenarios from JSON files:
  - `payment_timeout` (20 frames)
  - `db_pool_exhaustion` (25 frames)
  - `rate_limit_breach` (15 frames)
- Creates in-memory storage for active scenario instances
- Exposes REST API endpoints:
  - `/health` - Health check
  - `/scenarios` - List available scenarios
  - `/scenarios/{id}/start` - Start a scenario instance
  - `/telemetry/poll` - Get next frame (advances counter)
  - `/telemetry/peek` - Preview next frame (doesn't advance)

**Expected Output:**
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
Telemetry service starting...
Loaded scenarios: ['payment_timeout', 'db_pool_exhaustion', 'rate_limit_breach']
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

**✅ Success Indicator:** Server running, no errors

---

## Step 2: Start Backend Service

**Command:**
```powershell
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**What Happens:**

### 2.1 Database Initialization
- Creates SQLite database at `backend/data/autoops.db`
- Creates 4 tables:
  - `incidents` - Tracks active/resolved incidents
  - `timeline_events` - Event sourcing (all events)
  - `action_scores` - Learning data (Bayesian scores)
  - `telemetry_frames` - Stored telemetry data

### 2.2 Telemetry Connection Check
- Tests connection to telemetry service (port 8001)
- Verifies health endpoint responds

### 2.3 Orchestration Loop Start
- Starts background task running `sense_decide_act_learn_cycle()`
- This loop runs continuously:
  ```python
  while True:
      1. Poll telemetry for new frame
      2. If frame exists:
         - Generate incident signature
         - Run analyzer agent (Claude AI)
         - Run decision agent (Claude AI)
         - Execute action
         - Score outcome
         - Learn from result
      3. Sleep 5 seconds
  ```

### 2.4 Dashboard Serving
- Serves HTML dashboard at root (`/`)
- Exposes REST API at `/api/*`
- CORS configured for browser access

**Expected Output:**
```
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

**✅ Success Indicators:**
- Database initialized
- Telemetry service connected
- Orchestration loop started
- No errors

---

## Step 3: Test Telemetry Service Health

**Command:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8001/health"
```

**What Happens:**
- Sends GET request to telemetry service
- Service responds with status

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "telemetry-service",
  "active_instances": 0,
  "available_scenarios": [
    "payment_timeout",
    "db_pool_exhaustion",
    "rate_limit_breach"
  ]
}
```

**✅ Success:** Status is "healthy", scenarios listed

---

## Step 4: Test Backend Health

**Command:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/health"
```

**What Happens:**
- Backend checks its own status
- Checks telemetry service connection
- Returns health status

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "autoops-backend",
  "telemetry_service": "healthy",
  "timestamp": "2026-01-16T14:32:15.123456"
}
```

**✅ Success:** Both services healthy

---

## Step 5: Test Dashboard API

**Command:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/dashboard"
```

**What Happens:**
- Backend aggregates data from multiple sources:
  - Gets active incident from database
  - Gets latest telemetry frame
  - Gets timeline events for active incident
  - Gets intelligence summary
- Returns combined JSON

**Expected Response (Initial - No Scenario):**
```json
{
  "active_incident": null,
  "latest_telemetry": null,
  "timeline": [],
  "intelligence": {
    "top_actions": [],
    "total_learned_patterns": 0,
    "last_updated": "2026-01-16T14:32:15.123456"
  },
  "timestamp": "2026-01-16T14:32:15.123456"
}
```

**✅ Success:** API responds, returns structured data

---

## Step 6: Start a Scenario

**Command:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8001/scenarios/payment_timeout/start" -Method Post
```

**What Happens:**

### 6.1 Scenario Instance Creation
- Telemetry service creates new instance:
  - Generates unique instance ID: `payment_timeout_abc123`
  - Sets `current_frame = 0`
  - Records start time
  - Stores in `active_instances` dictionary

### 6.2 Response
- Returns instance details

**Expected Response:**
```json
{
  "instance_id": "payment_timeout_abc123",
  "scenario_id": "payment_timeout",
  "total_frames": 20
}
```

**✅ Success:** Instance created, ID returned

---

## Step 7: Autonomous System Processing

**What Happens Automatically (Backend Loop):**

### 7.1 First Poll (Within 5 seconds)
- Backend polls `/telemetry/poll`
- Receives frame 0:
  ```json
  {
    "frame_number": 0,
    "scenario_id": "payment_timeout",
    "signals": [
      {"metric_name": "latency_p99", "value": 100, "unit": "ms"},
      {"metric_name": "error_rate", "value": 0.01, "unit": "ratio"},
      ...
    ]
  }
  ```
- Telemetry service advances `current_frame` to 1

### 7.2 Signature Generation
- Intelligence engine analyzes signals
- Detects patterns:
  - `latency_p99 = 100ms` → `latency_elevated`
  - `error_rate = 0.01` → `errors_elevated`
- Generates signature: `payment-service:latency_elevated_errors_elevated`

### 7.3 Analyzer Agent (Claude AI)
- Sends telemetry to Claude Sonnet 4
- Claude analyzes and returns:
  ```json
  {
    "severity": "medium",
    "analysis": "Payment service showing early warning signs...",
    "recommended_actions": ["create_ticket", "wait"],
    "confidence": 0.75
  }
  ```
- Records analysis event in timeline

### 7.4 Incident Creation
- State manager checks for active incident
- Creates new incident:
  - Service: `payment-service`
  - Status: `active`
  - Severity: `medium` (from analysis)
  - Signature: `payment-service:latency_elevated_errors_elevated`

### 7.5 Decision Agent (Claude AI)
- Gets historical action scores (empty initially)
- Gets recent actions (empty)
- Claude decides best action:
  ```json
  {
    "action": "create_ticket",
    "reason": "New incident detected, creating ticket for tracking",
    "expected_outcome": "Incident tracked and monitored",
    "confidence": 0.85
  }
  ```
- Records decision event

### 7.6 Action Execution
- Action executor runs `create_ticket`:
  - Generates ticket ID: `INC-1-143215`
  - Records action in timeline
  - Returns success

### 7.7 Outcome Scoring
- Compares pre/post signals (if available)
- Determines outcome: `partial` (first action)
- Records outcome event
- Updates action scores:
  - Signature: `payment-service:latency_elevated_errors_elevated`
  - Action: `create_ticket`
  - Success value: `0.5` (partial)
  - Attempts: `1`
  - Success rate: `(0.5 + 1) / (1 + 2) = 0.5` (Bayesian)

### 7.8 Next Poll (5 seconds later)
- Process repeats with frame 1
- Latency increases → severity may escalate
- System learns from previous actions

**✅ Success Indicators:**
- Backend logs show processing
- Timeline events accumulate
- Action scores update
- Learning progress increases

---

## Step 8: Check Dashboard After Processing

**Command:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/dashboard"
```

**What Happens:**
- Backend queries database for latest state
- Aggregates all data

**Expected Response (After Processing):**
```json
{
  "active_incident": {
    "id": 1,
    "service": "payment-service",
    "status": "active",
    "severity": "medium",
    "signature": "payment-service:latency_elevated_errors_elevated",
    "created_at": "2026-01-16T14:32:20"
  },
  "latest_telemetry": {
    "frame_number": 1,
    "scenario_id": "payment_timeout",
    "signals": [...]
  },
  "timeline": [
    {
      "id": 1,
      "event_type": "analysis",
      "content": "Severity: medium, Recommended: ['create_ticket', 'wait']",
      "reasoning": "Payment service showing early warning signs...",
      "confidence": 0.75,
      "timestamp": "2026-01-16T14:32:21"
    },
    {
      "id": 2,
      "event_type": "decision",
      "content": "Decision: create_ticket",
      "reasoning": "New incident detected, creating ticket for tracking",
      "action_taken": "create_ticket",
      "confidence": 0.85,
      "timestamp": "2026-01-16T14:32:22"
    },
    {
      "id": 3,
      "event_type": "action",
      "content": "Created ticket INC-1-143215: [P2] Incident detected...",
      "action_taken": "create_ticket",
      "timestamp": "2026-01-16T14:32:23"
    },
    {
      "id": 4,
      "event_type": "outcome",
      "content": "Action result: partial (success=true)",
      "action_taken": "create_ticket",
      "confidence": 0.85,
      "timestamp": "2026-01-16T14:32:24"
    }
  ],
  "intelligence": {
    "top_actions": [
      {
        "signature": "payment-service:latency_elevated_errors_elevated",
        "action": "create_ticket",
        "success_rate": 0.5,
        "attempts": 1,
        "successes": 0.5
      }
    ],
    "total_learned_patterns": 1,
    "last_updated": "2026-01-16T14:32:25"
  }
}
```

**✅ Success:** Active incident, timeline events, intelligence data

---

## Step 9: Check Intelligence/Learning

**Command:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/intelligence/learning-progress"
```

**What Happens:**
- Queries `action_scores` table
- Calculates aggregate statistics

**Expected Response:**
```json
{
  "total_attempts": 1,
  "total_successes": 0.5,
  "average_success_rate": 0.5,
  "unique_patterns_learned": 1,
  "unique_actions_used": 1,
  "learning_confidence": 0.01
}
```

**Explanation:**
- **total_attempts**: Number of actions taken
- **total_successes**: Sum of success values (1.0 = success, 0.5 = partial, 0.0 = failure)
- **average_success_rate**: `total_successes / total_attempts`
- **unique_patterns_learned**: Number of distinct signatures
- **learning_confidence**: Grows with data (`min(1.0, attempts / 100)`)

**✅ Success:** Learning metrics show progress

---

## Step 10: View Dashboard in Browser

**URL:** `http://localhost:8000`

**What Happens:**

### 10.1 Page Load
- Browser requests `/`
- Backend serves `frontend/index.html`
- HTML loads with embedded JavaScript

### 10.2 Initial Data Fetch
- JavaScript calls `/api/dashboard`
- Receives JSON data
- Renders:
  - Active incident card
  - Timeline events
  - Intelligence panel

### 10.3 Auto-Refresh (Every 2 seconds)
- JavaScript `setInterval` calls `/api/dashboard` every 2000ms
- Updates DOM with new data
- Timeline auto-scrolls to bottom (if user hasn't scrolled up)

### 10.4 Visual Updates
- **Incident Card**: Shows status, severity (color-coded)
- **Timeline**: Displays events with:
  - Color-coded event types
  - Timestamps
  - Reasoning (from Claude)
  - Confidence bars
- **Intelligence Panel**: Shows:
  - Stat cards (attempts, success rate, patterns)
  - Learning confidence progress bar
  - Top actions table

**✅ Success:** Dashboard displays and updates automatically

---

## 📊 Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│ 1. Start Telemetry Service (Port 8001)                  │
│    - Loads scenarios                                    │
│    - Ready to serve frames                              │
└───────────────────┬─────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────┐
│ 2. Start Backend (Port 8000)                            │
│    - Initializes database                               │
│    - Connects to telemetry                              │
│    - Starts orchestration loop                          │
│    - Serves dashboard                                   │
└───────────────────┬─────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────┐
│ 3. Start Scenario                                       │
│    - Creates instance                                   │
│    - Frame counter = 0                                  │
└───────────────────┬─────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────┐
│ 4. Backend Loop (Every 5 seconds)                       │
│    ┌──────────────────────────────────────────────┐    │
│    │ SENSE: Poll telemetry → Get frame            │    │
│    └───────────────┬──────────────────────────────┘    │
│                    │                                     │
│    ┌───────────────▼──────────────────────────────┐    │
│    │ DECIDE:                                      │    │
│    │  - Generate signature                        │    │
│    │  - Analyzer agent (Claude)                   │    │
│    │  - Decision agent (Claude)                   │    │
│    └───────────────┬──────────────────────────────┘    │
│                    │                                     │
│    ┌───────────────▼──────────────────────────────┐    │
│    │ ACT: Execute action                           │    │
│    │  - create_ticket / escalate / etc.            │    │
│    └───────────────┬──────────────────────────────┘    │
│                    │                                     │
│    ┌───────────────▼──────────────────────────────┐    │
│    │ LEARN:                                        │    │
│    │  - Score outcome                              │    │
│    │  - Update action scores                       │    │
│    │  - Record in timeline                         │    │
│    └───────────────────────────────────────────────┘    │
└───────────────────┬─────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────┐
│ 5. Dashboard (Browser)                                  │
│    - Fetches /api/dashboard every 2s                   │
│    - Displays active incident                           │
│    - Shows timeline (auto-scrolls)                      │
│    - Updates intelligence panel                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🎯 Key Concepts Explained

### Sense-Decide-Act-Learn Cycle

1. **SENSE**: Poll telemetry for new data frames
2. **DECIDE**: Use Claude AI to analyze and choose action
3. **ACT**: Execute safe action (create ticket, escalate, etc.)
4. **LEARN**: Score outcome and update intelligence

### Bayesian Learning

- Each action is scored: `success` (1.0), `partial` (0.5), `failure` (0.0)
- Scores stored per `signature` (incident pattern) + `action`
- Formula: `P(success) = (successes + prior) / (attempts + prior_attempts)`
- System learns which actions work best for which patterns

### Event Sourcing

- Every state change recorded as timeline event
- Types: `telemetry`, `analysis`, `decision`, `action`, `outcome`
- Complete audit trail
- Can reconstruct state from events

### Pattern Matching

- Signatures identify incident types
- Format: `{service}:{anomaly_pattern}`
- Example: `payment-service:latency_critical_errors_high`
- Used for learning and recommendations

---

## ✅ Success Checklist

After running all steps:

- [ ] Telemetry service running (port 8001)
- [ ] Backend service running (port 8000)
- [ ] Database initialized
- [ ] Orchestration loop active
- [ ] Scenario started
- [ ] Dashboard loads in browser
- [ ] Active incident appears
- [ ] Timeline fills with events
- [ ] Intelligence panel shows learning
- [ ] Data updates automatically
- [ ] Backend logs show processing

---

## 🎉 You're Done!

The system is now running autonomously. Watch the dashboard update in real-time as the system:
- Detects incidents
- Makes intelligent decisions
- Takes actions
- Learns from outcomes

**The autonomous system is working!** 🚀

