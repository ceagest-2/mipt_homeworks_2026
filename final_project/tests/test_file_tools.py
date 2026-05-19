from __future__ import annotations

from pathlib import Path

import pytest
from final_project.tools.file_tools import inject_file_contents, resolve_file_path


def test_resolve_file_path_relative(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    path = tmp_path / 'sample.txt'
    path.write_text('ok', encoding='utf-8')
    resolved = resolve_file_path('sample.txt')
    assert resolved == path.resolve()


def test_inject_file_contents_success(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    path = tmp_path / 'note.txt'
    path.write_text('hello', encoding='utf-8')
    text, errors = inject_file_contents('Check @::note.txt::', max_file_bytes=1024)
    assert '\nhello' in text
    assert errors == []


def test_inject_file_contents_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    text, errors = inject_file_contents('Check @::missing.txt::', max_file_bytes=1024)
    assert 'missing.txt' in errors[0]
    assert '@::missing.txt::' not in text


def test_inject_file_contents_too_large(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    path = tmp_path / 'big.txt'
    path.write_text('ab', encoding='utf-8')
    text, errors = inject_file_contents('Data @::big.txt::', max_file_bytes=1)
    assert any('File too large' in error for error in errors)
    assert '@::big.txt::' not in text
