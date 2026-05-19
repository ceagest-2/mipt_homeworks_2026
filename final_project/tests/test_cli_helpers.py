from __future__ import annotations

from typing import Any, Final, Literal

from final_project.app.cli import (
    _build_chunk_prompt,
    _request_completion,
    _try_parse_file_chunk_command,
)
from final_project.core.message_history import Message
from final_project.llm.optional_openai import OpenAIError

ROLE_KEY: Final[Literal['role']] = 'role'
CONTENT_KEY: Final[Literal['content']] = 'content'
ROLE_USER: Final[Literal['user']] = 'user'
TEXT_HI = 'hi'
RESPONSE_OK = 'ok'


class DummyClient:
    def __init__(self, response: str = RESPONSE_OK, exc: BaseException | None = None) -> None:
        self.response = response
        self.exc = exc

    def chat(self, messages: list[Message], on_token: Any = None) -> str:
        if self.exc is not None:
            raise self.exc
        return self.response


def test_build_chunk_prompt() -> None:
    assert _build_chunk_prompt('', 'chunk') == 'chunk'
    assert _build_chunk_prompt(' prompt ', 'chunk') == 'prompt\n\nchunk'


def test_try_parse_file_chunk_command_valid() -> None:
    options = _try_parse_file_chunk_command('/filechunk paragraph=2')
    assert options is not None
    assert options.paragraph_count == 2


def test_try_parse_file_chunk_command_invalid() -> None:
    options = _try_parse_file_chunk_command('/filechunk foo=1')
    assert options is None


def test_request_completion_success() -> None:
    client = DummyClient(response=RESPONSE_OK)
    messages: list[Message] = [{ROLE_KEY: ROLE_USER, CONTENT_KEY: TEXT_HI}]
    assert _request_completion(client, messages, stream=False) == RESPONSE_OK


def test_request_completion_stream_success() -> None:
    client = DummyClient(response=RESPONSE_OK)
    messages: list[Message] = [{ROLE_KEY: ROLE_USER, CONTENT_KEY: TEXT_HI}]
    assert _request_completion(client, messages, stream=True) == RESPONSE_OK


def test_request_completion_keyboard_interrupt() -> None:
    client = DummyClient(exc=KeyboardInterrupt())
    messages: list[Message] = [{ROLE_KEY: ROLE_USER, CONTENT_KEY: TEXT_HI}]
    assert _request_completion(client, messages, stream=False) is None


def test_request_completion_openai_error() -> None:
    client = DummyClient(exc=OpenAIError('boom'))
    messages: list[Message] = [{ROLE_KEY: ROLE_USER, CONTENT_KEY: TEXT_HI}]
    assert _request_completion(client, messages, stream=False) is None
