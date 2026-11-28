# Hooks de Behave: equivalen a los fixtures y hooks de conftest.py en Pytest.
#
# - before_all:      lee la configuración (navegador, headless) y prepara carpetas y log.
# - before_scenario: abre un navegador nuevo para cada escenario @ui y un cliente HTTP para cada @api.
# - after_step:      si un paso falla, guarda una captura de pantalla en reports/behave/screenshots/.
# - after_scenario:  cierra el navegador / la sesión HTTP.
import logging
import os
import re
import sys
from datetime import datetime

import parse
from behave import register_type
from behave.model_core import Status

# Permite importar pages/ y utils/ al ejecutar `behave` desde la raíz del proyecto
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from utils.api_client import ApiClient  # noqa: E402
from utils.config import REPORTS_ROOT  # noqa: E402
from utils.driver_factory import create_driver  # noqa: E402

BEHAVE_REPORTS_DIR = os.path.join(REPORTS_ROOT, "behave")
SCREENSHOTS_DIR = os.path.join(BEHAVE_REPORTS_DIR, "screenshots")

logger = logging.getLogger("behave.framework")


# Tipo "Texto": acepta cadenas vacías entre comillas (ej. usuario "" en los casos negativos)
@parse.with_pattern(r'[^"]*')
def parse_texto(texto):
    return texto


register_type(Texto=parse_texto)


def before_all(context):
    userdata = context.config.userdata
    context.browser = userdata.get("browser", os.getenv("BROWSER", "chrome"))
    context.headless = userdata.getbool("headless", os.getenv("HEADLESS", "false").lower() == "true")

    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

    # Log detallado de la última ejecución en reports/behave/ejecucion.log
    file_handler = logging.FileHandler(
        os.path.join(BEHAVE_REPORTS_DIR, "ejecucion.log"), mode="w", encoding="utf-8"
    )
    file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    root_logger = logging.getLogger()
    root_logger.addHandler(file_handler)
    root_logger.setLevel(logging.DEBUG)
    for noisy_logger in ("selenium", "urllib3"):
        logging.getLogger(noisy_logger).setLevel(logging.WARNING)

    logger.info("Ejecución Behave | navegador=%s | headless=%s", context.browser, context.headless)


def before_scenario(context, scenario):
    logger.info("===== INICIO: %s =====", scenario.name)
    if "ui" in scenario.effective_tags:
        context.driver = create_driver(context.browser, context.headless)
    if "api" in scenario.effective_tags:
        context.api_client = ApiClient()


def after_step(context, step):
    if step.status != Status.failed or not hasattr(context, "driver"):
        return
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nombre = re.sub(r"[^\w\-]", "_", context.scenario.name)
    file_path = os.path.join(SCREENSHOTS_DIR, f"{timestamp}_{nombre}.png")
    try:
        context.driver.save_screenshot(file_path)
        logger.error("Paso fallido: '%s'. Captura guardada en: %s", step.name, file_path)
    except Exception as error:  # el navegador pudo haberse cerrado
        logger.error("No se pudo tomar la captura: %s", error)


def after_scenario(context, scenario):
    logger.info("===== FIN: %s -> %s =====", scenario.name, scenario.status.name)
    if hasattr(context, "driver"):
        context.driver.quit()
    if hasattr(context, "api_client"):
        context.api_client.close()
