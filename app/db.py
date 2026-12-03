"""Acceso a datos SQLite: conexión, esquema y datos iniciales."""
from __future__ import annotations

import sqlite3

import click
from flask import Flask, current_app, g
from werkzeug.security import generate_password_hash

# Credenciales de demostración (documentadas en README.md)
DEMO_USERS = (
    {"username": "admin", "password": "Admin123!", "full_name": "Administrador Demo"},
    {"username": "qa.tester", "password": "Tester123!", "full_name": "QA Tester Demo"},
)

SAMPLE_PRODUCTS = (
    ("Laptop Lenovo ThinkPad E14", "LAP-E14-001", "Electrónica", 12, 6_850_000, "Intel Core i5, 16 GB RAM, SSD 512 GB."),
    ("Monitor Dell 24\" P2422H", "MON-P24-002", "Electrónica", 8, 1_420_000, "Monitor IPS Full HD para oficina."),
    ("Router TP-Link Archer AX55", "NET-AX55-003", "Redes", 4, 595_000, "Router Wi-Fi 6 de doble banda."),
    ("Switch Cisco CBS110 16 puertos", "NET-CBS16-004", "Redes", 3, 980_000, "Switch no administrable Gigabit."),
    ("Teclado Logitech MX Keys", "ACC-MXK-005", "Accesorios", 15, 640_000, "Teclado inalámbrico retroiluminado."),
    ("Mouse Logitech M720", "ACC-M720-006", "Accesorios", 22, 245_000, "Mouse inalámbrico multidispositivo."),
    ("Disco SSD Samsung 1 TB", "STO-SSD1T-007", "Almacenamiento", 2, 520_000, "SSD NVMe M.2 serie 980."),
    ("Resma papel bond 8.5x11", "OFI-RES-008", "Oficina", 40, 35_000, "Paquete de 500 hojas."),
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    full_name     TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL CHECK (length(name) BETWEEN 1 AND 100),
    sku         TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    category    TEXT    NOT NULL,
    quantity    INTEGER NOT NULL CHECK (quantity >= 0),
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    description TEXT    NOT NULL DEFAULT '',
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS app_meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_exc: BaseException | None = None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db(seed_samples: bool = True) -> None:
    """Crea el esquema y carga usuarios demo (idempotente)."""
    conn = get_db()
    conn.executescript(SCHEMA)

    for user in DEMO_USERS:
        conn.execute(
            "INSERT OR IGNORE INTO users (username, password_hash, full_name) VALUES (?, ?, ?)",
            (user["username"], generate_password_hash(user["password"]), user["full_name"]),
        )

    already_seeded = conn.execute(
        "SELECT 1 FROM app_meta WHERE key = 'samples_seeded'"
    ).fetchone()
    if seed_samples and not already_seeded:
        conn.executemany(
            "INSERT OR IGNORE INTO products (name, sku, category, quantity, price_cents, description) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            SAMPLE_PRODUCTS,
        )
        conn.execute("INSERT INTO app_meta (key, value) VALUES ('samples_seeded', '1')")
    conn.commit()


def reset_db(seed_samples: bool = True) -> None:
    conn = get_db()
    conn.executescript(
        "DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS users; DROP TABLE IF EXISTS app_meta;"
    )
    conn.commit()
    init_db(seed_samples=seed_samples)


@click.command("reset-db")
@click.option("--empty", is_flag=True, help="No cargar productos de ejemplo.")
def reset_db_command(empty: bool) -> None:
    """Elimina y recrea la base de datos."""
    reset_db(seed_samples=not empty)
    click.echo("Base de datos reiniciada.")


def init_app(app: Flask) -> None:
    app.teardown_appcontext(close_db)
    app.cli.add_command(reset_db_command)
