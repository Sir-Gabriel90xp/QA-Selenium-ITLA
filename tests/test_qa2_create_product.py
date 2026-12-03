"""QA-2: Crear producto."""
import pytest

from pages import DashboardPage, ProductFormPage
from utils.data_factory import build_product, name_of_length

pytestmark = pytest.mark.create


def _open_new_product_form(dashboard: DashboardPage) -> ProductFormPage:
    dashboard.go_to_new_product()
    return ProductFormPage(dashboard.driver, dashboard.base_url).wait_loaded("Nuevo producto")


@pytest.mark.jira("QA-2", tc="TC-04", scenario="Camino feliz")
def test_qa2_crear_producto_valido(dashboard: DashboardPage, product_factory, inventory_db):
    """Un producto con datos válidos se guarda y aparece en el inventario."""
    product = build_product("Laptop QA", category="Electrónica", quantity=12, price_cents=125_050)
    product_factory.track(product.sku)
    total_before = inventory_db.count()

    form = _open_new_product_form(dashboard)
    form.fill(**product.as_form()).submit()

    dashboard.wait_loaded()
    assert dashboard.success_message() == f"Producto «{product.name}» creado correctamente."
    row = dashboard.row_data(product.sku)
    assert row == {
        "name": product.name,
        "sku": product.sku,
        "quantity": "12",
        "price": "RD$ 1,250.50",
    }

    stored = inventory_db.get_by_sku(product.sku)
    assert stored is not None, "El producto debe persistir en SQLite"
    assert stored["name"] == product.name
    assert stored["category"] == "Electrónica"
    assert stored["quantity"] == 12
    assert stored["price_cents"] == 125_050
    assert inventory_db.count() == total_before + 1


@pytest.mark.jira("QA-2", tc="TC-05", scenario="Negativo")
def test_qa2_crear_producto_nombre_vacio(dashboard: DashboardPage, product_factory, inventory_db):
    """El nombre es obligatorio: sin nombre no se crea el producto."""
    product = build_product()
    product_factory.track(product.sku)
    total_before = inventory_db.count()

    form = _open_new_product_form(dashboard)
    form.fill(**{**product.as_form(), "name": ""}).submit()

    form.wait_loaded("Nuevo producto")
    assert form.field_error("name") == "El nombre del producto es obligatorio."
    assert form.error_message() == "No se pudo guardar el producto. Corrige los campos marcados."
    assert form.current_path.startswith("/products/new")
    assert form.value("sku") == product.sku, "Los demás datos deben conservarse"
    assert inventory_db.get_by_sku(product.sku) is None
    assert inventory_db.count() == total_before


@pytest.mark.jira("QA-2", tc="TC-06", scenario="Límites")
def test_qa2_crear_producto_nombre_100_caracteres(dashboard: DashboardPage, product_factory, inventory_db):
    """Un nombre de exactamente 100 caracteres (límite máximo) es aceptado."""
    long_name = name_of_length(100, prefix="Crear limite")
    assert len(long_name) == 100
    product = build_product(name=long_name)
    product_factory.track(product.sku)

    form = _open_new_product_form(dashboard)
    form.fill(**product.as_form())
    assert form.name_counter() == "100/100"
    assert len(form.value("name")) == 100
    form.submit()

    dashboard.wait_loaded()
    assert dashboard.success_message() == f"Producto «{long_name}» creado correctamente."
    assert dashboard.row_data(product.sku)["name"] == long_name

    stored = inventory_db.get_by_sku(product.sku)
    assert stored is not None
    assert stored["name"] == long_name
    assert len(stored["name"]) == 100
