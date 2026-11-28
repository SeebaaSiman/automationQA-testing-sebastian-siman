# Lectura de datos de prueba desde archivos externos (JSON y CSV)
import csv
import json
import os

from utils.config import DATA_DIR


def load_json(file_name):
    # Carga un archivo JSON de la carpeta data/
    with open(os.path.join(DATA_DIR, file_name), encoding="utf-8") as file:
        return json.load(file)


def load_csv(file_name):
    # Carga un CSV de la carpeta data/ como lista de diccionarios (una fila = un caso)
    with open(os.path.join(DATA_DIR, file_name), encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))
