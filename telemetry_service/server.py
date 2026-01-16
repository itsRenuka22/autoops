"""Telemetry service FastAPI server."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime
from pydantic import BaseModel
import uuid

from telemetry_service.scenarios import SCENARIOS, Scenario, TelemetrySignal


class TelemetryFrame(BaseModel):
    """A frame of telemetry data."""
    frame_number: int
    scenario_id: str
    signals: list[TelemetrySignal]
    timestamp: datetime
    instance_id: str


class ScenarioInstance(BaseModel):
    """A running scenario instance."""
    instance_id: str
    scenario_id: str
    current_frame: int
    started_at: datetime
    actions_received: list[dict] = []


class StartScenarioResponse(BaseModel):
    """Response when starting a scenario."""
    instance_id: str
    scenario_id: str
    total_frames: int


class ActionFeedback(BaseModel):
    """Feedback about an action taken."""
    action: str
    params: dict = {}


# Track active scenario instances
active_instances: dict[str, ScenarioInstance] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    print("Telemetry service starting...")
    print(f"Loaded scenarios: {list(SCENARIOS.keys())}")
    yield
    print("Telemetry service shutting down...")


app = FastAPI(
    title="AutoOps Telemetry Service",
    description="Serves incident scenarios frame-by-frame for AutoOps",
    version="1.0.0",
    lifespan=lifespan
)

# CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "telemetry-service",
        "active_instances": len(active_instances),
        "available_scenarios": list(SCENARIOS.keys())
    }


@app.get("/scenarios")
async def list_scenarios() -> list[dict]:
    """List all available scenarios."""
    return [
        {
            "id": s.id,
            "name": s.name,
            "description": s.description,
            "service": s.service,
            "total_frames": s.total_frames
        }
        for s in SCENARIOS.values()
    ]


@app.get("/scenarios/{scenario_id}")
async def get_scenario(scenario_id: str) -> dict:
    """Get details about a specific scenario."""
    if scenario_id not in SCENARIOS:
        raise HTTPException(404, f"Scenario '{scenario_id}' not found")

    scenario = SCENARIOS[scenario_id]
    return {
        "id": scenario.id,
        "name": scenario.name,
        "description": scenario.description,
        "service": scenario.service,
        "total_frames": scenario.total_frames,
        "resolution_frame": scenario.resolution_frame
    }


@app.post("/scenarios/{scenario_id}/start")
async def start_scenario(scenario_id: str) -> StartScenarioResponse:
    """Start a new scenario instance."""
    if scenario_id not in SCENARIOS:
        raise HTTPException(404, f"Scenario '{scenario_id}' not found")

    scenario = SCENARIOS[scenario_id]
    instance_id = f"{scenario_id}_{uuid.uuid4().hex[:8]}"

    active_instances[instance_id] = ScenarioInstance(
        instance_id=instance_id,
        scenario_id=scenario_id,
        current_frame=0,
        started_at=datetime.utcnow()
    )

    print(f"Started scenario instance: {instance_id}")

    return StartScenarioResponse(
        instance_id=instance_id,
        scenario_id=scenario_id,
        total_frames=scenario.total_frames
    )


@app.delete("/scenarios/{instance_id}/stop")
async def stop_scenario(instance_id: str):
    """Stop a running scenario instance."""
    if instance_id not in active_instances:
        raise HTTPException(404, f"Instance '{instance_id}' not found")

    del active_instances[instance_id]
    return {"status": "stopped", "instance_id": instance_id}


@app.get("/instances")
async def list_instances() -> list[ScenarioInstance]:
    """List all active scenario instances."""
    return list(active_instances.values())


@app.get("/telemetry/poll")
async def poll_telemetry() -> TelemetryFrame | None:
    """Poll for the next telemetry frame from active scenarios.

    Returns the next frame from the oldest active instance,
    advancing its frame counter.
    """
    if not active_instances:
        return None

    # Find the oldest instance that still has frames
    oldest_instance = None
    for instance in active_instances.values():
        scenario = SCENARIOS.get(instance.scenario_id)
        if scenario and instance.current_frame < scenario.total_frames:
            if oldest_instance is None or instance.started_at < oldest_instance.started_at:
                oldest_instance = instance

    if oldest_instance is None:
        return None

    scenario = SCENARIOS[oldest_instance.scenario_id]
    frame_data = scenario.frames[oldest_instance.current_frame]

    # Build telemetry frame with timestamps
    signals_with_timestamps = []
    now = datetime.utcnow()
    for signal in frame_data.signals:
        signal_copy = signal.model_copy()
        signal_copy.timestamp = now
        signals_with_timestamps.append(signal_copy)

    frame = TelemetryFrame(
        frame_number=oldest_instance.current_frame,
        scenario_id=scenario.id,
        signals=signals_with_timestamps,
        timestamp=now,
        instance_id=oldest_instance.instance_id
    )

    # Advance frame counter
    oldest_instance.current_frame += 1

    # Clean up completed instances
    if oldest_instance.current_frame >= scenario.total_frames:
        print(f"Scenario instance completed: {oldest_instance.instance_id}")
        # Keep instance for a bit so we can see it completed
        # In production, you might want to clean up after some time

    return frame


@app.post("/telemetry/action_feedback/{instance_id}")
async def action_feedback(instance_id: str, feedback: ActionFeedback):
    """Receive feedback about actions taken by AutoOps.

    This can be used to adjust scenario behavior based on actions.
    """
    if instance_id not in active_instances:
        # Instance might have been cleaned up, that's ok
        return {"status": "instance_not_found", "received": True}

    instance = active_instances[instance_id]
    instance.actions_received.append({
        "action": feedback.action,
        "params": feedback.params,
        "frame": instance.current_frame,
        "timestamp": datetime.utcnow().isoformat()
    })

    print(f"Action feedback received for {instance_id}: {feedback.action}")

    return {"status": "received", "instance_id": instance_id}


@app.get("/telemetry/peek")
async def peek_telemetry() -> TelemetryFrame | None:
    """Peek at the next telemetry frame without advancing.

    Useful for dashboard preview.
    """
    if not active_instances:
        return None

    # Find the oldest instance that still has frames
    oldest_instance = None
    for instance in active_instances.values():
        scenario = SCENARIOS.get(instance.scenario_id)
        if scenario and instance.current_frame < scenario.total_frames:
            if oldest_instance is None or instance.started_at < oldest_instance.started_at:
                oldest_instance = instance

    if oldest_instance is None:
        return None

    scenario = SCENARIOS[oldest_instance.scenario_id]
    frame_data = scenario.frames[oldest_instance.current_frame]

    now = datetime.utcnow()
    signals_with_timestamps = []
    for signal in frame_data.signals:
        signal_copy = signal.model_copy()
        signal_copy.timestamp = now
        signals_with_timestamps.append(signal_copy)

    return TelemetryFrame(
        frame_number=oldest_instance.current_frame,
        scenario_id=scenario.id,
        signals=signals_with_timestamps,
        timestamp=now,
        instance_id=oldest_instance.instance_id
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
