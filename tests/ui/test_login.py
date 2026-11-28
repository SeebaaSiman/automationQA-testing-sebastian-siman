# Pruebas de login (positivas y negativas) con datos leídos de data/login_data.json
import pytest

from pages.inventory_page import InventoryPage
from utils.data_loader import load_json

pytestmark = pytest.mark.ui

LOGIN_DATA = load_json("login_data.json")


@pytest.mark.parametrize(
    "usuario",
    LOGIN_DATA["usuarios_validos"],
    ids=[u["username"] for u in LOGIN_DATA["usuarios_validos"]],
)
def test_login_exitoso(login_page, usuario):
    # Caso positivo: cada usuario válido accede al catálogo
    login_page.login(usuario["username"], usuario["password"])

    inventory = InventoryPage(login_page.driver)
    assert inventory.is_loaded(), "No se redirigió al catálogo"
    assert "inventory.html" in inventory.current_url
    assert inventory.get_logo_text() == "Swag Labs"
    assert inventory.get_page_title() == "Products"


@pytest.mark.parametrize(
    "caso",
    LOGIN_DATA["usuarios_invalidos"],
    ids=[c["caso"] for c in LOGIN_DATA["usuarios_invalidos"]],
)
def test_login_invalido(login_page, caso):
    # Caso negativo: credenciales inválidas muestran el error correspondiente
    login_page.login(caso["username"], caso["password"])

    assert caso["error_esperado"] in login_page.get_error_message()
    assert "inventory.html" not in login_page.current_url, "No debería haber ingresado al catálogo"


def test_logout(inventory_page, login_page):
    # Caso positivo: al cerrar sesión se vuelve a la pantalla de login
    inventory_page.logout()

    assert login_page.is_displayed(), "No se mostró el formulario de login tras el logout"
    assert "inventory.html" not in login_page.current_url
