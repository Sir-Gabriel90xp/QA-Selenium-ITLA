"""QA-1: Login – inicio de sesión con credenciales de demostración."""
import pytest

from pages import DashboardPage, LoginPage
from utils.settings import DEMO_PASSWORD, DEMO_USERNAME

pytestmark = pytest.mark.login


def _assert_no_session(page: LoginPage):
    """Sin sesión válida, la ruta protegida /dashboard debe responder con redirección al login."""
    assert page.protected_route_redirects("/dashboard"), "No debe existir una sesión autenticada"


@pytest.mark.jira("QA-1", tc="TC-01", scenario="Camino feliz")
def test_qa1_login_credenciales_validas(login_page: LoginPage, driver, base_url):
    """Inicio de sesión con credenciales válidas redirige al dashboard."""
    login_page.login(DEMO_USERNAME, DEMO_PASSWORD)

    dashboard = DashboardPage(driver, base_url).wait_loaded()
    assert dashboard.current_path == "/dashboard"
    assert dashboard.success_message() == "Bienvenido a StockPilot."
    assert "@admin" in dashboard.current_user_text()
    assert dashboard.is_displayed(dashboard.SEARCH_INPUT)
    assert not dashboard.protected_route_redirects("/dashboard"), "Debe existir una sesión activa"


@pytest.mark.jira("QA-1", tc="TC-02", scenario="Negativo")
def test_qa1_login_contrasena_incorrecta(login_page: LoginPage):
    """Contraseña incorrecta muestra un error y no crea sesión."""
    login_page.login(DEMO_USERNAME, "ClaveIncorrecta#1")

    assert login_page.login_error() == "Usuario o contraseña incorrectos."
    assert login_page.current_path.startswith("/login")
    assert login_page.username_value() == DEMO_USERNAME, "El usuario debe conservarse"
    assert login_page.password_value() == "", "La contraseña no debe re-mostrarse"
    assert not login_page.is_present(DashboardPage.CURRENT_USER)
    _assert_no_session(login_page)


@pytest.mark.jira("QA-1", tc="TC-03", scenario="Límites")
def test_qa1_login_campos_vacios(login_page: LoginPage):
    """Envío del formulario con usuario y contraseña vacíos es rechazado."""
    login_page.login("", "")

    assert login_page.login_error() == "El usuario y la contraseña son obligatorios."
    assert login_page.current_path.startswith("/login")
    assert login_page.username_value() == ""
    _assert_no_session(login_page)
