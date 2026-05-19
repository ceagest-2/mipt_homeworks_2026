from __future__ import annotations

from typing import Final, Literal

from final_project.core.message_history import (
    Message,
    _truncate_content,
    build_messages,
    trim_history_for_new_message,
)

ROLE_KEY: Final[Literal['role']] = 'role'
CONTENT_KEY: Final[Literal['content']] = 'content'
ROLE_USER: Final[Literal['user']] = 'user'
ROLE_ASSISTANT: Final[Literal['assistant']] = 'assistant'
TEXT_ABC = 'abc'


def test_build_messages_with_system_prompt() -> None:
    history: list[Message] = [{ROLE_KEY: ROLE_USER, CONTENT_KEY: 'Hi'}]
    messages = build_messages('System', history)
    assert messages[0][ROLE_KEY] == 'system'
    assert messages[0][CONTENT_KEY] == 'System'
    assert messages[1:] == history


def test_trim_history_message_limit() -> None:
    history: list[Message] = [
        {ROLE_KEY: ROLE_USER, CONTENT_KEY: 'A'},
        {ROLE_KEY: ROLE_ASSISTANT, CONTENT_KEY: 'B'},
    ]
    new_message: Message = {ROLE_KEY: ROLE_USER, CONTENT_KEY: 'C'}
    trimmed_history, trimmed_message = trim_history_for_new_message(
        history,
        new_message,
        limit_message=2,
        limit_chars=None,
    )
    assert trimmed_history == [{ROLE_KEY: ROLE_ASSISTANT, CONTENT_KEY: 'B'}]
    assert trimmed_message == {ROLE_KEY: ROLE_USER, CONTENT_KEY: 'C'}


def test_trim_history_char_limit() -> None:
    history: list[Message] = [
        {ROLE_KEY: ROLE_USER, CONTENT_KEY: '1234567'},
        {ROLE_KEY: ROLE_ASSISTANT, CONTENT_KEY: TEXT_ABC},
    ]
    new_message: Message = {ROLE_KEY: ROLE_USER, CONTENT_KEY: 'zz'}
    trimmed_history, _ = trim_history_for_new_message(
        history,
        new_message,
        limit_message=None,
        limit_chars=10,
    )
    assert trimmed_history == [{ROLE_KEY: ROLE_ASSISTANT, CONTENT_KEY: TEXT_ABC}]


def test_truncate_content_left() -> None:
    assert _truncate_content('abcdef', 3) == 'def'
    assert _truncate_content('abc', 3) == 'abc'
