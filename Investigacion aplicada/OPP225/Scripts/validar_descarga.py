
from pathlib import Path
import pandas as pd

# ============================================================
# 1. CONFIGURACION
# ============================================================

BASE = Path(__file__).resolve().parents[1]

CARPETA = BASE / "Datos" / "procesados" / "ERA5_2014_2025"

ANIO_INICIO = 2014
ANIO_FIN = 2025

PUNTOS = {
    "Constitucion": (-35.33, -72.42, -35.5, -72.5),
    "Talca": (-35.43, -71.67, -35.5, -71.75),
    "San_Clemente": (-35.55, -71.10, -35.5, -71.0),
}

VARIABLES = [
    "wind_speed_10m",
    "wind_direction_10m"
]

resultados = []


# ============================================================
# 2. VALIDAR CADA ARCHIVO
# ============================================================

print("INICIO DEL CONTROL GLOBAL DE CALIDAD")
print("Periodo:", ANIO_INICIO, "-", ANIO_FIN)

for anio in range(ANIO_INICIO, ANIO_FIN + 1):

    for nombre, coordenadas in PUNTOS.items():

        lat_sol, lon_sol, lat_grid, lon_grid = coordenadas

        archivo = (
            CARPETA
            / nombre
            / f"viento_{nombre}_{anio}.csv"
        )

        if not archivo.exists():
            raise FileNotFoundError(
                f"No se encontro el archivo: {archivo}"
            )

        tabla = pd.read_csv(archivo)

        # ----------------------------------------------------
        # 2.1 Comprobar columnas
        # ----------------------------------------------------

        columnas_requeridas = [
            "time",
            "wind_speed_10m",
            "wind_direction_10m",
            "fecha_hora_utc",
            "sitio",
            "latitud_solicitada",
            "longitud_solicitada",
            "latitud_grilla",
            "longitud_grilla",
            "modelo",
            "fuente"
        ]

        faltan_columnas = [
            columna
            for columna in columnas_requeridas
            if columna not in tabla.columns
        ]

        if faltan_columnas:
            raise ValueError(
                f"Faltan columnas en {archivo.name}: "
                f"{faltan_columnas}"
            )

        # ----------------------------------------------------
        # 2.2 Comprobar fechas
        # ----------------------------------------------------

        tabla["fecha_hora_utc"] = pd.to_datetime(
            tabla["fecha_hora_utc"],
            utc=True
        )

        horas_esperadas = pd.date_range(
            start=f"{anio}-01-01",
            end=f"{anio + 1}-01-01",
            inclusive="left",
            freq="h",
            tz="UTC"
        )

        cantidad_correcta = len(tabla) == len(horas_esperadas)

        fechas_correctas = (
            tabla["fecha_hora_utc"].equals(
                pd.Series(horas_esperadas)
            )
        )

        sin_duplicados = (
            not tabla["fecha_hora_utc"].duplicated().any()
        )

        # ----------------------------------------------------
        # 2.3 Comprobar valores faltantes
        # ----------------------------------------------------

        faltantes = tabla[VARIABLES].isna().sum().sum()

        # ----------------------------------------------------
        # 2.4 Comprobar rangos físicos
        # ----------------------------------------------------

        velocidad_valida = (
            tabla["wind_speed_10m"].ge(0).all()
        )

        direccion_valida = (
            tabla["wind_direction_10m"].between(0, 360).all()
        )

        # ----------------------------------------------------
        # 2.5 Comprobar coordenadas
        # ----------------------------------------------------

        coordenadas_validas = (
            tabla["latitud_solicitada"].eq(lat_sol).all()
            and tabla["longitud_solicitada"].eq(lon_sol).all()
            and tabla["latitud_grilla"].eq(lat_grid).all()
            and tabla["longitud_grilla"].eq(lon_grid).all()
        )

        # ----------------------------------------------------
        # 2.6 Comprobar localidad y modelo
        # ----------------------------------------------------

        sitio_correcto = tabla["sitio"].eq(nombre).all()

        modelo_correcto = tabla["modelo"].eq("ERA5").all()

        # ----------------------------------------------------
        # 2.7 Resultado del archivo
        # ----------------------------------------------------

        controles = [
            cantidad_correcta,
            fechas_correctas,
            sin_duplicados,
            faltantes == 0,
            velocidad_valida,
            direccion_valida,
            coordenadas_validas,
            sitio_correcto,
            modelo_correcto
        ]

        estado = all(controles)

        resultados.append({
            "localidad": nombre,
            "anio": anio,
            "registros": len(tabla),
            "faltantes": faltantes,
            "fechas_correctas": fechas_correctas,
            "sin_duplicados": sin_duplicados,
            "velocidad_valida": velocidad_valida,
            "direccion_valida": direccion_valida,
            "coordenadas_validas": coordenadas_validas,
            "sitio_correcto": sitio_correcto,
            "modelo_correcto": modelo_correcto,
            "estado": "CORRECTO" if estado else "REVISAR"
        })

        print(
            f"{nombre} | {anio} | "
            f"{len(tabla)} registros | "
            f"{'CORRECTO' if estado else 'REVISAR'}"
        )


# ============================================================
# 3. RESUMEN GLOBAL
# ============================================================

resumen = pd.DataFrame(resultados)

print("\n========================================")
print("RESUMEN GLOBAL")
print("========================================")

print("Archivos revisados:", len(resumen))
print(
    "Archivos correctos:",
    (resumen["estado"] == "CORRECTO").sum()
)
print(
    "Archivos que requieren revisión:",
    (resumen["estado"] == "REVISAR").sum()
)

print("\nRegistros por localidad:")
print(
    resumen.groupby("localidad")["registros"].sum()
)

print("\nRegistros totales:")
print(resumen["registros"].sum())

print("\nDistribución de resultados:")
print(resumen["estado"].value_counts())

if (resumen["estado"] == "REVISAR").any():
    print("\nATENCION: existen archivos que requieren revision.")
else:
    print("\nCONTROL GLOBAL FINALIZADO: TODOS LOS ARCHIVOS CORRECTOS.")
