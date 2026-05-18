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
    content: str | None = None
    error: str | None = None
    if raw_path == '':
        error = 'Empty file reference.'
    else:
        path = resolve_file_path(raw_path)
        if not path.exists():
            error = f'File not found: {raw_path}'
        elif not path.is_file():
            error = f'Not a file: {raw_path}'
        else:
            try:
                size = path.stat().st_size
            except OSError:
                error = f'Cannot stat file: {raw_path}'
            else:
                if size > max_file_bytes:
                    error = f'File too large ({size} bytes): {raw_path}'
                else:
                    try:
                        content = read_text_file(path)
                    except OSError:
                        error = f'Cannot read file: {raw_path}'
    return content, error
