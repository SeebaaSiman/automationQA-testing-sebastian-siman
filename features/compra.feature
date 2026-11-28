# language: es
@ui @compra
Característica: Carrito y compra de productos
  Como cliente que inició sesión
  Quiero agregar productos al carrito y pagarlos
  Para completar mi pedido en la tienda

  Antecedentes:
    Dado que el usuario inició sesión como "standard_user"

  @positivo
  Escenario: Agregar varios productos al carrito
    Cuando agrega al carrito los productos:
      | producto              |
      | Sauce Labs Backpack   |
      | Sauce Labs Bike Light |
    Entonces el ícono del carrito muestra 2 productos
    Y el carrito contiene los productos agregados

  @positivo @e2e
  Escenario: Compra completa de punta a punta
    Cuando agrega al carrito los productos:
      | producto                |
      | Sauce Labs Backpack     |
      | Sauce Labs Bolt T-Shirt |
    Y completa el checkout con nombre "Juan", apellido "Perez" y código postal "1425"
    Entonces el resumen muestra los productos agregados y el total correcto
    Cuando confirma la compra
    Entonces ve el mensaje de confirmación "Thank you for your order!"

  @negativo
  Esquema del escenario: El checkout exige los datos obligatorios (<caso>)
    Cuando agrega al carrito los productos:
      | producto            |
      | Sauce Labs Backpack |
    Y completa el checkout con nombre "<nombre>", apellido "<apellido>" y código postal "<codigo_postal>"
    Entonces ve el mensaje de error "<error>"
    Y no avanza al resumen de la compra

    Ejemplos:
      | caso              | nombre | apellido | codigo_postal | error                          |
      | sin nombre        |        | Perez    | 1425          | Error: First Name is required  |
      | sin apellido      | Juan   |          | 1425          | Error: Last Name is required   |
      | sin código postal | Juan   | Perez    |               | Error: Postal Code is required |
