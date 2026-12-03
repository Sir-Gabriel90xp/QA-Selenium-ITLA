"""StockPilot – Inventory Management & QA Automation.

Fábrica de la aplicación Flask.
"""
from __future__ import annotations

import os
import secrets
from pathlib import Path

from flask import Flask, redirect, render_template, url_for

from . import db
from .auth import bp as auth_bp
from .products import bp as products_bp
from .security import init_csrf

BASE_DIR = Path(__file__).resolve().parent.parent


def create_app(test_config: dict | None = None) -> Flask:
    """Crea y configura una instancia de la aplicación."""
    app = Flask(__name__, instance_path=str(BASE_DIR / "instance"))

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("STOCKPILOT_SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.environ.get(
            "STOCKPILOT_DATABASE", str(Path(app.instance_path) / "stockpilot.db")
        ),
        SEED_SAMPLE_DATA=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        LOW_STOCK_THRESHOLD=5,
    )

    if test_config:
        app.config.update(test_config)

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    init_csrf(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)

    @app.route("/")
    def index():
        return redirect(url_for("products.dashboard"))

    @app.context_processor
    def inject_globals():
        return {
            "APP_NAME": "StockPilot",
            "STUDENT_NAME": "Daury Gabriel Robles Mejía",
            "STUDENT_ID": "2023-2025",
        }

    error_titles = {
        400: ("Solicitud inválida", "La solicitud no pudo procesarse."),
        404: ("Página no encontrada", "La página que buscas no existe."),
        500: ("Error interno", "Ocurrió un error inesperado. Intenta nuevamente."),
    }

    def handle_error(error):
        code = getattr(error, "code", 500) or 500
        title, default_msg = error_titles.get(code, error_titles[500])
        message = getattr(error, "description", None) if code == 400 else default_msg
        return render_template("error.html", code=code, title=title, message=message), code

    for status_code in error_titles:
        app.register_error_handler(status_code, handle_error)

    @app.template_filter("money")
    def money_filter(cents: int) -> str:
        return f"RD$ {cents / 100:,.2f}"

    with app.app_context():
        db.init_db(seed_samples=app.config["SEED_SAMPLE_DATA"])

    return app
