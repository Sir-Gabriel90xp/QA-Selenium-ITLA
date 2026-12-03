"""Generación de datos de prueba únicos e independientes por ejecución."""
from __future__ import annotations

import uuid
from dataclasses import asdict, dataclass

NAME_MAX_LENGTH = 100


def unique_token(length: int = 8) -> str:
    return uuid.uuid4().hex[:length].upper()


def name_of_length(length: int, prefix: str = "Producto limite") -> str:
    """Devuelve un nombre único de exactamente `length` caracteres."""
    base = f"{prefix} {unique_token()} "
    if len(base) >= length:
        return base[:length]
    return base + "X" * (length - len(base))


def format_money(price_cents: int) -> str:
    """Mismo formato que la aplicación: RD$ 1,234.50"""
    return f"RD$ {price_cents / 100:,.2f}"


@dataclass
class ProductData:
    name: str
    sku: str
    category: str = "Electrónica"
    quantity: int = 10
    price_cents: int = 125_050
    description: str = "Producto generado por la suite automatizada."

    @property
    def price_text(self) -> str:
        """Valor que se escribe en el campo Precio del formulario."""
        return f"{self.price_cents / 100:.2f}"

    @property
    def price_display(self) -> str:
        return format_money(self.price_cents)

    def as_form(self) -> dict[str, str]:
        return {
            "name": self.name,
            "sku": self.sku,
            "category": self.category,
            "quantity": str(self.quantity),
            "price": self.price_text,
            "description": self.description,
        }

    def as_db(self) -> dict:
        return asdict(self)


def build_product(prefix: str = "Producto QA", **overrides) -> ProductData:
    token = unique_token()
    data = ProductData(name=f"{prefix} {token}", sku=f"QA-{token}")
    for key, value in overrides.items():
        setattr(data, key, value)
    return data
