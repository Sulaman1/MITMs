from pathlib import Path

import pytest

from mitms.config import ConfigError, load_config, validate_config


def test_default_config_values():
    config = validate_config({})
    assert config.log_level == "INFO"
    assert config.passive_only is True


def test_config_normalizes_log_level():
    config = validate_config({"app": {"log_level": "debug"}})
    assert config.log_level == "DEBUG"


def test_invalid_log_level_is_rejected():
    with pytest.raises(ConfigError, match="log_level"):
        validate_config({"app": {"log_level": "TRACE"}})


def test_non_passive_mode_is_rejected():
    with pytest.raises(ConfigError, match="passive_only"):
        validate_config({"app": {"passive_only": False}})


def test_invalid_app_table_is_rejected():
    with pytest.raises(ConfigError, match="'app'"):
        validate_config({"app": "not-a-table"})


def test_load_config_from_toml(tmp_path: Path):
    path = tmp_path / "settings.toml"
    path.write_text('[app]\nlog_level = "WARNING"\npassive_only = true\n')
    config = load_config(path)
    assert config.log_level == "WARNING"
    assert config.passive_only is True


def test_missing_config_file_is_reported(tmp_path: Path):
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "missing.toml")
