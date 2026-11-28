# Pasos de login: reutilizan los mismos Page Objects que las pruebas de Pytest
from behave import given, then, when

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.data_loader import load_json

USUARIOS_VALIDOS = {u["username"]: u["password"] for u in load_json("login_data.json")["usuarios_validos"]}


@given("que el usuario está en la página de login")
def step_abrir_login(context):
    context.login_page = LoginPage(context.driver).open()
    # Página sobre la que se valida el mensaje de error (login o checkout)
    context.pagina_actual = context.login_page


@given('que el usuario inició sesión como "{usuario}"')
def step_login_previo(context, usuario):
    # La contraseña se toma de data/login_data.json
    login_page = LoginPage(context.driver).open()
    login_page.login(usuario, USUARIOS_VALIDOS[usuario])
    context.inventory = InventoryPage(context.driver)
    assert context.inventory.is_loaded(), f"No se pudo iniciar sesión con {usuario}"


@when('inicia sesión con el usuario "{usuario:Texto}" y la contraseña "{password:Texto}"')
def step_login(context, usuario, password):
    context.login_page.login(usuario, password)


@then('ve el catálogo de productos con el título "{titulo}"')
def step_ver_catalogo(context, titulo):
    inventory = InventoryPage(context.driver)
    assert inventory.is_loaded(), "No se redirigió al catálogo"
    assert inventory.get_page_title() == titulo, f"Título: '{inventory.get_page_title()}'"


@then('ve el mensaje de error "{error}"')
def step_ver_error(context, error):
    mensaje = context.pagina_actual.get_error_message()
    assert error in mensaje, f"Se esperaba '{error}' y se mostró '{mensaje}'"


@then("permanece en la página de login")
def step_sigue_en_login(context):
    assert context.login_page.is_displayed(), "No se muestra el formulario de login"
    assert InventoryPage.PATH not in context.driver.current_url, "No debería haber ingresado al catálogo"
