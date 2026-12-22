"""Shared configuration for the CLI and API."""
from dataclasses import dataclass
from pathlib import Path

import yaml

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "settings.yaml"


def load_config(path: Path = CONFIG_PATH) -> dict:
    with path.open(encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}
    if not isinstance(config, dict):
        raise ValueError("Settings must be a mapping")
    return config


@dataclass(frozen=True)
class Settings:
    active_sources: tuple[str, ...] = ("devpost",)
    check_interval_hours: float = 3

    @classmethod
    def from_config(cls, config: dict) -> "Settings":
        sources = config.get("active_sources", ["devpost"])
        interval = config.get("check_interval_hours", 3)
        if not isinstance(sources, list) or not all(isinstance(s, str) for s in sources):
            raise ValueError("active_sources must be a list of names")
        if not isinstance(interval, (int, float)) or interval <= 0:
            raise ValueError("check_interval_hours must be positive")
        return cls(tuple(dict.fromkeys(sources)), interval)


def load_settings() -> Settings:
    return Settings.from_config(load_config())
