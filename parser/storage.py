"""Сохранение результата парсинга: JSON / CSV / SQLite."""

from __future__ import annotations

import csv
import json
import os
import sqlite3
from typing import Any, Dict, List


def save_json(items: List[Dict[str, Any]], path: str) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path + ".json", "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    return path + ".json"


def save_csv(items: List[Dict[str, Any]], path: str) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    out = path + ".csv"
    if not items:
        open(out, "w", encoding="utf-8").close()
        return out
    keys: List[str] = []
    for item in items:
        for k in item:
            if k not in keys:
                keys.append(k)
    with open(out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        writer.writeheader()
        for item in items:
            writer.writerow(
                {k: (v if not isinstance(v, list) else "; ".join(map(str, v))) for k, v in item.items()}
            )
    return out


def save_sqlite(items: List[Dict[str, Any]], path: str) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    db = path + ".sqlite"
    conn = sqlite3.connect(db)
    try:
        cur = conn.cursor()
        cur.execute(
            """CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payload TEXT NOT NULL
            )"""
        )
        cur.executemany(
            "INSERT INTO items (payload) VALUES (?)",
            [(json.dumps(item, ensure_ascii=False),) for item in items],
        )
        conn.commit()
    finally:
        conn.close()
    return db


def save(items: List[Dict[str, Any]], fmt: str, path: str) -> str:
    """Сохранить в указанный формат, вернуть путь к файлу."""
    fmt = (fmt or "json").lower()
    if fmt == "csv":
        return save_csv(items, path)
    if fmt == "sqlite":
        return save_sqlite(items, path)
    return save_json(items, path)