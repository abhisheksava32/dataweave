"""Core type definitions and enumerations."""

from enum import Enum


class DataType(Enum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"
    NULL = "null"

    @classmethod
    def from_python_type(cls, python_type):
        mapping = {
            str: cls.STRING,
            int: cls.INTEGER,
            float: cls.FLOAT,
            bool: cls.BOOLEAN,
        }
        return mapping.get(python_type, cls.STRING)

    @classmethod
    def coerce(cls, value, target_type):
        if value is None:
            return None
        coercers = {
            cls.STRING: str,
            cls.INTEGER: int,
            cls.FLOAT: float,
            cls.BOOLEAN: lambda v: str(v).lower() in ("true", "1", "yes"),
        }
        fn = coercers.get(target_type)
        if fn is None:
            return value
        return fn(value)


class StageType(Enum):
    EXTRACT = "extract"
    TRANSFORM = "transform"
    VALIDATE = "validate"
    LOAD = "load"


class JoinType(Enum):
    INNER = "inner"
    LEFT = "left"
    RIGHT = "right"
    FULL = "full"
    CROSS = "cross"


class AggFunc(Enum):
    SUM = "sum"
    AVG = "avg"
    COUNT = "count"
    MIN = "min"
    MAX = "max"
    MEDIAN = "median"
    STD = "std"
    FIRST = "first"
    LAST = "last"
    COUNT_DISTINCT = "count_distinct"


class FilterOp(Enum):
    EQ = "eq"
    NE = "ne"
    GT = "gt"
    GE = "ge"
    LT = "lt"
    LE = "le"
    IN = "in"
    NOT_IN = "not_in"
    LIKE = "like"
    REGEX = "regex"
    IS_NULL = "is_null"
    IS_NOT_NULL = "is_not_null"
    BETWEEN = "between"
    CONTAINS = "contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"


class PipelineStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


class SortOrder(Enum):
    ASC = "asc"
    DESC = "desc"


class FillStrategy(Enum):
    CONSTANT = "constant"
    FORWARD = "forward"
    BACKWARD = "backward"
    MEAN = "mean"
    MEDIAN = "median"
    MODE = "mode"
