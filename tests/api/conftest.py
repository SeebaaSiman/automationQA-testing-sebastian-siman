# Fixtures compartidas por las pruebas de API
import pytest

from utils.api_client import ApiClient


@pytest.fixture(scope="session")
def api_client():
    # Un único cliente HTTP para toda la sesión de pruebas de API
    client = ApiClient()
    yield client
    client.close()
