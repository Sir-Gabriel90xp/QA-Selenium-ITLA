"""Page Objects: dashboard de inventario y modal de eliminación."""
from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC

from .base_page import BasePage, testid


class DeleteModal(BasePage):
    MODAL = testid("delete-modal")
    PRODUCT_NAME = testid("delete-modal-product")
    CONFIRM = testid("confirm-delete-button")
    CANCEL = testid("cancel-delete-button")

    def wait_open(self) -> "DeleteModal":
        self.find_visible(self.MODAL)
        self.find_clickable(self.CONFIRM)
        return self

    def is_open(self) -> bool:
        return self.is_displayed(self.MODAL)

    def product_name(self) -> str:
        return self.find_visible(self.PRODUCT_NAME).text

    def confirm(self) -> None:
        self.click_and_wait_reload(self.CONFIRM)

    def cancel(self) -> None:
        self.click(self.CANCEL)
        self.wait_invisible(self.MODAL)


class DashboardPage(BasePage):
    PATH = "/dashboard"

    TITLE = testid("page-title")
    CURRENT_USER = testid("current-user")
    NEW_PRODUCT = testid("new-product-button")
    SEARCH_INPUT = testid("search-input")
    SEARCH_BUTTON = testid("search-button")
    RESULTS_COUNT = testid("results-count")
    PRODUCTS_TABLE = testid("products-table")
    PRODUCT_ROWS = testid("product-row")
    NO_RESULTS = testid("no-results")
    EMPTY_STATE = testid("empty-state")
    STAT_TOTAL_PRODUCTS = testid("stat-total-products")

    def open(self) -> "DashboardPage":
        super().open()
        self.wait_loaded()
        return self

    def wait_loaded(self) -> "DashboardPage":
        self.wait_for_path(self.PATH)
        self.wait.until(EC.text_to_be_present_in_element(self.TITLE, "Dashboard"),
                        message="El dashboard no cargó")
        self.find_visible(self.RESULTS_COUNT)
        return self

    # ---------- Información general ----------
    def current_user_text(self) -> str:
        return self.find_visible(self.CURRENT_USER).text

    def total_products_stat(self) -> int:
        return int(self.find_visible(self.STAT_TOTAL_PRODUCTS).text)

    def results_count(self) -> int:
        return int(self.find_visible(self.RESULTS_COUNT).get_attribute("data-count"))

    def results_text(self) -> str:
        return self.find_visible(self.RESULTS_COUNT).text

    def is_no_results_visible(self) -> bool:
        return self.is_displayed(self.NO_RESULTS)

    def no_results_text(self) -> str:
        return self.find_visible(self.NO_RESULTS).text

    def is_empty_state_visible(self) -> bool:
        return self.is_displayed(self.EMPTY_STATE)

    def empty_state_text(self) -> str:
        return self.find_visible(self.EMPTY_STATE).text

    # ---------- Búsqueda ----------
    def search(self, term: str) -> "DashboardPage":
        self.type(self.SEARCH_INPUT, term)
        self.click_and_wait_reload(self.SEARCH_BUTTON)
        return self.wait_loaded()

    def search_input_value(self) -> str:
        return self.find_visible(self.SEARCH_INPUT).get_attribute("value")

    # ---------- Filas de productos ----------
    def _row_locator(self, sku: str):
        return By.CSS_SELECTOR, f"[data-testid='product-row'][data-sku='{sku}']"

    def visible_skus(self) -> list[str]:
        return [row.get_attribute("data-sku") for row in self.driver.find_elements(*self.PRODUCT_ROWS)]

    def has_row(self, sku: str) -> bool:
        return self.is_present(self._row_locator(sku))

    def row(self, sku: str) -> WebElement:
        return self.find_visible(self._row_locator(sku))

    def row_data(self, sku: str) -> dict[str, str]:
        row = self.row(sku)
        return {
            "name": row.find_element(*testid("product-name")).text,
            "sku": row.find_element(*testid("product-sku")).text,
            "quantity": row.find_element(*testid("product-quantity")).text,
            "price": row.find_element(*testid("product-price")).text,
        }

    # ---------- Acciones ----------
    def go_to_new_product(self) -> None:
        self.click_and_wait_reload(self.NEW_PRODUCT)

    def click_edit(self, sku: str) -> None:
        self.click_and_wait_reload(self.row(sku).find_element(*testid("edit-button")))

    def click_delete(self, sku: str) -> DeleteModal:
        self.row(sku).find_element(*testid("delete-button")).click()
        return DeleteModal(self.driver, self.base_url).wait_open()
