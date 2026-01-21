"""Persistent execution history using SQLite."""

import os
import json
import logging
from datetime import datetime

from sqlalchemy import create_engine, Column, String, Float, Integer, Text
from sqlalchemy import DateTime, text
from sqlalchemy.orm import declarative_base, Session

logger = logging.getLogger(__name__)

Base = declarative_base()


class ExecutionRecord(Base):
    __tablename__ = "execution_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pipeline_name = Column(String(255), nullable=False, index=True)
    run_id = Column(String(36), unique=True, nullable=False)
    status = Column(String(20), nullable=False)
    duration_seconds = Column(Float)
    stage_count = Column(Integer)
    row_count = Column(Integer)
    error_message = Column(Text)
    stage_details = Column(Text)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)


class ExecutionHistory:
    """Persists pipeline execution history to SQLite."""

    def __init__(self, db_path="dataweave_history.db"):
        self.db_path = db_path
        self._engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self._engine)

    def save_run(self, pipeline_name, run_id, status, duration_seconds,
                 stage_count=0, row_count=0, error=None, stage_details=None):
        with Session(self._engine) as session:
            record = ExecutionRecord(
                pipeline_name=pipeline_name,
                run_id=run_id,
                status=status,
                duration_seconds=duration_seconds,
                stage_count=stage_count,
                row_count=row_count,
                error_message=str(error) if error else None,
                stage_details=json.dumps(stage_details) if stage_details else None,
                completed_at=datetime.utcnow(),
            )
            session.add(record)
            session.commit()
            logger.debug("Saved execution record: %s", run_id)

    def get_history(self, pipeline_name=None, limit=50, status=None):
        with Session(self._engine) as session:
            query = session.query(ExecutionRecord)
            if pipeline_name:
                query = query.filter_by(pipeline_name=pipeline_name)
            if status:
                query = query.filter_by(status=status)
            query = query.order_by(ExecutionRecord.started_at.desc())
            records = query.limit(limit).all()
            return [self._record_to_dict(r) for r in records]

    def get_run(self, run_id):
        with Session(self._engine) as session:
            record = session.query(ExecutionRecord).filter_by(
                run_id=run_id
            ).first()
            if record:
                return self._record_to_dict(record)
            return None

    def get_stats(self, pipeline_name):
        with Session(self._engine) as session:
            records = session.query(ExecutionRecord).filter_by(
                pipeline_name=pipeline_name
            ).all()
            if not records:
                return {}

            total = len(records)
            success = sum(1 for r in records if r.status == "success")
            durations = [r.duration_seconds for r in records if r.duration_seconds]

            return {
                "total_runs": total,
                "success_count": success,
                "failure_count": total - success,
                "success_rate": success / total,
                "avg_duration": sum(durations) / len(durations) if durations else 0,
            }

    def delete_old(self, days=30):
        cutoff = datetime.utcnow()
        from datetime import timedelta
        cutoff = cutoff - timedelta(days=days)
        with Session(self._engine) as session:
            deleted = session.query(ExecutionRecord).filter(
                ExecutionRecord.started_at < cutoff
            ).delete()
            session.commit()
            return deleted

    def _record_to_dict(self, record):
        return {
            "id": record.id,
            "pipeline_name": record.pipeline_name,
            "run_id": record.run_id,
            "status": record.status,
            "duration_seconds": record.duration_seconds,
            "stage_count": record.stage_count,
            "row_count": record.row_count,
            "error_message": record.error_message,
            "started_at": record.started_at.isoformat() if record.started_at else None,
            "completed_at": record.completed_at.isoformat() if record.completed_at else None,
        }
