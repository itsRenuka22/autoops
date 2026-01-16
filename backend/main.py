"""Main FastAPI application with orchestration loop."""
import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from backend.config import settings
from backend.database import db
from backend.schemas import ActionType, IncidentStatus
from backend.core.telemetry import telemetry_client
from backend.core.state import IncidentStateManager
from backend.core.intelligence import IntelligenceEngine
from backend.core.agents import analyzer_agent, decision_agent
from backend.core.actions import ActionExecutor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize core components
state_manager = IncidentStateManager(db)
intelligence = IntelligenceEngine(db)
action_executor = ActionExecutor(state_manager)

# Track recent actions globally to prevent repetition
recent_actions: list[str] = []

# Track the last telemetry frame for outcome comparison
last_frame_signals: list = []


async def sense_decide_act_learn_cycle():
    """Main orchestration cycle - the heart of AutoOps.

    This implements the closed-loop autonomous system:
    1. SENSE - Poll telemetry for new data
    2. DECIDE - Analyze with Claude and decide action
    3. ACT - Execute the decided action
    4. LEARN - Score outcome and update intelligence
    """
    global recent_actions, last_frame_signals

    # SENSE: Poll telemetry
    frame = await telemetry_client.poll()
    if not frame:
        logger.debug("No telemetry data available")
        return

    logger.info(f"Processing frame {frame.frame_number} for {frame.scenario_id}")

    # Generate signature for pattern matching
    signature = intelligence.generate_signature(frame.scenario_id, frame.signals)
    logger.info(f"Generated signature: {signature}")

    # DECIDE: Run analyzer agent
    logger.info("Running analyzer agent...")
    analysis = await analyzer_agent.analyze(frame)
    logger.info(
        f"Analysis: severity={analysis.severity.value}, "
        f"confidence={analysis.confidence:.2f}, "
        f"actions={[a.value for a in analysis.recommended_actions]}"
    )

    # Get or create incident based on analysis
    incident = await state_manager.get_or_create_incident(
        service=frame.scenario_id,
        signature=signature,
        severity=analysis.severity
    )

    # Record analysis event
    await state_manager.record_event(
        incident_id=incident.id,
        frame_id=frame.frame_number,
        event_type="analysis",
        content=analysis.analysis,
        reasoning=f"Severity: {analysis.severity.value}, Recommended: {[a.value for a in analysis.recommended_actions]}",
        confidence=analysis.confidence
    )

    # Store telemetry frame
    await state_manager.store_telemetry_frame(incident.id, frame)

    # Get historical action scores
    action_scores = await intelligence.get_action_scores(signature)

    # Get recent actions for this incident
    incident_recent_actions = await state_manager.get_recent_actions(incident.id, limit=5)

    # Run decision agent
    logger.info("Running decision agent...")
    decision = await decision_agent.decide(
        analysis=analysis,
        action_scores=action_scores,
        recent_actions=incident_recent_actions
    )
    logger.info(
        f"Decision: action={decision.action.value}, "
        f"confidence={decision.confidence:.2f}, "
        f"reason={decision.reason}"
    )

    # Record decision event
    await state_manager.record_event(
        incident_id=incident.id,
        frame_id=frame.frame_number,
        event_type="decision",
        content=f"Decision: {decision.action.value}",
        reasoning=decision.reason,
        action_taken=decision.action.value,
        confidence=decision.confidence
    )

    # ACT: Execute the action
    action_params = {
        "frame_id": frame.frame_number,
        "service": frame.scenario_id,
        "reason": decision.reason,
        "severity": analysis.severity.value,
        "from_severity": incident.severity.value,
        "to_severity": analysis.severity.value if analysis.severity.value != incident.severity.value else "high"
    }

    result = await action_executor.execute(
        action=decision.action,
        params=action_params,
        incident_id=incident.id
    )

    # Track recent actions
    if decision.action != ActionType.WAIT:
        recent_actions.append(decision.action.value)
        if len(recent_actions) > settings.MAX_RECENT_ACTIONS:
            recent_actions.pop(0)

    # LEARN: Determine outcome and record
    if last_frame_signals:
        outcome = intelligence.determine_outcome(
            pre_signals=last_frame_signals,
            post_signals=frame.signals
        )
    else:
        outcome = "partial" if result.success else "failure"

    # Update action scores
    await intelligence.record_outcome(
        signature=signature,
        action=decision.action,
        outcome=outcome,
        confidence=decision.confidence
    )

    # Record outcome event
    await state_manager.record_event(
        incident_id=incident.id,
        frame_id=frame.frame_number,
        event_type="outcome",
        content=f"Action result: {outcome} (success={result.success})",
        action_taken=decision.action.value,
        confidence=decision.confidence
    )

    # Update last frame signals for next comparison
    last_frame_signals = frame.signals

    # Check if incident should be resolved
    if await state_manager.check_incident_resolution(incident.id, analysis.severity):
        await state_manager.update_incident_status(
            incident_id=incident.id,
            status=IncidentStatus.RESOLVED,
            frame_id=frame.frame_number
        )
        logger.info(f"Incident {incident.id} resolved")


