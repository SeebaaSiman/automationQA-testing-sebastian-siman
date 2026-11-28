# Fixtures compartidas por las pruebas de UI
import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

STANDARD_USER = "standard_user"
PASSWORD = "secret_sauce"


@pytest.fixture
def login_page(driver):
    # Página de login ya abierta
    return LoginPage(driver).open()


@pytest.fixture
def inventory_page(login_page):
    # Sesión iniciada con el usuario estándar; devuelve el catálogo cargado
    login_page.login(STANDARD_USER, PASSWORD)
    inventory = InventoryPage(login_page.driver)
    assert inventory.is_loaded(), "El catálogo no cargó después del login"
    return inventory
