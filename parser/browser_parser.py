"""Парсер для сайтов с JS-рендерингом через Playwright.

Использует, когда обычный HTTP-запрос не отдаёт данные (контент
подгружается скриптами). Требует установки браузера:
    playwright install chromium
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .config import Settings


class BrowserParser:
    """Загрузка страниц в headless-браузере и извлечение HTML/данных."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def fetch_html(self, url: str, wait_selector: Optional[str] = None) -> Optional[str]:
        """Открыть страницу в браузере, дождаться селектора, вернуть HTML."""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            print(
                "[browser] Playwright не установлен. Выполните:\n"
                "    pip install playwright && playwright install chromium"
            )
            return None

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page(user_agent=self.settings.user_agent)
                page.goto(url, timeout=self.settings.timeout * 1000)
                if wait_selector:
                    page.wait_for_selector(wait_selector, timeout=self.settings.timeout * 1000)
                else:
                    page.wait_for_load_state("networkidle")
                return page.content()
            finally:
                browser.close()

    def extract_texts(self, url: str, selector: str) -> List[Dict[str, Any]]:
        """Извлечь тексты всех элементов по CSS-селектору."""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            print("[browser] Playwright не установлен.")
            return []

        results: List[Dict[str, Any]] = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page(user_agent=self.settings.user_agent)
                page.goto(url, timeout=self.settings.timeout * 1000)
                page.wait_for_selector(selector, timeout=self.settings.timeout * 1000)
                elements = page.query_selector_all(selector)
                for el in elements:
                    results.append({"text": el.inner_text(), "source": url})
            finally:
                browser.close()
        return results