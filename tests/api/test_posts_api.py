# Pruebas de la API pública JSONPlaceholder (https://jsonplaceholder.typicode.com).
#
# Cubre GET, POST, PUT y DELETE, validando códigos de estado, headers,
# estructura y contenido del JSON, escenarios de error y un flujo encadenado.

import pytest

from utils.data_loader import load_json

pytestmark = pytest.mark.api

API_DATA = load_json("api_posts.json")

# Estructura esperada de cada recurso: campo -> tipo
ESQUEMA_POST = {"userId": int, "id": int, "title": str, "body": str}
ESQUEMA_COMENTARIO = {"postId": int, "id": int, "name": str, "email": str, "body": str}
TIEMPO_MAXIMO_SEGUNDOS = 5


def validar_esquema(objeto, esquema):
    # Verifica que el JSON tenga todos los campos esperados con el tipo correcto
    for campo, tipo in esquema.items():
        assert campo in objeto, f"Falta el campo '{campo}' en {objeto}"
        assert isinstance(objeto[campo], tipo), f"'{campo}' debería ser {tipo.__name__}"


def validar_respuesta_json(response, status_esperado):
    # Validaciones comunes: código de estado, header JSON y tiempo de respuesta
    assert response.status_code == status_esperado, (
        f"Status {response.status_code}, se esperaba {status_esperado}"
    )
    assert "application/json" in response.headers["Content-Type"]
    assert response.elapsed.total_seconds() < TIEMPO_MAXIMO_SEGUNDOS, "La API respondió demasiado lento"


# ---------------------------------------------------------------------------
# GET
# ---------------------------------------------------------------------------
def test_obtener_post_por_id(api_client):
    # GET /posts/1: devuelve el post solicitado con la estructura correcta
    response = api_client.get("/posts/1")

    validar_respuesta_json(response, 200)
    post = response.json()
    validar_esquema(post, ESQUEMA_POST)
    assert post["id"] == 1
    assert post["title"].strip() != ""


def test_listar_posts(api_client):
    # GET /posts: devuelve la lista completa (100 posts) y todos con la misma estructura
    response = api_client.get("/posts")

    validar_respuesta_json(response, 200)
    posts = response.json()
    assert isinstance(posts, list)
    assert len(posts) == 100
    for post in posts:
        validar_esquema(post, ESQUEMA_POST)
    assert len({post["id"] for post in posts}) == len(posts), "Hay ids repetidos"


@pytest.mark.parametrize("user_id", API_DATA["usuarios_a_consultar"])
def test_filtrar_posts_por_usuario(api_client, user_id):
    # GET /posts?userId=N: todos los posts devueltos pertenecen a ese usuario
    response = api_client.get("/posts", params={"userId": user_id})

    validar_respuesta_json(response, 200)
    posts = response.json()
    assert len(posts) > 0, f"El usuario {user_id} no tiene posts"
    assert all(post["userId"] == user_id for post in posts)


def test_obtener_post_inexistente(api_client):
    # Escenario de error: GET de un recurso que no existe devuelve 404 y cuerpo vacío
    response = api_client.get("/posts/99999")

    assert response.status_code == 404
    assert response.json() == {}


def test_endpoint_inexistente(api_client):
    # Escenario de error: una ruta inválida devuelve 404
    response = api_client.get("/ruta-que-no-existe")

    assert response.status_code == 404


# ---------------------------------------------------------------------------
# POST / PUT / DELETE
# ---------------------------------------------------------------------------
def test_crear_post(api_client):
    # POST /posts: crea un recurso, responde 201 y devuelve los datos enviados con un id nuevo
    nuevo_post = API_DATA["nuevo_post"]

    response = api_client.post("/posts", nuevo_post)

    validar_respuesta_json(response, 201)
    creado = response.json()
    validar_esquema(creado, ESQUEMA_POST)
    assert creado["title"] == nuevo_post["title"]
    assert creado["body"] == nuevo_post["body"]
    assert creado["userId"] == nuevo_post["userId"]
    assert creado["id"] == 101, "JSONPlaceholder asigna el id 101 al nuevo recurso"


def test_actualizar_post(api_client):
    # PUT /posts/1: reemplaza el recurso y devuelve los datos actualizados
    post_actualizado = API_DATA["post_actualizado"]

    response = api_client.put("/posts/1", post_actualizado)

    validar_respuesta_json(response, 200)
    assert response.json() == post_actualizado


def test_eliminar_post(api_client):
    # DELETE /posts/1: responde 200 con un cuerpo vacío
    response = api_client.delete("/posts/1")

    validar_respuesta_json(response, 200)
    assert response.json() == {}


# ---------------------------------------------------------------------------
# Encadenamiento de peticiones
# ---------------------------------------------------------------------------
def test_flujo_encadenado_usuario_post_comentarios(api_client):
    # Cada petición usa datos de la anterior: usuario -> sus posts -> comentarios -> nuevo comentario
    # 1. Obtener un usuario
    usuario = api_client.get("/users/1")
    validar_respuesta_json(usuario, 200)
    user_id = usuario.json()["id"]

    # 2. Obtener los posts de ese usuario y elegir el primero
    posts = api_client.get("/posts", params={"userId": user_id})
    validar_respuesta_json(posts, 200)
    primer_post = posts.json()[0]
    assert primer_post["userId"] == user_id

    # 3. Obtener los comentarios de ese post
    comentarios = api_client.get(f"/posts/{primer_post['id']}/comments")
    validar_respuesta_json(comentarios, 200)
    assert len(comentarios.json()) > 0
    for comentario in comentarios.json():
        validar_esquema(comentario, ESQUEMA_COMENTARIO)
        assert comentario["postId"] == primer_post["id"]

    # 4. Crear un comentario nuevo asociado a ese post
    nuevo_comentario = {**API_DATA["nuevo_comentario"], "postId": primer_post["id"]}
    creado = api_client.post("/comments", nuevo_comentario)
    validar_respuesta_json(creado, 201)
    assert creado.json()["postId"] == primer_post["id"]
    assert creado.json()["email"] == nuevo_comentario["email"]
