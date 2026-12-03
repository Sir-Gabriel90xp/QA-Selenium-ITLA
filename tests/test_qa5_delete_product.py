"""QA-5: Eliminar producto con confirmación."""
import pytest

from pages import DashboardPage

pytestmark = pytest.mark.delete


@pytest.mark.jira("QA-5", tc="TC-13", scenario="Camino feliz")
def test_qa5_confirmar_eliminacion(dashboard: DashboardPage, product_factory, inventory_db):
    """Confirmar en el modal elimina el producto de la interfaz y de SQLite."""
    product = product_factory.create()
    keep = product_factory.create()
    total_before = inventory_db.count()

    dashboard.open()
    modal = dashboard.click_delete(product.sku)
    assert modal.product_name() == product.name
    modal.confirm()

    dashboard.wait_loaded()
    assert dashboard.success_message() == f"Producto «{product.name}» eliminado correctamente."
    assert not dashboard.has_row(product.sku)
    assert dashboard.has_row(keep.sku), "Solo debe eliminarse el producto seleccionado"
    assert inventory_db.get_by_sku(product.sku) is None
    assert inventory_db.count() == total_before - 1


@pytest.mark.jira("QA-5", tc="TC-14", scenario="Negativo")
def test_qa5_cancelar_eliminacion(dashboard: DashboardPage, product_factory, inventory_db):
    """Cancelar en el modal no elimina el producto."""
    product = product_factory.create()
    total_before = inventory_db.count()

    dashboard.open()
    modal = dashboard.click_delete(product.sku)
    assert modal.product_name() == product.name
    modal.cancel()

    assert not modal.is_open()
    assert dashboard.has_row(product.sku)
    assert dashboard.row_data(product.sku)["name"] == product.name
    assert inventory_db.get_by_sku(product.sku) is not None
    assert inventory_db.count() == total_before

    # Tras recargar, el producto sigue existiendo (persistencia real)
    dashboard.open()
    assert dashboard.has_row(product.sku)


@pytest.mark.jira("QA-5", tc="TC-15", scenario="Límites")
def test_qa5_eliminar_ultimo_registro(empty_inventory, dashboard: DashboardPage, product_factory):
    """Eliminar el único producto restante deja el inventario vacío y lo informa."""
    product = product_factory.create()

    dashboard.open()
    assert dashboard.total_products_stat() == 1
    assert dashboard.visible_skus() == [product.sku]

    dashboard.click_delete(product.sku).confirm()

    dashboard.wait_loaded()
    assert dashboard.success_message() == f"Producto «{product.name}» eliminado correctamente."
    assert dashboard.is_empty_state_visible()
    assert "El inventario está vacío" in dashboard.empty_state_text()
    assert dashboard.total_products_stat() == 0
    assert dashboard.results_count() == 0
    assert empty_inventory.count() == 0
