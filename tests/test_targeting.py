"""Tests for the targeting module."""

import pytest

from src.targeting import TargetingConfig, TargetingEngine


class TestTargetingConfig:
    """Tests for TargetingConfig dataclass."""

    def test_create_config_with_defaults(self):
        """Test creating a config with default values."""
        config = TargetingConfig(name="test")

        assert config.name == "test"
        assert config.enabled is True
        assert config.criteria == {}
        assert config.priority == 0

    def test_create_config_with_all_fields(self):
        """Test creating a config with all fields specified."""
        config = TargetingConfig(
            name="premium_users",
            enabled=False,
            criteria={"subscription": "premium"},
            priority=10,
        )

        assert config.name == "premium_users"
        assert config.enabled is False
        assert config.criteria == {"subscription": "premium"}
        assert config.priority == 10

    def test_is_valid_with_valid_config(self):
        """Test is_valid returns True for valid config."""
        config = TargetingConfig(name="test", criteria={"key": "value"})
        assert config.is_valid() is True

    def test_is_valid_with_empty_name(self):
        """Test is_valid returns False for empty name."""
        config = TargetingConfig(name="")
        assert config.is_valid() is False

    def test_to_dict(self):
        """Test converting config to dictionary."""
        config = TargetingConfig(
            name="test",
            enabled=True,
            criteria={"country": "US"},
            priority=5,
        )

        result = config.to_dict()

        assert result == {
            "name": "test",
            "enabled": True,
            "criteria": {"country": "US"},
            "priority": 5,
        }

    def test_from_dict(self):
        """Test creating config from dictionary."""
        data = {
            "name": "test",
            "enabled": False,
            "criteria": {"country": "CA"},
            "priority": 15,
        }

        config = TargetingConfig.from_dict(data)

        assert config.name == "test"
        assert config.enabled is False
        assert config.criteria == {"country": "CA"}
        assert config.priority == 15

    def test_from_dict_with_missing_fields(self):
        """Test creating config from dict with missing fields uses defaults."""
        data = {"name": "minimal"}

        config = TargetingConfig.from_dict(data)

        assert config.name == "minimal"
        assert config.enabled is True
        assert config.criteria == {}
        assert config.priority == 0


class TestTargetingEngine:
    """Tests for TargetingEngine class."""

    def test_add_config(self):
        """Test adding a configuration."""
        engine = TargetingEngine()
        config = TargetingConfig(name="test", criteria={"key": "value"})

        engine.add_config(config)

        assert len(engine.list_configs()) == 1
        assert engine.list_configs()[0].name == "test"

    def test_add_invalid_config_raises_error(self):
        """Test adding invalid config raises ValueError."""
        engine = TargetingEngine()
        config = TargetingConfig(name="")

        with pytest.raises(ValueError, match="Invalid configuration"):
            engine.add_config(config)

    def test_configs_sorted_by_priority(self):
        """Test configs are sorted by priority (highest first)."""
        engine = TargetingEngine()

        engine.add_config(TargetingConfig(name="low", priority=1))
        engine.add_config(TargetingConfig(name="high", priority=10))
        engine.add_config(TargetingConfig(name="medium", priority=5))

        configs = engine.list_configs()
        assert configs[0].name == "high"
        assert configs[1].name == "medium"
        assert configs[2].name == "low"

    def test_remove_config(self):
        """Test removing a configuration."""
        engine = TargetingEngine()
        engine.add_config(TargetingConfig(name="test"))

        result = engine.remove_config("test")

        assert result is True
        assert len(engine.list_configs()) == 0

    def test_remove_nonexistent_config(self):
        """Test removing a config that doesn't exist."""
        engine = TargetingEngine()

        result = engine.remove_config("nonexistent")

        assert result is False

    def test_get_config(self):
        """Test getting a configuration by name."""
        engine = TargetingEngine()
        engine.add_config(TargetingConfig(name="test", priority=5))

        config = engine.get_config("test")

        assert config is not None
        assert config.name == "test"
        assert config.priority == 5

    def test_get_nonexistent_config(self):
        """Test getting a config that doesn't exist returns None."""
        engine = TargetingEngine()

        config = engine.get_config("nonexistent")

        assert config is None

    def test_evaluate_with_matching_criteria(self):
        """Test evaluate returns matching configs."""
        engine = TargetingEngine()
        engine.add_config(
            TargetingConfig(name="us_users", criteria={"country": "US"})
        )

        matches = engine.evaluate({"country": "US"})

        assert len(matches) == 1
        assert matches[0].name == "us_users"

    def test_evaluate_with_no_matches(self):
        """Test evaluate returns empty list when no matches."""
        engine = TargetingEngine()
        engine.add_config(
            TargetingConfig(name="us_users", criteria={"country": "US"})
        )

        matches = engine.evaluate({"country": "CA"})

        assert len(matches) == 0

    def test_evaluate_skips_disabled_configs(self):
        """Test evaluate skips disabled configurations."""
        engine = TargetingEngine()
        engine.add_config(
            TargetingConfig(
                name="disabled_rule",
                criteria={"country": "US"},
                enabled=False,
            )
        )

        matches = engine.evaluate({"country": "US"})

        assert len(matches) == 0

    def test_evaluate_with_list_criteria(self):
        """Test evaluate with list criteria (value in list)."""
        engine = TargetingEngine()
        engine.add_config(
            TargetingConfig(
                name="north_america",
                criteria={"country": ["US", "CA", "MX"]},
            )
        )

        assert len(engine.evaluate({"country": "US"})) == 1
        assert len(engine.evaluate({"country": "CA"})) == 1
        assert len(engine.evaluate({"country": "UK"})) == 0

    def test_evaluate_with_nested_criteria(self):
        """Test evaluate with nested dict criteria."""
        engine = TargetingEngine()
        engine.add_config(
            TargetingConfig(
                name="premium_mobile",
                criteria={"subscription": {"tier": "premium"}},
            )
        )

        matches = engine.evaluate({"subscription": {"tier": "premium"}})
        assert len(matches) == 1

        matches = engine.evaluate({"subscription": {"tier": "free"}})
        assert len(matches) == 0

    def test_evaluate_with_multiple_criteria(self):
        """Test evaluate with multiple criteria (all must match)."""
        engine = TargetingEngine()
        engine.add_config(
            TargetingConfig(
                name="us_premium",
                criteria={"country": "US", "subscription": "premium"},
            )
        )

        # Both match
        matches = engine.evaluate(
            {"country": "US", "subscription": "premium"}
        )
        assert len(matches) == 1

        # Only one matches
        matches = engine.evaluate({"country": "US", "subscription": "free"})
        assert len(matches) == 0

    def test_evaluate_returns_sorted_by_priority(self):
        """Test evaluate returns matches sorted by priority."""
        engine = TargetingEngine()
        engine.add_config(
            TargetingConfig(name="low", criteria={"a": 1}, priority=1)
        )
        engine.add_config(
            TargetingConfig(name="high", criteria={"a": 1}, priority=10)
        )

        matches = engine.evaluate({"a": 1})

        assert len(matches) == 2
        assert matches[0].name == "high"
        assert matches[1].name == "low"
