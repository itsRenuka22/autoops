# AutoOps - Autonomous Incident Response Agent

<div align="center">

![AutoOps](https://img.shields.io/badge/AutoOps-Autonomous%20Incident%20Response-blue)
![Python](https://img.shields.io/badge/Python-3.9+-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green)
![Claude AI](https://img.shields.io/badge/Claude-AI%20Powered-purple)

**An autonomous incident response system that continuously monitors telemetry, makes intelligent decisions using Claude AI, takes safe actions, and learns from outcomes.**

[Features](#-features) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [API Documentation](#-api-documentation) • [Configuration](#-configuration)

</div>

---

## 🎯 Mission Statement

Build an autonomous incident response agent that continuously monitors telemetry, makes intelligent decisions using Claude AI, takes safe actions, and learns from outcomes—demonstrating true agent autonomy with visible improvement over time.

## ✨ Features

- 🤖 **Fully Autonomous Operation** - Continuous sense-decide-act-learn cycle without human intervention
- 🧠 **Claude AI Integration** - Intelligent analysis and decision-making powered by Anthropic's Claude Sonnet
- 📊 **Pattern Learning** - Bayesian-style action scoring that improves over time
- 📝 **Event Sourcing** - Complete timeline of all decisions and actions
- 🔄 **Real-time Monitoring** - Live telemetry polling and incident detection
- 🎯 **Safe Actions** - Five action types: create ticket, escalate, circuit breaker, post update, wait
- 📈 **Visible Learning** - Track action success rates and see measurable improvement
- 🚀 **Production Ready** - FastAPI backend with async SQLite database

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              FASTAPI BACKEND (Port 8000)                     │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │         MAIN ORCHESTRATOR (main.py)                │    │
│  │                                                     │    │
│  │  @app.on_event("startup")                          │    │
│  │  async def start_monitoring():                      │    │
│  │      while True:                                   │    │
│  │          1. SENSE: Fetch telemetry                 │    │
│  │          2. DECIDE: Run analyzer + decision agent  │    │
│  │          3. ACT: Execute action                    │    │
│  │          4. LEARN: Score outcome                   │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌──────────────────┐  ┌─────────────────────────────┐    │
│  │ Incident Manager │  │ Intelligence Engine         │    │
│  │ State Machine    │  │ Pattern Matching + Scoring  │    │
│  └──────────────────┘  └─────────────────────────────┘    │
│                                                              │
│  ┌──────────────────┐  ┌─────────────────────────────┐    │
│  │ Agent Runner     │  │ Action Executor             │    │
│  │ Claude API       │  │ Safe Action Execution       │    │
│  └──────────────────┘  └─────────────────────────────┘    │
└────────┬─────────────────────────┬────────────────┬────────┘
         │                         │                │
         ▼                         ▼                ▼
┌─────────────────┐  ┌──────────────────┐  ┌──────────────┐
│ Telemetry       │  │ Anthropic API    │  │ Anyscale     │
│ Endpoint        │  │ (Claude Sonnet)  │  │ (Ray Tasks)  │
│ (Port 8001)     │  │                  │  │              │
└─────────────────┘  └──────────────────┘  └──────────────┘
```

### Core Components

1. **Main Orchestrator** - Continuous polling loop running the sense-decide-act-learn cycle
2. **Incident Manager** - State machine tracking incident lifecycle and timeline events
3. **Intelligence Engine** - Pattern matching, signature generation, and Bayesian action scoring
4. **Agent System** - Analyzer and Decision agents powered by Claude AI
5. **Action Executor** - Safe execution of incident response actions
6. **Telemetry Service** - Scenario-based telemetry frame server

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+** (3.10 or 3.11 recommended)
- **Anthropic API Key** - Get one at [console.anthropic.com](https://console.anthropic.com)
- **Git** (for cloning the repository)

### Step 1: Clone the Repository

```bash
git clone https://github.com/itsRenuka22/autoops.git
cd autoops
```

### Step 2: Set Up Python Environment

**Option A: Using venv (Recommended)**

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip
```

**Option B: Using conda**

```bash
conda create -n autoops python=3.11
conda activate autoops
```

### Step 3: Install Dependencies

```bash
# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install telemetry service dependencies
cd ../telemetry_service
pip install -r requirements.txt

# Return to project root
cd ..
```

### Step 4: Configure Environment

```bash
# Copy example environment file
cp backend/.env.example backend/.env

# Edit .env and add your ANTHROPIC_API_KEY
# On macOS/Linux:
nano backend/.env
# On Windows:
notepad backend\.env
```

Required environment variable:
```env
ANTHROPIC_API_KEY=sk-ant-api03-...
```

### Step 5: Initialize Database

```bash
# From project root
python -m scripts.setup_db
```

This will create `backend/data/autoops.db` with all required tables.

### Step 6: Start the Services

**Option A: Using the Startup Script (Easiest)**

```bash
# Make script executable
chmod +x scripts/run.sh

# Run the script (starts both services)
./scripts/run.sh
```

**Option B: Manual Startup (Two Terminals)**

**Terminal 1 - Telemetry Service:**
```bash
cd telemetry_service
uvicorn server:app --host 0.0.0.0 --port 8001
```

**Terminal 2 - Backend:**
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Step 7: Start a Scenario

Once both services are running, start an incident scenario:

```bash
# Using curl
curl -X POST http://localhost:8001/scenarios/payment_timeout/start

# Or via the backend API
curl -X POST http://localhost:8000/api/scenarios/payment_timeout/start
```

### Step 8: Monitor the System

- **API Documentation**: http://localhost:8000/docs
- **Dashboard Data**: http://localhost:8000/api/dashboard
- **Health Check**: http://localhost:8000/health

Watch the logs to see the autonomous system in action!

---

## 📋 Available Scenarios

The system includes three pre-built incident scenarios:

1. **`payment_timeout`** (20 frames)
   - Payment service experiencing increasing latency
   - Simulates gradual degradation with timeout errors

2. **`db_pool_exhaustion`** (25 frames)
   - Database connection pool approaching limit
   - Demonstrates resource exhaustion patterns

3. **`rate_limit_breach`** (15 frames)
   - API rate limits being exceeded
   - Shows throttling and circuit breaker scenarios

### Starting Scenarios

```bash
# List available scenarios
curl http://localhost:8001/scenarios

# Start a scenario
curl -X POST http://localhost:8001/scenarios/{scenario_id}/start

# List active instances
curl http://localhost:8001/instances
```

---

## 📡 API Documentation

### Backend API (Port 8000)

#### Health & Status

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Service health check |
| GET | `/api/dashboard` | Complete dashboard data (active incident, timeline, intelligence) |

#### Incidents

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/incidents/` | List all incidents |
| GET | `/api/incidents/active` | Get current active incident |
| GET | `/api/incidents/{id}` | Get incident details |
| GET | `/api/incidents/{id}/summary` | Get incident summary with stats |
| PATCH | `/api/incidents/{id}` | Update incident |
| POST | `/api/incidents/{id}/resolve` | Mark incident as resolved |

#### Timeline

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/timeline/{incident_id}` | Get full timeline for incident |
| GET | `/api/timeline/{incident_id}/latest` | Get latest events (for auto-scroll) |
| GET | `/api/timeline/{incident_id}/actions` | Get only action events |
| GET | `/api/timeline/{incident_id}/analyses` | Get only analysis events |
| GET | `/api/timeline/{incident_id}/decisions` | Get only decision events |

#### Intelligence

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/intelligence/summary` | Get intelligence summary |
| GET | `/api/intelligence/scores/{signature}` | Get action scores for signature |
| GET | `/api/intelligence/top-actions` | Get top performing actions |
| GET | `/api/intelligence/learning-progress` | Get learning metrics |

#### Scenario Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/scenarios` | List available scenarios |
| POST | `/api/scenarios/{id}/start` | Start a scenario instance |
| GET | `/api/instances` | List active instances |

### Telemetry Service API (Port 8001)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/scenarios` | List available scenarios |
| GET | `/scenarios/{id}` | Get scenario details |
| POST | `/scenarios/{id}/start` | Start scenario instance |
| DELETE | `/scenarios/{instance_id}/stop` | Stop scenario instance |
| GET | `/instances` | List active instances |
| GET | `/telemetry/poll` | Get next telemetry frame (advances counter) |
| GET | `/telemetry/peek` | Peek at next frame (doesn't advance) |
| POST | `/telemetry/action_feedback/{instance_id}` | Send action feedback |

---

## ⚙️ Configuration

### Environment Variables

Create `backend/.env` with the following variables:

```env
# Required
ANTHROPIC_API_KEY=sk-ant-api03-...

# Optional (with defaults)
API_HOST=0.0.0.0
API_PORT=8000
TELEMETRY_URL=http://localhost:8001
POLL_INTERVAL_SECONDS=5.0
CLAUDE_MODEL=claude-sonnet-4-20250514

# Database
DATABASE_PATH=./data/autoops.db

# Orchestration
MAX_ACTIONS_PER_CYCLE=3
ERROR_BACKOFF_SECONDS=10.0
MAX_RECENT_ACTIONS=5

# Action Cooldowns (seconds)
ESCALATE_COOLDOWN=60
CIRCUIT_BREAKER_COOLDOWN=120

# Ray/Anyscale (Optional)
RAY_ENABLED=true
RAY_ADDRESS=auto
```

### Configuration File

Settings are managed via `backend/config.py` using Pydantic Settings, which automatically loads from:
1. Environment variables
2. `.env` file
3. Default values

---

## 🔄 How It Works

### Sense-Decide-Act-Learn Cycle

The system operates in a continuous loop:

1. **SENSE** 📡
   - Polls telemetry service for new data frames
   - Detects anomalies and incident patterns
   - Generates incident signatures for pattern matching

2. **DECIDE** 🧠
   - **Analyzer Agent**: Assesses severity and recommends actions using Claude AI
   - **Decision Agent**: Chooses best action based on analysis + historical success rates
   - Considers recent actions to avoid repetition

3. **ACT** ⚡
   - Executes the chosen action:
     - `create_ticket` - Create incident ticket
     - `escalate_severity` - Escalate incident severity
     - `adjust_circuit_breaker` - Adjust circuit breaker thresholds
     - `post_update` - Post status update to communication channel
     - `wait` - Continue monitoring, no action

4. **LEARN** 📈
   - Compares pre/post telemetry signals to determine outcome
   - Scores action success (success/partial/failure)
   - Updates Bayesian action scores for future decisions
   - Visible improvement over time as more data is collected

### Learning System

The intelligence engine uses **Bayesian-style scoring**:

- Tracks success/failure rates per action per incident type (signature)
- Applies smoothing priors to handle cold-start (new actions/patterns)
- Formula: `P(success) = (successes + prior) / (attempts + prior_attempts)`
- Prevents action repetition through recency penalties
- Recommendations improve as historical data accumulates

### Pattern Matching

Incident signatures are generated based on telemetry patterns:
- Format: `{service}:{anomaly_pattern}`
- Examples:
  - `payment_service:latency_critical_errors_high`
  - `api_service:ratelimit_breached`
  - `database_service:pool_critical_connection_elevated`

---

## 📁 Project Structure

```
autoops/
├── backend/                          # Main backend application
│   ├── __init__.py
│   ├── main.py                       # FastAPI app + orchestration loop
│   ├── config.py                     # Configuration with env support
│   ├── database.py                   # Async SQLite database layer
│   ├── schemas.py                    # Pydantic models
│   ├── requirements.txt              # Python dependencies
│   ├── .env.example                  # Environment variable template
│   ├── data/                         # Database storage (created at runtime)
│   │   └── autoops.db               # SQLite database
│   ├── core/                         # Core business logic
│   │   ├── __init__.py
│   │   ├── state.py                 # Incident state manager
│   │   ├── intelligence.py          # Pattern matching + Bayesian scoring
│   │   ├── agents.py                # Claude API integration
│   │   ├── actions.py               # Action executors
│   │   ├── telemetry.py             # Telemetry client
│   │   └── ray_tasks.py             # Anyscale/Ray integration (optional)
│   └── api/                         # FastAPI route handlers
│       ├── __init__.py
│       ├── incidents.py             # Incident CRUD endpoints
│       ├── timeline.py              # Timeline event endpoints
│       └── intelligence.py          # Intelligence/learning endpoints
│
├── telemetry_service/               # Telemetry frame server
│   ├── __init__.py
│   ├── server.py                    # FastAPI telemetry server
│   ├── scenarios.py                 # Scenario definitions
│   ├── requirements.txt             # Dependencies
│   └── data/                        # Scenario data files
│       ├── payment_timeout.json     # 20 frames
│       ├── db_pool_exhaustion.json  # 25 frames
│       └── rate_limit_breach.json   # 15 frames
│
├── scripts/                         # Utility scripts
│   ├── setup_db.py                  # Database initialization
│   └── run.sh                       # Startup script for both services
│
├── .gitignore                       # Git ignore rules
└── README.md                        # This file
```

---

## 🧪 Demo Flow

1. **Start Services**
   ```bash
   ./scripts/run.sh
   ```

2. **Start a Scenario**
   ```bash
   curl -X POST http://localhost:8001/scenarios/payment_timeout/start
   ```

3. **Watch the System Work**
   - Check logs to see the sense-decide-act-learn cycle
   - System will automatically:
     - Detect the incident
     - Analyze telemetry using Claude
     - Make intelligent decisions
     - Take appropriate actions
     - Learn from outcomes

4. **Monitor Progress**
   ```bash
   # Get dashboard data
   curl http://localhost:8000/api/dashboard | jq

   # Check learning progress
   curl http://localhost:8000/api/intelligence/learning-progress | jq

   # View incident timeline
   curl http://localhost:8000/api/timeline/1 | jq
   ```

5. **Watch Improvement Over Time**
   - Run multiple scenarios
   - Check `/api/intelligence/learning-progress` to see:
     - Total attempts and successes
     - Average success rate
     - Unique patterns learned
     - Learning confidence (grows with data)

---

## 🔧 Troubleshooting

### Common Issues

**1. Port Already in Use**
```bash
# Find process using port 8000
lsof -i :8000
# Kill the process
kill -9 <PID>

# Or use different ports via .env
API_PORT=8002
```

**2. Anthropic API Key Error**
```
Error: Invalid API key
```
- Ensure `ANTHROPIC_API_KEY` is set in `backend/.env`
- Verify the key is valid at [console.anthropic.com](https://console.anthropic.com)
- Check for extra spaces or quotes in `.env` file

**3. Database Locked Error**
```
Error: database is locked
```
- Close any processes accessing `backend/data/autoops.db`
- Delete and reinitialize: `rm backend/data/autoops.db && python -m scripts.setup_db`

**4. Telemetry Service Not Available**
```
Warning: Telemetry service is not available
```
- Ensure telemetry service is running on port 8001
- Check `TELEMETRY_URL` in `.env` matches the service URL
- Verify firewall isn't blocking connections

**5. Import Errors**
```
ModuleNotFoundError: No module named 'backend'
```
- Ensure you're running from project root, not from subdirectories
- Activate virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r backend/requirements.txt`

### Debug Mode

Enable detailed logging:

```python
# In backend/main.py, change log level
logging.basicConfig(level=logging.DEBUG)
```

Or set environment variable:
```bash
export LOG_LEVEL=DEBUG
```

---

## 🚢 Deployment

### Production Considerations

1. **Database**: Replace SQLite with PostgreSQL for production
2. **Environment Variables**: Use secure secret management (AWS Secrets Manager, etc.)
3. **Monitoring**: Add structured logging, metrics (Prometheus), and tracing
4. **Scaling**: Use Ray/Anyscale for distributed agent execution
5. **Security**: Add authentication/authorization, rate limiting, input validation
6. **Backup**: Regular database backups and disaster recovery plan

### Docker Deployment (Future)

A Dockerfile and docker-compose.yml would be ideal for containerized deployment.

---

## 📚 Technology Stack

- **Backend Framework**: FastAPI
- **Database**: SQLite (async with aiosqlite)
- **AI**: Anthropic Claude Sonnet 4
- **Async Runtime**: Python asyncio
- **Data Validation**: Pydantic v2
- **HTTP Client**: httpx (async)
- **Distributed Computing**: Ray (optional)
- **API Documentation**: Swagger/OpenAPI (auto-generated)

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is built for demonstration purposes as part of a hackathon project.

---

## 👤 Author

**Renuka** - [@itsRenuka22](https://github.com/itsRenuka22)

---

## 🙏 Acknowledgments

- **Anthropic** for Claude AI API
- **FastAPI** team for the excellent framework
- The open-source community for amazing tools

---

## 📞 Support

For issues and questions:
- Open an issue on [GitHub](https://github.com/itsRenuka22/autoops/issues)
- Check the [API Documentation](http://localhost:8000/docs) when services are running

---

<div align="center">

**Built with ❤️ for Autonomous Incident Response**

⭐ Star this repo if you find it useful!

</div>
