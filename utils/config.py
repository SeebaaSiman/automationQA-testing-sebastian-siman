# Configuración central del framework (URLs, tiempos de espera, rutas)
import os

# Raíz del proyecto (carpeta que contiene este paquete utils/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Sitio web bajo prueba (UI)
BASE_URL = "https://www.saucedemo.com/"

# API pública bajo prueba
API_BASE_URL = "https://jsonplaceholder.typicode.com"

# Tiempo máximo (segundos) de las esperas explícitas de Selenium
DEFAULT_TIMEOUT = 10

# Tiempo máximo (segundos) para las peticiones HTTP
API_TIMEOUT = 10

# Carpetas de datos de prueba y de reportes
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
REPORTS_ROOT = os.path.join(PROJECT_ROOT, "reports")
