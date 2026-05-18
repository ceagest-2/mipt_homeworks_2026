"""Configuration loading and validation."""  # noqa: WPS232

from __future__ import annotations

import importlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

yaml = None

ENV_KEYS = (
    'API_KEY',
    'API_HOST',
    'LIMIT_MESSAGE',
    'LIMIT_CHARS',
    'TEMPERATURE',
    'MODEL',
    'STREAM',
)

DEFAULT_MODEL = 'gpt-3.5-turbo'


class ConfigError(ValueError):
    """Raised when configuration is missing or invalid."""


@dataclass(frozen=True)
class AppConfig:
    api_key: str
    api_host: str
    model: str
    temperature: float
    limit_message: int | None
    limit_chars: int | None
    system_prompt: str | None
    stream: bool


def load_config(config_path: Path | None = None) -> AppConfig:  # noqa: WPS231, WPS238
    path = config_path or Path('config.yaml')
    yaml_data = _load_yaml(path) if path.is_file() else {}
    env_present = any(os.environ.get(key) is not None for key in ENV_KEYS)
    if not path.is_file() and not env_present:
        raise ConfigError('No config.yaml or environment variables found.')

    api_key = _require_str('API_KEY', 'api_key', yaml_data)
    api_host = _require_str('API_HOST', 'api_host', yaml_data)
    temperature = _optional_float(
        'TEMPERATURE',
        'temperature',
        yaml_data,
    )
    limit_message = _optional_int('LIMIT_MESSAGE', 'limit_message', yaml_data)
    limit_chars = _optional_int('LIMIT_CHARS', 'limit_chars', yaml_data)
    model = _optional_str('MODEL', 'model', yaml_data) or DEFAULT_MODEL
    stream = _optional_bool('STREAM', 'stream', yaml_data) or False
    system_prompt = _optional_str(None, 'system_prompt', yaml_data)

    _validate_temperature(temperature)

    if limit_message is not None and limit_message <= 0:
        raise ConfigError('limit_message must be positive.')
    if limit_chars is not None and limit_chars <= 0:
        raise ConfigError('limit_chars must be positive.')

    if limit_message is None and limit_chars is None:
        raise ConfigError('Set limit_message, limit_chars, or both.')

    if model.strip() == '':
        raise ConfigError('model must be a non-empty string.')

    return AppConfig(
        api_key=api_key,
        api_host=api_host,
        model=model,
        temperature=temperature,
        limit_message=limit_message,
        limit_chars=limit_chars,
        system_prompt=system_prompt,
        stream=stream,
    )


def _load_yaml(path: Path) -> dict[str, Any]:  # noqa: WPS238
    try:
        raw_text = path.read_text(encoding='utf-8')
    except OSError as exc:
        raise ConfigError(f'Cannot read config file: {path}') from exc

    try:
        yaml_module = importlib.import_module('yaml')
    except ModuleNotFoundError as exc:
        raise ConfigError('PyYAML is required to read config.yaml.') from exc
    try:
        data = yaml_module.safe_load(raw_text)
    except Exception as exc:
        raise ConfigError(f'Invalid YAML in {path}') from exc

    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ConfigError('config.yaml must contain a mapping at top level.')
    return data


def _get_raw_value(
    env_key: str | None,
    yaml_key: str,
    yaml_data: dict[str, Any],
) -> object | None:
    if env_key is not None:
        env_value = os.environ.get(env_key)
        if env_value is not None:
            return env_value
    return yaml_data.get(yaml_key)


def _optional_str(
    env_key: str | None,
    yaml_key: str,
    yaml_data: dict[str, Any],
) -> str | None:
    raw = _get_raw_value(env_key, yaml_key, yaml_data)
    if raw is None:
        return None
    if not isinstance(raw, str):
        raise ConfigError(f'{yaml_key} must be a string.')
    value = raw.strip()
    if value:
        return value
    return None


def _require_str(env_key: str, yaml_key: str, yaml_data: dict[str, Any]) -> str:
    value = _optional_str(env_key, yaml_key, yaml_data)
    if value is None:
        raise ConfigError(f'{yaml_key} is required (env or config.yaml).')
    return value


def _optional_int(
    env_key: str,
    yaml_key: str,
    yaml_data: dict[str, Any],
) -> int | None:
    raw = _get_raw_value(env_key, yaml_key, yaml_data)
    if raw is None:
        return None
    if isinstance(raw, bool):
        raise ConfigError(f'{yaml_key} must be an integer.')
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str):
        value = raw.strip()
        if value == '':
            return None
        try:
            return int(value)
        except ValueError as exc:
            raise ConfigError(f'{yaml_key} must be an integer.') from exc
    raise ConfigError(f'{yaml_key} must be an integer.')


def _optional_float(
    env_key: str,
    yaml_key: str,
    yaml_data: dict[str, Any],
    default: float | None = None,
) -> float:  # noqa: WPS231, WPS238
    raw = _get_raw_value(env_key, yaml_key, yaml_data)
    if raw is None:
        if default is None:
            raise ConfigError(f'{yaml_key} is required (env or config.yaml).')
        return default
    if isinstance(raw, bool):
        raise ConfigError(f'{yaml_key} must be a number.')
    if isinstance(raw, (int, float)):
        return float(raw)
    if isinstance(raw, str):
        value = raw.strip()
        if value == '':
            if default is None:
                raise ConfigError(f'{yaml_key} is required (env or config.yaml).')
            return default
        try:
            return float(value)
        except ValueError as exc:
            raise ConfigError(f'{yaml_key} must be a number.') from exc
    raise ConfigError(f'{yaml_key} must be a number.')


def _optional_bool(
    env_key: str,
    yaml_key: str,
    yaml_data: dict[str, Any],
) -> bool | None:
    raw = _get_raw_value(env_key, yaml_key, yaml_data)
    if raw is None:
        return None
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, str):
        value = raw.strip().lower()
        if value in ('1', 'true', 'yes', 'y', 'on'):
            return True
        if value in ('0', 'false', 'no', 'n', 'off'):
            return False
    raise ConfigError(f'{yaml_key} must be a boolean.')


def _validate_temperature(value: float) -> None:
    if value < 0 or value > 1:
        raise ConfigError('temperature must be between 0 and 1.')
