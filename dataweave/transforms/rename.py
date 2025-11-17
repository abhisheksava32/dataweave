"""Rename transform for column renaming."""

import logging

from dataweave.transforms.base import BaseTransform
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class RenameTransform(BaseTransform):
    """Renames DataFrame columns."""

    def __init__(self, rename_map=None, prefix=None, suffix=None,
                 case_transform=None):
        super().__init__("rename", "Rename columns")
        self.rename_map = rename_map or {}
        self.prefix = prefix
        self.suffix = suffix
        self.case_transform = case_transform

    def execute(self, df):
        try:
            result = df.copy()

            if self.rename_map:
                result = result.rename(columns=self.rename_map)

            if self.prefix:
                result.columns = [f"{self.prefix}{c}" for c in result.columns]

            if self.suffix:
                result.columns = [f"{c}{self.suffix}" for c in result.columns]

            if self.case_transform == "lower":
                result.columns = [c.lower() for c in result.columns]
            elif self.case_transform == "upper":
                result.columns = [c.upper() for c in result.columns]
            elif self.case_transform == "snake":
                result.columns = [self._to_snake(c) for c in result.columns]

            logger.info("Rename: renamed %d columns", len(result.columns))
            return result
        except Exception as exc:
            raise TransformError(
                f"Rename failed: {exc}", transform_name=self.name
            ) from exc

    @staticmethod
    def _to_snake(name):
        import re
        s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
        return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower().replace(" ", "_")
