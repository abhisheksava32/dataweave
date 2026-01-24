"""Data lineage tracking."""

import uuid
import logging
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class LineageNode:
    """Represents a node in the data lineage graph."""

    def __init__(self, node_id, node_type, name, metadata=None):
        self.node_id = node_id
        self.node_type = node_type
        self.name = name
        self.metadata = metadata or {}
        self.created_at = datetime.utcnow()

    def to_dict(self):
        return {
            "node_id": self.node_id,
            "node_type": self.node_type,
            "name": self.name,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
        }


class LineageEdge:
    """Represents a transformation relationship between nodes."""

    def __init__(self, source_id, target_id, transform_name,
                 columns_affected=None):
        self.edge_id = str(uuid.uuid4())
        self.source_id = source_id
        self.target_id = target_id
        self.transform_name = transform_name
        self.columns_affected = columns_affected or []
        self.created_at = datetime.utcnow()

    def to_dict(self):
        return {
            "edge_id": self.edge_id,
            "source_id": self.source_id,
            "target_id": self.target_id,
            "transform_name": self.transform_name,
            "columns_affected": self.columns_affected,
        }


class LineageTracker:
    """Tracks data lineage across pipeline stages."""

    def __init__(self):
        self._nodes = {}
        self._edges = []
        self._column_lineage = defaultdict(list)

    def add_source(self, name, source_type, metadata=None):
        node_id = str(uuid.uuid4())
        node = LineageNode(node_id, "source", name, metadata)
        self._nodes[node_id] = node
        logger.debug("Added source node: %s (%s)", name, node_id[:8])
        return node_id

    def add_transform(self, name, source_ids, metadata=None):
        node_id = str(uuid.uuid4())
        node = LineageNode(node_id, "transform", name, metadata)
        self._nodes[node_id] = node

        for src_id in source_ids:
            edge = LineageEdge(src_id, node_id, name)
            self._edges.append(edge)

        return node_id

    def add_output(self, name, source_ids, metadata=None):
        node_id = str(uuid.uuid4())
        node = LineageNode(node_id, "output", name, metadata)
        self._nodes[node_id] = node

        for src_id in source_ids:
            edge = LineageEdge(src_id, node_id, "output")
            self._edges.append(edge)

        return node_id

    def track_column(self, output_column, source_column, transform_name):
        self._column_lineage[output_column].append({
            "source_column": source_column,
            "transform": transform_name,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def get_upstream(self, node_id):
        upstream = []
        for edge in self._edges:
            if edge.target_id == node_id:
                if edge.source_id in self._nodes:
                    upstream.append(self._nodes[edge.source_id])
        return upstream

    def get_downstream(self, node_id):
        downstream = []
        for edge in self._edges:
            if edge.source_id == node_id:
                if edge.target_id in self._nodes:
                    downstream.append(self._nodes[edge.target_id])
        return downstream

    def get_column_lineage(self, column_name):
        return self._column_lineage.get(column_name, [])

    def get_full_lineage(self):
        return {
            "nodes": [n.to_dict() for n in self._nodes.values()],
            "edges": [e.to_dict() for e in self._edges],
            "column_lineage": dict(self._column_lineage),
        }

    def clear(self):
        self._nodes.clear()
        self._edges.clear()
        self._column_lineage.clear()

    @property
    def node_count(self):
        return len(self._nodes)

    @property
    def edge_count(self):
        return len(self._edges)
