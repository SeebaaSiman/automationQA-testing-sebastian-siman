# Pasos de la API: reutilizan el ApiClient de utils/api_client.py
from behave import then, when

ESQUEMA_POST = {"userId": int, "id": int, "title": str, "body": str}


@when("se consulta la publicación con id {post_id:d}")
def step_consultar_post(context, post_id):
    context.response = context.api_client.get(f"/posts/{post_id}")


@when('se crea una publicación con el título "{titulo}" y el texto "{texto}"')
def step_crear_post(context, titulo, texto):
    context.response = context.api_client.post("/posts", {"title": titulo, "body": texto, "userId": 1})


@then("la respuesta tiene el código de estado {status:d}")
def step_validar_status(context, status):
    actual = context.response.status_code
    assert actual == status, f"Status {actual}, se esperaba {status}"
    assert "application/json" in context.response.headers["Content-Type"]


@then("la publicación tiene el id {post_id:d} y todos sus campos")
def step_validar_post(context, post_id):
    post = context.response.json()
    for campo, tipo in ESQUEMA_POST.items():
        assert campo in post, f"Falta el campo '{campo}'"
        assert isinstance(post[campo], tipo), f"'{campo}' debería ser {tipo.__name__}"
    assert post["id"] == post_id


@then('la publicación creada tiene el título "{titulo}"')
def step_validar_creado(context, titulo):
    creado = context.response.json()
    assert creado["title"] == titulo
    assert "id" in creado, "La API no asignó un id"
