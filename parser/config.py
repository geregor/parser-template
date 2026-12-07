"""Конфигурация парсера.

Настройки читаются из переменных окружения (или файла .env).
Никаких секретов в репозитории — только .env.example.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


@dataclass
class Settings:
    """Настройки запуска парсера."""

    # Режим извлечения: "http" (requests+bs4) или "browser" (playwright).
    mode: str = field(default_factory=lambda: _env("PARSER_MODE", "http"))

    # Задержка между запросами (сек), чтобы не нагружать сайт.
    delay: float = field(default_factory=lambda: float(_env("PARSER_DELAY", "1.0")))

    # Таймаут ответа (сек).
    timeout: int = field(default_factory=lambda: _env_int("PARSER_TIMEOUT", 20))

    # Количество повторов при сетевых ошибках.
    retries: int = field(default_factory=lambda: _env_int("PARSER_RETRIES", 3))

    # User-Agent (по умолчанию — обычный браузерный).
    user_agent: str = field(
        default_factory=lambda: _env(
            "PARSER_USER_AGENT",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/125.0 Safari/537.36",
        )
    )

    # Формат сохранения результата: json / csv / sqlite.
    output_format: str = field(default_factory=lambda: _env("PARSER_OUTPUT", "json"))

    # Путь к файлу/БД для результата.
    output_path: str = field(default_factory=lambda: _env("PARSER_OUTPUT_PATH", "data/result"))

    # Количество страниц для пагинации (0 — только первая).
    max_pages: int = field(default_factory=lambda: _env_int("PARSER_MAX_PAGES", 1))


def load_settings() -> Settings:
    """Загрузить .env (если есть) и вернуть настройки."""
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass
    return Settings()