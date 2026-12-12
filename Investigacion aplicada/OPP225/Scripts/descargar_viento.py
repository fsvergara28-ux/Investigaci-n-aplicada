
# ============================================================
# DESCARGA DE VIENTO ERA5 - REGION DEL MAULE
# Periodo: 2014-2025
# Localidades: Constitucion, Talca y San Clemente
#
# Este script es independiente de Ejemplo1.py
# Es decir, no me modificara los archivos originales del ejemplo analizar viento.py
# ============================================================

from pathlib import Path
import time
import requests
import pandas as pd


# ------------------------------------------------------------
# 1. CONFIGURACION GENERAL
# ------------------------------------------------------------

BASE = Path(__file__).resolve().parents[1]

DESTINO = BASE / "Datos" / "procesados" / "ERA5_2014_2025"

URL = "https://archive-api.open-meteo.com/v1/archive"

ANIO_INICIO = 2014
ANIO_FIN = 2025

PUNTOS = {
    "Constitucion": (-35.33, -72.42),
    "Talca": (-35.43, -71.67),
    "San_Clemente": (-35.55, -71.10),
}

VARIABLES = "wind_speed_10m,wind_direction_10m"


# ------------------------------------------------------------
# 2. FUNCION PARA DESCARGAR UN AÑO Y UNA LOCALIDAD
# ------------------------------------------------------------

def descargar_anio(nombre, lat, lon, anio):

    inicio = f"{anio}-01-01"
    termino = f"{anio}-12-31"

    parametros = {
        "latitude": lat,
        "longitude": lon,
        "start_date": inicio,
        "end_date": termino,
        "hourly": VARIABLES,
        "wind_speed_unit": "ms",
        "timezone": "GMT",
        "models": "era5",
        "cell_selection": "land",
    }

    # Solicitud con reintentos ante errores de conexion o servidor
    for intento in range(1, 6):

        try:
            respuesta = requests.get(
                URL,
                params=parametros,
                timeout=120
            )
            respuesta.raise_for_status()
            contenido = respuesta.json()
            break

        except requests.RequestException as error:

            if intento == 5:
                raise RuntimeError(
                    f"Fallo la descarga de {nombre}, {anio}"
                ) from error

            print(
                f"Error en intento {intento}: {error}"
            )

            time.sleep(5 * intento)

    # Comprobar que la respuesta contenga datos horarios
    if "hourly" not in contenido:
        raise ValueError(
            f"Respuesta sin datos horarios: {nombre}, {anio}"
        )

    tabla = pd.DataFrame(contenido["hourly"])

    # Incorporar informacion temporal y geografica
    tabla["fecha_hora_utc"] = pd.to_datetime(
        tabla["time"],
        utc=True
    )

    tabla["sitio"] = nombre
    tabla["latitud_solicitada"] = lat
    tabla["longitud_solicitada"] = lon

    tabla["latitud_grilla"] = contenido["latitude"]
    tabla["longitud_grilla"] = contenido["longitude"]

    tabla["modelo"] = "ERA5"
    tabla["fuente"] = "Open-Meteo Historical Weather API"

    # --------------------------------------------------------
    # 3. CONTROL DE CALIDAD
    # --------------------------------------------------------

    horas_esperadas = pd.date_range(
        start=f"{anio}-01-01",
        end=f"{anio + 1}-01-01",
        inclusive="left",
        freq="h",
        tz="UTC"
    )

    if len(tabla) != len(horas_esperadas):
        raise ValueError(
            f"Cantidad incorrecta de horas: {nombre}, {anio}"
        )

    if not tabla["fecha_hora_utc"].equals(
        pd.Series(horas_esperadas)
    ):
        raise ValueError(
            f"Fechas incorrectas o discontinuas: {nombre}, {anio}"
        )

    if tabla[["wind_speed_10m", "wind_direction_10m"]].isna().any().any():
        raise ValueError(
            f"Hay datos faltantes: {nombre}, {anio}"
        )

    if tabla["wind_speed_10m"].lt(0).any():
        raise ValueError(
            f"Velocidades negativas: {nombre}, {anio}"
        )

    if not tabla["wind_direction_10m"].between(0, 360).all():
        raise ValueError(
            f"Direcciones fuera del rango 0-360: {nombre}, {anio}"
        )

    # --------------------------------------------------------
    # 4. GUARDAR SIN SOBRESCRIBIR ARCHIVOS EXISTENTES
    # --------------------------------------------------------

    carpeta_sitio = DESTINO / nombre
    carpeta_sitio.mkdir(parents=True, exist_ok=True)

    archivo = carpeta_sitio / f"viento_{nombre}_{anio}.csv"

    if archivo.exists():
        raise FileExistsError(
            f"El archivo ya existe y no sera sobrescrito: {archivo}"
        )

    tabla.to_csv(archivo, index=False)

    print(
        f"{nombre} | {anio} | "
        f"{len(tabla)} registros | "
        f"Grilla: {contenido['latitude']}, "
        f"{contenido['longitude']}"
    )


# ------------------------------------------------------------
# 5. EJECUCION DE LAS DESCARGAS
# ------------------------------------------------------------


if __name__ == "__main__":

    print("INICIO DE DESCARGA ERA5")
    print(f"Periodo: {ANIO_INICIO}-{ANIO_FIN}")

    # Comprobar que ninguno de los 36 archivos exista previamente
    archivos_existentes = [
        DESTINO / nombre / f"viento_{nombre}_{anio}.csv"
        for anio in range(ANIO_INICIO, ANIO_FIN + 1)
        for nombre in PUNTOS
        if (DESTINO / nombre / f"viento_{nombre}_{anio}.csv").exists()
    ]

    if archivos_existentes:
        raise FileExistsError(
            "Se encontraron archivos previos. "
            "No se iniciara ninguna descarga:\n"
            + "\n".join(str(archivo) for archivo in archivos_existentes)
        )

    print("Control de archivos: carpeta de destino disponible.")

    for anio in range(ANIO_INICIO, ANIO_FIN + 1):

        for nombre, coordenadas in PUNTOS.items():

            lat, lon = coordenadas

            descargar_anio(
                nombre,
                lat,
                lon,
                anio
            )

            # Pausa breve entre solicitudes
            time.sleep(1)

    print("\nProceso de descarga finalizado.")

