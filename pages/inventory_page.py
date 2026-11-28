# Page Object del catálogo de productos (inventory.html)
import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class InventoryPage(BasePage):
    PATH = "inventory.html"

    # Localizadores
    APP_LOGO = (By.CLASS_NAME, "app_logo")
    TITLE = (By.CLASS_NAME, "title")
    PRODUCTS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    PRODUCT_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    PRODUCT_PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    SORT_DROPDOWN = (By.CLASS_NAME, "product_sort_container")
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")

    @staticmethod
    def _product_button(product_name):
        # Botón 'Add to cart' / 'Remove' de un producto, buscado por su nombre
        return (
            By.XPATH,
            f"//div[@data-test='inventory-item-name' and text()='{product_name}']"
            "/ancestor::div[@data-test='inventory-item']//button",
        )

    # ---------- Estado de la página ----------
    def is_loaded(self):
        # Espera a que el catálogo esté cargado
        self.wait_for_url(self.PATH)
        return self.is_visible(self.TITLE)

    def get_page_title(self):
        return self.get_text(self.TITLE)

    def get_logo_text(self):
        return self.get_text(self.APP_LOGO)

    def is_menu_visible(self):
        return self.is_visible(self.MENU_BUTTON)

    def is_sort_visible(self):
        return self.is_visible(self.SORT_DROPDOWN)

    # ---------- Productos ----------
    def get_products(self):
        # Lista de productos visibles como diccionarios {name, price}
        products = []
        for item in self.find_all(self.PRODUCTS):
            name = item.find_element(*self.PRODUCT_NAME).text
            price = float(item.find_element(*self.PRODUCT_PRICE).text.replace("$", ""))
            products.append({"name": name, "price": price})
        logger.info("Productos en catálogo: %d", len(products))
        return products

    def get_product_names(self):
        return [product["name"] for product in self.get_products()]

    def get_product_prices(self):
        return [product["price"] for product in self.get_products()]

    def sort_by(self, option_value):
        # Ordena el catálogo. Valores válidos: az, za, lohi, hilo
        logger.info("Ordenando catálogo por: %s", option_value)
        Select(self.find(self.SORT_DROPDOWN)).select_by_value(option_value)

    # ---------- Carrito ----------
    def add_product_to_cart(self, product_name):
        logger.info("Agregando al carrito: %s", product_name)
        self.click(self._product_button(product_name))

    def remove_product_from_cart(self, product_name):
        logger.info("Quitando del carrito: %s", product_name)
        self.click(self._product_button(product_name))

    def get_product_button_text(self, product_name):
        return self.get_text(self._product_button(product_name))

    def get_cart_count(self):
        # Número del badge del carrito (0 si el badge no existe)
        if self.count(self.CART_BADGE) == 0:
            return 0
        return int(self.get_text(self.CART_BADGE))

    def go_to_cart(self):
        # Navega al carrito y devuelve su Page Object
        from pages.cart_page import CartPage  # import local para evitar ciclos

        logger.info("Navegando al carrito")
        self.click(self.CART_LINK)
        cart = CartPage(self.driver)
        cart.wait_for_url(CartPage.PATH)
        return cart

    # ---------- Sesión ----------
    def logout(self):
        # Cierra la sesión desde el menú lateral
        logger.info("Cerrando sesión")
        self.click(self.MENU_BUTTON)
        self.click(self.LOGOUT_LINK)
