"""Pipeline definition with stages."""

import uuid
import logging
from datetime import datetime

from dataweave.core.types import StageType, PipelineStatus

logger = logging.getLogger(__name__)


class PipelineDefinition:
    """Defines a data pipeline with ordered stages."""

    def __init__(self, name, description="", version="1.0.0"):
        self.pipeline_id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.version = version
        self.stages = []
        self.metadata = {}
        self.created_at = datetime.utcnow()
        self.status = PipelineStatus.PENDING
        self._tags = set()

    def add_extract(self, connector, name=None):
        return self._add_stage(StageType.EXTRACT, connector, name)

    def add_transform(self, transform, name=None):
        return self._add_stage(StageType.TRANSFORM, transform, name)

    def add_validate(self, validator, name=None):
        return self._add_stage(StageType.VALIDATE, validator, name)

    def add_load(self, connector, name=None):
        return self._add_stage(StageType.LOAD, connector, name)

    def _add_stage(self, stage_type, component, name):
        stage = {
            "id": str(uuid.uuid4()),
            "type": stage_type,
            "name": name or f"{stage_type.value}_{len(self.stages)}",
            "component": component,
            "order": len(self.stages),
        }
        self.stages.append(stage)
        logger.debug("Added stage '%s' (%s) to pipeline '%s'",
                      stage["name"], stage_type.value, self.name)
        return self

    def remove_stage(self, name):
        self.stages = [s for s in self.stages if s["name"] != name]
        for i, s in enumerate(self.stages):
            s["order"] = i
        return self

    def get_stage(self, name):
        for stage in self.stages:
            if stage["name"] == name:
                return stage
        return None

    def add_tag(self, tag):
        self._tags.add(tag)
        return self

    def get_tags(self):
        return set(self._tags)

    def set_metadata(self, key, value):
        self.metadata[key] = value
        return self

    def to_dict(self):
        return {
            "pipeline_id": self.pipeline_id,
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "stages": [
                {
                    "name": s["name"],
                    "type": s["type"].value,
                    "order": s["order"],
                }
                for s in self.stages
            ],
            "metadata": self.metadata,
            "tags": list(self._tags),
            "created_at": self.created_at.isoformat(),
            "status": self.status.value,
        }

    @property
    def stage_count(self):
        return len(self.stages)

    def __repr__(self):
        return f"PipelineDefinition(name={self.name}, stages={len(self.stages)})"
