# language: es
@ui @login
Característica: Inicio de sesión en Sauce Demo
  Como cliente de la tienda
  Quiero iniciar sesión con mi usuario
  Para poder ver el catálogo y comprar productos

  Antecedentes:
    Dado que el usuario está en la página de login

  @positivo
  Esquema del escenario: Login exitoso con un usuario válido
    Cuando inicia sesión con el usuario "<usuario>" y la contraseña "secret_sauce"
    Entonces ve el catálogo de productos con el título "Products"

    Ejemplos:
      | usuario                 |
      | standard_user           |
      | problem_user            |
      | performance_glitch_user |

  @negativo
  Esquema del escenario: Login rechazado por credenciales inválidas (<caso>)
    Cuando inicia sesión con el usuario "<usuario>" y la contraseña "<password>"
    Entonces ve el mensaje de error "<error>"
    Y permanece en la página de login

    Ejemplos:
      | caso                | usuario         | password         | error                                                       |
      | usuario bloqueado   | locked_out_user | secret_sauce     | Sorry, this user has been locked out.                       |
      | password incorrecta | standard_user   | clave_incorrecta | Username and password do not match any user in this service |
      | usuario vacío       |                 | secret_sauce     | Username is required                                        |
      | password vacía      | standard_user   |                  | Password is required                                        |
