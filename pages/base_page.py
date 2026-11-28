# Clase base del Page Object Model.
#
# Centraliza las interacciones genéricas con Selenium (esperas explícitas,
# clicks, escritura, lectura de textos) para que las páginas concretas solo
# declaren sus localizadores y sus acciones de negocio.

import logging

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.config import BASE_URL, DEFAULT_TIMEOUT

logger = logging.getLogger(__name__)


class BasePage:
    # Acciones comunes a todas las páginas del sitio.

    # Ruta relativa de la página respecto de BASE_URL (cada página la redefine)
    PATH = ""

    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    # ---------- Navegación ----------
    def open(self):
        # Abre la página directamente por URL.
        url = BASE_URL + self.PATH
        logger.info("Abriendo URL: %s", url)
        self.driver.get(url)
        return self

    def wait_for_url(self, fragment):
        # Espera hasta que la URL actual contenga el fragmento indicado.
        self.wait.until(EC.url_contains(fragment))

    @property
    def current_url(self):
        return self.driver.current_url

    @property
    def title(self):
        return self.driver.title

    # ---------- Búsqueda de elementos ----------
    def find(self, locator):
        # Devuelve un elemento visible (espera explícita).
        logger.debug("Buscando elemento visible: %s", locator)
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        # Devuelve todos los elementos presentes que coinciden con el localizador.
        logger.debug("Buscando elementos: %s", locator)
        return self.wait.until(EC.presence_of_all_elements_located(locator))

    def count(self, locator):
        # Cantidad de elementos presentes en este momento (sin esperar).
        return len(self.driver.find_elements(*locator))

    def is_visible(self, locator, timeout=3):
        # Indica si un elemento se vuelve visible dentro del tiempo indicado.
        try:
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    # ---------- Acciones ----------
    def click(self, locator):
        # Hace click cuando el elemento es clickeable
        logger.debug("Click en: %s", locator)
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text, sensitive=False):
        # Limpia el campo y escribe el texto indicado (sensitive=True oculta el valor en el log)
        logger.debug("Escribiendo '%s' en: %s", "****" if sensitive else text, locator)
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        # Texto visible de un elemento
        return self.find(locator).text
