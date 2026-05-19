from __future__ import annotations

import importlib
from typing import Any

OpenAIRuntime: Any | None = None
OpenAIError: type[Exception] = Exception
ChatCompletionMessageParam: Any = Any
OpenAIClient = Any


def _optional_import(module_name: str) -> Any | None:
    try:
        return importlib.import_module(module_name)
    except ModuleNotFoundError:
        return None


openai_module = _optional_import('openai')
if openai_module is not None:
    OpenAIRuntime = getattr(openai_module, 'OpenAI', None)
    OpenAIError = getattr(openai_module, 'OpenAIError', Exception)
    chat_types = _optional_import('openai.types.chat')
    if chat_types is not None:
        ChatCompletionMessageParam = getattr(chat_types, 'ChatCompletionMessageParam', Any)

__all__ = [
    'OpenAIRuntime',
    'OpenAIError',
    'OpenAIClient',
    'ChatCompletionMessageParam',
]
