# Page Object del paso 2 del checkout: resumen de la compra
import logging
import re

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


def _extract_amount(text):
    # Convierte un texto como 'Item total: $39.98' en 39.98
    match = re.search(r"\$([\d.]+)", text)
    return float(match.group(1)) if match else 0.0


class CheckoutOverviewPage(BasePage):
    PATH = "checkout-step-two.html"

    # Localizadores
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    SUBTOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX_LABEL = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='total-label']")
    FINISH_BUTTON = (By.ID, "finish")

    def get_item_names(self):
        return [element.text for element in self.find_all(self.ITEM_NAMES)]

    def get_item_prices(self):
        return [_extract_amount(element.text) for element in self.find_all(self.ITEM_PRICES)]

    def get_subtotal(self):
        return _extract_amount(self.get_text(self.SUBTOTAL_LABEL))

    def get_tax(self):
        return _extract_amount(self.get_text(self.TAX_LABEL))

    def get_total(self):
        return _extract_amount(self.get_text(self.TOTAL_LABEL))

    def finish(self):
        # Confirma la compra y devuelve la página de confirmación
        from pages.checkout_complete_page import CheckoutCompletePage

        logger.info("Finalizando compra")
        self.click(self.FINISH_BUTTON)
        page = CheckoutCompletePage(self.driver)
        page.wait_for_url(CheckoutCompletePage.PATH)
        return page
