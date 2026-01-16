"""Ray/Anyscale integration for distributed decision making."""
import json
import logging
import os
from typing import Any

import ray

from backend.config import settings

logger = logging.getLogger(__name__)

# Track if Ray is initialized
_ray_initialized = False


def init_ray():
    """Initialize Ray if enabled and not already initialized."""
    global _ray_initialized

    if not settings.RAY_ENABLED:
        logger.info("Ray is disabled in settings")
        return False

    if _ray_initialized:
        return True

    try:
        if ray.is_initialized():
            _ray_initialized = True
            return True

        # Initialize Ray
        ray.init(
            address=settings.RAY_ADDRESS if settings.RAY_ADDRESS != "auto" else None,
            ignore_reinit_error=True,
            logging_level=logging.WARNING
        )
        _ray_initialized = True
        logger.info(f"Ray initialized: {ray.cluster_resources()}")
        return True

    except Exception as e:
        logger.warning(f"Failed to initialize Ray: {e}")
        return False


def shutdown_ray():
    """Shutdown Ray if initialized."""
    global _ray_initialized
    if _ray_initialized and ray.is_initialized():
        ray.shutdown()
        _ray_initialized = False
        logger.info("Ray shutdown complete")


@ray.remote
def run_decision_agent_task(
    analysis_dict: dict,
    action_scores_dict: dict,
    recent_actions: list[str],
    api_key: str,
    model: str
) -> dict:
    """Run the decision agent as a Ray task.

    This allows the decision-making to be distributed across
    multiple workers for horizontal scaling.

    Args:
        analysis_dict: The analysis result as a dict
        action_scores_dict: Action scores as a dict
        recent_actions: List of recent action names
        api_key: Gemini API key
        model: Gemini model to use

    Returns:
        Decision result as a dict
    """
    import google.generativeai as genai

    # Configure Gemini
    genai.configure(api_key=api_key)

    # System prompt for decision agent
    DECISION_SYSTEM_PROMPT = """You are an incident decision agent for AutoOps.
Given an analysis and historical action success rates, decide the best action.

Return a JSON object with exactly these fields:
- action: One of "create_ticket", "escalate_severity", "adjust_circuit_breaker", "post_update", or "wait"
- reason: A brief explanation of why this action
- expected_outcome: What we expect to happen
- confidence: A float between 0 and 1

Return ONLY valid JSON, no explanation or markdown."""

    # Format prompt
    scores_text = []
    for action_name, score in action_scores_dict.items():
        scores_text.append(
            f"  - {action_name}: success_rate={score.get('success_rate', 0.5):.2f}, "
            f"attempts={score.get('attempts', 0)}"
        )

    prompt = f"""Make a decision based on this analysis and history:

CURRENT ANALYSIS:
- Severity: {analysis_dict.get('severity', 'medium')}
- Analysis: {analysis_dict.get('analysis', 'No analysis')}
- Recommended Actions: {analysis_dict.get('recommended_actions', [])}
- Confidence: {analysis_dict.get('confidence', 0.5)}

HISTORICAL ACTION SUCCESS RATES:
{chr(10).join(scores_text)}

RECENTLY TAKEN ACTIONS (avoid repeating): {recent_actions if recent_actions else "None"}

Choose the single best action to take right now. Return as JSON."""

    try:
        gemini_model = genai.GenerativeModel(
            model_name=model,
            system_instruction=DECISION_SYSTEM_PROMPT
        )
        response = gemini_model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=300,
                temperature=0.3
            )
        )
        response_text = response.text

        # Parse JSON
        text = response_text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]

        return json.loads(text)

    except Exception as e:
        # Return fallback decision
        recommended = analysis_dict.get('recommended_actions', ['wait'])
        fallback_action = recommended[0] if recommended else 'wait'
        return {
            "action": fallback_action,
            "reason": f"Fallback due to Ray task error: {str(e)[:50]}",
            "expected_outcome": "Unknown",
            "confidence": 0.3
        }


