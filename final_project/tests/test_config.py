from __future__ import annotations

import importlib
import textwrap
from pathlib import Path

import pytest
from final_project.core.config import ConfigError, load_config

if importlib.util.find_spec('yaml') is None:
    pytest.skip('PyYAML is not installed', allow_module_level=True)

ENV_KEYS = (
    'API_KEY',
    'API_HOST',
    'LIMIT_MESSAGE',
    'LIMIT_CHARS',
    'TEMPERATURE',
    'MODEL',
    'STREAM',
)


def _write_config(tmp_path: Path, content: str) -> Path:
    path = tmp_path / 'config.yaml'
    normalized = '{}\n'.format(textwrap.dedent(content).strip())
    path.write_text(normalized, encoding='utf-8')
    return path


@pytest.fixture(autouse=True)
def _clear_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)


def test_load_config_from_yaml(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_config(
        tmp_path,
        """
        api_key: key-1
        api_host: http://localhost:11434/v1/
        model: model-x
        temperature: 0.3
        limit_message: 5
        limit_chars: 50
        system_prompt: Hello
        stream: true
        """,
    )
    monkeypatch.chdir(tmp_path)
    config = load_config()
    actual = {
        'api_key': config.api_key,
        'api_host': config.api_host,
        'model': config.model,
        'temperature': config.temperature,
        'limit_message': config.limit_message,
        'limit_chars': config.limit_chars,
        'system_prompt': config.system_prompt,
        'stream': config.stream,
    }
    expected = {
        'api_key': 'key-1',
        'api_host': 'http://localhost:11434/v1/',
        'model': 'model-x',
        'temperature': pytest.approx(0.3),
        'limit_message': 5,
        'limit_chars': 50,
        'system_prompt': 'Hello',
        'stream': True,
    }
    assert actual == expected


def test_env_overrides_yaml(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_config(
        tmp_path,
        """
        api_key: yaml-key
        api_host: http://yaml-host/
        temperature: 0.2
        limit_message: 2
        limit_chars: 10
        model: yaml-model
        stream: false
        """,
    )
    monkeypatch.setenv('API_KEY', 'env-key')
    monkeypatch.setenv('LIMIT_CHARS', '99')
    monkeypatch.setenv('MODEL', 'env-model')
    monkeypatch.chdir(tmp_path)
    config = load_config()
    assert config.api_key == 'env-key'
    assert config.limit_chars == 99
    assert config.model == 'env-model'


def test_missing_config_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ConfigError):
        load_config()


def test_invalid_temperature_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_config(
        tmp_path,
        """
        api_key: key-1
        api_host: http://localhost:11434/v1/
        temperature: 1.5
        limit_message: 2
        """,
    )
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ConfigError):
        load_config()
