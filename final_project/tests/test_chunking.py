from __future__ import annotations

import pytest
from final_project.tools.chunking import (
    ChunkOptions,
    chunk_text,
    parse_file_chunk_command,
    split_paragraphs,
)


def test_parse_file_chunk_default() -> None:
    options = parse_file_chunk_command('/filechunk')
    assert options.mode == 'paragraph'
    assert options.paragraph_count == 1
    assert options.auto is False


def test_parse_file_chunk_len() -> None:
    options = parse_file_chunk_command('/filechunk len=10 -y')
    assert options.mode == 'length'
    assert options.length == 10
    assert options.auto is True


def test_parse_file_chunk_invalid() -> None:
    with pytest.raises(ValueError):
        parse_file_chunk_command('/filechunk len=0')


def test_chunk_text_paragraph() -> None:
    text = 'one\n\ntwo\n\nthree'
    options = ChunkOptions(mode='paragraph', paragraph_count=2)
    chunks = chunk_text(text, options)
    assert chunks == ['one\n\ntwo', 'three']


def test_chunk_text_length() -> None:
    options = ChunkOptions(mode='length', length=2)
    chunks = chunk_text('abcdef', options)
    assert chunks == ['ab', 'cd', 'ef']


def test_split_paragraphs_lines() -> None:
    text = 'a\n\nb\n\n'
    assert split_paragraphs(text) == ['a', 'b']

    text_single = 'a\nb\n'
    assert split_paragraphs(text_single) == ['a', 'b']
