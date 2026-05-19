from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, cast

from final_project.core.config import AppConfig
from final_project.core.message_history import Message
from final_project.llm.optional_openai import (
    ChatCompletionMessageParam,
    OpenAIClient,
    OpenAIRuntime,
)

TokenCallback = Callable[[str], None]


@dataclass(frozen=True)
class LLMClient:
    _client: OpenAIClient
    model: str
    temperature: float
    stream: bool

    @classmethod
    def from_config(cls, config: AppConfig) -> 'LLMClient':
        if OpenAIRuntime is None:
            raise RuntimeError('openai package is required to use LLMClient.')
        client = OpenAIRuntime(api_key=config.api_key, base_url=config.api_host)
        return cls(client, config.model, config.temperature, config.stream)

    def chat(self, messages: list[Message], on_token: TokenCallback | None = None) -> str:
        chat_messages = cast(list[ChatCompletionMessageParam], messages)
        if self.stream:
            return self._stream_response(chat_messages, on_token)
        return self._complete_response(chat_messages)

    def _complete_response(self, chat_messages: list[ChatCompletionMessageParam]) -> str:
        response = self._client.chat.completions.create(
            model=self.model,
            messages=chat_messages,
            temperature=self.temperature,
        )
        content = response.choices[0].message.content
        return content or ''

    def _stream_response(
        self,
        chat_messages: list[ChatCompletionMessageParam],
        on_token: TokenCallback | None,
    ) -> str:
        stream = self._client.chat.completions.create(
            model=self.model,
            messages=chat_messages,
            temperature=self.temperature,
            stream=True,
        )
        parts: list[str] = []
        for event in stream:
            delta = event.choices[0].delta
            content = delta.content if delta else None
            if not content:
                continue
            parts.append(content)
            if on_token is not None:
                on_token(content)
        return ''.join(parts)
