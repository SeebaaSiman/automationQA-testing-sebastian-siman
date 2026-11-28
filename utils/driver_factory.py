# Creación del WebDriver, compartida por Pytest (conftest.py) y Behave (features/environment.py).
# Selenium Manager descarga automáticamente el driver que corresponde al navegador instalado.
from selenium import webdriver

NAVEGADORES_SOPORTADOS = ["chrome", "edge", "firefox"]


def _chromium_options(options, headless):
    # Opciones comunes para Chrome y Edge.
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    # Evita el popup de "contraseña filtrada" que bloquea la UI después del login
    options.add_argument("--disable-features=PasswordLeakDetection")
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )
    return options


def create_driver(browser="chrome", headless=False):
    # Crea el WebDriver solicitado (chrome, edge o firefox).
    if browser == "chrome":
        return webdriver.Chrome(options=_chromium_options(webdriver.ChromeOptions(), headless))
    if browser == "edge":
        return webdriver.Edge(options=_chromium_options(webdriver.EdgeOptions(), headless))
    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        driver = webdriver.Firefox(options=options)
        driver.set_window_size(1920, 1080)
        return driver
    raise ValueError(f"Navegador no soportado: {browser}")
