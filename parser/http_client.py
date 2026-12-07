"""HTTP-клиент для парсинга статических сайтов и API.

requests + BeautifulSoup с ретраями, задержками и браузерным User-Agent.
"""

from __future__ import annotations

import time
from typing import Optional

import requests
from bs4 import BeautifulSoup

from .config import Settings


class HttpClient:
    """Обёртка над requests с вежливыми задержками и повторами."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": settings.user_agent,
                "Accept-Language": "ru,en;q=0.9",
            }
        )

    def get(self, url: str) -> Optional[str]:
        """Получить HTML страницы с ретраями. None при неудаче."""
        last_error: Optional[Exception] = None
        for attempt in range(1, self.settings.retries + 1):
            try:
                resp = self.session.get(url, timeout=self.settings.timeout)
                resp.raise_for_status()
                resp.encoding = resp.apparent_encoding or "utf-8"
                return resp.text
            except requests.RequestException as exc:  # сеть/таймаут/код
                last_error = exc
                if attempt < self.settings.retries:
                    time.sleep(self.settings.delay * attempt)
        if last_error:
            print(f"[http] не удалось загрузить {url}: {last_error}")
        return None

    def get_soup(self, url: str) -> Optional[BeautifulSoup]:
        """Вернуть BeautifulSoup-объект страницы или None."""
        html = self.get(url)
        if html is None:
            return None
        return BeautifulSoup(html, "html.parser")

    def get_json(self, url: str) -> Optional[object]:
        """Получить JSON из API."""
        last_error: Optional[Exception] = None
        for attempt in range(1, self.settings.retries + 1):
            try:
                resp = self.session.get(url, timeout=self.settings.timeout)
                resp.raise_for_status()
                return resp.json()
            except (requests.RequestException, ValueError) as exc:
                last_error = exc
                if attempt < self.settings.retries:
                    time.sleep(self.settings.delay * attempt)
        if last_error:
            print(f"[http] не удалось получить JSON {url}: {last_error}")
        return None

    def close(self) -> None:
        self.session.close()