"""Dashboard de inventario y CRUD de productos."""
from __future__ import annotations

import sqlite3

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from .db import get_db
from .security import login_required
from .validators import CATEGORIES, DESCRIPTION_MAX_LENGTH, NAME_MAX_LENGTH, ProductForm

bp = Blueprint("products", __name__)


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _get_product_or_none(product_id: int):
    return get_db().execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()


def _render_form(form: ProductForm, mode: str, product=None, status: int = 200):
    return (
        render_template(
            "product_form.html",
            form=form,
            mode=mode,
            product=product,
            categories=CATEGORIES,
            name_max=NAME_MAX_LENGTH,
            description_max=DESCRIPTION_MAX_LENGTH,
        ),
        status,
    )


@bp.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    query = request.args.get("q", "").strip()
    low_stock = current_app.config["LOW_STOCK_THRESHOLD"]

    stats = db.execute(
        """
        SELECT COUNT(*)                                   AS total_products,
               COALESCE(SUM(quantity), 0)                 AS total_units,
               COALESCE(SUM(quantity * price_cents), 0)   AS inventory_value,
               COALESCE(SUM(CASE WHEN quantity <= ? THEN 1 ELSE 0 END), 0) AS low_stock
        FROM products
        """,
        (low_stock,),
    ).fetchone()

    if query:
        pattern = f"%{_escape_like(query)}%"
        products = db.execute(
            """
            SELECT * FROM products
            WHERE name LIKE ? ESCAPE '\\' OR sku LIKE ? ESCAPE '\\' OR category LIKE ? ESCAPE '\\'
            ORDER BY updated_at DESC, id DESC
            """,
            (pattern, pattern, pattern),
        ).fetchall()
    else:
        products = db.execute("SELECT * FROM products ORDER BY updated_at DESC, id DESC").fetchall()

    return render_template(
        "dashboard.html",
        stats=stats,
        products=products,
        query=query,
        searched="q" in request.args,
        low_stock_threshold=low_stock,
        highlight=request.args.get("highlight", type=int),
    )


@bp.route("/products/new", methods=("GET", "POST"))
@login_required
def create_product():
    if request.method == "GET":
        return _render_form(ProductForm(), mode="create")

    form = ProductForm.from_request(request.form)
    if form.validate():
        db = get_db()
        try:
            cursor = db.execute(
                "INSERT INTO products (name, sku, category, quantity, price_cents, description) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (form.name, form.sku, form.category, form.quantity_value, form.price_cents, form.description),
            )
            db.commit()
        except sqlite3.IntegrityError:
            form.errors["sku"] = "Ya existe un producto con este SKU."
        else:
            flash(f"Producto «{form.name}» creado correctamente.", "success")
            return redirect(url_for("products.dashboard", highlight=cursor.lastrowid))

    flash("No se pudo guardar el producto. Corrige los campos marcados.", "error")
    return _render_form(form, mode="create", status=400)


@bp.route("/products/<int:product_id>/edit", methods=("GET", "POST"))
@login_required
def edit_product(product_id: int):
    product = _get_product_or_none(product_id)
    if product is None:
        flash("El producto solicitado no existe.", "error")
        return redirect(url_for("products.dashboard"))

    if request.method == "GET":
        return _render_form(ProductForm.from_row(product), mode="edit", product=product)

    form = ProductForm.from_request(request.form)
    if form.validate():
        db = get_db()
        try:
            db.execute(
                """
                UPDATE products
                SET name = ?, sku = ?, category = ?, quantity = ?, price_cents = ?, description = ?,
                    updated_at = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (form.name, form.sku, form.category, form.quantity_value, form.price_cents,
                 form.description, product_id),
            )
            db.commit()
        except sqlite3.IntegrityError:
            form.errors["sku"] = "Ya existe un producto con este SKU."
        else:
            flash(f"Producto «{form.name}» actualizado correctamente.", "success")
            return redirect(url_for("products.dashboard", highlight=product_id))

    flash("No se pudo actualizar el producto. Corrige los campos marcados.", "error")
    return _render_form(form, mode="edit", product=product, status=400)


@bp.route("/products/<int:product_id>/delete", methods=("POST",))
@login_required
def delete_product(product_id: int):
    product = _get_product_or_none(product_id)
    if product is None:
        flash("El producto ya no existe o fue eliminado previamente.", "error")
        return redirect(url_for("products.dashboard"))

    db = get_db()
    db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    db.commit()
    flash(f"Producto «{product['name']}» eliminado correctamente.", "success")
    return redirect(url_for("products.dashboard"))
