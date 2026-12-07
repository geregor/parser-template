# Парсер под ключ

Готовый шаблон парсера для фриланс-заказов на выгрузку и парсинг данных:
товары, цены, каталоги, контактные данные, мониторинг сайтов.

Два режима извлечения на выбор:

- **HTTP** (`requests` + `BeautifulSoup`) — для статических сайтов и API, быстро и легко;
- **Browser** (`Playwright`) — для сайтов с JS-рендерингом, где данные подгружаются скриптами.

Результат сохраняется в **JSON**, **CSV** или **SQLite** — на выбор.

## Что даёт заказчику

- Рабочую основу парсера, которую можно адаптировать под любой сайт за минуты;
- Понятную структуру: отдельно загрузка (`http_client` / `browser_parser`), отдельно извлечение (`extractor`), отдельно сохранение (`storage`);
- Готовый пример экстрактора (`quotes`) и заготовку под каталог товаров (`products`);
- Демо без сети, чтобы проверить, что всё работает;
- Docker для запуска одним командами.

## Стек

- Python 3.12
- requests, beautifulsoup4, python-dotenv
- playwright (опционально, для JS-сайтов)
- Docker / docker-compose

## Быстрый старт

### Локально

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

# Демо без сети (проверка, что всё работает):
python -m parser --demo

# Реальный парсинг:
python -m parser https://quotes.toscrape.com --extractor quotes --format csv
```

### Docker

```bash
cp .env.example .env
docker compose up --build
```

## Как адаптировать под свой сайт

1. Откройте нужный сайт в браузере → DevTools (F12) → вкладка Elements.
2. Найдите селекторы карточек (класс/атрибут) для названия, цены, ссылки.
3. Замените селекторы в `parser/extractor.py` (класс `ProductsExtractor` — заготовка).
4. Запустите и проверьте результат.

Если сайт рендерит данные скриптами (в HTML пусто, а на странице видно) —
переключите `PARSER_MODE=browser` и установите Playwright:

```bash
pip install playwright && playwright install chromium
```

## Структура

```
parser/
  __main__.py        # точка входа CLI
  config.py          # настройки из .env
  http_client.py     # загрузка страниц (requests + ретраи)
  browser_parser.py  # загрузка через Playwright (JS-сайты)
  extractor.py       # логика извлечения (примеры)
  storage.py         # сохранение в JSON/CSV/SQLite
demo/
  sample.html        # демо-страница для офлайн-проверки
requirements.txt
Dockerfile
docker-compose.yml
.env.example
```

## Лицензия

MIT — используйте свободно, в том числе в коммерческих проектах.