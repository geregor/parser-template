"""Экстракторы — логика извлечения данных из страницы.

Базовый класс BaseExtractor задаёт контракт. Примеры показывают,
как писать свои парсеры под конкретный сайт (товары/цены/каталог).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup


class BaseExtractor(ABC):
    """Контракт экстрактора: принять HTML, вернуть список словарей."""

    @abstractmethod
    def extract(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Вернуть список записей (dict) с найденными данными."""


class ProductsExtractor(BaseExtractor):
    """Пример: извлечение карточек товара (название, цена, ссылка).

    Это заготовка-пример структуры — под конкретный сайт селекторы
    нужно заменить на реальные (через DevTools → Elements).
    """

    def extract(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        # Пример типичной разметки каталога. Замените селекторы под свой сайт.
        for card in soup.select("[class*=product], [class*=card], article"):
            title_el = card.select_one(
                "[class*=title], [class*=name], h2, h3, a[title]"
            )
            price_el = card.select_one("[class*=price], [class*=cost]")
            link_el = card.select_one("a[href]")
            title = title_el.get_text(strip=True) if title_el else ""
            price = price_el.get_text(strip=True) if price_el else ""
            link = ""
            if link_el and link_el.get("href"):
                href = link_el["href"]
                if href.startswith("http"):
                    link = href
                elif url:
                    from urllib.parse import urljoin

                    link = urljoin(url, href)
            if title or price:
                items.append(
                    {"title": title, "price": price, "url": link, "source": url}
                )
        return items


class QuotesExtractor(BaseExtractor):
    """Пример: парсер цитат с quotes.toscrape.com (учебный сайт).

    Рабочий пример — используется в демо и тестах.
    """

    def extract(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        for quote in soup.select("div.quote"):
            text_el = quote.select_one(".text")
            author_el = quote.select_one(".author")
            tags_el = quote.select(".tag")
            items.append(
                {
                    "text": text_el.get_text(strip=True) if text_el else "",
                    "author": author_el.get_text(strip=True) if author_el else "",
                    "tags": [t.get_text(strip=True) for t in tags_el],
                    "source": url,
                }
            )
        return items


def get_extractor(name: str) -> BaseExtractor:
    """Фабрика экстракторов по имени."""
    registry = {
        "products": ProductsExtractor,
        "quotes": QuotesExtractor,
    }
    cls = registry.get(name)
    if cls is None:
        raise ValueError(
            f"Неизвестный экстрактор: {name}. Доступны: {', '.join(registry)}"
        )
    return cls()