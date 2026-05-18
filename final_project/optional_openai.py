from __future__ import annotations

import importlib
from typing import Any

OpenAIRuntime: Any | None = None
OpenAIError: type[Exception] = Exception
ChatCompletionMessageParam: Any = Any
OpenAIClient = Any

try:
    openai_module = importlib.import_module('openai')
    OpenAIRuntime = getattr(openai_module, 'OpenAI', None)
    OpenAIError = getattr(openai_module, 'OpenAIError', Exception)
    chat_types: Any | None
    try:
        chat_types = importlib.import_module('openai.types.chat')
    except ModuleNotFoundError:
        chat_types = None
    if chat_types is not None:
        ChatCompletionMessageParam = getattr(chat_types, 'ChatCompletionMessageParam', Any)
except ModuleNotFoundError:
    OpenAIRuntime = None

__all__ = [
    'OpenAIRuntime',
    'OpenAIError',
    'OpenAIClient',
    'ChatCompletionMessageParam',
]
