# Page Object del paso 1 del checkout: datos del comprador
import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class CheckoutInfoPage(BasePage):
    PATH = "checkout-step-one.html"

    # Localizadores
    FIRST_NAME_INPUT = (By.ID, "first-name")
    LAST_NAME_INPUT = (By.ID, "last-name")
    POSTAL_CODE_INPUT = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "h3[data-test='error']")

    def fill_form(self, first_name, last_name, postal_code):
        logger.info(
            "Completando datos de checkout: nombre='%s', apellido='%s', CP='%s'",
            first_name, last_name, postal_code,
        )
        self.type(self.FIRST_NAME_INPUT, first_name)
        self.type(self.LAST_NAME_INPUT, last_name)
        self.type(self.POSTAL_CODE_INPUT, postal_code)

    def continue_checkout(self):
        # Envía el formulario. Si los datos son válidos se pasa al resumen
        self.click(self.CONTINUE_BUTTON)

    def continue_to_overview(self):
        # Envía el formulario y devuelve el Page Object del resumen
        from pages.checkout_overview_page import CheckoutOverviewPage

        self.continue_checkout()
        page = CheckoutOverviewPage(self.driver)
        page.wait_for_url(CheckoutOverviewPage.PATH)
        return page

    def get_error_message(self):
        message = self.get_text(self.ERROR_MESSAGE)
        logger.info("Mensaje de error en checkout: %s", message)
        return message
