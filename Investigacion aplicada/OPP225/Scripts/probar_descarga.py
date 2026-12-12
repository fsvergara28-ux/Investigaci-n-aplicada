
from pathlib import Path
import requests
import pandas as pd

# 1. Configuración de la prueba
URL = "https://archive-api.open-meteo.com/v1/archive"

NOMBRE = "San_Clemente"
LATITUD = -35.55
LONGITUD = -71.10
ANIO = 2014

# 2. Carpeta exclusiva para esta prueba
BASE = Path(__file__).resolve().parents[1]
DESTINO = BASE / "Datos" / "pruebas" / "ERA5"

DESTINO.mkdir(parents=True, exist_ok=True)

ARCHIVO = DESTINO / f"prueba_{NOMBRE}_{ANIO}.csv"

# Evitar sobrescribir una prueba anterior
if ARCHIVO.exists():
    raise FileExistsError(
        f"El archivo ya existe y no sera sobrescrito: {ARCHIVO}"
    )

# 3. Parámetros de consulta a Open-Meteo
parametros = {
    "latitude": LATITUD,
    "longitude": LONGITUD,
    "start_date": f"{ANIO}-01-01",
    "end_date": f"{ANIO}-12-31",
    "hourly": "wind_speed_10m,wind_direction_10m",
    "wind_speed_unit": "ms",
    "timezone": "GMT",
    "models": "era5",
    "cell_selection": "land",
}

# 4. Solicitar los datos
print("Solicitando datos a Open-Meteo...")

respuesta = requests.get(URL, params=parametros, timeout=120)
respuesta.raise_for_status()

contenido = respuesta.json()

if "hourly" not in contenido:
    raise ValueError(f"La respuesta no contiene datos horarios: {contenido}")

# 5. Convertir la respuesta en una tabla
tabla = pd.DataFrame(contenido["hourly"])

tabla["fecha_hora_utc"] = pd.to_datetime(
    tabla["time"], utc=True
)

# 6. Verificar la cantidad y continuidad de las horas
horas_esperadas = pd.date_range(
    start=f"{ANIO}-01-01",
    end=f"{ANIO + 1}-01-01",
    inclusive="left",
    freq="h",
    tz="UTC",
)

print("\n--- CONTROL DE CALIDAD ---")
print("Registros obtenidos:", len(tabla))
print("Registros esperados:", len(horas_esperadas))

if not tabla["fecha_hora_utc"].equals(
    pd.Series(horas_esperadas)
):
    raise ValueError("Las fechas no coinciden con las horas esperadas.")

print("Continuidad temporal: correcta")

# 7. Revisar valores faltantes
print("\nValores faltantes:")
print(tabla[["wind_speed_10m", "wind_direction_10m"]].isna().sum())

# 8. Mostrar coordenadas solicitadas y de la grilla ERA5
print("\n--- COORDENADAS ---")
print("Coordenadas solicitadas:", LATITUD, LONGITUD)
print(
    "Coordenadas de grilla:",
    contenido["latitude"],
    contenido["longitude"],
)

# 9. Guardar la tabla de prueba
tabla["sitio"] = NOMBRE
tabla["modelo"] = "ERA5"

tabla.to_csv(ARCHIVO, index=False)

print("\nPrueba finalizada.")
print("Archivo guardado en:", ARCHIVO)
