"""Pydantic models for AutoOps."""
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum
from typing import Literal


class Severity(str, Enum):
    """Incident severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class IncidentStatus(str, Enum):
    """Incident lifecycle status."""
    ACTIVE = "active"
    MITIGATING = "mitigating"
    RESOLVED = "resolved"


class ActionType(str, Enum):
    """Available action types."""
    CREATE_TICKET = "create_ticket"
    ESCALATE_SEVERITY = "escalate_severity"
    ADJUST_CIRCUIT_BREAKER = "adjust_circuit_breaker"
    POST_UPDATE = "post_update"
    WAIT = "wait"


class EventType(str, Enum):
    """Timeline event types."""
    TELEMETRY = "telemetry"
    ANALYSIS = "analysis"
    DECISION = "decision"
    ACTION = "action"
    OUTCOME = "outcome"


# Telemetry Models
class TelemetrySignal(BaseModel):
    """A single telemetry metric reading."""
    metric_name: str
    value: float
    unit: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    labels: dict[str, str] = Field(default_factory=dict)


class TelemetryFrame(BaseModel):
    """A frame of telemetry data from a scenario."""
    frame_number: int
    scenario_id: str
    signals: list[TelemetrySignal]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Incident Models
class Incident(BaseModel):
    """An incident being tracked."""
    id: int | None = None
    service: str
    status: IncidentStatus = IncidentStatus.ACTIVE
    severity: Severity = Severity.MEDIUM
    signature: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: datetime | None = None

    class Config:
        from_attributes = True


class IncidentCreate(BaseModel):
    """Schema for creating a new incident."""
    service: str
    severity: Severity
    signature: str


class IncidentUpdate(BaseModel):
    """Schema for updating an incident."""
    status: IncidentStatus | None = None
    severity: Severity | None = None
    resolved_at: datetime | None = None


# Timeline Models
class TimelineEvent(BaseModel):
    """An event in the incident timeline."""
    id: int | None = None
    incident_id: int
    frame_id: int
    event_type: str
    content: str
    reasoning: str | None = None
    action_taken: str | None = None
    confidence: float | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


# Action Scoring Models
class ActionScore(BaseModel):
    """Historical success rate for an action on a signature."""
    id: int | None = None
    signature: str
    action: str
    successes: float = 0.0
    attempts: int = 0
    avg_confidence: float = 0.0
    last_used: datetime | None = None
    success_rate: float = 0.5  # Computed field

    class Config:
        from_attributes = True


# Agent Response Models
class AnalysisResult(BaseModel):
    """Result from the Analyzer Agent."""
    severity: Severity
    analysis: str
    recommended_actions: list[ActionType]
    confidence: float = Field(ge=0, le=1)


class DecisionResult(BaseModel):
    """Result from the Decision Agent."""
    action: ActionType
    reason: str
    expected_outcome: str
    confidence: float = Field(ge=0, le=1)


class ActionResult(BaseModel):
    """Result from executing an action."""
    success: bool
    action: ActionType
    details: dict = Field(default_factory=dict)
    error: str | None = None


# API Response Models
class DashboardData(BaseModel):
    """Data for the Retool dashboard."""
    active_incident: Incident | None = None
    latest_telemetry: TelemetryFrame | None = None
    timeline: list[TimelineEvent] = Field(default_factory=list)
    intelligence: dict = Field(default_factory=dict)


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
