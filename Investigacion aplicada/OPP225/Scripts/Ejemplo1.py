# %%
print("Hola, investigacion del viento en Maule")
print("2 + 3 =", 2 + 3)
# %%
from pathlib import Path
import requests
import pandas as pd
BASE = Path(__file__).resolve().parents[1]
DESTINO = BASE / "datos"
DESTINO.mkdir(exist_ok=True)
URL = "https://archive-api.open-meteo.com/v1/archive"
PUNTOS = {
    "Constitucion": (-35.33, -72.42),
    "Talca": (-35.43, -71.67),
    "San_Clemente": (-35.55, -71.10),
    }
for nombre, (lat, lon) in PUNTOS.items():
    parametros = {
        "latitude": lat,
        "longitude": lon,
        "start_date": "2025-09-01",
        "end_date": "2025-09-30",
        "hourly": "wind_speed_10m,wind_direction_10m",
        "wind_speed_unit": "ms",
        "timezone": "GMT",
        "models": "era5",
    }
    respuesta = requests.get(URL, params=parametros, timeout=90)
    respuesta.raise_for_status()
    contenido = respuesta.json()
    if "hourly" not in contenido:
        raise ValueError(f"Respuesta inesperada: {contenido}")
    tabla = pd.DataFrame(contenido["hourly"])
    tabla["fecha_hora_utc"] = pd.to_datetime(tabla["time"], utc=True)
    tabla["sitio"] = nombre
    tabla["latitud_solicitada"] = lat
    tabla["longitud_solicitada"] = lon
    tabla["latitud_grilla"] = contenido["latitude"]
    tabla["longitud_grilla"] = contenido["longitude"]
    tabla.to_csv(DESTINO / f"viento_{nombre}.csv", index=False)
    print(nombre, len(tabla), "filas;", "grilla:",
      contenido["latitude"], contenido["longitude"])

