"""Async SQLite database layer for AutoOps."""
import aiosqlite
import json
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any

from backend.config import settings
from backend.schemas import (
    Incident, IncidentStatus, Severity, TimelineEvent, ActionScore, TelemetryFrame
)


class Database:
    """Async SQLite database manager."""

    def __init__(self, db_path: Path | str = settings.DATABASE_PATH):
        self.db_path = Path(db_path)

    @asynccontextmanager
    async def connection(self):
        """Get an async database connection."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            await db.execute("PRAGMA journal_mode=WAL")
            await db.execute("PRAGMA busy_timeout=5000")
            yield db

    async def init_tables(self):
        """Create all database tables."""
        async with self.connection() as db:
            await db.executescript("""
                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    service TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'active',
                    severity TEXT NOT NULL DEFAULT 'medium',
                    signature TEXT NOT NULL DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    resolved_at TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS timeline_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    incident_id INTEGER NOT NULL,
                    frame_id INTEGER NOT NULL,
                    event_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    reasoning TEXT,
                    action_taken TEXT,
                    confidence REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (incident_id) REFERENCES incidents(id)
                );

                CREATE TABLE IF NOT EXISTS action_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    signature TEXT NOT NULL,
                    action TEXT NOT NULL,
                    successes REAL DEFAULT 0,
                    attempts INTEGER DEFAULT 0,
                    avg_confidence REAL DEFAULT 0,
                    last_used TIMESTAMP,
                    UNIQUE(signature, action)
                );

                CREATE TABLE IF NOT EXISTS telemetry_frames (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    incident_id INTEGER,
                    frame_number INTEGER NOT NULL,
                    scenario_id TEXT NOT NULL,
                    signals TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (incident_id) REFERENCES incidents(id)
                );

                CREATE INDEX IF NOT EXISTS idx_timeline_incident
                    ON timeline_events(incident_id);
                CREATE INDEX IF NOT EXISTS idx_action_scores_signature
                    ON action_scores(signature);
                CREATE INDEX IF NOT EXISTS idx_incidents_service_status
                    ON incidents(service, status);
            """)
            await db.commit()

    # Incident CRUD
    async def create_incident(self, incident: Incident) -> int:
        """Create a new incident and return its ID."""
        async with self.connection() as db:
            cursor = await db.execute(
                """INSERT INTO incidents (service, status, severity, signature)
                   VALUES (?, ?, ?, ?)""",
                (incident.service, incident.status.value,
                 incident.severity.value, incident.signature)
            )
            await db.commit()
            return cursor.lastrowid

    async def get_incident(self, incident_id: int) -> Incident | None:
        """Get an incident by ID."""
        async with self.connection() as db:
            async with db.execute(
                "SELECT * FROM incidents WHERE id = ?", (incident_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return self._row_to_incident(row)
        return None

    async def get_active_incident(self, service: str) -> Incident | None:
        """Get the active incident for a service."""
        async with self.connection() as db:
            async with db.execute(
                """SELECT * FROM incidents
                   WHERE service = ? AND status != 'resolved'
                   ORDER BY created_at DESC LIMIT 1""",
                (service,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return self._row_to_incident(row)
        return None

    async def get_incidents(self, status: str | None = None) -> list[Incident]:
        """Get all incidents, optionally filtered by status."""
        async with self.connection() as db:
            if status:
                query = "SELECT * FROM incidents WHERE status = ? ORDER BY created_at DESC"
                params = (status,)
            else:
                query = "SELECT * FROM incidents ORDER BY created_at DESC"
                params = ()

            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [self._row_to_incident(row) for row in rows]

    async def update_incident(self, incident_id: int, updates: dict[str, Any]):
        """Update an incident."""
        if not updates:
            return

        set_clauses = []
        values = []
        for key, value in updates.items():
            set_clauses.append(f"{key} = ?")
            if isinstance(value, datetime):
                values.append(value.isoformat())
            elif hasattr(value, 'value'):  # Enum
                values.append(value.value)
            else:
                values.append(value)

        values.append(incident_id)

        async with self.connection() as db:
            await db.execute(
                f"UPDATE incidents SET {', '.join(set_clauses)} WHERE id = ?",
                values
            )
            await db.commit()

    def _row_to_incident(self, row: aiosqlite.Row) -> Incident:
        """Convert a database row to an Incident."""
        return Incident(
            id=row['id'],
            service=row['service'],
            status=IncidentStatus(row['status']),
            severity=Severity(row['severity']),
            signature=row['signature'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else datetime.utcnow(),
            resolved_at=datetime.fromisoformat(row['resolved_at']) if row['resolved_at'] else None
        )

    # Timeline Events
    async def create_timeline_event(self, event: TimelineEvent) -> int:
        """Create a timeline event and return its ID."""
        async with self.connection() as db:
            cursor = await db.execute(
                """INSERT INTO timeline_events
                   (incident_id, frame_id, event_type, content, reasoning, action_taken, confidence)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (event.incident_id, event.frame_id, event.event_type,
                 event.content, event.reasoning, event.action_taken, event.confidence)
            )
            await db.commit()
            return cursor.lastrowid

    async def get_timeline_events(self, incident_id: int) -> list[TimelineEvent]:
        """Get all timeline events for an incident."""
        async with self.connection() as db:
            async with db.execute(
                """SELECT * FROM timeline_events
                   WHERE incident_id = ?
                   ORDER BY timestamp ASC""",
                (incident_id,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [self._row_to_timeline_event(row) for row in rows]

    async def get_latest_timeline_events(
        self, incident_id: int, limit: int = 10
    ) -> list[TimelineEvent]:
        """Get latest timeline events for auto-scrolling dashboard."""
        async with self.connection() as db:
            async with db.execute(
                """SELECT * FROM timeline_events
                   WHERE incident_id = ?
                   ORDER BY timestamp DESC LIMIT ?""",
                (incident_id, limit)
            ) as cursor:
                rows = await cursor.fetchall()
                events = [self._row_to_timeline_event(row) for row in rows]
                return list(reversed(events))  # Return in chronological order

    def _row_to_timeline_event(self, row: aiosqlite.Row) -> TimelineEvent:
        """Convert a database row to a TimelineEvent."""
        return TimelineEvent(
            id=row['id'],
            incident_id=row['incident_id'],
            frame_id=row['frame_id'],
            event_type=row['event_type'],
            content=row['content'],
            reasoning=row['reasoning'],
            action_taken=row['action_taken'],
            confidence=row['confidence'],
            timestamp=datetime.fromisoformat(row['timestamp']) if row['timestamp'] else datetime.utcnow()
        )

    # Action Scores
    async def get_action_scores_by_signature(self, signature: str) -> dict[str, ActionScore]:
        """Get all action scores for a signature."""
        async with self.connection() as db:
            async with db.execute(
                "SELECT * FROM action_scores WHERE signature = ?",
                (signature,)
            ) as cursor:
                rows = await cursor.fetchall()
                scores = {}
                for row in rows:
                    score = self._row_to_action_score(row)
                    scores[score.action] = score
                return scores

    async def update_action_score(
        self,
        signature: str,
        action: str,
        success_value: float,
        confidence: float
    ):
        """Update or insert action score with running average."""
        async with self.connection() as db:
            # Check if exists
            async with db.execute(
                "SELECT * FROM action_scores WHERE signature = ? AND action = ?",
                (signature, action)
            ) as cursor:
                existing = await cursor.fetchone()

            if existing:
                # Update with running average
                new_attempts = existing['attempts'] + 1
                new_successes = existing['successes'] + success_value
                new_avg_confidence = (
                    (existing['avg_confidence'] * existing['attempts'] + confidence)
                    / new_attempts
                )

                await db.execute(
                    """UPDATE action_scores
                       SET successes = ?, attempts = ?, avg_confidence = ?, last_used = ?
                       WHERE signature = ? AND action = ?""",
                    (new_successes, new_attempts, new_avg_confidence,
                     datetime.utcnow().isoformat(), signature, action)
                )
            else:
                # Insert new
                await db.execute(
                    """INSERT INTO action_scores
                       (signature, action, successes, attempts, avg_confidence, last_used)
                       VALUES (?, ?, ?, 1, ?, ?)""",
                    (signature, action, success_value, confidence,
                     datetime.utcnow().isoformat())
                )

            await db.commit()

    async def get_top_actions(self, limit: int = 10) -> list[dict]:
        """Get top performing actions across all signatures."""
        async with self.connection() as db:
            async with db.execute(
                """SELECT signature, action, successes, attempts,
                          CAST(successes AS REAL) / NULLIF(attempts, 0) as success_rate
                   FROM action_scores
                   WHERE attempts > 0
                   ORDER BY success_rate DESC, attempts DESC
                   LIMIT ?""",
                (limit,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [
                    {
                        "signature": row['signature'],
                        "action": row['action'],
                        "successes": row['successes'],
                        "attempts": row['attempts'],
                        "success_rate": row['success_rate'] or 0
                    }
                    for row in rows
                ]

    def _row_to_action_score(self, row: aiosqlite.Row) -> ActionScore:
        """Convert a database row to an ActionScore."""
        attempts = row['attempts']
        successes = row['successes']
        # Bayesian smoothing: P(success) = (successes + 1) / (attempts + 2)
        success_rate = (successes + 1) / (attempts + 2) if attempts >= 0 else 0.5

        return ActionScore(
            id=row['id'],
            signature=row['signature'],
            action=row['action'],
            successes=successes,
            attempts=attempts,
            avg_confidence=row['avg_confidence'],
            last_used=datetime.fromisoformat(row['last_used']) if row['last_used'] else None,
            success_rate=success_rate
        )

    # Telemetry Frames
    async def store_telemetry_frame(
        self,
        incident_id: int | None,
        frame: TelemetryFrame
    ) -> int:
        """Store a telemetry frame."""
        async with self.connection() as db:
            signals_json = json.dumps([s.model_dump(mode='json') for s in frame.signals])
            cursor = await db.execute(
                """INSERT INTO telemetry_frames
                   (incident_id, frame_number, scenario_id, signals)
                   VALUES (?, ?, ?, ?)""",
                (incident_id, frame.frame_number, frame.scenario_id, signals_json)
            )
            await db.commit()
            return cursor.lastrowid


# Global database instance
db = Database()
