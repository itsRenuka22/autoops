"""Telemetry client for polling telemetry service."""
import httpx
import logging
from datetime import datetime

from backend.config import settings
from backend.schemas import TelemetryFrame, TelemetrySignal

logger = logging.getLogger(__name__)


class TelemetryClient:
    """Client for interacting with the telemetry service."""

    def __init__(self, base_url: str = settings.TELEMETRY_URL):
        self.base_url = base_url
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create the HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=10.0)
        return self._client

    async def poll(self) -> TelemetryFrame | None:
        """Poll for the next telemetry frame.

        Returns:
            The next telemetry frame, or None if no data available
        """
        try:
            client = await self._get_client()
            response = await client.get(f"{self.base_url}/telemetry/poll")

            if response.status_code == 200:
                data = response.json()
                if data:
                    # Parse the response into our schema
                    signals = [
                        TelemetrySignal(
                            metric_name=s["metric_name"],
                            value=s["value"],
                            unit=s["unit"],
                            timestamp=datetime.fromisoformat(s["timestamp"]) if s.get("timestamp") else datetime.utcnow(),
                            labels=s.get("labels", {})
                        )
                        for s in data.get("signals", [])
                    ]

                    return TelemetryFrame(
                        frame_number=data["frame_number"],
                        scenario_id=data["scenario_id"],
                        signals=signals,
                        timestamp=datetime.fromisoformat(data["timestamp"]) if data.get("timestamp") else datetime.utcnow()
                    )
            return None

        except httpx.RequestError as e:
            logger.error(f"Telemetry poll failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error polling telemetry: {e}")
            return None

    async def peek(self) -> TelemetryFrame | None:
        """Peek at the next frame without advancing.

        Useful for dashboard previews.

        Returns:
            The next telemetry frame, or None if no data available
        """
        try:
            client = await self._get_client()
            response = await client.get(f"{self.base_url}/telemetry/peek")

            if response.status_code == 200:
                data = response.json()
                if data:
                    signals = [
                        TelemetrySignal(
                            metric_name=s["metric_name"],
                            value=s["value"],
                            unit=s["unit"],
                            timestamp=datetime.fromisoformat(s["timestamp"]) if s.get("timestamp") else datetime.utcnow(),
                            labels=s.get("labels", {})
                        )
                        for s in data.get("signals", [])
                    ]

                    return TelemetryFrame(
                        frame_number=data["frame_number"],
                        scenario_id=data["scenario_id"],
                        signals=signals,
                        timestamp=datetime.fromisoformat(data["timestamp"]) if data.get("timestamp") else datetime.utcnow()
                    )
            return None

        except httpx.RequestError as e:
            logger.warning(f"Telemetry peek failed: {e}")
            return None

    async def start_scenario(self, scenario_id: str) -> str | None:
        """Start a new scenario instance.

        Args:
            scenario_id: The scenario to start

        Returns:
            The instance ID if successful, None otherwise
        """
        try:
            client = await self._get_client()
            response = await client.post(
                f"{self.base_url}/scenarios/{scenario_id}/start"
            )

            if response.status_code == 200:
                data = response.json()
                logger.info(f"Started scenario {scenario_id}: {data.get('instance_id')}")
                return data.get("instance_id")

            logger.error(f"Failed to start scenario: {response.status_code}")
            return None

        except httpx.RequestError as e:
            logger.error(f"Failed to start scenario: {e}")
            return None

    async def list_scenarios(self) -> list[dict]:
        """List available scenarios.

        Returns:
            List of scenario metadata
        """
        try:
            client = await self._get_client()
            response = await client.get(f"{self.base_url}/scenarios")

            if response.status_code == 200:
                return response.json()
            return []

        except httpx.RequestError as e:
            logger.error(f"Failed to list scenarios: {e}")
            return []

    async def list_instances(self) -> list[dict]:
        """List active scenario instances.

        Returns:
            List of active instance metadata
        """
        try:
            client = await self._get_client()
            response = await client.get(f"{self.base_url}/instances")

            if response.status_code == 200:
                return response.json()
            return []

        except httpx.RequestError as e:
            logger.error(f"Failed to list instances: {e}")
            return []

    async def send_action_feedback(
        self,
        instance_id: str,
        action: str,
        params: dict
    ):
        """Send action feedback to the telemetry service.

        This allows the telemetry service to adjust scenario
        behavior based on actions taken.

        Args:
            instance_id: The scenario instance ID
            action: The action that was taken
            params: Action parameters
        """
        try:
            client = await self._get_client()
            await client.post(
                f"{self.base_url}/telemetry/action_feedback/{instance_id}",
                json={"action": action, "params": params}
            )
        except httpx.RequestError as e:
            logger.warning(f"Failed to send action feedback: {e}")

    async def health_check(self) -> bool:
        """Check if the telemetry service is healthy.

        Returns:
            True if service is healthy
        """
        try:
            client = await self._get_client()
            response = await client.get(f"{self.base_url}/health")
            return response.status_code == 200
        except httpx.RequestError:
            return False

    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None


# Global telemetry client instance
telemetry_client = TelemetryClient()
