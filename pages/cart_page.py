# Page Object del carrito de compras (cart.html)
import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class CartPage(BasePage):
    PATH = "cart.html"

    # Localizadores
    CART_ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping")

    @staticmethod
    def _remove_button(product_name):
        return (
            By.XPATH,
            f"//div[@data-test='inventory-item-name' and text()='{product_name}']"
            "/ancestor::div[@data-test='inventory-item']//button",
        )

    def wait_until_loaded(self):
        # Sauce Demo es una app React: la URL cambia a cart.html antes de que se dibuje el carrito,
        # y el catálogo usa los mismos data-test. Se espera un elemento exclusivo del carrito
        # (botón Checkout) para no leer productos del catálogo que ya no existen (StaleElement).
        self.wait_for_url(self.PATH)
        self.find(self.CHECKOUT_BUTTON)
        return self

    def get_items_count(self):
        return self.count(self.CART_ITEMS)

    def get_item_names(self):
        names = [element.text for element in self.driver.find_elements(*self.ITEM_NAMES)]
        logger.info("Productos en el carrito: %s", names)
        return names

    def remove_product(self, product_name):
        logger.info("Quitando del carrito: %s", product_name)
        self.click(self._remove_button(product_name))

    def continue_shopping(self):
        self.click(self.CONTINUE_SHOPPING_BUTTON)

    def proceed_to_checkout(self):
        # Avanza al primer paso del checkout y devuelve su Page Object
        from pages.checkout_info_page import CheckoutInfoPage

        logger.info("Iniciando checkout")
        self.click(self.CHECKOUT_BUTTON)
        page = CheckoutInfoPage(self.driver)
        page.wait_for_url(CheckoutInfoPage.PATH)
        return page
