"""Configuración global de Pytest para la suite E2E de StockPilot.

- Levanta la aplicación Flask real en un hilo con una base SQLite temporal.
- Crea un navegador Chrome (visible o headless) por prueba.
- Captura una imagen de cada escenario (exitoso o fallido) en reports/screenshots.
- Enriquece el reporte de pytest-html con el código Jira, el ID del caso y el escenario.
"""
from __future__ import annotations

import base64
import html
import logging
import os
import platform
import shutil
import sys
import threading
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from werkzeug.serving import make_server

from app import create_app
from pages import DashboardPage, LoginPage
from utils.data_factory import ProductData, build_product
from utils.db_helper import InventoryDB
from utils.settings import DEMO_PASSWORD, DEMO_USERNAME, JIRA_BOARD_URL, JIRA_BROWSE_URL

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"


# ==========================================================================
# Opciones de línea de comandos
# ==========================================================================
def _env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "si", "sí"}


def pytest_addoption(parser):
    group = parser.getgroup("stockpilot", "Opciones de StockPilot")
    group.addoption(
        "--headless",
        action="store_true",
        default=_env_flag("HEADLESS"),
        help="Ejecuta Chrome sin interfaz gráfica (también: variable HEADLESS=1).",
    )
    group.addoption(
        "--window-size",
        default=os.environ.get("WINDOW_SIZE", "1440,900"),
        help="Tamaño de la ventana del navegador, p. ej. 1440,900.",
    )


# ==========================================================================
# Configuración de sesión y reporte
# ==========================================================================
def pytest_configure(config):
    config.addinivalue_line("markers", "jira(key, tc, scenario): historia de Jira, caso y tipo de escenario")
    REPORTS_DIR.mkdir(exist_ok=True)

    try:
        from pytest_metadata.plugin import metadata_key
    except ImportError:  # pytest-html no instalado
        return
    metadata = config.stash[metadata_key]
    for noisy in ("JAVA_HOME", "Packages", "Plugins"):
        metadata.pop(noisy, None)
    metadata.update(
        {
            "Proyecto": "StockPilot – Inventory Management & QA Automation",
            "Estudiante": "Daury Gabriel Robles Mejía",
            "Matrícula": "2023-2025",
            "Institución": "Instituto Tecnológico de las Américas (ITLA)",
            "Tablero Jira": JIRA_BOARD_URL,
            "Navegador": "Google Chrome (" + ("headless" if config.getoption("--headless") else "visible") + ")",
            "Sistema operativo": f"{platform.system()} {platform.release()}",
            "Python": sys.version.split()[0],
            "Fecha de ejecución": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    )


def pytest_sessionstart(session):
    # Cada ejecución genera evidencias nuevas: se limpian las capturas anteriores
    # para que el reporte y las imágenes correspondan exactamente a la misma corrida.
    if SCREENSHOTS_DIR.exists():
        shutil.rmtree(SCREENSHOTS_DIR)
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)


def pytest_html_report_title(report):
    report.title = "StockPilot – Reporte de pruebas automatizadas (Selenium WebDriver)"


def pytest_html_results_summary(prefix, summary, postfix):
    prefix.append(
        "<p><strong>Proyecto académico ITLA</strong> · Daury Gabriel Robles Mejía · Matrícula 2023-2025<br>"
        f"Historias de usuario: QA-1 Login · QA-2 Crear · QA-3 Consultar · QA-4 Actualizar · QA-5 Eliminar "
        f"(<a href='{JIRA_BOARD_URL}' target='_blank'>tablero Jira</a>)<br>"
        "Cada prueba adjunta la captura real tomada por Selenium al finalizar el escenario "
        "(archivos en <code>reports/screenshots/</code>).</p>"
    )


def pytest_html_results_table_header(cells):
    cells.insert(1, "<th>Caso</th>")
    cells.insert(2, "<th>Jira</th>")
    cells.insert(3, "<th>Escenario</th>")
    cells.insert(4, "<th>Descripción</th>")


def pytest_html_results_table_row(report, cells):
    jira = getattr(report, "jira", "-")
    jira_cell = (
        f"<a href='{JIRA_BROWSE_URL}/{html.escape(jira)}' target='_blank'>{html.escape(jira)}</a>"
        if jira != "-" else "-"
    )
    nowrap = "style='white-space:nowrap'"
    cells.insert(1, f"<td {nowrap}>{html.escape(getattr(report, 'tc', '-'))}</td>")
    cells.insert(2, f"<td {nowrap}>{jira_cell}</td>")
    cells.insert(3, f"<td {nowrap}>{html.escape(getattr(report, 'scenario', '-'))}</td>")
    cells.insert(4, f"<td>{html.escape(getattr(report, 'description', ''))}</td>")


