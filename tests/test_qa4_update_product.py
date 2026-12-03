"""QA-4: Actualizar producto."""
import pytest

from pages import DashboardPage, ProductFormPage
from utils.data_factory import name_of_length, unique_token

pytestmark = pytest.mark.update


def _open_edit_form(dashboard: DashboardPage, sku: str) -> ProductFormPage:
    dashboard.open()
    dashboard.click_edit(sku)
    return ProductFormPage(dashboard.driver, dashboard.base_url).wait_loaded("Editar producto")


@pytest.mark.jira("QA-4", tc="TC-10", scenario="Camino feliz")
def test_qa4_actualizar_producto_valido(dashboard: DashboardPage, product_factory, inventory_db):
    """Modificar nombre, cantidad y precio guarda los cambios en la base de datos."""
    product = product_factory.create(quantity=10, price_cents=50_000)
    new_name = f"Producto Actualizado {unique_token()}"

    form = _open_edit_form(dashboard, product.sku)
    assert form.value("name") == product.name, "El formulario debe cargar los datos actuales"
    assert form.value("sku") == product.sku
    form.fill(name=new_name, quantity=25, price="799.99").submit()

    dashboard.wait_loaded()
    assert dashboard.success_message() == f"Producto «{new_name}» actualizado correctamente."
    assert dashboard.row_data(product.sku) == {
        "name": new_name,
        "sku": product.sku,
        "quantity": "25",
        "price": "RD$ 799.99",
    }

    stored = inventory_db.get_by_sku(product.sku)
    assert stored["name"] == new_name
    assert stored["quantity"] == 25
    assert stored["price_cents"] == 79_999


@pytest.mark.jira("QA-4", tc="TC-11", scenario="Negativo")
def test_qa4_actualizar_producto_nombre_vacio(dashboard: DashboardPage, product_factory, inventory_db):
    """Borrar el nombre al editar es rechazado y el producto no cambia."""
    product = product_factory.create()
    before = inventory_db.get_by_sku(product.sku)

    form = _open_edit_form(dashboard, product.sku)
    form.fill(name="").submit()

    form.wait_loaded("Editar producto")
    assert form.field_error("name") == "El nombre del producto es obligatorio."
    assert form.error_message() == "No se pudo actualizar el producto. Corrige los campos marcados."
    assert form.current_path == f"/products/{before['id']}/edit"

    after = inventory_db.get_by_sku(product.sku)
    assert after == before, "El registro no debe modificarse"
    assert dashboard.open().row_data(product.sku)["name"] == product.name


@pytest.mark.jira("QA-4", tc="TC-12", scenario="Límites")
def test_qa4_actualizar_producto_nombre_100_caracteres(dashboard: DashboardPage, product_factory, inventory_db):
    """Actualizar el nombre a exactamente 100 caracteres (límite máximo) es aceptado."""
    product = product_factory.create()
    long_name = name_of_length(100, prefix="Editar limite")
    assert len(long_name) == 100

    form = _open_edit_form(dashboard, product.sku)
    form.fill(name=long_name)
    assert form.name_counter() == "100/100"
    form.submit()

    dashboard.wait_loaded()
    assert dashboard.success_message() == f"Producto «{long_name}» actualizado correctamente."
    assert dashboard.row_data(product.sku)["name"] == long_name

    stored = inventory_db.get_by_sku(product.sku)
    assert stored["name"] == long_name
    assert len(stored["name"]) == 100
