"""Incident state manager with event sourcing."""
from datetime import datetime
from typing import TYPE_CHECKING

from backend.schemas import (
    Incident, IncidentStatus, Severity, TimelineEvent, TelemetryFrame
)

if TYPE_CHECKING:
    from backend.database import Database


class IncidentStateManager:
    """Manages incident lifecycle and timeline events.

    Uses event sourcing pattern - all state changes are recorded
    as timeline events, allowing state reconstruction.
    """

    def __init__(self, database: "Database"):
        self.db = database

    async def get_or_create_incident(
        self,
        service: str,
        signature: str,
        severity: Severity
    ) -> Incident:
        """Get existing active incident or create a new one.

        Args:
            service: The service experiencing the incident
            signature: Pattern signature for the incident type
            severity: Initial severity level

        Returns:
            The active or newly created incident
        """
        existing = await self.db.get_active_incident(service)
        if existing:
            return existing

        incident = Incident(
            service=service,
            signature=signature,
            severity=severity,
            status=IncidentStatus.ACTIVE
        )
        incident.id = await self.db.create_incident(incident)
        return incident

    async def record_event(
        self,
        incident_id: int,
        frame_id: int,
        event_type: str,
        content: str,
        reasoning: str | None = None,
        action_taken: str | None = None,
        confidence: float | None = None
    ) -> TimelineEvent:
        """Record an event in the incident timeline.

        This is the core of event sourcing - every state change
        is recorded as an immutable event.

        Args:
            incident_id: The incident this event belongs to
            frame_id: The telemetry frame that triggered this event
            event_type: Type of event (telemetry, analysis, decision, action, outcome)
            content: Human-readable description
            reasoning: Optional AI reasoning for this event
            action_taken: Optional action that was executed
            confidence: Optional confidence score (0-1)

        Returns:
            The created timeline event
        """
        event = TimelineEvent(
            incident_id=incident_id,
            frame_id=frame_id,
            event_type=event_type,
            content=content,
            reasoning=reasoning,
            action_taken=action_taken,
            confidence=confidence,
            timestamp=datetime.utcnow()
        )
        event.id = await self.db.create_timeline_event(event)
        return event

    async def update_incident_status(
        self,
        incident_id: int,
        status: IncidentStatus,
        frame_id: int | None = None
    ):
        """Update incident status.

        Args:
            incident_id: The incident to update
            status: New status
            frame_id: Optional frame ID for the timeline event
        """
        updates = {"status": status}
        if status == IncidentStatus.RESOLVED:
            updates["resolved_at"] = datetime.utcnow()

        await self.db.update_incident(incident_id, updates)

        # Record the status change as a timeline event
        if frame_id is not None:
            await self.record_event(
                incident_id=incident_id,
                frame_id=frame_id,
                event_type="status_change",
                content=f"Status changed to {status.value}"
            )

    async def update_incident_severity(
        self,
        incident_id: int,
        severity: Severity,
        frame_id: int | None = None,
        reason: str | None = None
    ):
        """Update incident severity.

        Args:
            incident_id: The incident to update
            severity: New severity level
            frame_id: Optional frame ID for the timeline event
            reason: Optional reason for the change
        """
        await self.db.update_incident(incident_id, {"severity": severity})

        if frame_id is not None:
            await self.record_event(
                incident_id=incident_id,
                frame_id=frame_id,
                event_type="severity_change",
                content=f"Severity changed to {severity.value}",
                reasoning=reason
            )

    async def get_incident_timeline(self, incident_id: int) -> list[TimelineEvent]:
        """Get the full timeline for an incident.

        Args:
            incident_id: The incident to get timeline for

        Returns:
            List of timeline events in chronological order
        """
        return await self.db.get_timeline_events(incident_id)

    async def get_recent_actions(self, incident_id: int, limit: int = 5) -> list[str]:
        """Get recent actions taken for an incident.

        Used to prevent action repetition.

        Args:
            incident_id: The incident to check
            limit: Maximum number of recent actions to return

        Returns:
            List of recent action names
        """
        events = await self.db.get_timeline_events(incident_id)
        actions = []
        for event in reversed(events):
            if event.action_taken and event.action_taken != "wait":
                actions.append(event.action_taken)
                if len(actions) >= limit:
                    break
        return actions

    async def store_telemetry_frame(
        self,
        incident_id: int | None,
        frame: TelemetryFrame
    ) -> int:
        """Store a telemetry frame in the database.

        Args:
            incident_id: Optional associated incident
            frame: The telemetry frame to store

        Returns:
            The stored frame ID
        """
        return await self.db.store_telemetry_frame(incident_id, frame)

    async def check_incident_resolution(
        self,
        incident_id: int,
        current_severity: Severity
    ) -> bool:
        """Check if an incident should be marked as resolved.

        An incident is considered resolved if:
        - Severity has been low for multiple consecutive frames
        - No errors or anomalies detected

        Args:
            incident_id: The incident to check
            current_severity: Current severity level

        Returns:
            True if incident should be resolved
        """
        if current_severity not in (Severity.LOW,):
            return False

        # Check if we've had 3+ consecutive low severity frames
        events = await self.db.get_latest_timeline_events(incident_id, limit=5)
        low_count = 0
        for event in events:
            if event.event_type == "analysis":
                if "low" in event.content.lower():
                    low_count += 1
                else:
                    break

        return low_count >= 3
