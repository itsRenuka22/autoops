"""Action executor for incident response actions."""
import logging
from datetime import datetime
from typing import TYPE_CHECKING

from backend.schemas import ActionType, ActionResult, Severity

if TYPE_CHECKING:
    from backend.core.state import IncidentStateManager

logger = logging.getLogger(__name__)


class ActionExecutor:
    """Executes incident response actions.

    In production, these would integrate with:
    - Ticketing systems (Jira, PagerDuty)
    - Communication platforms (Slack, Teams)
    - Infrastructure APIs (service mesh, load balancers)
    """

    def __init__(self, state_manager: "IncidentStateManager"):
        self.state_manager = state_manager
        self._action_handlers = {
            ActionType.CREATE_TICKET: self._create_ticket,
            ActionType.ESCALATE_SEVERITY: self._escalate_severity,
            ActionType.ADJUST_CIRCUIT_BREAKER: self._adjust_circuit_breaker,
            ActionType.POST_UPDATE: self._post_update,
            ActionType.WAIT: self._wait,
        }

    async def execute(
        self,
        action: ActionType,
        params: dict,
        incident_id: int
    ) -> ActionResult:
        """Execute an action and return the result.

        Args:
            action: The action type to execute
            params: Parameters for the action
            incident_id: The incident this action is for

        Returns:
            The action result
        """
        handler = self._action_handlers.get(action)
        if not handler:
            return ActionResult(
                success=False,
                action=action,
                error=f"Unknown action type: {action}"
            )

        try:
            result = await handler(params, incident_id)
            logger.info(f"Action {action.value} executed successfully for incident {incident_id}")
            return ActionResult(success=True, action=action, details=result)

        except Exception as e:
            logger.error(f"Action {action.value} failed: {e}")
            return ActionResult(
                success=False,
                action=action,
                error=str(e)
            )

    async def _create_ticket(self, params: dict, incident_id: int) -> dict:
        """Create an incident ticket.

        In production: Integrate with Jira, PagerDuty, ServiceNow, etc.

        Args:
            params: Should contain 'title', 'priority', 'service'
            incident_id: The incident ID

        Returns:
            Ticket details
        """
        service = params.get("service", "unknown-service")
        severity = params.get("severity", "high")
        reason = params.get("reason", "Automated incident detection")

        # Generate ticket ID (in production, this comes from the ticketing system)
        priority = "P1" if severity == "critical" else "P2" if severity == "high" else "P3"
        ticket_id = f"INC-{incident_id}-{datetime.utcnow().strftime('%H%M%S')}"
        title = f"[{priority}] Incident detected in {service}"

        # Record the action in timeline
        await self.state_manager.record_event(
            incident_id=incident_id,
            frame_id=params.get("frame_id", 0),
            event_type="action",
            content=f"Created ticket {ticket_id}: {title}",
            action_taken="create_ticket",
            reasoning=reason
        )

        logger.info(f"Created ticket {ticket_id} for incident {incident_id}")

        return {
            "ticket_id": ticket_id,
            "title": title,
            "priority": priority,
            "service": service,
            "created_at": datetime.utcnow().isoformat()
        }

    async def _escalate_severity(self, params: dict, incident_id: int) -> dict:
        """Escalate incident severity.

        Args:
            params: Should contain 'from_severity', 'to_severity', 'reason'
            incident_id: The incident ID

        Returns:
            Escalation details
        """
        from_severity = params.get("from_severity", "medium")
        to_severity = params.get("to_severity", "high")
        reason = params.get("reason", "Automated escalation")

        # Map string to enum
        try:
            new_severity = Severity(to_severity)
        except ValueError:
            new_severity = Severity.HIGH

        # Update incident severity
        await self.state_manager.update_incident_severity(
            incident_id=incident_id,
            severity=new_severity,
            frame_id=params.get("frame_id", 0),
            reason=reason
        )

        # Record the action in timeline
        await self.state_manager.record_event(
            incident_id=incident_id,
            frame_id=params.get("frame_id", 0),
            event_type="action",
            content=f"Escalated severity: {from_severity} -> {to_severity}. Reason: {reason}",
            action_taken="escalate_severity",
            reasoning=reason
        )

        logger.info(f"Escalated incident {incident_id} from {from_severity} to {to_severity}")

        return {
            "from_severity": from_severity,
            "to_severity": to_severity,
            "reason": reason,
            "escalated_at": datetime.utcnow().isoformat()
        }

    async def _adjust_circuit_breaker(self, params: dict, incident_id: int) -> dict:
        """Adjust circuit breaker settings.

        In production: Integrate with service mesh (Istio, Envoy, Linkerd)
        or application circuit breakers.

        Args:
            params: Should contain 'service', 'threshold', 'action'
            incident_id: The incident ID

        Returns:
            Circuit breaker adjustment details
        """
        service = params.get("service", "unknown-service")
        threshold = params.get("threshold", 0.5)
        cb_action = params.get("cb_action", "reduce_traffic")
        reason = params.get("reason", "Protecting system from cascading failures")

        # In production: Make API calls to service mesh
        # Example: Update Istio DestinationRule or Envoy circuit breaker config

        # Record the action in timeline
        await self.state_manager.record_event(
            incident_id=incident_id,
            frame_id=params.get("frame_id", 0),
            event_type="action",
            content=f"Adjusted circuit breaker for {service}: threshold={threshold}, action={cb_action}",
            action_taken="adjust_circuit_breaker",
            reasoning=reason
        )

        logger.info(f"Adjusted circuit breaker for {service}: threshold={threshold}")

        return {
            "service": service,
            "threshold": threshold,
            "cb_action": cb_action,
            "reason": reason,
            "adjusted_at": datetime.utcnow().isoformat()
        }

    async def _post_update(self, params: dict, incident_id: int) -> dict:
        """Post a status update to communication channel.

        In production: Integrate with Slack, Teams, PagerDuty, etc.

        Args:
            params: Should contain 'channel', 'message', 'severity'
            incident_id: The incident ID

        Returns:
            Post details
        """
        channel = params.get("channel", "#incidents")
        severity = params.get("severity", "high")
        service = params.get("service", "unknown-service")
        reason = params.get("reason", "Status update")

        # Build message
        emoji = {
            "critical": ":rotating_light:",
            "high": ":warning:",
            "medium": ":large_yellow_circle:",
            "low": ":large_green_circle:"
        }.get(severity, ":information_source:")

        message = params.get(
            "message",
            f"{emoji} [{severity.upper()}] Incident in {service}: {reason}"
        )

        # In production: Send to Slack/Teams API
        # Example: slack_client.chat_postMessage(channel=channel, text=message)

        # Record the action in timeline
        await self.state_manager.record_event(
            incident_id=incident_id,
            frame_id=params.get("frame_id", 0),
            event_type="action",
            content=f"Posted to {channel}: {message[:100]}...",
            action_taken="post_update",
            reasoning=reason
        )

        logger.info(f"Posted update to {channel} for incident {incident_id}")

        return {
            "channel": channel,
            "message": message,
            "severity": severity,
            "posted_at": datetime.utcnow().isoformat()
        }

    async def _wait(self, params: dict, incident_id: int) -> dict:
        """Take no action, continue monitoring.

        This is an intentional no-op that signals the system
        is actively monitoring but not intervening.

        Args:
            params: Should contain 'reason'
            incident_id: The incident ID

        Returns:
            Wait details
        """
        reason = params.get("reason", "Monitoring situation - no action needed")

        # Record the action in timeline
        await self.state_manager.record_event(
            incident_id=incident_id,
            frame_id=params.get("frame_id", 0),
            event_type="action",
            content=f"Waiting: {reason}",
            action_taken="wait",
            reasoning=reason
        )

        logger.info(f"Waiting for incident {incident_id}: {reason}")

        return {
            "reason": reason,
            "recorded_at": datetime.utcnow().isoformat()
        }
