"""Acceso directo a la base SQLite de pruebas para preparar datos y verificar persistencia."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path


class InventoryDB:
    def __init__(self, db_path: Path | str):
        self.db_path = str(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def insert_product(self, *, name: str, sku: str, category: str, quantity: int,
                       price_cents: int, description: str = "") -> int:
        with closing(self._connect()) as conn, conn:
            cursor = conn.execute(
                "INSERT INTO products (name, sku, category, quantity, price_cents, description) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (name, sku, category, quantity, price_cents, description),
            )
            return cursor.lastrowid

    def get_by_sku(self, sku: str) -> dict | None:
        with closing(self._connect()) as conn:
            row = conn.execute("SELECT * FROM products WHERE sku = ?", (sku,)).fetchone()
            return dict(row) if row else None

    def get_by_id(self, product_id: int) -> dict | None:
        with closing(self._connect()) as conn:
            row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            return dict(row) if row else None

    def count(self) -> int:
        with closing(self._connect()) as conn:
            return conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]

    def delete_by_sku(self, sku: str) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute("DELETE FROM products WHERE sku = ?", (sku,))

    def delete_all(self) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute("DELETE FROM products")
