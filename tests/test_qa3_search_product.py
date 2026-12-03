"""QA-3: Consultar / buscar productos."""
import pytest

from pages import DashboardPage
from utils.data_factory import unique_token

pytestmark = pytest.mark.search


@pytest.mark.jira("QA-3", tc="TC-07", scenario="Camino feliz")
def test_qa3_buscar_producto_existente(dashboard: DashboardPage, product_factory):
    """Buscar por un término de un producto existente lo muestra en los resultados."""
    token = unique_token()
    target = product_factory.create(name=f"Monitor Consulta {token}", quantity=7, price_cents=1_420_000)
    other = product_factory.create(name=f"Teclado Distractor {unique_token()}")

    dashboard.open().search(f"Consulta {token}")

    assert dashboard.search_input_value() == f"Consulta {token}"
    assert dashboard.results_count() == 1
    assert dashboard.visible_skus() == [target.sku]
    assert not dashboard.has_row(other.sku)
    assert dashboard.row_data(target.sku) == {
        "name": target.name,
        "sku": target.sku,
        "quantity": "7",
        "price": "RD$ 14,200.00",
    }
    assert "1 resultado para" in dashboard.results_text()


@pytest.mark.jira("QA-3", tc="TC-08", scenario="Negativo")
def test_qa3_buscar_producto_inexistente(dashboard: DashboardPage, product_factory):
    """Buscar un producto que no existe muestra el estado 'Sin resultados'."""
    product_factory.create()  # garantiza que el inventario no está vacío
    term = f"NO-EXISTE-{unique_token()}"

    dashboard.search(term)

    assert dashboard.results_count() == 0
    assert dashboard.is_no_results_visible()
    assert f"No se encontraron productos que coincidan con «{term}»." in dashboard.no_results_text()
    assert dashboard.visible_skus() == []
    assert not dashboard.is_present(DashboardPage.PRODUCTS_TABLE)


@pytest.mark.jira("QA-3", tc="TC-09", scenario="Límites")
def test_qa3_busqueda_vacia(dashboard: DashboardPage, product_factory, inventory_db):
    """Una búsqueda vacía (o solo espacios) no filtra: lista todo el inventario."""
    first = product_factory.create()
    second = product_factory.create()

    dashboard.search("   ")

    total = inventory_db.count()
    assert total >= 2
    assert dashboard.results_count() == total
    assert len(dashboard.visible_skus()) == total
    assert {first.sku, second.sku}.issubset(set(dashboard.visible_skus()))
    assert not dashboard.is_no_results_visible()
    assert dashboard.results_text() == f"Mostrando {total} productos"
