# Pasos del carrito y del checkout: reutilizan los Page Objects de pages/
from behave import then, when

from pages.checkout_info_page import CheckoutInfoPage
from pages.checkout_overview_page import CheckoutOverviewPage


@when("agrega al carrito los productos:")
def step_agregar_productos(context):
    # Los productos vienen de la tabla del paso en el .feature
    context.precios_catalogo = {p["name"]: p["price"] for p in context.inventory.get_products()}
    context.productos = [fila["producto"] for fila in context.table]
    for producto in context.productos:
        context.inventory.add_product_to_cart(producto)


@then("el ícono del carrito muestra {cantidad:d} productos")
def step_badge_carrito(context, cantidad):
    actual = context.inventory.get_cart_count()
    assert actual == cantidad, f"El carrito muestra {actual} y se esperaban {cantidad}"


@then("el carrito contiene los productos agregados")
def step_carrito_contiene(context):
    context.cart = context.inventory.go_to_cart()
    assert sorted(context.cart.get_item_names()) == sorted(context.productos)


@when('completa el checkout con nombre "{nombre:Texto}", apellido "{apellido:Texto}" y código postal "{codigo_postal:Texto}"')
def step_completar_checkout(context, nombre, apellido, codigo_postal):
    cart = getattr(context, "cart", None) or context.inventory.go_to_cart()
    context.checkout_info = cart.proceed_to_checkout()
    context.checkout_info.fill_form(nombre, apellido, codigo_postal)
    context.checkout_info.continue_checkout()
    context.pagina_actual = context.checkout_info


@then("el resumen muestra los productos agregados y el total correcto")
def step_validar_resumen(context):
    context.overview = CheckoutOverviewPage(context.driver)
    context.overview.wait_for_url(CheckoutOverviewPage.PATH)

    assert sorted(context.overview.get_item_names()) == sorted(context.productos)
    subtotal_esperado = round(sum(context.precios_catalogo[p] for p in context.productos), 2)
    subtotal = context.overview.get_subtotal()
    assert subtotal == subtotal_esperado, f"Subtotal {subtotal}, se esperaba {subtotal_esperado}"
    total_esperado = round(subtotal + context.overview.get_tax(), 2)
    assert context.overview.get_total() == total_esperado, "El total no es subtotal + impuestos"


@when("confirma la compra")
def step_confirmar_compra(context):
    context.complete = context.overview.finish()


@then('ve el mensaje de confirmación "{mensaje}"')
def step_ver_confirmacion(context, mensaje):
    assert context.complete.get_confirmation_message() == mensaje


@then("no avanza al resumen de la compra")
def step_no_avanza(context):
    assert CheckoutInfoPage.PATH in context.driver.current_url, "No debería avanzar al resumen"
