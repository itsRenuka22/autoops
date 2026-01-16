"""Incident API endpoints."""
from fastapi import APIRouter, HTTPException
from backend.database import db
from backend.schemas import Incident, IncidentStatus, IncidentUpdate

router = APIRouter()


@router.get("/")
async def list_incidents(
    status: str | None = None,
    limit: int = 50
) -> list[Incident]:
    """List all incidents, optionally filtered by status.

    Args:
        status: Filter by status (active, mitigating, resolved)
        limit: Maximum number of incidents to return

    Returns:
        List of incidents
    """
    incidents = await db.get_incidents(status=status)
    return incidents[:limit]


@router.get("/active")
async def get_active_incident() -> Incident | None:
    """Get the currently active incident.

    Returns:
        The active incident or None
    """
    incidents = await db.get_incidents(status="active")
    if not incidents:
        incidents = await db.get_incidents(status="mitigating")

    return incidents[0] if incidents else None


@router.get("/{incident_id}")
async def get_incident(incident_id: int) -> Incident:
    """Get a specific incident by ID.

    Args:
        incident_id: The incident ID

    Returns:
        The incident

    Raises:
        HTTPException: If incident not found
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.patch("/{incident_id}")
async def update_incident(incident_id: int, update: IncidentUpdate):
    """Update an incident.

    Args:
        incident_id: The incident ID
        update: Fields to update

    Returns:
        Success status
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    updates = {}
    if update.status is not None:
        updates["status"] = update.status
    if update.severity is not None:
        updates["severity"] = update.severity
    if update.resolved_at is not None:
        updates["resolved_at"] = update.resolved_at

    if updates:
        await db.update_incident(incident_id, updates)

    return {"status": "updated", "incident_id": incident_id}


@router.post("/{incident_id}/resolve")
async def resolve_incident(incident_id: int):
    """Mark an incident as resolved.

    Args:
        incident_id: The incident ID

    Returns:
        Success status
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    from datetime import datetime
    await db.update_incident(incident_id, {
        "status": IncidentStatus.RESOLVED,
        "resolved_at": datetime.utcnow()
    })

    return {"status": "resolved", "incident_id": incident_id}


@router.get("/{incident_id}/summary")
async def get_incident_summary(incident_id: int) -> dict:
    """Get a summary of an incident including timeline stats.

    Args:
        incident_id: The incident ID

    Returns:
        Incident summary with statistics
    """
    incident = await db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    timeline = await db.get_timeline_events(incident_id)

    # Calculate statistics
    actions_taken = [e for e in timeline if e.event_type == "action"]
    analyses = [e for e in timeline if e.event_type == "analysis"]

    action_counts = {}
    for event in actions_taken:
        action = event.action_taken or "unknown"
        action_counts[action] = action_counts.get(action, 0) + 1

    return {
        "incident": incident,
        "total_events": len(timeline),
        "total_actions": len(actions_taken),
        "total_analyses": len(analyses),
        "action_breakdown": action_counts,
        "duration_seconds": (
            (incident.resolved_at - incident.created_at).total_seconds()
            if incident.resolved_at
            else None
        )
    }
