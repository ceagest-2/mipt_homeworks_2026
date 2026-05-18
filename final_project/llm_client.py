from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, cast

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

from .config import AppConfig
from .message_history import Message

TokenCallback = Callable[[str], None]


@dataclass(frozen=True)
class LLMClient:
    _client: OpenAI
    model: str
    temperature: float
    stream: bool

    @classmethod
    def from_config(cls, config: AppConfig) -> 'LLMClient':
        client = OpenAI(api_key=config.api_key, base_url=config.api_host)
        return cls(client, config.model, config.temperature, config.stream)

    def chat(self, messages: list[Message], on_token: TokenCallback | None = None) -> str:
        chat_messages = cast(list[ChatCompletionMessageParam], messages)
        if self.stream:
            stream = self._client.chat.completions.create(
                model=self.model,
                messages=chat_messages,
                temperature=self.temperature,
                stream=True,
            )
            parts: list[str] = []
            for event in stream:
                delta = event.choices[0].delta
                content = delta.content if delta is not None else None
                if content:
                    parts.append(content)
                    if on_token is not None:
                        on_token(content)
            return ''.join(parts)

        response = self._client.chat.completions.create(
            model=self.model,
            messages=chat_messages,
            temperature=self.temperature,
        )
        content = response.choices[0].message.content
        return content or ''
