# language: es
@api
Característica: API REST de publicaciones (JSONPlaceholder)
  Como consumidor de la API
  Quiero consultar y crear publicaciones
  Para integrar los datos en mi aplicación

  @positivo
  Esquema del escenario: Consultar una publicación existente
    Cuando se consulta la publicación con id <id>
    Entonces la respuesta tiene el código de estado 200
    Y la publicación tiene el id <id> y todos sus campos

    Ejemplos:
      | id  |
      | 1   |
      | 50  |
      | 100 |

  @negativo
  Escenario: Consultar una publicación inexistente
    Cuando se consulta la publicación con id 99999
    Entonces la respuesta tiene el código de estado 404

  @positivo
  Escenario: Crear una publicación nueva
    Cuando se crea una publicación con el título "Publicación desde Behave" y el texto "Creada en un escenario BDD"
    Entonces la respuesta tiene el código de estado 201
    Y la publicación creada tiene el título "Publicación desde Behave"
