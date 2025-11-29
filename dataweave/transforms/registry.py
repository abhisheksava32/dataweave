"""Transform registration and factory."""

from dataweave.core.registry import transform_registry
from dataweave.transforms.filter import FilterTransform
from dataweave.transforms.map import MapTransform
from dataweave.transforms.aggregate import AggregateTransform
from dataweave.transforms.join import JoinTransform
from dataweave.transforms.sort import SortTransform
from dataweave.transforms.deduplicate import DeduplicateTransform
from dataweave.transforms.pivot import PivotTransform, UnpivotTransform
from dataweave.transforms.rename import RenameTransform
from dataweave.transforms.cast import CastTransform
from dataweave.transforms.fill import FillTransform
from dataweave.transforms.split import SplitTransform
from dataweave.transforms.merge import MergeColumnsTransform
from dataweave.transforms.date_parse import DateParseTransform


def register_default_transforms():
    transform_registry.register("filter", FilterTransform)
    transform_registry.register("map", MapTransform)
    transform_registry.register("aggregate", AggregateTransform)
    transform_registry.register("join", JoinTransform)
    transform_registry.register("sort", SortTransform)
    transform_registry.register("deduplicate", DeduplicateTransform)
    transform_registry.register("pivot", PivotTransform)
    transform_registry.register("unpivot", UnpivotTransform)
    transform_registry.register("rename", RenameTransform)
    transform_registry.register("cast", CastTransform)
    transform_registry.register("fill", FillTransform)
    transform_registry.register("split", SplitTransform)
    transform_registry.register("merge_columns", MergeColumnsTransform)
    transform_registry.register("date_parse", DateParseTransform)


def get_transform(transform_type, **kwargs):
    return transform_registry.create(transform_type, **kwargs)


register_default_transforms()
