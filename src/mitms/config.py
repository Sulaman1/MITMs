"""Configuration loading and validation for MITMs."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path


class ConfigError(ValueError):
    """Raised when a configuration file is invalid."""


@dataclass(frozen=True, slots=True)
class AppConfig:
    log_level: str = "INFO"
    passive_only: bool = True


_VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


def validate_config(data: dict) -> AppConfig:
    """Validate raw TOML data and return an immutable application config."""
    if not isinstance(data, dict):
        raise ConfigError("Configuration root must be a TOML table.")

    app = data.get("app", {})
    if not isinstance(app, dict):
        raise ConfigError("'app' must be a TOML table.")

    log_level = app.get("log_level", "INFO")
    if not isinstance(log_level, str) or log_level.upper() not in _VALID_LOG_LEVELS:
        allowed = ", ".join(sorted(_VALID_LOG_LEVELS))
        raise ConfigError(f"'app.log_level' must be one of: {allowed}.")

    passive_only = app.get("passive_only", True)
    if not isinstance(passive_only, bool):
        raise ConfigError("'app.passive_only' must be true or false.")
    if passive_only is not True:
        raise ConfigError("This release only supports passive_only = true.")

    return AppConfig(log_level=log_level.upper(), passive_only=True)


def load_config(path: str | Path) -> AppConfig:
    """Load and validate a TOML configuration file."""
    config_path = Path(path).expanduser()
    try:
        with config_path.open("rb") as stream:
            raw = tomllib.load(stream)
    except FileNotFoundError as exc:
        raise ConfigError(f"Configuration file not found: {config_path}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"Invalid TOML in {config_path}: {exc}") from exc
    return validate_config(raw)
