import csv
import json
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# 1. Ciudades que vamos a consultar (nombre, latitud, longitud)
CIUDADES = [
    ("Santiago", -33.45, -70.67),
    ("Valparaíso", -33.05, -71.61),
    ("Concepción", -36.83, -73.05),
]

# 2. Datos que pedimos a la API
VARIABLES = ["temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m"]

# 3. Archivo que funciona como base de datos
ARCHIVO = Path("datos/clima.csv")
COLUMNAS = ["fecha_hora_dato", "ciudad", "temperatura_c", "humedad_pct",
            "precipitacion_mm", "viento_kmh", "fecha_hora_descarga"]


def consultar_api():
    latitudes = ",".join(str(c[1]) for c in CIUDADES)
    longitudes = ",".join(str(c[2]) for c in CIUDADES)
    url = ("https://api.open-meteo.com/v1/forecast"
           f"?latitude={latitudes}&longitude={longitudes}"
           f"&current={','.join(VARIABLES)}"
           "&timezone=America%2FSantiago")
    with urllib.request.urlopen(url, timeout=30) as respuesta:
        return json.load(respuesta)


def leer_registros_existentes():
    if not ARCHIVO.exists():
        return set()
    with ARCHIVO.open(newline="", encoding="utf-8") as f:
        return {(fila["fecha_hora_dato"], fila["ciudad"]) for fila in csv.DictReader(f)}


def guardar(respuesta):
    existentes = leer_registros_existentes()
    descarga = datetime.now(ZoneInfo("America/Santiago")).strftime("%Y-%m-%d %H:%M")
    ARCHIVO.parent.mkdir(exist_ok=True)
    es_nuevo = not ARCHIVO.exists()
    agregadas = 0
    with ARCHIVO.open("a", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        if es_nuevo:
            escritor.writerow(COLUMNAS)
        # La API responde las ciudades en el mismo orden en que las pedimos
        for (ciudad, _, _), bloque in zip(CIUDADES, respuesta):
            actual = bloque["current"]
            fecha = actual["time"].replace("T", " ")
            if (fecha, ciudad) in existentes:
                continue  # evita filas repetidas
            escritor.writerow([fecha, ciudad] + [actual[v] for v in VARIABLES] + [descarga])
            agregadas += 1
    print(f"Filas agregadas = {agregadas}")


if __name__ == "__main__":
    guardar(consultar_api())
