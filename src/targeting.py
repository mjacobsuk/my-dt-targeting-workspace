"""
Targeting module - Core targeting logic and configuration.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class TargetingConfig:
    """Configuration for targeting rules."""

    name: str
    enabled: bool = True
    criteria: dict[str, Any] = field(default_factory=dict)
    priority: int = 0

    def is_valid(self) -> bool:
        """Check if the configuration is valid."""
        return bool(self.name) and isinstance(self.criteria, dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            "name": self.name,
            "enabled": self.enabled,
            "criteria": self.criteria,
            "priority": self.priority,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TargetingConfig":
        """Create configuration from dictionary."""
        return cls(
            name=data.get("name", ""),
            enabled=data.get("enabled", True),
            criteria=data.get("criteria", {}),
            priority=data.get("priority", 0),
        )


class TargetingEngine:
    """Engine for evaluating targeting rules against user data."""

    def __init__(self) -> None:
        self._configs: list[TargetingConfig] = []

    def add_config(self, config: TargetingConfig) -> None:
        """Add a targeting configuration."""
        if not config.is_valid():
            raise ValueError(f"Invalid configuration: {config.name}")
        self._configs.append(config)
        self._configs.sort(key=lambda c: c.priority, reverse=True)

    def remove_config(self, name: str) -> bool:
        """Remove a targeting configuration by name."""
        initial_count = len(self._configs)
        self._configs = [c for c in self._configs if c.name != name]
        return len(self._configs) < initial_count

    def get_config(self, name: str) -> TargetingConfig | None:
        """Get a targeting configuration by name."""
        for config in self._configs:
            if config.name == name:
                return config
        return None

    def list_configs(self) -> list[TargetingConfig]:
        """List all targeting configurations."""
        return list(self._configs)

    def evaluate(self, user_data: dict[str, Any]) -> list[TargetingConfig]:
        """
        Evaluate all enabled configurations against user data.

        Returns list of matching configurations sorted by priority.
        """
        matches = []
        for config in self._configs:
            if not config.enabled:
                continue
            if self._matches_criteria(user_data, config.criteria):
                matches.append(config)
        return matches

    def _matches_criteria(
        self, user_data: dict[str, Any], criteria: dict[str, Any]
    ) -> bool:
        """Check if user data matches the given criteria."""
        for key, expected in criteria.items():
            actual = user_data.get(key)

            # Handle list criteria (user value must be in list)
            if isinstance(expected, list):
                if actual not in expected:
                    return False
            # Handle dict criteria (recursive matching)
            elif isinstance(expected, dict) and isinstance(actual, dict):
                if not self._matches_criteria(actual, expected):
                    return False
            # Handle direct comparison
            elif actual != expected:
                return False

        return True


def main() -> None:
    """Example usage of the targeting module."""
    # Create engine
    engine = TargetingEngine()

    # Add some sample configurations
    engine.add_config(
        TargetingConfig(
            name="us_users",
            criteria={"country": "US"},
            priority=10,
        )
    )

    engine.add_config(
        TargetingConfig(
            name="premium_users",
            criteria={"subscription": "premium"},
            priority=20,
        )
    )

    engine.add_config(
        TargetingConfig(
            name="beta_testers",
            criteria={"country": ["US", "CA"], "beta_enabled": True},
            priority=30,
        )
    )

    # Test with sample user data
    user = {
        "id": "user_123",
        "country": "US",
        "subscription": "premium",
        "beta_enabled": True,
    }

    matches = engine.evaluate(user)
    print(f"User matches {len(matches)} targeting rules:")
    for match in matches:
        print(f"  - {match.name} (priority: {match.priority})")


if __name__ == "__main__":
    main()
