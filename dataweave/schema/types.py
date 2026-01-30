"""Schema type definitions."""

from dataweave.core.types import DataType


class ColumnSchema:
    """Schema definition for a single column."""

    def __init__(self, name, data_type, nullable=True, unique=False,
                 min_value=None, max_value=None, pattern=None,
                 allowed_values=None, default=None):
        self.name = name
        self.data_type = data_type if isinstance(data_type, DataType) else DataType(data_type)
        self.nullable = nullable
        self.unique = unique
        self.min_value = min_value
        self.max_value = max_value
        self.pattern = pattern
        self.allowed_values = allowed_values
        self.default = default

    def to_dict(self):
        result = {
            "name": self.name,
            "type": self.data_type.value,
            "nullable": self.nullable,
        }
        if self.unique:
            result["unique"] = True
        if self.min_value is not None:
            result["min_value"] = self.min_value
        if self.max_value is not None:
            result["max_value"] = self.max_value
        if self.pattern:
            result["pattern"] = self.pattern
        if self.allowed_values:
            result["allowed_values"] = self.allowed_values
        return result

    def __repr__(self):
        return f"ColumnSchema({self.name}, {self.data_type.value})"


class SchemaDefinition:
    """Complete schema definition for a dataset."""

    def __init__(self, name="", version="1.0"):
        self.name = name
        self.version = version
        self.columns = {}
        self.primary_key = None
        self.extra_columns = "allow"

    def add_column(self, column_schema):
        self.columns[column_schema.name] = column_schema
        return self

    def add(self, name, data_type, **kwargs):
        col = ColumnSchema(name, data_type, **kwargs)
        self.columns[name] = col
        return self

    def set_primary_key(self, columns):
        if isinstance(columns, str):
            columns = [columns]
        self.primary_key = columns
        return self

    def get_column(self, name):
        return self.columns.get(name)

    def get_column_names(self):
        return list(self.columns.keys())

    def to_dict(self):
        return {
            "name": self.name,
            "version": self.version,
            "columns": {n: c.to_dict() for n, c in self.columns.items()},
            "primary_key": self.primary_key,
            "extra_columns": self.extra_columns,
        }

    @classmethod
    def from_dict(cls, data):
        schema = cls(name=data.get("name", ""), version=data.get("version", "1.0"))
        for col_name, col_data in data.get("columns", {}).items():
            col = ColumnSchema(
                name=col_name,
                data_type=col_data["type"],
                nullable=col_data.get("nullable", True),
                unique=col_data.get("unique", False),
                min_value=col_data.get("min_value"),
                max_value=col_data.get("max_value"),
                pattern=col_data.get("pattern"),
                allowed_values=col_data.get("allowed_values"),
            )
            schema.add_column(col)
        schema.primary_key = data.get("primary_key")
        schema.extra_columns = data.get("extra_columns", "allow")
        return schema

    def __repr__(self):
        return f"SchemaDefinition({self.name}, columns={len(self.columns)})"
