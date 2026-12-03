"""Rutas de inicio y cierre de sesión."""
from __future__ import annotations

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from .db import get_db
from .security import get_csrf_token, is_safe_next

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=("GET", "POST"))
def login():
    if g.get("user") is not None:
        return redirect(url_for("products.dashboard"))

    username = ""
    error = None
    status = 200

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username and not password:
            error = "El usuario y la contraseña son obligatorios."
        elif not username:
            error = "El usuario es obligatorio."
        elif not password:
            error = "La contraseña es obligatoria."
        else:
            user = get_db().execute(
                "SELECT id, password_hash FROM users WHERE username = ?", (username,)
            ).fetchone()
            if user is None or not check_password_hash(user["password_hash"], password):
                error = "Usuario o contraseña incorrectos."
            else:
                next_url = request.args.get("next")
                session.clear()
                session["user_id"] = user["id"]
                get_csrf_token()
                flash("Bienvenido a StockPilot.", "success")
                return redirect(next_url if is_safe_next(next_url) else url_for("products.dashboard"))

        status = 400 if error else 200

    return render_template("login.html", error=error, username=username), status


@bp.route("/logout", methods=("POST",))
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("auth.login"))
