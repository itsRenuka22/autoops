"""Intelligence API endpoints."""
from fastapi import APIRouter
from backend.database import db
from backend.schemas import ActionScore
from backend.core.intelligence import IntelligenceEngine

router = APIRouter()

# Initialize intelligence engine
intelligence = IntelligenceEngine(db)


@router.get("/scores/{signature}")
async def get_action_scores(signature: str) -> dict[str, ActionScore]:
    """Get action scores for a specific signature.

    Args:
        signature: The incident signature

    Returns:
        Dict mapping action names to their scores
    """
    return await intelligence.get_action_scores(signature)


@router.get("/top-actions")
async def get_top_actions(limit: int = 10) -> list[dict]:
    """Get top performing actions across all signatures.

    Args:
        limit: Maximum number of results

    Returns:
        List of top performing actions with their stats
    """
    return await db.get_top_actions(limit=limit)


@router.get("/summary")
async def get_intelligence_summary() -> dict:
    """Get a summary of all intelligence data.

    Returns:
        Summary including patterns learned and top actions
    """
    return await intelligence.get_intelligence_summary()


@router.get("/signatures")
async def list_signatures() -> list[str]:
    """List all known incident signatures.

    Returns:
        List of unique signatures
    """
    top_actions = await db.get_top_actions(limit=100)
    signatures = list(set(a["signature"] for a in top_actions))
    return sorted(signatures)


@router.get("/action-history/{action}")
async def get_action_history(action: str) -> list[dict]:
    """Get history of a specific action across all signatures.

    Args:
        action: The action name

    Returns:
        List of action scores for this action type
    """
    all_actions = await db.get_top_actions(limit=100)
    return [a for a in all_actions if a["action"] == action]


@router.get("/learning-progress")
async def get_learning_progress() -> dict:
    """Get metrics showing the system's learning progress.

    Returns:
        Learning metrics including total attempts and patterns
    """
    top_actions = await db.get_top_actions(limit=100)

    total_attempts = sum(a["attempts"] for a in top_actions)
    total_successes = sum(a["successes"] for a in top_actions)
    unique_signatures = len(set(a["signature"] for a in top_actions))
    unique_actions = len(set(a["action"] for a in top_actions))

    # Calculate average success rate
    avg_success_rate = total_successes / total_attempts if total_attempts > 0 else 0

    return {
        "total_attempts": total_attempts,
        "total_successes": total_successes,
        "average_success_rate": avg_success_rate,
        "unique_patterns_learned": unique_signatures,
        "unique_actions_used": unique_actions,
        "learning_confidence": min(1.0, total_attempts / 100)  # Confidence grows with data
    }
