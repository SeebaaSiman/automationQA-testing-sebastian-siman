# Pruebas del catálogo de productos: contenido, navegación y ordenamiento
import pytest
from pytest_check import check

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.ui


def test_catalogo_visible(inventory_page):
    # Caso positivo: el catálogo muestra título, productos, menú y filtro.
    # Usa verificaciones "blandas" (pytest-check): si una falla, el test sigue
    # y al final informa todas las fallas juntas en el reporte.
    productos = inventory_page.get_products()

    check.equal(inventory_page.title, "Swag Labs", "Título de la pestaña incorrecto")
    check.equal(len(productos), 6, f"Se esperaban 6 productos y hay {len(productos)}")
    for producto in productos:
        with check:
            assert producto["name"], "Hay un producto sin nombre"
        with check:
            assert producto["price"] > 0, f"Precio inválido en {producto['name']}"
    check.is_true(inventory_page.is_menu_visible(), "El menú no está visible")
    check.is_true(inventory_page.is_sort_visible(), "El filtro de orden no está visible")


@pytest.mark.parametrize(
    "orden, descendente",
    [("lohi", False), ("hilo", True)],
    ids=["precio_menor_a_mayor", "precio_mayor_a_menor"],
)
def test_ordenar_por_precio(inventory_page, orden, descendente):
    # Caso positivo: el filtro ordena los productos por precio
    inventory_page.sort_by(orden)

    precios = inventory_page.get_product_prices()
    assert precios == sorted(precios, reverse=descendente), f"Precios mal ordenados: {precios}"


@pytest.mark.parametrize(
    "orden, descendente",
    [("az", False), ("za", True)],
    ids=["nombre_a_z", "nombre_z_a"],
)
def test_ordenar_por_nombre(inventory_page, orden, descendente):
    # Caso positivo: el filtro ordena los productos alfabéticamente
    inventory_page.sort_by(orden)

    nombres = inventory_page.get_product_names()
    assert nombres == sorted(nombres, reverse=descendente), f"Nombres mal ordenados: {nombres}"


def test_acceso_sin_login(driver):
    # Caso negativo: no se puede entrar al catálogo sin iniciar sesión
    InventoryPage(driver).open()

    login_page = LoginPage(driver)
    assert "You can only access '/inventory.html' when you are logged in." in login_page.get_error_message()
