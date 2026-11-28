# Proyecto Final – Framework de Automatización de Pruebas

Framework de testing automatizado en **Python** que combina pruebas de **interfaz web** (Selenium WebDriver + Page Object Model) sobre [Sauce Demo](https://www.saucedemo.com) y pruebas de **API REST** (requests) sobre [JSONPlaceholder](https://jsonplaceholder.typicode.com), más escenarios **BDD** escritos en Gherkin con **Behave**, con reportes HTML, capturas de pantalla automáticas, logging e integración continua con GitHub Actions.

Trabajo Final Integrador del curso **Automation Testing – Talento Tech**.

## Propósito del proyecto

- Automatizar flujos completos de un e-commerce de práctica: login, catálogo, ordenamiento, carrito y compra (checkout) de punta a punta.
- Validar una API pública con los métodos GET, POST, PUT y DELETE, incluyendo escenarios de error y peticiones encadenadas.
- Describir los flujos principales en lenguaje natural (Gherkin, en español) con Behave, reutilizando los mismos Page Objects.
- Aplicar buenas prácticas: Page Object Model, datos de prueba externos (data-driven), pruebas independientes, reportes claros y logging para depurar.

## Tecnologías utilizadas

| Herramienta | Uso |
|---|---|
| **Python 3.10+** | Lenguaje principal |
| **Pytest** | Framework de testing (fixtures, parametrización, marcadores) |
| **Selenium WebDriver** | Automatización del navegador (Chrome, Edge o Firefox) |
| **Requests** | Pruebas de API REST |
| **pytest-html** | Reporte HTML con estado, duración, logs y capturas |
| **pytest-check** | Aserciones "blandas": el test sigue aunque falle una verificación y al final informa todas |
| **pytest-rerunfailures** | Reintenta tests que fallan por inestabilidad (se usa en CI con `--reruns 1`) |
| **Behave** | Pruebas BDD en Gherkin (`Característica` / `Escenario` / `Dado` / `Cuando` / `Entonces`) |
| **logging** (librería estándar) | Registro de los pasos de cada prueba |
| **Git + GitHub** | Control de versiones (ramas por funcionalidad) |
| **GitHub Actions** | Ejecución automática de las pruebas en cada push |

## Estructura del proyecto

```
├── .github/workflows/tests.yml   # Pipeline de CI: instala, ejecuta pruebas y publica reportes
├── features/                     # Pruebas BDD con Behave (Gherkin en español)
│   ├── environment.py            #   hooks: navegador por escenario, capturas en fallos, log
│   ├── login.feature
│   ├── compra.feature            #   carrito, compra E2E y datos obligatorios del checkout
│   ├── api.feature
│   └── steps/                    #   definición de pasos (reutilizan pages/ y utils/)
├── data/                         # Datos de prueba externos
│   ├── login_data.json           #   usuarios válidos e inválidos con el error esperado
│   ├── productos.json            #   combinaciones de productos para el carrito
│   ├── checkout_data.csv         #   datos del comprador (válidos y con campos faltantes)
│   └── api_posts.json            #   payloads para POST / PUT de la API
├── pages/                        # Page Object Model (una clase por página)
│   ├── base_page.py              #   acciones genéricas: esperas, click, escribir, leer texto
│   ├── login_page.py
│   ├── inventory_page.py         #   catálogo: productos, ordenamiento, carrito, logout
│   ├── cart_page.py
│   ├── checkout_info_page.py     #   paso 1: datos del comprador
│   ├── checkout_overview_page.py #   paso 2: resumen y totales
│   └── checkout_complete_page.py #   confirmación de compra
├── tests/
│   ├── ui/                       # Pruebas de interfaz (marcador: ui)
│   │   ├── conftest.py           #   fixtures login_page e inventory_page (sesión iniciada)
│   │   ├── test_login.py
│   │   ├── test_inventario.py
│   │   ├── test_carrito.py
│   │   ├── test_checkout.py
│   │   └── test_demo_fallo.py    #   falla a propósito para mostrar la captura (excluido por defecto)
│   └── api/                      # Pruebas de API (marcador: api)
│       ├── conftest.py           #   fixture api_client
│       └── test_posts_api.py
├── utils/
│   ├── config.py                 # URLs, timeouts y rutas
│   ├── data_loader.py            # Lectura de JSON y CSV
│   ├── api_client.py             # Cliente HTTP con logging de peticiones/respuestas
│   └── driver_factory.py         # Creación del WebDriver (compartida por Pytest y Behave)
├── conftest.py                   # Driver, opciones --browser/--headless, capturas, reporte y log
├── pytest.ini                    # Configuración de Pytest, marcadores y logging
├── behave.ini                    # Configuración de Behave (formato, reporte JUnit, navegador)
└── requirements.txt
```

## Casos de prueba

### UI – Sauce Demo (26 casos)

| Archivo | Prueba | Tipo |
|---|---|---|
| `test_login.py` | Login exitoso con 5 usuarios (desde JSON) | Positivo |
| | Login inválido: usuario bloqueado, contraseña incorrecta, usuario inexistente, usuario vacío, contraseña vacía (desde JSON) | **Negativo** |
| | Logout desde el menú lateral | Positivo |
| `test_inventario.py` | Catálogo visible: título, 6 productos, menú y filtro (aserciones blandas con pytest-check) | Positivo |
| | Ordenar por precio (asc/desc) y por nombre (A-Z/Z-A) | Positivo |
| | Acceso a `/inventory.html` sin login | **Negativo** |
| `test_carrito.py` | Agregar 1, 2 y 3 productos (desde JSON): badge y contenido del carrito | Positivo |
| | Quitar producto desde el catálogo y desde el carrito | Positivo |
| `test_checkout.py` | **Compra completa E2E**: login → carrito → datos → resumen (valida subtotal y total) → confirmación (desde CSV) | Positivo |
| | Checkout sin nombre / apellido / código postal (desde CSV) | **Negativo** |

### API – JSONPlaceholder (11 casos)

| Prueba | Método | Validaciones |
|---|---|---|
| Obtener post por id | GET | 200, header JSON, tiempo de respuesta, estructura y tipos |
| Listar posts | GET | 200, 100 elementos, estructura de cada uno, ids únicos |
| Filtrar posts por usuario (3 usuarios) | GET | todos los posts pertenecen al usuario |
| Post inexistente / endpoint inexistente | GET | **404** (escenario de error) |
| Crear post | POST | **201**, datos devueltos iguales a los enviados, id asignado |
| Actualizar post | PUT | 200, recurso actualizado |
| Eliminar post | DELETE | 200, cuerpo vacío |
| **Flujo encadenado** | GET → GET → GET → POST | usuario → sus posts → comentarios del post → crear comentario en ese post |

### BDD – Behave (17 escenarios)

Los escenarios están escritos en Gherkin en español (`# language: es`) y los pasos reutilizan los mismos Page Objects y el `ApiClient`. Ejemplo de `features/compra.feature`:

```gherkin
Escenario: Compra completa de punta a punta
  Cuando agrega al carrito los productos:
    | producto                |
    | Sauce Labs Backpack     |
    | Sauce Labs Bolt T-Shirt |
  Y completa el checkout con nombre "Juan", apellido "Perez" y código postal "1425"
  Entonces el resumen muestra los productos agregados y el total correcto
  Cuando confirma la compra
  Entonces ve el mensaje de confirmación "Thank you for your order!"
```

| Feature | Escenarios | Tipo |
|---|---|---|
| `login.feature` | Login exitoso con 3 usuarios (`Esquema del escenario` + `Ejemplos`) | Positivo |
| | Login rechazado: usuario bloqueado, contraseña incorrecta, usuario vacío, contraseña vacía | **Negativo** |
| `compra.feature` | Agregar productos al carrito y compra completa E2E | Positivo |
| | Checkout sin nombre / apellido / código postal | **Negativo** |
| `api.feature` | Consultar 3 publicaciones (GET) y crear una (POST) | Positivo |
| | Consultar una publicación inexistente (404) | **Negativo** |

## Instalación

Requisitos: Python 3.10 o superior y un navegador instalado (Chrome por defecto; también Edge o Firefox).
No hace falta descargar drivers: **Selenium Manager** los obtiene automáticamente.

```bash
git clone https://github.com/SeebaaSiman/pre-entrega-automation-testing-sebastian-siman.git
cd pre-entrega-automation-testing-sebastian-siman

python -m venv venv
# Windows (PowerShell)
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

## Ejecución de las pruebas

```bash
pytest                          # todas las pruebas (UI + API)
pytest -m ui                    # solo UI
pytest -m api                   # solo API
pytest tests/ui/test_checkout.py                 # un archivo
pytest -k "login_invalido"                       # por nombre
pytest --browser edge           # otro navegador: chrome | edge | firefox
pytest --headless               # sin abrir la ventana del navegador
pytest -m demo_fallo            # test que falla a propósito para ver la captura en el reporte
pytest --reruns 1               # reintenta una vez los tests fallidos (pytest-rerunfailures)
```

También se pueden usar variables de entorno: `BROWSER=firefox` y `HEADLESS=true`.

**Escenarios BDD (Behave)**

```bash
behave                                       # todos los escenarios
behave --tags=@login                         # por etiqueta: @ui, @api, @login, @compra, @positivo, @negativo, @e2e
behave features/compra.feature               # una feature
behave -D browser=edge -D headless=true      # otro navegador / sin interfaz
```

## Reportes y cómo interpretarlos

Cada ejecución crea una carpeta nueva con la fecha y hora:

```
reports/2025-06-01_18-30-00/
├── reporte.html        # reporte visual (autocontenido, se abre con cualquier navegador)
├── ejecucion.log       # log detallado de todos los pasos
└── screenshots/        # capturas de los tests fallidos: <fecha_hora>_<nombre_del_test>.png
```

Behave guarda sus resultados en `reports/behave/`: un reporte **JUnit XML** por feature (`TESTS-<feature>.xml`), el `ejecucion.log` de la última ejecución y las capturas de los pasos fallidos en `screenshots/`. En la consola, el formato `pretty` muestra cada paso en verde (pasó) o rojo (falló).

**reporte.html**

- **Summary**: cantidad de tests ejecutados y cuántos *Passed*, *Failed*, *Skipped* y *Errors*, más la duración total.
- **Environment**: versión de Python, navegador usado, modo headless, sitio y API bajo prueba.
- **Results**: una fila por test con su resultado (verde = pasó, rojo = falló) y su **duración**. Los casos parametrizados muestran el dato usado entre corchetes, por ejemplo `test_login_invalido[usuario_bloqueado]`.
- Al expandir un test fallido se ve el **mensaje de la aserción**, el traceback, la **captura de pantalla incrustada** y el log de los pasos que ejecutó ese test. En los tests con pytest-check aparecen **todas** las verificaciones que fallaron, no solo la primera.
- Con `--reruns`, un test reintentado figura como *Rerun*: indica un fallo intermitente (no un error del código).

**ejecucion.log**

Registra en orden cada paso: inicio y fin de cada test, navegador abierto, URL visitada, acciones (login, agregar al carrito, ordenar, checkout), cada petición HTTP con su status y tiempo de respuesta, el resultado de cada test y la ruta de la captura cuando falla. Las contraseñas se ocultan (`****`).

## Integración continua (GitHub Actions)

El workflow `.github/workflows/tests.yml` se ejecuta en cada **push a `main`**, en cada **pull request** y manualmente desde la pestaña *Actions*:

1. Instala Python 3.12 y las dependencias.
2. Ejecuta todas las pruebas de Pytest en Chrome headless, con un reintento para fallos intermitentes (`--reruns 1`).
3. Ejecuta los escenarios BDD con Behave.
4. Publica la carpeta `reports/` como **artefacto** (`reporte-pruebas-<n°>`), incluso si alguna prueba falla. Se descarga desde la página de la ejecución en *Actions → Artifacts*.

## Buenas prácticas aplicadas

- **Page Object Model**: los tests no contienen localizadores; solo llaman a métodos de las páginas (`login()`, `add_product_to_cart()`, `proceed_to_checkout()`...).
- **Pruebas independientes**: cada test abre su propio navegador e inicia su propia sesión, así la falla de uno no afecta a los demás.
- **Esperas explícitas** (`WebDriverWait`) en lugar de pausas fijas.
- **Data-driven testing**: los datos viven en `data/` y se inyectan con `@pytest.mark.parametrize`; para agregar un caso basta con sumar una fila al JSON/CSV. En Behave, los casos se agregan como filas de la tabla `Ejemplos`.
- **Aserciones blandas** (pytest-check) en los tests con varias verificaciones independientes, para ver todos los problemas en una sola ejecución.
- **Reutilización**: Pytest y Behave comparten Page Objects, `ApiClient` y la creación del navegador (`utils/driver_factory.py`).
- **Fácil de extender**: para una nueva página se crea una clase que hereda de `BasePage`; para un nuevo endpoint se reutiliza `ApiClient`.

## Autor

Sebastian Siman
