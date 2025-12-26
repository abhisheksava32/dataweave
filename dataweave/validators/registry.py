"""Validator registration and factory."""

from dataweave.core.registry import validator_registry
from dataweave.validators.type_validator import TypeValidator
from dataweave.validators.range_validator import RangeValidator
from dataweave.validators.regex_validator import RegexValidator
from dataweave.validators.unique_validator import UniqueValidator
from dataweave.validators.null_validator import NullValidator
from dataweave.validators.schema_validator import SchemaValidator
from dataweave.validators.custom_validator import CustomValidator


def register_default_validators():
    validator_registry.register("type", TypeValidator)
    validator_registry.register("range", RangeValidator)
    validator_registry.register("regex", RegexValidator)
    validator_registry.register("unique", UniqueValidator)
    validator_registry.register("null", NullValidator)
    validator_registry.register("schema", SchemaValidator)
    validator_registry.register("custom", CustomValidator)


def get_validator(validator_type, **kwargs):
    return validator_registry.create(validator_type, **kwargs)


register_default_validators()