def _screenshot_name(report, item) -> str:
    status = "PASSED" if report.passed else ("SKIPPED" if report.skipped else "FAILED")
    phase = "" if report.when == "call" else f"_{report.when}"
    return f"{report.tc}_{report.jira}_{item.name}{phase}_{status}.png"


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield

    marker = item.get_closest_marker("jira")
    report.jira = marker.args[0] if marker and marker.args else "-"
    report.tc = marker.kwargs.get("tc", "-") if marker else "-"
    report.scenario = marker.kwargs.get("scenario", "-") if marker else "-"
    doc = (item.function.__doc__ or "").strip()
    report.description = doc.splitlines()[0] if doc else ""

    take_capture = report.when == "call" or (report.when == "setup" and report.failed)
    driver = item.funcargs.get("driver") if hasattr(item, "funcargs") else None
    if take_capture and driver is not None:
        filename = _screenshot_name(report, item)
        path = SCREENSHOTS_DIR / filename
        try:
            png = driver.get_screenshot_as_png()
            path.write_bytes(png)
        except Exception as exc:  # el navegador pudo haberse cerrado
            report.sections.append(("Captura", f"No fue posible tomar la captura: {exc}"))
        else:
            try:
                import pytest_html

                extras = getattr(report, "extras", [])
                extras.append(pytest_html.extras.png(base64.b64encode(png).decode("ascii"), name=filename))
                extras.append(pytest_html.extras.url(f"screenshots/{filename}", name=f"Archivo: {filename}"))
                extras.append(pytest_html.extras.url(f"{JIRA_BROWSE_URL}/{report.jira}", name=f"Jira {report.jira}"))
                report.extras = extras
            except ImportError:
                pass
            item.user_properties.append(("screenshot", str(path.relative_to(PROJECT_ROOT))))
    if report.when == "call":
        item.user_properties.append(("jira", report.jira))
    return report


# ==========================================================================
# Servidor de la aplicación (real) con base de datos aislada
# ==========================================================================
@dataclass
class LiveServer:
    url: str
    db_path: Path


@pytest.fixture(scope="session")
def live_server(tmp_path_factory) -> LiveServer:
    db_path = tmp_path_factory.mktemp("stockpilot") / "stockpilot_test.db"
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(db_path),
            "SEED_SAMPLE_DATA": False,
            "SECRET_KEY": "stockpilot-test-secret",
        }
    )
    logging.getLogger("werkzeug").setLevel(logging.WARNING)  # evita ruido en el reporte
    server = make_server("127.0.0.1", 0, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, name="stockpilot-live-server", daemon=True)
    thread.start()
    yield LiveServer(url=f"http://127.0.0.1:{server.server_port}", db_path=db_path)
    server.shutdown()
    thread.join(timeout=5)


@pytest.fixture(scope="session")
def base_url(live_server) -> str:
    return live_server.url


@pytest.fixture(scope="session")
def inventory_db(live_server) -> InventoryDB:
    return InventoryDB(live_server.db_path)


# ==========================================================================
# Navegador
# ==========================================================================
def _build_chrome_options(config) -> webdriver.ChromeOptions:
    options = webdriver.ChromeOptions()
    width, height = (config.getoption("--window-size").replace("x", ",").split(",") + ["900"])[:2]
    if config.getoption("--headless"):
        options.add_argument("--headless=new")
    options.add_argument(f"--window-size={width.strip()},{height.strip()}")
    options.add_argument("--lang=es-DO")
    options.add_argument("--disable-search-engine-choice-screen")
    options.add_argument("--disable-features=PasswordLeakDetection,PasswordCheck")
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")
    if platform.system() == "Linux":  # contenedores / CI
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    if os.environ.get("CHROME_BINARY"):
        options.binary_location = os.environ["CHROME_BINARY"]
    return options


@pytest.fixture
def driver(request):
    options = _build_chrome_options(request.config)
    # Selenium Manager resuelve ChromeDriver automáticamente.
    # CHROMEDRIVER_PATH permite usar un driver local (entornos sin internet).
    driver_path = os.environ.get("CHROMEDRIVER_PATH")
    service = Service(executable_path=driver_path) if driver_path else Service()
    browser = webdriver.Chrome(service=service, options=options)
    browser.implicitly_wait(0)  # solo esperas explícitas
    browser.set_page_load_timeout(30)
    yield browser
    browser.quit()


# ==========================================================================
# Page Objects y datos de prueba
# ==========================================================================
@pytest.fixture
def login_page(driver, base_url) -> LoginPage:
    return LoginPage(driver, base_url).open()


@pytest.fixture
def dashboard(driver, base_url) -> DashboardPage:
    """Inicia sesión por la interfaz con las credenciales demo y devuelve el dashboard."""
    LoginPage(driver, base_url).open().login(DEMO_USERNAME, DEMO_PASSWORD)
    return DashboardPage(driver, base_url).wait_loaded()


@pytest.fixture
def product_factory(inventory_db):
    """Crea productos directamente en SQLite y los elimina al terminar la prueba."""
    created: list[str] = []

    class Factory:
        def create(self, **overrides) -> ProductData:
            product = build_product(**overrides)
            inventory_db.insert_product(**product.as_db())
            created.append(product.sku)
            return product

        def track(self, sku: str) -> None:
            """Registra un SKU creado por la interfaz para limpiarlo al final."""
            created.append(sku)

    yield Factory()

    for sku in created:
        inventory_db.delete_by_sku(sku)


@pytest.fixture
def empty_inventory(inventory_db):
    """Deja el inventario sin productos (aislado: la BD de pruebas es temporal)."""
    inventory_db.delete_all()
    assert inventory_db.count() == 0
    return inventory_db
