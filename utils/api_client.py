# Cliente HTTP reutilizable para las pruebas de API (basado en requests)
import logging

import requests

from utils.config import API_BASE_URL, API_TIMEOUT

logger = logging.getLogger(__name__)


class ApiClient:
    # Envuelve requests.Session: arma la URL completa y registra cada petición en el log

    def __init__(self, base_url=API_BASE_URL, timeout=API_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json; charset=UTF-8"})

    def _request(self, method, endpoint, **kwargs):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        logger.info("%s %s | params=%s | body=%s", method, url, kwargs.get("params"), kwargs.get("json"))
        response = self.session.request(method, url, timeout=self.timeout, **kwargs)
        logger.info(
            "Respuesta %s en %.0f ms | %s",
            response.status_code,
            response.elapsed.total_seconds() * 1000,
            response.text[:300],
        )
        return response

    def get(self, endpoint, params=None):
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint, payload):
        return self._request("POST", endpoint, json=payload)

    def put(self, endpoint, payload):
        return self._request("PUT", endpoint, json=payload)

    def delete(self, endpoint):
        return self._request("DELETE", endpoint)

    def close(self):
        self.session.close()
