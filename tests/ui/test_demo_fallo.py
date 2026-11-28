# Test que falla a propósito para demostrar la captura automática de pantalla.
#
# No se ejecuta por defecto (pytest.ini excluye el marcador demo_fallo).
# Para verlo en acción:  pytest -m demo_fallo

import pytest

pytestmark = [pytest.mark.ui, pytest.mark.demo_fallo]


def test_demo_fallo_captura_pantalla(inventory_page):
    # Fallo intencional: espera 99 productos en el badge del carrito
    inventory_page.add_product_to_cart("Sauce Labs Backpack")

    assert inventory_page.get_cart_count() == 99, "Fallo intencional para generar la captura de pantalla"
