"""Tests for component registry."""

import pytest
from dataweave.core.registry import ComponentRegistry
from dataweave.core.exceptions import DataWeaveError


class TestComponentRegistry:

    def test_register_and_get(self):
        reg = ComponentRegistry()
        reg.register("csv", dict)
        assert reg.get("csv") is dict

    def test_register_duplicate(self):
        reg = ComponentRegistry()
        reg.register("csv", dict)
        with pytest.raises(DataWeaveError):
            reg.register("csv", list)

    def test_get_missing(self):
        reg = ComponentRegistry()
        with pytest.raises(DataWeaveError):
            reg.get("nonexistent")

    def test_create(self):
        reg = ComponentRegistry()
        reg.register("mydict", dict)
        obj = reg.create("mydict")
        assert isinstance(obj, dict)

    def test_list_names(self):
        reg = ComponentRegistry()
        reg.register("b", dict)
        reg.register("a", list)
        assert reg.list_names() == ["a", "b"]

    def test_has(self):
        reg = ComponentRegistry()
        reg.register("x", dict)
        assert reg.has("x")
        assert not reg.has("y")

    def test_unregister(self):
        reg = ComponentRegistry()
        reg.register("x", dict)
        reg.unregister("x")
        assert not reg.has("x")

    def test_len(self):
        reg = ComponentRegistry()
        assert len(reg) == 0
        reg.register("a", dict)
        assert len(reg) == 1

    def test_contains(self):
        reg = ComponentRegistry()
        reg.register("a", dict)
        assert "a" in reg
        assert "b" not in reg

    def test_clear(self):
        reg = ComponentRegistry()
        reg.register("a", dict)
        reg.register("b", list)
        reg.clear()
        assert len(reg) == 0
