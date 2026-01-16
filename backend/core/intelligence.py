"""Intelligence engine for pattern matching and action scoring."""
from typing import Literal, TYPE_CHECKING
from datetime import datetime

from backend.schemas import (
    ActionScore, ActionType, TelemetrySignal, AnalysisResult
)

if TYPE_CHECKING:
    from backend.database import Database


class IntelligenceEngine:
    """Pattern matching, action scoring, and learning.

    Uses Bayesian-style scoring with priors for action recommendations.
    """

    # Bayesian smoothing parameters
    PRIOR_SUCCESSES = 1.0
    PRIOR_ATTEMPTS = 2

    def __init__(self, database: "Database"):
        self.db = database

    def generate_signature(self, service: str, signals: list[TelemetrySignal]) -> str:
        """Generate an incident signature for pattern matching.

        The signature captures the type of incident for pattern matching
        against historical data.

        Format: {service}:{anomaly_pattern}

        Args:
            service: The service experiencing issues
            signals: Telemetry signals from the service

        Returns:
            A signature string for pattern matching
        """
        anomaly_types = set()

        for signal in signals:
            metric = signal.metric_name.lower()
            value = signal.value

            # Detect latency issues
            if "latency" in metric:
                if value > 1000:  # > 1 second
                    anomaly_types.add("latency_critical")
                elif value > 500:
                    anomaly_types.add("latency_high")
                elif value > 200:
                    anomaly_types.add("latency_elevated")

            # Detect error rate issues
            if "error_rate" in metric:
                if value > 0.1:  # > 10%
                    anomaly_types.add("errors_critical")
                elif value > 0.05:  # > 5%
                    anomaly_types.add("errors_high")
                elif value > 0.02:
                    anomaly_types.add("errors_elevated")

            # Detect connection pool issues
            if "connection" in metric or "pool" in metric:
                if value > 0.9:  # > 90%
                    anomaly_types.add("pool_critical")
                elif value > 0.8:
                    anomaly_types.add("pool_high")
                elif value > 0.6:
                    anomaly_types.add("pool_elevated")

            # Detect rate limit issues
            if "rate_limit" in metric:
                if value > 1.0:  # Over limit
                    anomaly_types.add("ratelimit_breached")
                elif value > 0.9:
                    anomaly_types.add("ratelimit_critical")
                elif value > 0.75:
                    anomaly_types.add("ratelimit_high")

            # Detect circuit breaker state
            if "circuit_breaker" in metric and value > 0:
                anomaly_types.add("circuit_breaker_open")

        # Build signature
        if not anomaly_types:
            anomaly_types.add("nominal")

        pattern = "_".join(sorted(anomaly_types))
        return f"{service}:{pattern}"

    async def get_action_scores(self, signature: str) -> dict[str, ActionScore]:
        """Get success rates for all actions for this signature.

        Uses Bayesian smoothing to handle cold-start:
        P(success) = (successes + prior) / (attempts + prior_attempts)

        Args:
            signature: The incident signature

        Returns:
            Dict mapping action names to their scores
        """
        historical = await self.db.get_action_scores_by_signature(signature)

        scores = {}
        for action in ActionType:
            existing = historical.get(action.value)

            if existing:
                # Apply Bayesian smoothing
                success_rate = (
                    (existing.successes + self.PRIOR_SUCCESSES) /
                    (existing.attempts + self.PRIOR_ATTEMPTS)
                )
                scores[action.value] = ActionScore(
                    signature=signature,
                    action=action.value,
                    successes=existing.successes,
                    attempts=existing.attempts,
                    avg_confidence=existing.avg_confidence,
                    last_used=existing.last_used,
                    success_rate=success_rate
                )
            else:
                # No history - use prior
                scores[action.value] = ActionScore(
                    signature=signature,
                    action=action.value,
                    successes=0,
                    attempts=0,
                    avg_confidence=0,
                    success_rate=self.PRIOR_SUCCESSES / self.PRIOR_ATTEMPTS
                )

        return scores

    async def record_outcome(
        self,
        signature: str,
        action: ActionType,
        outcome: Literal["success", "partial", "failure"],
        confidence: float
    ):
        """Update action scores based on outcome.

        Args:
            signature: The incident signature
            action: The action that was taken
            outcome: The result of the action
            confidence: Confidence score of the decision
        """
        success_value = {
            "success": 1.0,
            "partial": 0.5,
            "failure": 0.0
        }[outcome]

        await self.db.update_action_score(
            signature=signature,
            action=action.value,
            success_value=success_value,
            confidence=confidence
        )

    def recommend_actions(
        self,
        analysis_recommended: list[ActionType],
        historical_scores: dict[str, ActionScore],
        recent_actions: list[str] | None = None
    ) -> list[tuple[ActionType, float]]:
        """Combine analysis recommendations with historical success rates.

        Uses a weighted combination:
        - 60% historical success rate
        - 40% model confidence (via historical avg_confidence)

        Penalizes recently taken actions to encourage variety.

        Args:
            analysis_recommended: Actions recommended by the analyzer
            historical_scores: Historical success rates
            recent_actions: Recently taken actions (to avoid repetition)

        Returns:
            List of (action, score) tuples sorted by score descending
        """
        recent_actions = recent_actions or []
        scored_actions = []

        for action in analysis_recommended:
            history = historical_scores.get(action.value)

            if history and history.attempts > 0:
                # Weighted score: 60% historical, 40% confidence
                base_score = (
                    0.6 * history.success_rate +
                    0.4 * history.avg_confidence
                )
            else:
                # No history, use default
                base_score = 0.5

            # Penalize recently taken actions
            if action.value in recent_actions:
                recency_penalty = 0.3 * (
                    recent_actions.index(action.value) + 1
                ) / len(recent_actions)
                base_score -= recency_penalty

            # Ensure score is in valid range
            base_score = max(0.0, min(1.0, base_score))
            scored_actions.append((action, base_score))

        # Sort by score descending
        return sorted(scored_actions, key=lambda x: x[1], reverse=True)

    def determine_outcome(
        self,
        pre_signals: list[TelemetrySignal],
        post_signals: list[TelemetrySignal]
    ) -> Literal["success", "partial", "failure"]:
        """Determine action outcome by comparing pre/post signals.

        Compares key metrics before and after an action to determine
        if it was successful.

        Args:
            pre_signals: Telemetry signals before action
            post_signals: Telemetry signals after action

        Returns:
            The outcome classification
        """
        if not pre_signals or not post_signals:
            return "partial"

        improvements = 0
        degradations = 0
        total_comparisons = 0

        # Build signal lookup
        pre_lookup = {s.metric_name: s.value for s in pre_signals}
        post_lookup = {s.metric_name: s.value for s in post_signals}

        for metric in pre_lookup:
            if metric not in post_lookup:
                continue

            pre_val = pre_lookup[metric]
            post_val = post_lookup[metric]
            total_comparisons += 1

            # For most metrics, lower is better
            # Exceptions: circuit_breaker_state should go to 0
            if "rate" in metric.lower() and "request" not in metric.lower():
                # Error rate - lower is better
                if post_val < pre_val * 0.9:
                    improvements += 1
                elif post_val > pre_val * 1.1:
                    degradations += 1
            elif "latency" in metric.lower():
                # Latency - lower is better
                if post_val < pre_val * 0.9:
                    improvements += 1
                elif post_val > pre_val * 1.1:
                    degradations += 1
            elif "pool" in metric.lower() or "connection" in metric.lower():
                # Pool usage - lower is better
                if post_val < pre_val * 0.95:
                    improvements += 1
                elif post_val > pre_val * 1.05:
                    degradations += 1
            elif "circuit_breaker" in metric.lower():
                # Circuit breaker - 0 is good
                if post_val == 0 and pre_val > 0:
                    improvements += 2  # Weight heavily
                elif post_val > 0 and pre_val == 0:
                    degradations += 2

        if total_comparisons == 0:
            return "partial"

        if improvements > degradations * 2:
            return "success"
        elif degradations > improvements * 2:
            return "failure"
        else:
            return "partial"

    async def get_intelligence_summary(self) -> dict:
        """Get a summary of intelligence data for the dashboard.

        Returns:
            Summary including top actions and patterns
        """
        top_actions = await self.db.get_top_actions(limit=10)

        return {
            "top_actions": top_actions,
            "total_learned_patterns": len(set(a["signature"] for a in top_actions)),
            "last_updated": datetime.utcnow().isoformat()
        }
