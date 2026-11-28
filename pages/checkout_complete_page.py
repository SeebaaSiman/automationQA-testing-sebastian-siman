# Page Object de la confirmación de compra
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutCompletePage(BasePage):
    PATH = "checkout-complete.html"

    # Localizadores
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")
    BACK_HOME_BUTTON = (By.ID, "back-to-products")

    def get_confirmation_message(self):
        return self.get_text(self.COMPLETE_HEADER)

    def back_home(self):
        self.click(self.BACK_HOME_BUTTON)