@ray.remote
def run_analyzer_task(
    frame_dict: dict,
    api_key: str,
    model: str
) -> dict:
    """Run the analyzer agent as a Ray task.

    Args:
        frame_dict: The telemetry frame as a dict
        api_key: Gemini API key
        model: Gemini model to use

    Returns:
        Analysis result as a dict
    """
    import google.generativeai as genai

    # Configure Gemini
    genai.configure(api_key=api_key)

    ANALYZER_SYSTEM_PROMPT = """You are an incident analysis agent for AutoOps.
Analyze telemetry signals and provide a structured assessment.

Return a JSON object with exactly these fields:
- severity: One of "critical", "high", "medium", or "low"
- analysis: A brief explanation of what's happening
- recommended_actions: An array from ["create_ticket", "escalate_severity", "adjust_circuit_breaker", "post_update", "wait"]
- confidence: A float between 0 and 1

Return ONLY valid JSON, no explanation or markdown."""

    # Format signals
    signals_text = []
    for signal in frame_dict.get('signals', []):
        labels_str = ", ".join(f"{k}={v}" for k, v in signal.get('labels', {}).items())
        signals_text.append(
            f"  - {signal['metric_name']}: {signal['value']} {signal['unit']} [{labels_str}]"
        )

    prompt = f"""Analyze this telemetry frame from service: {frame_dict.get('scenario_id', 'unknown')}

Frame Number: {frame_dict.get('frame_number', 0)}

Telemetry Signals:
{chr(10).join(signals_text)}

Provide your analysis as JSON."""

    try:
        gemini_model = genai.GenerativeModel(
            model_name=model,
            system_instruction=ANALYZER_SYSTEM_PROMPT
        )
        response = gemini_model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=500,
                temperature=0.3
            )
        )
        response_text = response.text

        text = response_text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]

        return json.loads(text)

    except Exception as e:
        return {
            "severity": "medium",
            "analysis": f"Analysis failed in Ray task: {str(e)[:50]}",
            "recommended_actions": ["create_ticket"],
            "confidence": 0.3
        }


class RayAgentRunner:
    """Runs agents as distributed Ray tasks."""

    def __init__(self):
        self.enabled = settings.RAY_ENABLED
        self._initialized = False

    async def initialize(self) -> bool:
        """Initialize Ray connection.

        Returns:
            True if Ray is ready
        """
        if not self.enabled:
            return False

        if self._initialized:
            return True

        self._initialized = init_ray()
        return self._initialized

    async def run_analyzer(self, frame_dict: dict) -> dict:
        """Run analyzer as Ray task.

        Args:
            frame_dict: Telemetry frame as dict

        Returns:
            Analysis result as dict
        """
        if not self._initialized:
            await self.initialize()

        if not self._initialized:
            raise RuntimeError("Ray not initialized")

        # Submit task and wait for result
        future = run_analyzer_task.remote(
            frame_dict=frame_dict,
            api_key=settings.GEMINI_API_KEY,
            model=settings.GEMINI_MODEL
        )
        result = ray.get(future)
        return result

    async def run_decision(
        self,
        analysis_dict: dict,
        action_scores_dict: dict,
        recent_actions: list[str]
    ) -> dict:
        """Run decision agent as Ray task.

        Args:
            analysis_dict: Analysis result as dict
            action_scores_dict: Action scores as dict
            recent_actions: List of recent actions

        Returns:
            Decision result as dict
        """
        if not self._initialized:
            await self.initialize()

        if not self._initialized:
            raise RuntimeError("Ray not initialized")

        future = run_decision_agent_task.remote(
            analysis_dict=analysis_dict,
            action_scores_dict=action_scores_dict,
            recent_actions=recent_actions,
            api_key=settings.GEMINI_API_KEY,
            model=settings.GEMINI_MODEL
        )
        result = ray.get(future)
        return result

    def shutdown(self):
        """Shutdown Ray connection."""
        shutdown_ray()
        self._initialized = False


# For async support
import asyncio

# Global Ray agent runner
ray_agent_runner = RayAgentRunner()
