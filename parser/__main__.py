"""Точка входа парсера: python -m parser <url> [--extractor NAME] [--format FMT].

Примеры:
    python -m parser https://quotes.toscrape.com --extractor quotes
    python -m parser https://example.com/catalog --extractor products --format csv
    python -m parser --demo            # офлайн-демо на локальном HTML
"""

from __future__ import annotations

import argparse
import os
import sys
import time

from .config import load_settings
from .extractor import get_extractor
from . import storage


def run_demo() -> int:
    """Офлайн-демо: разобрать локальный sample.html и показать результат."""
    from bs4 import BeautifulSoup

    demo_path = os.path.join(os.path.dirname(__file__), "..", "demo", "sample.html")
    demo_path = os.path.normpath(demo_path)
    if not os.path.exists(demo_path):
        print(f"[demo] файл не найден: {demo_path}")
        return 1
    with open(demo_path, encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
    extractor = get_extractor("quotes")
    items = extractor.extract(soup, "demo://sample.html")
    print(f"[demo] найдено записей: {len(items)}")
    for item in items[:3]:
        print("  -", item.get("author"), ":", (item.get("text") or "")[:60], "...")
    out = storage.save(items, "json", os.path.join("data", "demo_result"))
    print(f"[demo] результат сохранён: {out}")
    return 0


def run_url(url: str, extractor_name: str, fmt: str, output_path: str) -> int:
    settings = load_settings()
    extractor = get_extractor(extractor_name)

    if settings.mode == "browser":
        from .browser_parser import BrowserParser

        bp = BrowserParser(settings)
        html = bp.fetch_html(url)
        if html is None:
            return 1
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")
    else:
        from .http_client import HttpClient

        client = HttpClient(settings)
        try:
            soup = client.get_soup(url)
        finally:
            client.close()
        if soup is None:
            return 1

    items = extractor.extract(soup, url)
    print(f"[parser] найдено записей: {len(items)}")
    if not items:
        print("[parser] ничего не найдено — проверьте селекторы экстрактора.")
        return 1
    out = storage.save(items, fmt, output_path)
    print(f"[parser] результат сохранён: {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Парсер под ключ — шаблон")
    parser.add_argument("url", nargs="?", help="URL страницы для парсинга")
    parser.add_argument("--extractor", default="quotes", help="имя экстрактора")
    parser.add_argument("--format", default="json", help="формат: json/csv/sqlite")
    parser.add_argument("--output", default="data/result", help="путь к результату")
    parser.add_argument("--demo", action="store_true", help="офлайн-демо")
    args = parser.parse_args(argv)

    if args.demo:
        return run_demo()
    if not args.url:
        parser.print_help()
        return 1
    return run_url(args.url, args.extractor, args.format, args.output)


if __name__ == "__main__":
    raise SystemExit(main())