"""Claude agent integration using Anthropic SDK."""
import json
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

import anthropic

from backend.config import settings
from backend.schemas import (
    TelemetryFrame, AnalysisResult, DecisionResult,
    ActionScore, ActionType, Severity
)

logger = logging.getLogger(__name__)


# System prompts for agents
ANALYZER_SYSTEM_PROMPT = """You are an incident analysis agent for AutoOps, an autonomous incident response system.

Your job is to analyze telemetry signals and provide a structured assessment of the current situation.

Given telemetry data, you must return a JSON object with exactly these fields:
- severity: One of "critical", "high", "medium", or "low"
- analysis: A brief (1-2 sentence) explanation of what's happening
- recommended_actions: An array of action names from ["create_ticket", "escalate_severity", "adjust_circuit_breaker", "post_update", "wait"]
- confidence: A float between 0 and 1 indicating your certainty

Severity guidelines:
- critical: Service is down or severely degraded (>10% errors, >2s latency, >90% resource usage)
- high: Service is significantly impaired (5-10% errors, 1-2s latency, 80-90% resource usage)
- medium: Service showing early warning signs (2-5% errors, 500ms-1s latency, 60-80% resource usage)
- low: Normal or recovering state (<2% errors, <500ms latency, <60% resource usage)

Action selection guidelines:
- create_ticket: For new incidents that need tracking
- escalate_severity: When conditions are worsening
- adjust_circuit_breaker: For timeout/latency issues to shed load
- post_update: To communicate status to stakeholders
- wait: When situation is stable or improving, or when observing

Return ONLY valid JSON, no explanation or markdown."""

DECISION_SYSTEM_PROMPT = """You are an incident decision agent for AutoOps, an autonomous incident response system.

Your job is to decide the single best action to take right now, given the analysis and historical action success rates.

You will receive:
1. An analysis with severity, description, and recommended actions
2. Historical success rates for each action on similar incidents
3. Recently taken actions (to avoid repetition)

Return a JSON object with exactly these fields:
- action: One of "create_ticket", "escalate_severity", "adjust_circuit_breaker", "post_update", or "wait"
- reason: A brief (1 sentence) explanation of why this action
- expected_outcome: What we expect to happen
- confidence: A float between 0 and 1

Decision guidelines:
- Prefer actions with higher historical success rates
- Don't repeat recently taken actions unless critical
- Use "wait" if the situation is improving or stable
- Use "escalate_severity" when conditions are worsening despite actions
- Use "adjust_circuit_breaker" for timeout/latency issues to protect the system
- Use "create_ticket" for new incidents that need tracking
- Use "post_update" to keep stakeholders informed during active incidents

Return ONLY valid JSON, no explanation or markdown."""


class AnalyzerAgent:
    """Agent that analyzes telemetry data using Claude."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.CLAUDE_MODEL

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10)
    )
    async def analyze(self, frame: TelemetryFrame) -> AnalysisResult:
        """Analyze a telemetry frame and return structured assessment.

        Args:
            frame: The telemetry frame to analyze

        Returns:
            Structured analysis result
        """
        # Format signals for the prompt
        signals_text = []
        for signal in frame.signals:
            labels_str = ", ".join(f"{k}={v}" for k, v in signal.labels.items())
            signals_text.append(
                f"  - {signal.metric_name}: {signal.value} {signal.unit} [{labels_str}]"
            )

        prompt = f"""Analyze this telemetry frame from service: {frame.scenario_id}

Frame Number: {frame.frame_number}
Timestamp: {frame.timestamp.isoformat()}

Telemetry Signals:
{chr(10).join(signals_text)}

