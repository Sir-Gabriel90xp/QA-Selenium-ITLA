"""Page Object: formulario de creación / edición de productos."""
from __future__ import annotations

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from .base_page import BasePage, testid


class ProductFormPage(BasePage):
    PATH = "/products/new"

    TITLE = testid("page-title")
    NAME = testid("name-input")
    NAME_COUNTER = testid("name-counter")
    SKU = testid("sku-input")
    CATEGORY = testid("category-select")
    QUANTITY = testid("quantity-input")
    PRICE = testid("price-input")
    DESCRIPTION = testid("description-input")
    SAVE = testid("save-button")
    CANCEL = testid("cancel-button")

    FIELDS = {
        "name": NAME,
        "sku": SKU,
        "quantity": QUANTITY,
        "price": PRICE,
        "description": DESCRIPTION,
    }

    def open(self) -> "ProductFormPage":
        super().open()
        return self.wait_loaded("Nuevo producto")

    def wait_loaded(self, title: str) -> "ProductFormPage":
        self.wait.until(EC.text_to_be_present_in_element(self.TITLE, title),
                        message=f"El formulario '{title}' no cargó")
        self.find_visible(self.NAME)
        return self

    def fill(self, **values) -> "ProductFormPage":
        """Completa solo los campos indicados. Un valor "" deja el campo vacío."""
        for field, value in values.items():
            if field == "category":
                Select(self.find_visible(self.CATEGORY)).select_by_visible_text(value)
            else:
                self.type(self.FIELDS[field], str(value))
        return self

    def submit(self) -> None:
        self.click_and_wait_reload(self.SAVE)

    def value(self, field: str) -> str:
        return self.find_visible(self.FIELDS[field]).get_attribute("value")

    def name_counter(self) -> str:
        return self.find_visible(self.NAME_COUNTER).text

    def field_error(self, field: str) -> str:
        return self.find_visible(testid(f"error-{field}")).text

    def has_field_error(self, field: str) -> bool:
        return self.is_displayed(testid(f"error-{field}"))
