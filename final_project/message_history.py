from __future__ import annotations

from typing import Iterable, Literal, TypedDict

Role = Literal['user', 'assistant', 'system']


class Message(TypedDict):
    role: Role
    content: str


def build_messages(system_prompt: str | None, history: Iterable[Message]) -> list[Message]:
    messages: list[Message] = []
    if system_prompt:
        messages.append({'role': 'system', 'content': system_prompt})
    messages.extend(history)
    return messages


def trim_history_for_new_message(
    history: list[Message],
    new_message: Message,
    limit_message: int | None,
    limit_chars: int | None,
) -> tuple[list[Message], Message]:
    trimmed_message: Message = {
        'role': new_message['role'],
        'content': _truncate_content(new_message['content'], limit_chars),
    }
    trimmed_history = list(history)

    if limit_message is not None:
        while len(trimmed_history) + 1 > limit_message and trimmed_history:
            trimmed_history.pop(0)

    if limit_chars is not None:
        history_total = sum(len(msg['content']) for msg in trimmed_history)
        total = history_total + len(trimmed_message['content'])
        while trimmed_history and total > limit_chars:
            removed = trimmed_history.pop(0)
            total -= len(removed['content'])

    return trimmed_history, trimmed_message


def _truncate_content(content: str, limit_chars: int | None) -> str:
    if limit_chars is None or len(content) <= limit_chars:
        return content
    return content[-limit_chars:]