Provide your analysis as JSON."""

        try:
            # Use sync client in async context (anthropic handles this)
            message = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                system=ANALYZER_SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract text content
            response_text = ""
            for block in message.content:
                if hasattr(block, 'text'):
                    response_text += block.text

            # Parse JSON response
            return self._parse_analysis_response(response_text)

        except anthropic.APIError as e:
            logger.error(f"Anthropic API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            # Return conservative fallback
            return AnalysisResult(
                severity=Severity.MEDIUM,
                analysis=f"Analysis failed: {str(e)[:100]}",
                recommended_actions=[ActionType.CREATE_TICKET],
                confidence=0.3
            )

    def _parse_analysis_response(self, response_text: str) -> AnalysisResult:
        """Parse Claude's response into AnalysisResult.

        Args:
            response_text: Raw text from Claude

        Returns:
            Parsed AnalysisResult
        """
        try:
            # Try to extract JSON from response
            text = response_text.strip()

            # Handle markdown code blocks
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]

            data = json.loads(text)

            # Parse severity
            severity = Severity(data.get("severity", "medium").lower())

            # Parse recommended actions
            actions = []
            for action_name in data.get("recommended_actions", []):
                try:
                    actions.append(ActionType(action_name))
                except ValueError:
                    logger.warning(f"Unknown action: {action_name}")

            if not actions:
                actions = [ActionType.WAIT]

            return AnalysisResult(
                severity=severity,
                analysis=data.get("analysis", "No analysis provided"),
                recommended_actions=actions,
                confidence=float(data.get("confidence", 0.5))
            )

        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse analysis JSON: {e}")
            # Try to extract what we can
            severity = Severity.MEDIUM
            if "critical" in response_text.lower():
                severity = Severity.CRITICAL
            elif "high" in response_text.lower():
                severity = Severity.HIGH
            elif "low" in response_text.lower():
                severity = Severity.LOW

            return AnalysisResult(
                severity=severity,
                analysis=response_text[:200],
                recommended_actions=[ActionType.CREATE_TICKET],
                confidence=0.3
            )


class DecisionAgent:
    """Agent that decides which action to take using Claude."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.CLAUDE_MODEL

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10)
    )
    async def decide(
        self,
        analysis: AnalysisResult,
        action_scores: dict[str, ActionScore],
        recent_actions: list[str]
    ) -> DecisionResult:
        """Decide which action to take based on analysis and history.

        Args:
            analysis: The analysis result from the analyzer agent
            action_scores: Historical success rates for actions
            recent_actions: Recently taken actions

        Returns:
            The decision result
        """
        # Format action scores for prompt
        scores_text = []
        for action_name, score in action_scores.items():
            scores_text.append(
                f"  - {action_name}: success_rate={score.success_rate:.2f}, "
                f"attempts={score.attempts}, avg_confidence={score.avg_confidence:.2f}"
            )

        prompt = f"""Make a decision based on this analysis and history:

CURRENT ANALYSIS:
- Severity: {analysis.severity.value}
- Analysis: {analysis.analysis}
- Recommended Actions: {[a.value for a in analysis.recommended_actions]}
- Confidence: {analysis.confidence}

HISTORICAL ACTION SUCCESS RATES:
{chr(10).join(scores_text)}

RECENTLY TAKEN ACTIONS (avoid repeating): {recent_actions if recent_actions else "None"}

Choose the single best action to take right now. Return as JSON."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                system=DECISION_SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract text content
            response_text = ""
            for block in message.content:
                if hasattr(block, 'text'):
                    response_text += block.text

            return self._parse_decision_response(response_text, analysis)

        except anthropic.APIError as e:
            logger.error(f"Anthropic API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Decision failed: {e}")
            # Return fallback based on analysis
            fallback_action = analysis.recommended_actions[0] if analysis.recommended_actions else ActionType.WAIT
            return DecisionResult(
                action=fallback_action,
                reason=f"Fallback decision due to error: {str(e)[:50]}",
                expected_outcome="Unknown",
                confidence=0.3
            )

    def _parse_decision_response(
        self,
        response_text: str,
        analysis: AnalysisResult
    ) -> DecisionResult:
        """Parse Claude's response into DecisionResult.

        Args:
            response_text: Raw text from Claude
            analysis: The analysis for fallback

        Returns:
            Parsed DecisionResult
        """
        try:
            text = response_text.strip()

            # Handle markdown code blocks
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]

            data = json.loads(text)

            # Parse action
            action_name = data.get("action", "wait")
            try:
                action = ActionType(action_name)
            except ValueError:
                logger.warning(f"Unknown action: {action_name}, defaulting to wait")
                action = ActionType.WAIT

            return DecisionResult(
                action=action,
                reason=data.get("reason", "No reason provided"),
                expected_outcome=data.get("expected_outcome", "Unknown"),
                confidence=float(data.get("confidence", 0.5))
            )

        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse decision JSON: {e}")
            # Fallback to first recommended action
            return DecisionResult(
                action=analysis.recommended_actions[0] if analysis.recommended_actions else ActionType.WAIT,
                reason="Fallback due to parse error",
                expected_outcome="Unknown",
                confidence=0.3
            )


# Global agent instances
analyzer_agent = AnalyzerAgent()
decision_agent = DecisionAgent()