async def orchestration_loop():
    """Continuous orchestration loop.

    Runs indefinitely, processing telemetry frames
    and executing the sense-decide-act-learn cycle.
    """
    logger.info("Starting orchestration loop...")
    logger.info(f"Poll interval: {settings.POLL_INTERVAL_SECONDS}s")

    while True:
        try:
            await sense_decide_act_learn_cycle()
        except Exception as e:
            logger.error(f"Orchestration cycle error: {e}", exc_info=True)
            # Wait longer on error to avoid tight error loops
            await asyncio.sleep(settings.ERROR_BACKOFF_SECONDS)
            continue

        # Normal poll interval
        await asyncio.sleep(settings.POLL_INTERVAL_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager.

    Handles startup and shutdown tasks:
    - Initialize database
    - Start orchestration loop
    - Clean up on shutdown
    """
    # Startup
    logger.info("=" * 50)
    logger.info("AutoOps Backend Starting")
    logger.info("=" * 50)

    # Initialize database
    logger.info("Initializing database...")
    await db.init_tables()
    logger.info(f"Database initialized at: {db.db_path}")

    # Check telemetry service health
    if await telemetry_client.health_check():
        logger.info("Telemetry service is healthy")
    else:
        logger.warning("Telemetry service is not available")

    # Start orchestration loop as background task
    logger.info("Starting orchestration loop...")
    loop_task = asyncio.create_task(orchestration_loop())

    logger.info("AutoOps Backend Ready!")
    logger.info(f"API available at: http://{settings.API_HOST}:{settings.API_PORT}")
    logger.info("=" * 50)

    yield

    # Shutdown
    logger.info("Shutting down AutoOps Backend...")
    loop_task.cancel()
    try:
        await loop_task
    except asyncio.CancelledError:
        pass

    await telemetry_client.close()
    logger.info("AutoOps Backend stopped")


# Create FastAPI application
app = FastAPI(
    title="AutoOps Backend",
    description="Autonomous Incident Response System - Sense, Decide, Act, Learn",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for dashboard access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Retool
        "http://localhost:5173",  # Vite dev server
        "http://localhost:8080",  # Generic dev server
        "*"  # Allow all for demo
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend dashboard
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
if FRONTEND_DIR.exists():
    @app.get("/")
    async def serve_dashboard():
        """Serve the dashboard HTML."""
        index_path = FRONTEND_DIR / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        return {"message": "Dashboard not found. Please ensure frontend/index.html exists."}


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    telemetry_healthy = await telemetry_client.health_check()
    return {
        "status": "healthy",
        "service": "autoops-backend",
        "telemetry_service": "healthy" if telemetry_healthy else "unavailable",
        "timestamp": datetime.utcnow().isoformat()
    }


# Dashboard data endpoint
@app.get("/api/dashboard")
async def get_dashboard_data():
    """Get all data needed for the dashboard in one call."""
    # Get active incidents
    incidents = await db.get_incidents(status="active")
    active_incident = incidents[0] if incidents else None

    # Get latest telemetry
    latest_telemetry = await telemetry_client.peek()

    # Get timeline for active incident
    timeline = []
    if active_incident:
        timeline = await db.get_latest_timeline_events(active_incident.id, limit=50)

    # Get intelligence summary
    intel_summary = await intelligence.get_intelligence_summary()

    return {
        "active_incident": active_incident,
        "latest_telemetry": latest_telemetry,
        "timeline": timeline,
        "intelligence": intel_summary,
        "timestamp": datetime.utcnow().isoformat()
    }


# Include API routers (we'll create these next)
from backend.api import incidents, timeline, intelligence as intel_api

app.include_router(incidents.router, prefix="/api/incidents", tags=["incidents"])
app.include_router(timeline.router, prefix="/api/timeline", tags=["timeline"])
app.include_router(intel_api.router, prefix="/api/intelligence", tags=["intelligence"])


# Scenario management endpoints (for demo convenience)
@app.get("/api/scenarios")
async def list_scenarios():
    """List available scenarios."""
    return await telemetry_client.list_scenarios()


@app.post("/api/scenarios/{scenario_id}/start")
async def start_scenario(scenario_id: str):
    """Start a new scenario instance."""
    instance_id = await telemetry_client.start_scenario(scenario_id)
    if instance_id:
        return {"status": "started", "instance_id": instance_id}
    return {"status": "failed", "error": "Could not start scenario"}


@app.get("/api/instances")
async def list_instances():
    """List active scenario instances."""
    return await telemetry_client.list_instances()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        log_level="info"
    )
