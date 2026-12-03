"""Reglas de validación de productos (lado servidor)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

NAME_MAX_LENGTH = 100
DESCRIPTION_MAX_LENGTH = 500
MAX_QUANTITY = 1_000_000
MAX_PRICE = Decimal("10000000")
SKU_PATTERN = re.compile(r"^[A-Z0-9-]{3,20}$")

CATEGORIES = (
    "Electrónica",
    "Redes",
    "Accesorios",
    "Almacenamiento",
    "Oficina",
    "Otros",
)


@dataclass
class ProductForm:
    """Datos de formulario normalizados + errores por campo."""

    name: str = ""
    sku: str = ""
    category: str = CATEGORIES[0]
    quantity: str = ""
    price: str = ""
    description: str = ""
    errors: dict[str, str] = field(default_factory=dict)
    quantity_value: int | None = None
    price_cents: int | None = None

    @classmethod
    def from_request(cls, form) -> "ProductForm":
        return cls(
            name=form.get("name", "").strip(),
            sku=form.get("sku", "").strip().upper(),
            category=form.get("category", "").strip(),
            quantity=form.get("quantity", "").strip(),
            price=form.get("price", "").strip().replace(",", ""),
            description=form.get("description", "").strip(),
        )

    @classmethod
    def from_row(cls, row) -> "ProductForm":
        return cls(
            name=row["name"],
            sku=row["sku"],
            category=row["category"],
            quantity=str(row["quantity"]),
            price=f"{row['price_cents'] / 100:.2f}",
            description=row["description"],
        )

    @property
    def is_valid(self) -> bool:
        return not self.errors

    def validate(self) -> bool:
        self.errors.clear()

        # Nombre: obligatorio, máximo 100 caracteres
        if not self.name:
            self.errors["name"] = "El nombre del producto es obligatorio."
        elif len(self.name) > NAME_MAX_LENGTH:
            self.errors["name"] = f"El nombre no puede exceder {NAME_MAX_LENGTH} caracteres."

        # SKU: obligatorio, formato controlado
        if not self.sku:
            self.errors["sku"] = "El SKU es obligatorio."
        elif not SKU_PATTERN.match(self.sku):
            self.errors["sku"] = "El SKU debe tener de 3 a 20 caracteres: letras, números o guiones."

        if self.category not in CATEGORIES:
            self.errors["category"] = "Selecciona una categoría válida."

        # Cantidad: entero >= 0
        if self.quantity == "":
            self.errors["quantity"] = "La cantidad es obligatoria."
        else:
            try:
                qty = int(self.quantity)
                if qty < 0 or qty > MAX_QUANTITY:
                    raise ValueError
                self.quantity_value = qty
            except ValueError:
                self.errors["quantity"] = f"La cantidad debe ser un número entero entre 0 y {MAX_QUANTITY:,}."

        # Precio: decimal >= 0 con hasta 2 decimales
        if self.price == "":
            self.errors["price"] = "El precio es obligatorio."
        else:
            try:
                price = Decimal(self.price)
                if not price.is_finite() or price < 0 or price > MAX_PRICE:
                    raise InvalidOperation
                if price.as_tuple().exponent < -2:
                    self.errors["price"] = "El precio admite como máximo 2 decimales."
                else:
                    self.price_cents = int((price * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
            except InvalidOperation:
                self.errors["price"] = "El precio debe ser un número entre 0 y 10,000,000."

        if len(self.description) > DESCRIPTION_MAX_LENGTH:
            self.errors["description"] = f"La descripción no puede exceder {DESCRIPTION_MAX_LENGTH} caracteres."

        return self.is_valid
