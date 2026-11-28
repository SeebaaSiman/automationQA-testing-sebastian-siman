# Configuración global de Pytest.

# - Crea una carpeta por ejecución en reports/<fecha_hora>/ con el reporte HTML,  el log de la ejecución y las capturas de pantalla.
# - Provee el fixture `driver` (un navegador nuevo por test => tests independientes).
# - Captura pantalla automáticamente cuando falla un test de UI y la incrusta en el reporte.

import logging
import os
import re
from datetime import datetime

import pytest

from utils.config import BASE_URL, API_BASE_URL, REPORTS_ROOT
from utils.driver_factory import NAVEGADORES_SOPORTADOS, create_driver

logger = logging.getLogger("framework")

FECHA_EJECUCION = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
RUN_DIR = os.path.join(REPORTS_ROOT, FECHA_EJECUCION)
SCREENSHOTS_DIR = os.path.join(RUN_DIR, "screenshots")


# ---------------------------------------------------------------------------
# Opciones de línea de comandos
# ---------------------------------------------------------------------------
def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        action="store",
        default=os.getenv("BROWSER", "chrome"),
        choices=NAVEGADORES_SOPORTADOS,
        help="Navegador para las pruebas de UI (por defecto: chrome).",
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=os.getenv("HEADLESS", "false").lower() == "true",
        help="Ejecuta el navegador sin interfaz gráfica (útil en CI).",
    )


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    # Define rutas dinámicas del reporte HTML y del archivo de log para esta ejecución.
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

    # Si el usuario no indicó --html, el reporte se guarda en la carpeta de la ejecución
    if not config.getoption("htmlpath", default=None):
        config.option.htmlpath = os.path.join(RUN_DIR, "reporte.html")

    # El log detallado de la ejecución se guarda junto al reporte
    if not config.getoption("log_file", default=None):
        config.option.log_file = os.path.join(RUN_DIR, "ejecucion.log")

    # Las librerías internas generan demasiado detalle: solo mostramos sus advertencias
    for noisy_logger in ("selenium", "urllib3"):
        logging.getLogger(noisy_logger).setLevel(logging.WARNING)


# ---------------------------------------------------------------------------
# Personalización del reporte HTML (pytest-html)
# ---------------------------------------------------------------------------
def pytest_html_report_title(report):
    report.title = "Reporte de pruebas automatizadas - Sauce Demo (UI) y JSONPlaceholder (API)"


def pytest_sessionstart(session):
    # Agrega datos de la ejecución a la sección 'Environment' del reporte.
    try:
        from pytest_metadata.plugin import metadata_key
    except ImportError:
        return
    metadata = session.config.stash[metadata_key]
    metadata["Sitio UI"] = BASE_URL
    metadata["API"] = API_BASE_URL
    metadata["Navegador"] = session.config.getoption("browser")
    metadata["Headless"] = str(session.config.getoption("headless"))


# ---------------------------------------------------------------------------
# WebDriver (la creación del navegador está en utils/driver_factory.py)
# ---------------------------------------------------------------------------
@pytest.fixture
def driver(request):
    # Navegador nuevo para cada test (aislamiento total entre pruebas).
    browser = request.config.getoption("browser")
    headless = request.config.getoption("headless")
    logger.info("Iniciando navegador %s (headless=%s)", browser, headless)
    driver = create_driver(browser, headless)

    yield driver

    logger.info("Cerrando navegador")
    driver.quit()


# ---------------------------------------------------------------------------
# Logging de inicio / fin de cada test
# ---------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def log_test_lifecycle(request):
    logger.info("===== INICIO: %s =====", request.node.nodeid)
    yield
    logger.info("===== FIN: %s =====", request.node.nodeid)


# ---------------------------------------------------------------------------
# Captura de pantalla automática en fallos
# ---------------------------------------------------------------------------
def _screenshot_name(test_name):
    # Nombre descriptivo: <fecha_hora>_<nombre_del_test>.png (sin caracteres inválidos).
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    safe_name = re.sub(r"[^\w\-]", "_", test_name)
    return f"{timestamp}_{safe_name}.png"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call":
        estado = "PASÓ" if report.passed else "FALLÓ" if report.failed else "OMITIDO"
        logger.info("Resultado %s: %s (%.2fs)", item.nodeid, estado, report.duration)

    # Solo para fallos en la ejecución o preparación de tests que usan navegador
    if report.when in ("setup", "call") and report.failed:
        driver = item.funcargs.get("driver")
        if driver is None:
            return

        file_path = os.path.join(SCREENSHOTS_DIR, _screenshot_name(item.name))
        try:
            driver.save_screenshot(file_path)
            logger.error("Test fallido. Captura guardada en: %s", file_path)
        except Exception as error:  # el navegador pudo haberse cerrado
            logger.error("No se pudo tomar la captura: %s", error)
            return

        # Incrusta la captura (base64) en el reporte HTML autocontenido
        pytest_html = item.config.pluginmanager.getplugin("html")
        if pytest_html is not None:
            extras = getattr(report, "extras", [])
            extras.append(pytest_html.extras.png(driver.get_screenshot_as_base64(), "Captura del fallo"))
            report.extras = extras
