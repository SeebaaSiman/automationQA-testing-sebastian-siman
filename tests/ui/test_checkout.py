# Pruebas del flujo de compra completo con datos de data/checkout_data.csv
import pytest
from pytest_check import check

from utils.data_loader import load_csv

pytestmark = pytest.mark.ui

CHECKOUT_DATA = load_csv("checkout_data.csv")
DATOS_VALIDOS = [fila for fila in CHECKOUT_DATA if fila["resultado_esperado"] == "OK"]
DATOS_INVALIDOS = [fila for fila in CHECKOUT_DATA if fila["resultado_esperado"] != "OK"]

PRODUCTOS_COMPRA = ["Sauce Labs Backpack", "Sauce Labs Bike Light"]


@pytest.mark.parametrize("datos", DATOS_VALIDOS, ids=[d["caso"] for d in DATOS_VALIDOS])
def test_compra_completa(inventory_page, datos):
    # Flujo completo (E2E): login -> agregar productos -> carrito -> checkout -> confirmación
    precios_catalogo = {p["name"]: p["price"] for p in inventory_page.get_products()}
    for producto in PRODUCTOS_COMPRA:
        inventory_page.add_product_to_cart(producto)

    cart = inventory_page.go_to_cart()
    assert sorted(cart.get_item_names()) == sorted(PRODUCTOS_COMPRA)

    checkout_info = cart.proceed_to_checkout()
    checkout_info.fill_form(datos["first_name"], datos["last_name"], datos["postal_code"])
    overview = checkout_info.continue_to_overview()

    # El resumen debe listar los mismos productos y sumar bien los importes.
    # Verificaciones blandas (pytest-check): se informan todas las diferencias juntas.
    subtotal_esperado = round(sum(precios_catalogo[p] for p in PRODUCTOS_COMPRA), 2)
    check.equal(sorted(overview.get_item_names()), sorted(PRODUCTOS_COMPRA), "Productos del resumen")
    check.equal(sorted(overview.get_item_prices()), sorted(precios_catalogo[p] for p in PRODUCTOS_COMPRA),
                "Precios del resumen distintos a los del catálogo")
    check.equal(overview.get_subtotal(), subtotal_esperado, "Subtotal mal calculado")
    check.equal(overview.get_total(), round(overview.get_subtotal() + overview.get_tax(), 2),
                "Total distinto a subtotal + impuestos")

    complete = overview.finish()
    assert complete.get_confirmation_message() == "Thank you for your order!"


@pytest.mark.parametrize("datos", DATOS_INVALIDOS, ids=[d["caso"] for d in DATOS_INVALIDOS])
def test_checkout_datos_obligatorios(inventory_page, datos):
    # Caso negativo: el checkout no avanza si falta un dato obligatorio
    inventory_page.add_product_to_cart("Sauce Labs Backpack")
    checkout_info = inventory_page.go_to_cart().proceed_to_checkout()

    checkout_info.fill_form(datos["first_name"], datos["last_name"], datos["postal_code"])
    checkout_info.continue_checkout()

    assert checkout_info.get_error_message() == datos["resultado_esperado"]
    assert checkout_info.PATH in checkout_info.current_url, "No debería avanzar al resumen"
