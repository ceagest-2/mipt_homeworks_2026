# flake8: noqa: WPS232
"""Chunking utilities."""

from __future__ import annotations

import re
import shlex
from dataclasses import dataclass
from typing import Literal

ChunkMode = Literal['paragraph', 'length']


@dataclass(frozen=True)
class ChunkOptions:
    mode: ChunkMode
    paragraph_count: int = 1
    length: int | None = None
    auto: bool = False


def parse_file_chunk_command(command: str) -> ChunkOptions:  # noqa: WPS231, WPS238
    tokens = shlex.split(command)
    if not tokens:
        raise ValueError('Empty command.')
    cmd = tokens[0]
    if cmd not in ('/filechunk', '/file_chunk'):
        raise ValueError('Not a file chunk command.')

    paragraph_count = 1
    length: int | None = None
    auto = False

    for token in tokens[1:]:
        if token in ('-y', '--yes'):
            auto = True
            continue
        if token.startswith('paragraph='):
            if length is not None:
                raise ValueError('Cannot combine paragraph and len.')
            value = token.split('=', 1)[1]
            paragraph_count = _parse_positive_int(value, 'paragraph')
            continue
        if token.startswith('len='):
            if paragraph_count != 1:
                raise ValueError('Cannot combine paragraph and len.')
            value = token.split('=', 1)[1]
            length = _parse_positive_int(value, 'len')
            continue
        raise ValueError(f'Unknown option: {token}')

    if length is not None:
        return ChunkOptions(mode='length', length=length, auto=auto)
    return ChunkOptions(mode='paragraph', paragraph_count=paragraph_count, auto=auto)


def chunk_text(text: str, options: ChunkOptions) -> list[str]:
    if options.mode == 'length':
        length = options.length or 0
        if length <= 0:
            return []
        chunks: list[str] = []
        for index in range(0, len(text), length):
            chunks.append(text[index : index + length])
        return chunks

    paragraphs = split_paragraphs(text)
    if options.paragraph_count <= 1:
        return paragraphs

    paragraph_chunks: list[str] = []
    for index in range(0, len(paragraphs), options.paragraph_count):
        chunk_parts = paragraphs[index : index + options.paragraph_count]
        chunk = '\n\n'.join(chunk_parts)
        paragraph_chunks.append(chunk)
    return paragraph_chunks


def split_paragraphs(text: str) -> list[str]:
    stripped = text.strip()
    if stripped == '':
        return []
    parts = re.split(r'\n\s*\n', stripped)
    if len(parts) == 1:
        return [line.strip() for line in stripped.splitlines() if line.strip()]
    return [part.strip() for part in parts if part.strip()]


def _parse_positive_int(value: str, name: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise ValueError(f'{name} must be an integer.') from exc
    if number <= 0:
        raise ValueError(f'{name} must be positive.')
    return number
