"""Join transform for combining datasets."""

import logging

import pandas as pd
import numpy as np

from dataweave.transforms.base import BaseTransform
from dataweave.core.types import JoinType
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class JoinTransform(BaseTransform):
    """Joins two DataFrames on specified keys."""

    def __init__(self, right_data=None, left_on=None, right_on=None,
                 join_type=JoinType.INNER, suffixes=("_left", "_right")):
        super().__init__("join", "Join two datasets")
        self.right_data = right_data
        self.left_on = left_on
        self.right_on = right_on or left_on
        self.join_type = join_type if isinstance(join_type, JoinType) else JoinType(join_type)
        self.suffixes = suffixes

    def set_right_data(self, data):
        self.right_data = data
        return self

    def execute(self, df):
        if self.right_data is None:
            raise TransformError("Right dataset not provided for join", transform_name=self.name)

        if self.left_on is None:
            raise TransformError("Join key not specified", transform_name=self.name)

        try:
            result = self._perform_join(df, self.right_data)
            logger.info("Join (%s): %d left + %d right -> %d result rows",
                        self.join_type.value, len(df), len(self.right_data), len(result))
            return result
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(
                f"Join transform failed: {exc}", transform_name=self.name
            ) from exc

    def _perform_join(self, left_df, right_df):
        if self.join_type == JoinType.CROSS:
            return self._cross_join(left_df, right_df)

        left_key = self.left_on if isinstance(self.left_on, list) else [self.left_on]
        right_key = self.right_on if isinstance(self.right_on, list) else [self.right_on]

        how_map = {
            JoinType.INNER: "inner",
            JoinType.LEFT: "left",
            JoinType.RIGHT: "right",
            JoinType.FULL: "outer",
        }
        how = how_map[self.join_type]

        left_idx = self._build_index(left_df, left_key)
        right_idx = self._build_index(right_df, right_key)

        results = []
        matched_right = set()

        for key, left_rows in left_idx.items():
            if self._is_null_key(key):
                if how in ("left", "outer"):
                    for li in left_rows:
                        merged = self._merge_rows(
                            left_df.iloc[li], None, right_cols=right_df.columns
                        )
                        results.append(merged)
                continue

            if key in right_idx:
                for li in left_rows:
                    for ri in right_idx[key]:
                        merged = self._merge_rows(
                            left_df.iloc[li], right_df.iloc[ri]
                        )
                        results.append(merged)
                        matched_right.add(ri)
            elif how in ("left", "outer"):
                for li in left_rows:
                    merged = self._merge_rows(
                        left_df.iloc[li], None, right_cols=right_df.columns
                    )
                    results.append(merged)

        if how in ("right", "outer"):
            for ri in range(len(right_df)):
                if ri not in matched_right:
                    row_key = tuple(right_df.iloc[ri][k] for k in right_key) if len(right_key) > 1 else right_df.iloc[ri][right_key[0]]
                    if self._is_null_key(row_key):
                        merged = self._merge_rows(
                            None, right_df.iloc[ri], left_cols=left_df.columns
                        )
                        results.append(merged)
                    else:
                        merged = self._merge_rows(
                            None, right_df.iloc[ri], left_cols=left_df.columns
                        )
                        results.append(merged)

        if not results:
            all_cols = self._combined_columns(left_df.columns, right_df.columns)
            return pd.DataFrame(columns=all_cols)

        return pd.DataFrame(results).reset_index(drop=True)

    def _is_null_key(self, key):
        if key is None:
            return True
        if isinstance(key, float) and np.isnan(key):
            return True
        if isinstance(key, tuple):
            return any(
                v is None or (isinstance(v, float) and np.isnan(v))
                for v in key
            )
        return False

    def _build_index(self, df, keys):
        index = {}
        for i, row in df.iterrows():
            key = tuple(row[k] for k in keys) if len(keys) > 1 else row[keys[0]]
            if key not in index:
                index[key] = []
            index[key].append(i)
        return index

    def _merge_rows(self, left_row, right_row, left_cols=None, right_cols=None):
        merged = {}
        if left_row is not None:
            for col in left_row.index:
                col_name = col + self.suffixes[0] if right_row is not None and col in right_row.index and col not in (self.left_on if isinstance(self.left_on, list) else [self.left_on]) else col
                merged[col_name] = left_row[col]
        else:
            for col in left_cols:
                merged[col] = None

        if right_row is not None:
            right_keys = self.right_on if isinstance(self.right_on, list) else [self.right_on]
            for col in right_row.index:
                if col in right_keys:
                    continue
                col_name = col + self.suffixes[1] if col in merged else col
                merged[col_name] = right_row[col]
        elif right_cols is not None:
            right_keys = self.right_on if isinstance(self.right_on, list) else [self.right_on]
            for col in right_cols:
                if col in right_keys:
                    continue
                if col not in merged:
                    merged[col] = None

        return merged

    def _cross_join(self, left_df, right_df):
        left_df = left_df.copy()
        right_df = right_df.copy()
        left_df["_cross_key"] = 1
        right_df["_cross_key"] = 1
        result = pd.merge(left_df, right_df, on="_cross_key", suffixes=self.suffixes)
        result.drop("_cross_key", axis=1, inplace=True)
        return result.reset_index(drop=True)

    def _combined_columns(self, left_cols, right_cols):
        right_keys = self.right_on if isinstance(self.right_on, list) else [self.right_on]
        cols = list(left_cols)
        for col in right_cols:
            if col not in right_keys:
                if col in cols:
                    cols.append(col + self.suffixes[1])
                else:
                    cols.append(col)
        return cols
