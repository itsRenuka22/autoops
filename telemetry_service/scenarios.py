"""Incident scenario definitions for telemetry service."""
from pydantic import BaseModel
from datetime import datetime
from typing import Literal
import json
from pathlib import Path


class TelemetrySignal(BaseModel):
    """A single telemetry metric reading."""
    metric_name: str
    value: float
    unit: str
    timestamp: datetime | None = None
    labels: dict[str, str] = {}


class ScenarioFrame(BaseModel):
    """A single frame in a scenario."""
    frame_number: int
    signals: list[TelemetrySignal]
    expected_severity: Literal["critical", "high", "medium", "low"] | None = None
    hint: str | None = None


class Scenario(BaseModel):
    """An incident scenario with frame-by-frame telemetry."""
    id: str
    name: str
    description: str
    service: str
    total_frames: int
    frames: list[ScenarioFrame] = []
    resolution_frame: int


def load_scenarios_from_data() -> dict[str, Scenario]:
    """Load scenario definitions and frames from JSON files."""
    data_dir = Path(__file__).parent / "data"
    scenarios = {}

    # Define base scenarios
    scenario_defs = {
        "payment_timeout": Scenario(
            id="payment_timeout",
            name="Payment Service Timeout",
            description="Payment service experiencing increasing latency leading to timeouts",
            service="payment-service",
            total_frames=20,
            resolution_frame=15,
            frames=[]
        ),
        "db_pool_exhaustion": Scenario(
            id="db_pool_exhaustion",
            name="Database Pool Exhaustion",
            description="Connection pool approaching limit due to long-running queries",
            service="db-pool",
            total_frames=25,
            resolution_frame=18,
            frames=[]
        ),
        "rate_limit_breach": Scenario(
            id="rate_limit_breach",
            name="API Rate Limit Breach",
            description="External API rate limits being exceeded by aggressive retry logic",
            service="api-gateway",
            total_frames=15,
            resolution_frame=10,
            frames=[]
        )
    }

    # Load frames from JSON files if they exist
    for scenario_id, scenario in scenario_defs.items():
        json_path = data_dir / f"{scenario_id}.json"
        if json_path.exists():
            with open(json_path) as f:
                data = json.load(f)
                scenario.frames = [ScenarioFrame(**frame) for frame in data.get("frames", [])]
        else:
            # Generate default frames
            scenario.frames = generate_default_frames(scenario_id, scenario.total_frames)

        scenarios[scenario_id] = scenario

    return scenarios


def generate_default_frames(scenario_id: str, total_frames: int) -> list[ScenarioFrame]:
    """Generate default frames for a scenario."""
    frames = []

    if scenario_id == "payment_timeout":
        # Simulate increasing latency leading to timeouts
        for i in range(total_frames):
            progress = i / total_frames
            base_latency = 100 + (progress * 2400)  # 100ms -> 2500ms
            error_rate = min(0.01 + (progress * 0.15), 0.16)  # 1% -> 16%
            request_rate = max(1000 - (progress * 400), 600)  # Decreasing due to timeouts

            severity = "low"
            if progress > 0.7:
                severity = "critical"
            elif progress > 0.4:
                severity = "high"
            elif progress > 0.2:
                severity = "medium"

            frames.append(ScenarioFrame(
                frame_number=i,
                signals=[
                    TelemetrySignal(metric_name="latency_p99", value=base_latency, unit="ms",
                                    labels={"service": "payment-service"}),
                    TelemetrySignal(metric_name="latency_p50", value=base_latency * 0.6, unit="ms",
                                    labels={"service": "payment-service"}),
                    TelemetrySignal(metric_name="error_rate", value=error_rate, unit="ratio",
                                    labels={"service": "payment-service", "error_type": "timeout"}),
                    TelemetrySignal(metric_name="request_rate", value=request_rate, unit="req/s",
                                    labels={"service": "payment-service"}),
                    TelemetrySignal(metric_name="circuit_breaker_state", value=1.0 if progress > 0.6 else 0.0,
                                    unit="boolean", labels={"service": "payment-service"})
                ],
                expected_severity=severity,
                hint=f"Latency increasing: {base_latency:.0f}ms, errors: {error_rate*100:.1f}%"
            ))

    elif scenario_id == "db_pool_exhaustion":
        # Simulate connection pool saturation
        for i in range(total_frames):
            progress = i / total_frames
            pool_usage = 0.3 + (progress * 0.65)  # 30% -> 95%
            query_latency = 50 + (progress * 450)  # 50ms -> 500ms
            active_connections = int(20 + (progress * 75))  # 20 -> 95

            severity = "low"
            if pool_usage > 0.9:
                severity = "critical"
            elif pool_usage > 0.8:
                severity = "high"
            elif pool_usage > 0.6:
                severity = "medium"

            frames.append(ScenarioFrame(
                frame_number=i,
                signals=[
                    TelemetrySignal(metric_name="connection_pool_usage", value=pool_usage, unit="ratio",
                                    labels={"database": "primary-db"}),
                    TelemetrySignal(metric_name="active_connections", value=active_connections, unit="count",
                                    labels={"database": "primary-db"}),
                    TelemetrySignal(metric_name="query_latency_avg", value=query_latency, unit="ms",
                                    labels={"database": "primary-db"}),
                    TelemetrySignal(metric_name="connection_wait_time", value=progress * 200, unit="ms",
                                    labels={"database": "primary-db"}),
                    TelemetrySignal(metric_name="long_running_queries", value=int(progress * 10), unit="count",
                                    labels={"database": "primary-db"})
                ],
                expected_severity=severity,
                hint=f"Pool usage: {pool_usage*100:.0f}%, connections: {active_connections}"
            ))

    elif scenario_id == "rate_limit_breach":
        # Simulate rate limit being exceeded
        for i in range(total_frames):
            progress = i / total_frames
            rate_limit_usage = 0.5 + (progress * 0.55)  # 50% -> 105%
            retry_count = int(progress * 50)
            rejected_requests = int(progress * progress * 100)

            severity = "low"
            if rate_limit_usage > 1.0:
                severity = "critical"
            elif rate_limit_usage > 0.9:
                severity = "high"
            elif rate_limit_usage > 0.75:
                severity = "medium"

            frames.append(ScenarioFrame(
                frame_number=i,
                signals=[
                    TelemetrySignal(metric_name="rate_limit_usage", value=rate_limit_usage, unit="ratio",
                                    labels={"api": "external-payment-api"}),
                    TelemetrySignal(metric_name="requests_per_minute", value=500 + (progress * 200), unit="req/min",
                                    labels={"api": "external-payment-api"}),
                    TelemetrySignal(metric_name="retry_count", value=retry_count, unit="count",
                                    labels={"api": "external-payment-api"}),
                    TelemetrySignal(metric_name="rejected_requests", value=rejected_requests, unit="count",
                                    labels={"api": "external-payment-api"}),
                    TelemetrySignal(metric_name="api_latency", value=100 + (progress * 300), unit="ms",
                                    labels={"api": "external-payment-api"})
                ],
                expected_severity=severity,
                hint=f"Rate limit usage: {rate_limit_usage*100:.0f}%, retries: {retry_count}"
            ))

    return frames


# Load scenarios on module import
SCENARIOS = load_scenarios_from_data()
