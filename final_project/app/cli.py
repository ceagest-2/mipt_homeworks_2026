from __future__ import annotations

from typing import Callable, Protocol

from final_project.core.config import AppConfig, ConfigError, load_config
from final_project.core.message_history import Message, build_messages, trim_history_for_new_message
from final_project.llm.llm_client import LLMClient
from final_project.llm.optional_openai import OpenAIError
from final_project.tools.chunking import ChunkOptions, chunk_text, parse_file_chunk_command
from final_project.tools.file_tools import (
    MAX_FILE_BYTES,
    inject_file_contents,
    read_text_file,
    resolve_file_path,
)

TokenCallback = Callable[[str], None]
QUIT_COMMAND = r'\q'
RESET_COMMAND = '/reset'
INPUT_PROMPT = '> '
NEXT_CHUNK_PROMPT = r'Press Enter for next chunk or \q to exit: '


class ChatClient(Protocol):
    def chat(
        self,
        messages: list[Message],
        on_token: TokenCallback | None = None,
    ) -> str: ...


def run() -> int:  # noqa: C901, WPS210, WPS231
    try:
        config = load_config()
    except ConfigError as exc:
        print(f'Config error: {exc}')
        return 1

    client = LLMClient.from_config(config)
    history: list[Message] = []

    while True:
        user_input = input(INPUT_PROMPT)
        command = user_input.strip()
        if command == '':
            continue
        if command == QUIT_COMMAND:
            print('Bye.')
            return 0
        if command == RESET_COMMAND:
            history.clear()
            clear_screen()
            continue

        options = _try_parse_file_chunk_command(command)
        if options is not None:
            run_file_chunk_mode(options, client, config)
            continue

        prepared_text, errors = inject_file_contents(user_input, MAX_FILE_BYTES)
        for error in errors:
            print(f'Attachment error: {error}')

        user_message: Message = {'role': 'user', 'content': prepared_text}
        trimmed_history, user_message = trim_history_for_new_message(
            history,
            user_message,
            config.limit_message,
            config.limit_chars,
        )
        messages = build_messages(config.system_prompt, [*trimmed_history, user_message])

        response = _request_completion(client, messages, config.stream)
        if response is None:
            continue

        if not config.stream:
            print(response)

        history = trimmed_history
        history.append(user_message)
        history.append({'role': 'assistant', 'content': response})


def run_file_chunk_mode(
    options: ChunkOptions,
    client: LLMClient,
    config: AppConfig,
) -> None:  # noqa: C901, WPS231
    file_input = input('File path: ').strip()
    if file_input == QUIT_COMMAND:
        return
    file_path = resolve_file_path(file_input)
    try:
        text = read_text_file(file_path)
    except OSError:
        print(f'Cannot read file: {file_input}')
        return

    user_prompt = input('User prompt for each chunk: ').strip()
    if user_prompt == QUIT_COMMAND:
        return

    chunks = chunk_text(text, options)
    if not chunks:
        print('No chunks to process.')
        return

    print('Processing chunks...')
    total = len(chunks)
    for index, chunk in enumerate(chunks, start=1):
        combined_prompt = _build_chunk_prompt(user_prompt, chunk)
        messages = build_messages(
            config.system_prompt,
            [{'role': 'user', 'content': combined_prompt}],
        )
        response = _request_completion(client, messages, config.stream)
        if response is None:
            return
        if not config.stream:
            print(response)
        if options.auto:
            continue
        if index == total:
            break
        next_input = input(NEXT_CHUNK_PROMPT)
        if next_input.strip() == QUIT_COMMAND:
            break
    print('File chunking completed.')


def clear_screen() -> None:
    import os

    os.system('cls' if os.name == 'nt' else 'clear')


def _build_chunk_prompt(user_prompt: str, chunk: str) -> str:
    cleaned_prompt = user_prompt.strip()
    if cleaned_prompt == '':
        return chunk
    return f'{cleaned_prompt}\n\n{chunk}'


def _try_parse_file_chunk_command(command: str) -> ChunkOptions | None:
    if not (command.startswith('/filechunk') or command.startswith('/file_chunk')):
        return None
    try:
        return parse_file_chunk_command(command)
    except ValueError as exc:
        print(f'Invalid /filechunk command: {exc}')
        return None


def _request_completion(
    client: ChatClient,
    messages: list[Message],
    stream: bool,
) -> str | None:
    try:
        return _call_client(client, messages, stream)
    except KeyboardInterrupt:
        print('\nRequest cancelled.')
        return None
    except OpenAIError as exc:
        print(f'LLM error: {exc}')
        return None
    except Exception as exc:
        print(f'Unexpected error: {exc}')
        return None


def _call_client(client: ChatClient, messages: list[Message], stream: bool) -> str:
    if stream:
        response = client.chat(messages, on_token=_print_stream_chunk)
        print()
        return response
    return client.chat(messages)


def _print_stream_chunk(text: str) -> None:
    print(text, end='', flush=True)
