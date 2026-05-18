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
        raw_path = match.group(1).strip()
        if raw_path == '':
            errors.append('Empty file reference.')
            return ''
        path = resolve_file_path(raw_path)
        if not path.exists():
            errors.append(f'File not found: {raw_path}')
            return ''
        if not path.is_file():
            errors.append(f'Not a file: {raw_path}')
            return ''
        try:
            size = path.stat().st_size
        except OSError:
            errors.append(f'Cannot stat file: {raw_path}')
            return ''
        if size > max_file_bytes:
            errors.append(f'File too large ({size} bytes): {raw_path}')
            return ''
        try:
            content = read_text_file(path)
        except OSError:
            errors.append(f'Cannot read file: {raw_path}')
            return ''
        return f'\n{content}'

    new_text = FILE_REF_PATTERN.sub(replace, text)
    return new_text, errors
