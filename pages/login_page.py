# Page Object de la pantalla de login de Sauce Demo
import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class LoginPage(BasePage):
    PATH = ""

    # Localizadores
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "h3[data-test='error']")

    def login(self, username, password):
        # Completa el formulario de login y lo envía
        logger.info("Login con usuario: '%s'", username)
        self.type(self.USERNAME_INPUT, username)
        self.type(self.PASSWORD_INPUT, password, sensitive=True)
        self.click(self.LOGIN_BUTTON)

    def get_error_message(self):
        # Mensaje de error mostrado al fallar el login
        message = self.get_text(self.ERROR_MESSAGE)
        logger.info("Mensaje de error en login: %s", message)
        return message

    def is_displayed(self):
        # Indica si el formulario de login está visible
        return self.is_visible(self.LOGIN_BUTTON)
