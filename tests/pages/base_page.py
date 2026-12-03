"""Clase base del Page Object Model: esperas explícitas y utilidades comunes."""
from __future__ import annotations

import uuid

from selenium.common.exceptions import StaleElementReferenceException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

Locator = tuple[str, str]

DEFAULT_TIMEOUT = 10

# Errores transitorios que Chrome puede devolver mientras un documento se reemplaza por otro
# (p. ej. justo después de enviar un formulario). Solo estos se reintentan dentro de una espera.
TRANSIENT_ERRORS = (
    "does not belong to the document",
    "no such execution context",
    "cannot find context with specified id",
    "inspected target navigated or closed",
)


def _is_transient(exc: WebDriverException) -> bool:
    message = (exc.msg or str(exc)).lower()
    return any(text in message for text in TRANSIENT_ERRORS)


class SafeWait(WebDriverWait):
    """WebDriverWait que reintenta (en lugar de fallar) ante referencias obsoletas y
    errores transitorios de navegación. Cualquier otro error se propaga normalmente."""

    def until(self, method, message: str = ""):
        def guarded(driver):
            try:
                return method(driver)
            except StaleElementReferenceException:
                return False
            except WebDriverException as exc:
                if _is_transient(exc):
                    return False
                raise

        return super().until(guarded, message)


def testid(value: str) -> Locator:
    """Localizador estable basado en el atributo data-testid."""
    return By.CSS_SELECTOR, f"[data-testid='{value}']"


class BasePage:
    PATH = "/"

    FLASH_SUCCESS = testid("flash-success")
    FLASH_ERROR = testid("flash-error")

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = DEFAULT_TIMEOUT):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = SafeWait(driver, timeout)

    # ---------- Navegación ----------
    def open(self):
        self.driver.get(f"{self.base_url}{self.PATH}")
        return self

    @property
    def current_path(self) -> str:
        url = self.driver.current_url
        return url.replace(self.base_url, "", 1) if url.startswith(self.base_url) else url

    def wait_for_path(self, path_prefix: str) -> None:
        self.wait.until(
            lambda d: self.current_path.startswith(path_prefix),
            message=f"La URL no llegó a '{path_prefix}' (actual: {self.driver.current_url})",
        )

    # ---------- Esperas explícitas ----------
    def find_visible(self, locator: Locator) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator), message=f"No visible: {locator}")

    def find_clickable(self, locator: Locator) -> WebElement:
        return self.wait.until(EC.element_to_be_clickable(locator), message=f"No clicable: {locator}")

    def wait_invisible(self, locator: Locator) -> None:
        self.wait.until(EC.invisibility_of_element_located(locator), message=f"Sigue visible: {locator}")

    def is_present(self, locator: Locator) -> bool:
        return len(self.driver.find_elements(*locator)) > 0

    def is_displayed(self, locator: Locator) -> bool:
        elements = self.driver.find_elements(*locator)
        return bool(elements) and elements[0].is_displayed()

    # ---------- Acciones ----------
    def click(self, locator: Locator) -> None:
        self.find_clickable(locator).click()

    def type(self, locator: Locator, text: str, clear: bool = True) -> None:
        element = self.find_visible(locator)
        if clear:
            element.clear()
        if text:
            element.send_keys(text)

    def click_and_wait_reload(self, locator_or_element) -> None:
        """Hace clic en un elemento que provoca navegación y espera a que el navegador
        muestre un documento NUEVO y completamente cargado.

        Antes del clic se marca el documento actual con un token único; la espera termina
        cuando el documento visible ya no tiene ese token y su readyState es 'complete'.
        Así se evita leer por error elementos de la página anterior."""
        element = (
            self.find_clickable(locator_or_element)
            if isinstance(locator_or_element, tuple)
            else locator_or_element
        )
        token = uuid.uuid4().hex
        self.driver.execute_script(
            "document.documentElement.setAttribute('data-page-token', arguments[0]);", token
        )
        element.click()
        self.wait.until(
            lambda d: d.execute_script(
                "return document.readyState === 'complete' && "
                "document.documentElement.getAttribute('data-page-token') !== arguments[0];",
                token,
            ),
            message="La página no se recargó tras la acción",
        )

    def wait_document_ready(self) -> None:
        self.wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete",
            message="La página no terminó de cargar",
        )

    def protected_route_redirects(self, path: str = "/dashboard") -> bool:
        """Solicita una ruta protegida con las cookies actuales del navegador (sin navegar)
        y devuelve True si el servidor responde con una redirección (no hay sesión)."""
        script = """
            const done = arguments[arguments.length - 1];
            fetch(arguments[0], {credentials: 'same-origin', redirect: 'manual'})
              .then(r => done(r.type === 'opaqueredirect' || (r.status >= 300 && r.status < 400)))
              .catch(e => done('error: ' + e));
        """
        result = self.driver.execute_async_script(script, f"{self.base_url}{path}")
        assert isinstance(result, bool), f"No se pudo verificar la sesión: {result}"
        return result

    # ---------- Mensajes ----------
    def visible_text(self, locator: Locator) -> str:
        """Espera a que el elemento sea visible y devuelve su texto (lectura reintentable)."""
        return self.wait.until(
            lambda d: (lambda el: el.text if el.is_displayed() else False)(d.find_element(*locator)),
            message=f"No visible: {locator}",
        )

    def success_message(self) -> str:
        return self.visible_text((By.CSS_SELECTOR, "[data-testid='flash-success'] [data-testid='flash-message']"))

    def error_message(self) -> str:
        return self.visible_text((By.CSS_SELECTOR, "[data-testid='flash-error'] [data-testid='flash-message']"))
