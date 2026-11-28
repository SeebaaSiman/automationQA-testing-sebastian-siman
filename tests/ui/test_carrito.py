# Pruebas del carrito con productos leídos de data/productos.json
import pytest

from utils.data_loader import load_json

pytestmark = pytest.mark.ui

CASOS_PRODUCTOS = load_json("productos.json")


@pytest.mark.parametrize("caso", CASOS_PRODUCTOS, ids=[c["caso"] for c in CASOS_PRODUCTOS])
def test_agregar_productos_al_carrito(inventory_page, caso):
    # Caso positivo: los productos agregados se cuentan en el badge y aparecen en el carrito
    productos = caso["productos"]

    for producto in productos:
        inventory_page.add_product_to_cart(producto)
        assert inventory_page.get_product_button_text(producto) == "Remove"

    assert inventory_page.get_cart_count() == len(productos), "El badge del carrito no coincide"

    cart = inventory_page.go_to_cart()
    assert cart.get_items_count() == len(productos)
    assert sorted(cart.get_item_names()) == sorted(productos)


def test_remover_producto_desde_catalogo(inventory_page):
    # Caso positivo: al quitar el único producto el badge desaparece
    producto = "Sauce Labs Backpack"
    inventory_page.add_product_to_cart(producto)
    assert inventory_page.get_cart_count() == 1

    inventory_page.remove_product_from_cart(producto)

    assert inventory_page.get_cart_count() == 0, "El badge del carrito no desapareció"
    assert inventory_page.get_product_button_text(producto) == "Add to cart"


def test_remover_producto_desde_carrito(inventory_page):
    # Caso positivo: quitar un producto dentro del carrito deja solo los restantes
    inventory_page.add_product_to_cart("Sauce Labs Backpack")
    inventory_page.add_product_to_cart("Sauce Labs Bike Light")
    cart = inventory_page.go_to_cart()

    cart.remove_product("Sauce Labs Backpack")

    assert cart.get_item_names() == ["Sauce Labs Bike Light"]
