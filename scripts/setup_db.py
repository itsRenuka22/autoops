#!/usr/bin/env python3
"""Initialize the AutoOps database."""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import db


async def main():
    """Initialize database tables."""
    print("Initializing AutoOps database...")
    print(f"Database path: {db.db_path}")

    # Create data directory
    db.db_path.parent.mkdir(parents=True, exist_ok=True)

    # Initialize tables
    await db.init_tables()

    print("Database initialized successfully!")
    print("\nTables created:")
    print("  - incidents")
    print("  - timeline_events")
    print("  - action_scores")
    print("  - telemetry_frames")


if __name__ == "__main__":
    asyncio.run(main())
