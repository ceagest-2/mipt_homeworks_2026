# Итоговый проект: GigaVibeMiptCode

Консольный чат для OpenAI-совместимых LLM с ограничением контекста, вложениями файлов и
обработкой файла по чанкам.

## Быстрый старт

1) Установите зависимости:

```
pip install -r final_project/requirements.txt
```

2) Создайте config.yaml в рабочей директории (можно в корне репозитория):

```yaml
api_key: your_api_key_here
api_host: http://localhost:11434/v1/
model: gemma3:270m
temperature: 0.7
limit_message: 20
limit_chars: 2000
system_prompt: You are a helpful assistant.
stream: false
```

Если в `api_host` указан локальный Ollama (как в примере выше), модель нужно предварительно скачать:

```
ollama pull gemma3:270m

# проверить, что модель появилась
ollama list
```

Если Ollama-сервис ещё не запущен, запустите его (или просто откройте приложение Ollama):

```
ollama serve
```

3) Запуск:

```
python -m final_project
# or
python final_project/main.py
```

## Переменные окружения

Переменные окружения перекрывают YAML (system_prompt читается только из YAML).

- API_KEY
- API_HOST
- LIMIT_MESSAGE
- LIMIT_CHARS
- TEMPERATURE
- MODEL
- STREAM

## Команды

- \q — выход
- /reset — очистить историю и экран
- /filechunk или /file_chunk — обработка файла по чанкам
	- /filechunk paragraph=3
	- /filechunk len=150
	- /filechunk paragraph=3 -y

## Вложения файлов

Используйте @::path:: в сообщении. Размер каждого файла — не более 5 МБ. Содержимое
добавляется к тексту сообщения.

## Примечания

- config.yaml игнорируется git.
- Укажите limit_message, limit_chars или оба параметра для обрезки контекста.

## Тесты и покрытие

```
py -m pytest final_project/tests --cov=final_project --cov-report html:final_project/htmlcov
```

Отчёт с покрытием: final_project/htmlcov/index.html