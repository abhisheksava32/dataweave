"""Database migration script for execution history."""

import os
import sys
import logging

from sqlalchemy import create_engine, text, inspect

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MIGRATIONS = [
    {
        "version": 1,
        "description": "Create execution history table",
        "sql": """
            CREATE TABLE IF NOT EXISTS execution_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pipeline_name VARCHAR(255) NOT NULL,
                run_id VARCHAR(36) UNIQUE NOT NULL,
                status VARCHAR(20) NOT NULL,
                duration_seconds FLOAT,
                stage_count INTEGER,
                row_count INTEGER,
                error_message TEXT,
                stage_details TEXT,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            )
        """,
    },
    {
        "version": 2,
        "description": "Add index on pipeline_name",
        "sql": """
            CREATE INDEX IF NOT EXISTS idx_pipeline_name
            ON execution_history(pipeline_name)
        """,
    },
    {
        "version": 3,
        "description": "Create migrations tracking table",
        "sql": """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version INTEGER PRIMARY KEY,
                description TEXT,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """,
    },
]


def get_applied_versions(engine):
    inspector = inspect(engine)
    if "schema_migrations" not in inspector.get_table_names():
        return set()

    with engine.connect() as conn:
        result = conn.execute(text("SELECT version FROM schema_migrations"))
        return {row[0] for row in result}


def apply_migration(engine, migration):
    version = migration["version"]
    desc = migration["description"]

    logger.info("Applying migration v%d: %s", version, desc)

    with engine.connect() as conn:
        conn.execute(text(migration["sql"]))

        inspector = inspect(engine)
        if "schema_migrations" in inspector.get_table_names():
            conn.execute(
                text("INSERT INTO schema_migrations (version, description) VALUES (:v, :d)"),
                {"v": version, "d": desc},
            )
        conn.commit()

    logger.info("Migration v%d applied successfully", version)


def main():
    db_path = sys.argv[1] if len(sys.argv) > 1 else "dataweave_history.db"
    engine = create_engine(f"sqlite:///{db_path}")

    applied = get_applied_versions(engine)
    pending = [m for m in MIGRATIONS if m["version"] not in applied]

    if not pending:
        logger.info("Database is up to date")
        return

    logger.info("Found %d pending migrations", len(pending))

    for migration in sorted(pending, key=lambda m: m["version"]):
        apply_migration(engine, migration)

    logger.info("All migrations applied")


if __name__ == "__main__":
    main()
