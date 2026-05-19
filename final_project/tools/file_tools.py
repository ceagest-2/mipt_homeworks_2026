from __future__ import annotations

import re
from pathlib import Path

MAX_FILE_BYTES = 5 * 1024 * 1024
FILE_REF_PATTERN = re.compile(r'@::(.*?)::')


def resolve_file_path(path_value: str) -> Path:
    path = Path(path_value).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    return path


def read_text_file(path: Path) -> str:
    return path.read_text(encoding='utf-8', errors='replace')


def inject_file_contents(text: str, max_file_bytes: int = MAX_FILE_BYTES) -> tuple[str, list[str]]:
    errors: list[str] = []

    def replace(match: re.Match[str]) -> str:
        content, error = _load_file_content(match, max_file_bytes)
        if error is not None:
            errors.append(error)
            return ''
        if content is None:
            return ''
        return f'\n{content}'

    new_text = FILE_REF_PATTERN.sub(replace, text)
    return new_text, errors


def _load_file_content(
    match: re.Match[str],
    max_file_bytes: int,
) -> tuple[str | None, str | None]:
    raw_path = match.group(1).strip()
    if raw_path == '':
        return None, 'Empty file reference.'

    path = resolve_file_path(raw_path)
    exists, exists_error = _validate_path(path, raw_path)
    if not exists:
        return None, exists_error

    size_ok, size_error = _validate_size(path, raw_path, max_file_bytes)
    if not size_ok:
        return None, size_error

    content, read_error = _read_file_safe(path, raw_path)
    if read_error is not None:
        return None, read_error
    return content, None


def _validate_path(path: Path, raw_path: str) -> tuple[bool, str | None]:
    if not path.exists():
        return False, f'File not found: {raw_path}'
    if not path.is_file():
        return False, f'Not a file: {raw_path}'
    return True, None


def _validate_size(
    path: Path,
    raw_path: str,
    max_file_bytes: int,
) -> tuple[bool, str | None]:
    try:
        size = path.stat().st_size
    except OSError:
        return False, f'Cannot stat file: {raw_path}'
    if size > max_file_bytes:
        return False, f'File too large ({size} bytes): {raw_path}'
    return True, None


def _read_file_safe(path: Path, raw_path: str) -> tuple[str | None, str | None]:
    try:
        content = read_text_file(path)
    except OSError:
        return None, f'Cannot read file: {raw_path}'
    return content, None
