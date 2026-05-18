from __future__ import annotations

from typing import Final, Iterable, Literal, TypedDict

Role = Literal['user', 'assistant', 'system']
ROLE_KEY: Final[Literal['role']] = 'role'
CONTENT_KEY: Final[Literal['content']] = 'content'
SYSTEM_ROLE: Final[Role] = 'system'


class Message(TypedDict):
    role: Role
    content: str


def build_messages(system_prompt: str | None, history: Iterable[Message]) -> list[Message]:
    messages: list[Message] = []
    if system_prompt:
        messages.append({ROLE_KEY: SYSTEM_ROLE, CONTENT_KEY: system_prompt})
    messages.extend(history)
    return messages


def trim_history_for_new_message(
    history: list[Message],
    new_message: Message,
    limit_message: int | None,
    limit_chars: int | None,
) -> tuple[list[Message], Message]:
    trimmed_message: Message = {
        ROLE_KEY: new_message[ROLE_KEY],
        CONTENT_KEY: _truncate_content(new_message[CONTENT_KEY], limit_chars),
    }
    trimmed_history = list(history)

    if limit_message is not None:
        while len(trimmed_history) + 1 > limit_message and trimmed_history:
            trimmed_history.pop(0)

    if limit_chars is not None:
        history_total = sum(len(msg[CONTENT_KEY]) for msg in trimmed_history)
        total = history_total + len(trimmed_message[CONTENT_KEY])
        while trimmed_history and total > limit_chars:
            removed = trimmed_history.pop(0)
            total -= len(removed[CONTENT_KEY])

    return trimmed_history, trimmed_message


def _truncate_content(content: str, limit_chars: int | None) -> str:
    if limit_chars is None or len(content) <= limit_chars:
        return content
    return content[-limit_chars:]
