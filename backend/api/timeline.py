"""Timeline API endpoints."""
from fastapi import APIRouter, HTTPException
from backend.database import db
from backend.schemas import TimelineEvent

router = APIRouter()


@router.get("/{incident_id}")
async def get_timeline(incident_id: int) -> list[TimelineEvent]:
    """Get the full timeline for an incident.

    Args:
        incident_id: The incident ID

    Returns:
        List of timeline events in chronological order
    """
    # Verify incident exists
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    return await db.get_timeline_events(incident_id)


@router.get("/{incident_id}/latest")
async def get_latest_events(
    incident_id: int,
    limit: int = 20
) -> list[TimelineEvent]:
    """Get the latest timeline events for an incident.

    Useful for auto-scrolling dashboard display.

    Args:
        incident_id: The incident ID
        limit: Maximum number of events to return

    Returns:
        List of latest timeline events
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    return await db.get_latest_timeline_events(incident_id, limit=limit)


@router.get("/{incident_id}/actions")
async def get_actions(incident_id: int) -> list[TimelineEvent]:
    """Get only action events for an incident.

    Args:
        incident_id: The incident ID

    Returns:
        List of action events
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    events = await db.get_timeline_events(incident_id)
    return [e for e in events if e.event_type == "action"]


@router.get("/{incident_id}/analyses")
async def get_analyses(incident_id: int) -> list[TimelineEvent]:
    """Get only analysis events for an incident.

    Args:
        incident_id: The incident ID

    Returns:
        List of analysis events
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    events = await db.get_timeline_events(incident_id)
    return [e for e in events if e.event_type == "analysis"]


@router.get("/{incident_id}/decisions")
async def get_decisions(incident_id: int) -> list[TimelineEvent]:
    """Get only decision events for an incident.

    Args:
        incident_id: The incident ID

    Returns:
        List of decision events
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    events = await db.get_timeline_events(incident_id)
    return [e for e in events if e.event_type == "decision"]


@router.get("/{incident_id}/by-type/{event_type}")
async def get_events_by_type(
    incident_id: int,
    event_type: str
) -> list[TimelineEvent]:
    """Get timeline events filtered by type.

    Args:
        incident_id: The incident ID
        event_type: The event type to filter by

    Returns:
        List of filtered timeline events
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    events = await db.get_timeline_events(incident_id)
    return [e for e in events if e.event_type == event_type]
