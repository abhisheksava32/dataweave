"""Component registry for DataWeave."""

from dataweave.core.exceptions import DataWeaveError


class ComponentRegistry:
    """Registry for connectors, transforms, validators, and formatters."""

    def __init__(self):
        self._components = {}

    def register(self, name, component_class):
        if name in self._components:
            raise DataWeaveError(f"Component '{name}' is already registered")
        self._components[name] = component_class

    def get(self, name):
        if name not in self._components:
            raise DataWeaveError(
                f"Component '{name}' not found. Available: {list(self._components.keys())}"
            )
        return self._components[name]

    def create(self, name, **kwargs):
        cls = self.get(name)
        return cls(**kwargs)

    def list_names(self):
        return sorted(self._components.keys())

    def has(self, name):
        return name in self._components

    def unregister(self, name):
        if name in self._components:
            del self._components[name]

    def clear(self):
        self._components.clear()

    def __len__(self):
        return len(self._components)

    def __contains__(self, name):
        return name in self._components

    def __repr__(self):
        return f"ComponentRegistry(components={list(self._components.keys())})"


connector_registry = ComponentRegistry()
transform_registry = ComponentRegistry()
validator_registry = ComponentRegistry()
formatter_registry = ComponentRegistry()
