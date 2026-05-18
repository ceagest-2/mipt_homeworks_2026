from __future__ import annotations

from final_project.message_history import (
    Message,
    _truncate_content,
    build_messages,
    trim_history_for_new_message,
)


def test_build_messages_with_system_prompt() -> None:
    history: list[Message] = [{'role': 'user', 'content': 'Hi'}]
    messages = build_messages('System', history)
    assert messages[0]['role'] == 'system'
    assert messages[0]['content'] == 'System'
    assert messages[1:] == history


def test_trim_history_message_limit() -> None:
    history: list[Message] = [
        {'role': 'user', 'content': 'A'},
        {'role': 'assistant', 'content': 'B'},
    ]
    new_message: Message = {'role': 'user', 'content': 'C'}
    trimmed_history, trimmed_message = trim_history_for_new_message(
        history,
        new_message,
        limit_message=2,
        limit_chars=None,
    )
    assert trimmed_history == [{'role': 'assistant', 'content': 'B'}]
    assert trimmed_message == {'role': 'user', 'content': 'C'}


def test_trim_history_char_limit() -> None:
    history: list[Message] = [
        {'role': 'user', 'content': '1234567'},
        {'role': 'assistant', 'content': 'abc'},
    ]
    new_message: Message = {'role': 'user', 'content': 'zz'}
    trimmed_history, _ = trim_history_for_new_message(
        history,
        new_message,
        limit_message=None,
        limit_chars=10,
    )
    assert trimmed_history == [{'role': 'assistant', 'content': 'abc'}]


def test_truncate_content_left() -> None:
    assert _truncate_content('abcdef', 3) == 'def'
    assert _truncate_content('abc', 3) == 'abc'
