

# ANALISIS ESTADISTICO DEL VIENTO ERA5
# Periodo: 2014-2025
# Localidades: Constitucion, Talca y San Clemente

# 1. IMPORTAR LIBRERIAS

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
# 2. DEFINIR RUTAS DEL PROYECTO
# Path(__file__).resolve().parents[1] ayuda a identificar automáticamente la carpeta principal del proyecto, sin depender de dónde haya sido ejecutado el programa

BASE = Path(__file__).resolve().parents[1]

DATOS = BASE / "Datos" / "procesados" / "ERA5_2014_2025"

FIGURAS = BASE / "Figuras" / "ERA5_2014_2025"

RESULTADOS = BASE / "Datos" / "resultados" / "ERA5_2014_2025"

FIGURAS.mkdir(parents=True, exist_ok=True)
RESULTADOS.mkdir(parents=True, exist_ok=True)


# 3. DEFINIR LOCALIDADES

LOCALIDADES = [
    "Constitucion",
    "Talca",
    "San_Clemente"
]


# 4. CARGAR LOS ARCHIVOS CSV

tablas = []

for localidad in LOCALIDADES:

    for anio in range(2014, 2026):

        archivo = (
            DATOS
            / localidad
            / f"viento_{localidad}_{anio}.csv"
        )

        tabla = pd.read_csv(archivo)

        tablas.append(tabla)

        print(
            f"Cargado: {localidad} - {anio} "
            f"({len(tabla)} registros)"
        )


# 5. UNIR LOS 36 ARCHIVOS con pd.concat(tablas, ignore_index=True) en una sola tabla y así poder estudiar los 12 años sin tener que analizar cada archivo csv por separado.

datos = pd.concat(
    tablas,
    ignore_index=True
)


# 6. PREPARAR VARIABLES TEMPORALES

datos["fecha_hora_utc"] = pd.to_datetime(
    datos["fecha_hora_utc"],
    utc=True
)

datos["anio"] = datos["fecha_hora_utc"].dt.year

datos["mes"] = datos["fecha_hora_utc"].dt.month

datos["dia"] = datos["fecha_hora_utc"].dt.day


# 7. COMPROBAR LA CARGA

print("\n================================")
print("CONTROL DE CARGA")
print("================================")

print("Total de registros:", len(datos))

print("\nRegistros por localidad:")
print(datos.groupby("sitio").size())

print("\nPeriodo temporal:")
print(datos["fecha_hora_utc"].min())
print(datos["fecha_hora_utc"].max())


# 8. ESTADISTICA DESCRIPTIVA DE LA VELOCIDAD DEL VIENTO

print("\n================================")
print("ESTADISTICA DESCRIPTIVA")
print("================================")

estadisticas = (
    datos.groupby("sitio")["wind_speed_10m"]
    .agg(
        observaciones="count",
        media="mean",
        mediana="median",
        desviacion_estandar="std",
        minimo="min",
        maximo="max"
    )
)

# Calcular percentiles
percentiles = (
    datos.groupby("sitio")["wind_speed_10m"]
    .quantile([0.90, 0.95, 0.99])
    .unstack()
)

percentiles.columns = [
    "percentil_90",
    "percentil_95",
    "percentil_99"
]

# Unir los estadisticos y percentiles
estadisticas = estadisticas.join(percentiles)

# Redondear resultados
estadisticas = estadisticas.round(2)

print(estadisticas)

# Guardar resultados
archivo_resultado = (
    RESULTADOS / "estadistica_descriptiva_viento.csv"
)

estadisticas.to_csv(archivo_resultado)

print("\nTabla guardada en:")
print(archivo_resultado)


# 9. DISTRIBUCION DE LA VELOCIDAD DEL VIENTO
#showfliers=False oculta los puntos extremos individuales para que el gráfico sea más claro.

print("\nGenerando diagrama de cajas...")

orden = [
    "Constitucion",
    "Talca",
    "San_Clemente"
]

velocidades = [
    datos.loc[
        datos["sitio"] == localidad,
        "wind_speed_10m"
    ].dropna()
    for localidad in orden
]

plt.figure(figsize=(10, 6))

plt.boxplot(
    velocidades,
    tick_labels=["Constitución", "Talca", "San Clemente"],
    showfliers=False
)

plt.title(
    "Distribución de la velocidad del viento ERA5 (2014-2025)"
)

plt.xlabel("Localidad")
plt.ylabel("Velocidad del viento (m/s)")

plt.grid(
    axis="y",
    linestyle="--",
    alpha=0.5
)

plt.tight_layout()

figura = FIGURAS / "distribucion_velocidad_viento.png"

plt.savefig(
    figura,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Figura guardada en:")
print(figura)

# 10. VARIACION MENSUAL DE LA VELOCIDAD DEL VIENTO

print("\nCalculando velocidad media mensual...")

# Primero calculamos la media de cada mes para cada año y localidad
medias_anuales_mensuales = (
    datos.groupby(["sitio", "anio", "mes"])["wind_speed_10m"]
    .mean()
    .reset_index(name="velocidad_media_mensual")
)

# Después promediamos cada mes entre los 12 años
climatologia_mensual = (
    medias_anuales_mensuales.groupby(["sitio", "mes"])[
        "velocidad_media_mensual"
    ]
    .mean()
    .reset_index()
)

# Organizamos los resultados en una tabla comparativa
tabla_mensual = climatologia_mensual.pivot(
    index="mes",
    columns="sitio",
    values="velocidad_media_mensual"
)

tabla_mensual = tabla_mensual.round(2)

print("\n================================")
print("VELOCIDAD MEDIA MENSUAL (m/s)")
print("================================")
print(tabla_mensual)

# Guardamos los resultados
archivo_mensual = RESULTADOS / "velocidad_media_mensual_viento.csv"
tabla_mensual.to_csv(archivo_mensual)

print("\nTabla mensual guardada en:")
print(archivo_mensual)


# 11. GRAFICO DE VARIACION MENSUAL

print("\nGenerando gráfico de variación mensual...")

nombres_meses = [
    "Ene", "Feb", "Mar", "Abr", "May", "Jun",
    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"
]

plt.figure(figsize=(11, 6))

for localidad in ["Constitucion", "Talca", "San_Clemente"]:
    serie = tabla_mensual[localidad]

    plt.plot(
        nombres_meses,
        serie.values,
        marker="o",
        linewidth=2,
        label=localidad.replace("_", " ")
    )

plt.title("Variación mensual de la velocidad media del viento ERA5 (2014-2025)")
plt.xlabel("Mes")
plt.ylabel("Velocidad media del viento (m/s)")
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()

figura_mensual = FIGURAS / "variacion_mensual_viento.png"

plt.savefig(
    figura_mensual,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nGráfico guardado en:")
print(figura_mensual)


##############################################################################
# Cambio de analisis a dirección del viento

# 12. FRECUENCIA DE LAS DIRECCIONES DEL VIENTO

print("\nCalculando frecuencia de las direcciones del viento...")

# Definimos los ocho sectores direccionales
sectores = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

# Excluimos registros sin dirección y períodos de calma
datos_direccion = datos.dropna(
    subset=["wind_direction_10m", "wind_speed_10m"]
).copy()

# Conservamos solamente registros con velocidad igual o superior a 0.5 m/s
datos_direccion = datos_direccion[
    datos_direccion["wind_speed_10m"] >= 0.5
].copy()

print(
    "\nRegistros utilizados para el análisis direccional:",
    len(datos_direccion)
)

# Clasificamos cada dirección en un sector de 45 grados
indice_sector = (
    (datos_direccion["wind_direction_10m"] + 22.5) % 360
    // 45
).astype(int)

datos_direccion["sector"] = [
    sectores[i] for i in indice_sector
]

# Calculamos el porcentaje de registros por sector y localidad
frecuencia_direcciones = pd.crosstab(
    datos_direccion["sitio"],
    datos_direccion["sector"],
    normalize="index"
) * 100

# Mantenemos el orden geográfico de los sectores
frecuencia_direcciones = frecuencia_direcciones.reindex(
    columns=sectores,
    fill_value=0
)

frecuencia_direcciones = frecuencia_direcciones.round(2)

print("\n================================")
print("FRECUENCIA DE DIRECCIONES (%)")
print("================================")
print(frecuencia_direcciones)

# Guardamos la tabla
archivo_direcciones = (
    RESULTADOS / "frecuencia_direcciones_viento.csv"
)

frecuencia_direcciones.to_csv(archivo_direcciones)

print("\nTabla guardada en:")
print(archivo_direcciones)


# 13. GRAFICO DE FRECUENCIA DIRECCIONAL

print("\nGenerando gráfico de frecuencia direccional...")

frecuencia_direcciones.T.plot(
    kind="bar",
    figsize=(11, 6),
    width=0.8
)

plt.title(
    "Frecuencia de las direcciones del viento ERA5 (2014-2025)"
)
plt.xlabel("Sector de procedencia del viento")
plt.ylabel("Frecuencia de observaciones (%)")
plt.xticks(rotation=0)
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.legend(title="Localidad")
plt.tight_layout()

figura_direcciones = FIGURAS / "frecuencia_direcciones_viento.png"

plt.savefig(
    figura_direcciones,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nGráfico guardado en:")
print(figura_direcciones)

# 14. FRECUENCIA DIRECCIONAL MENSUAL

# Contar las observaciones de cada sector para cada sitio y mes
conteos_mensuales = (
    datos_direccion.groupby(["sitio", "mes", "sector"])
    .size()
    .reset_index(name="observaciones")
)

# Calcular el porcentaje que representa cada sector
# respecto del total de observaciones de ese sitio y mes
conteos_mensuales["frecuencia_pct"] = (
    conteos_mensuales["observaciones"]
    / conteos_mensuales.groupby(["sitio", "mes"])["observaciones"].transform("sum")
    * 100
)

# Organizar los resultados en una tabla
tabla_direccional_mensual = conteos_mensuales.pivot_table(
    index=["sitio", "mes"],
    columns="sector",
    values="frecuencia_pct",
    fill_value=0
).reindex(columns=sectores)

# Guardar los resultados
ruta_resultado = (
    BASE / "Datos" / "resultados" / "ERA5_2014_2025"
    / "frecuencia_direcciones_mensual.csv"
)

tabla_direccional_mensual.to_csv(ruta_resultado, encoding="utf-8-sig")

print("\nFRECUENCIA DIRECCIONAL MENSUAL (%)")
print(tabla_direccional_mensual.round(2))

print("\nArchivo guardado en:")
print(ruta_resultado)

# 15. MAPAS DE CALOR DE FRECUENCIA DIRECCIONAL MENSUAL

# Crear una figura con tres gráficos, uno por localidad
fig, ejes = plt.subplots(
    nrows=3,
    ncols=1,
    figsize=(12, 15)
)

# Orden de las localidades
localidades = ["Constitucion", "San_Clemente", "Talca"]

# Orden de los sectores direccionales
orden_sectores = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

# Recorrer cada localidad y su respectivo gráfico
for eje, localidad in zip(ejes, localidades):

    # Seleccionar los datos de la localidad
    datos_localidad = tabla_direccional_mensual.loc[localidad]

    # Asegurar el orden de los meses y sectores
    datos_localidad = datos_localidad.reindex(
        index=range(1, 13),
        columns=orden_sectores
    )

    # Crear el mapa de calor
    sns.heatmap(
        datos_localidad.T,
        ax=eje,
        cmap="YlOrRd",
        annot=True,
        fmt=".1f",
        linewidths=0.5,
        vmin=0,
        vmax=65,
        cbar_kws={"label": "Frecuencia (%)"}
    )

    # Título y etiquetas
    eje.set_title(localidad.replace("_", " "), fontsize=12)
    eje.set_xlabel("Mes")
    eje.set_ylabel("Dirección del viento")

    eje.set_xticklabels(
        ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    )

# Ajustar espacios globales entre gráficos
plt.tight_layout(pad=5.0)

# Guardar figura
ruta_figura = (
    BASE / "Figuras" / "ERA5_2014_2025"
    / "mapas_calor_frecuencia_direccional.png"
)

plt.savefig(ruta_figura, dpi=300, bbox_inches="tight")

print("\nMapas de calor guardados en:")
print(ruta_figura)

plt.show()

# 16. VELOCIDAD DEL VIENTO SEGUN DIRECCION

estadistica_velocidad_sector = (
    datos_direccion
    .groupby(["sitio", "sector"])["wind_speed_10m"]
    .agg(
        observaciones="count",
        media="mean",
        mediana="median",
        percentil_90=lambda x: x.quantile(0.90),
        maximo="max"
    )
    .round(2)
)

# Ordenar los sectores direccionales
orden_sectores = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

estadistica_velocidad_sector = (
    estadistica_velocidad_sector
    .reindex(
        pd.MultiIndex.from_product(
            [
                ["Constitucion", "San_Clemente", "Talca"],
                orden_sectores
            ],
            names=["sitio", "sector"]
        )
    )
)

# Guardar resultados
ruta_resultado = (
    BASE / "Datos" / "resultados" / "ERA5_2014_2025"
    / "velocidad_viento_por_direccion.csv"
)

estadistica_velocidad_sector.to_csv(
    ruta_resultado,
    encoding="utf-8-sig"
)

print("\n================================")
print("VELOCIDAD DEL VIENTO POR DIRECCION")
print("================================")
print(estadistica_velocidad_sector)

print("\nTabla guardada en:")
print(ruta_resultado)

# 17. MAPA DE CALOR DE VELOCIDAD MEDIA POR DIRECCION

# Transformar la tabla para organizar sectores y localidades
tabla_velocidad_sector = (
    estadistica_velocidad_sector["media"]
    .unstack("sitio")
)

# Ordenar sectores y localidades
tabla_velocidad_sector = tabla_velocidad_sector.reindex(
    index=["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
    columns=["Constitucion", "San_Clemente", "Talca"]
)

# Crear figura
plt.figure(figsize=(9, 7))

# Crear mapa de calor
sns.heatmap(
    tabla_velocidad_sector,
    annot=True,
    fmt=".2f",
    cmap="YlOrRd",
    linewidths=0.5,
    vmin=0,
    vmax=5,
    cbar_kws={"label": "Velocidad media (m/s)"}
)

# Configurar título y ejes
plt.title("Velocidad media del viento según dirección (2014–2025)")
plt.xlabel("Localidad")
plt.ylabel("Dirección del viento")

plt.xticks(
    ticks=[0.5, 1.5, 2.5],
    labels=["Constitución", "San Clemente", "Talca"]
)

plt.tight_layout()

# Guardar figura
ruta_figura = (
    BASE / "Figuras" / "ERA5_2014_2025"
    / "mapa_calor_velocidad_por_direccion.png"
)

plt.savefig(ruta_figura, dpi=300, bbox_inches="tight")

print("\nMapa de calor de velocidad media guardado en:")
print(ruta_figura)

plt.show()

# 18. CLASIFICACION DE ESTACIONES DEL AÑO

# Asignar una estación a cada mes (hemisferio sur)
estaciones = {
    12: "Verano",
    1: "Verano",
    2: "Verano",
    3: "Otono",
    4: "Otono",
    5: "Otono",
    6: "Invierno",
    7: "Invierno",
    8: "Invierno",
    9: "Primavera",
    10: "Primavera",
    11: "Primavera"
}

datos_direccion["temporada"] = datos_direccion["mes"].map(estaciones)

# Definir el orden de las estaciones
orden_temporadas = ["Verano", "Otono", "Invierno", "Primavera"]

datos_direccion["temporada"] = pd.Categorical(
    datos_direccion["temporada"],
    categories=orden_temporadas,
    ordered=True
)

print("\nDistribución de registros por estación:")
print(datos_direccion["temporada"].value_counts().reindex(orden_temporadas))

# 19. VELOCIDAD DEL VIENTO POR ESTACION Y DIRECCION

# Calcular estadísticas para cada localidad, estación y sector
estadistica_temporal_direccion = (
    datos_direccion
    .groupby(
        ["sitio", "temporada", "sector"],
        observed=True
    )["wind_speed_10m"]
    .agg(
        observaciones="count",
        media="mean",
        mediana="median",
        percentil_90=lambda x: x.quantile(0.90),
        maximo="max"
    )
    .round(2)
)

# Definir el orden de las categorías
orden_localidades = [
    "Constitucion",
    "San_Clemente",
    "Talca"
]

orden_temporadas = [
    "Verano",
    "Otono",
    "Invierno",
    "Primavera"
]

orden_sectores = [
    "N", "NE", "E", "SE", "S", "SW", "W", "NW"
]

# Ordenar la tabla
indice_ordenado = pd.MultiIndex.from_product(
    [
        orden_localidades,
        orden_temporadas,
        orden_sectores
    ],
    names=["sitio", "temporada", "sector"]
)

estadistica_temporal_direccion = (
    estadistica_temporal_direccion
    .reindex(indice_ordenado)
)

# Guardar resultados
ruta_resultado = (
    BASE / "Datos" / "resultados" / "ERA5_2014_2025"
    / "velocidad_viento_estacional_por_direccion.csv"
)

estadistica_temporal_direccion.to_csv(
    ruta_resultado,
    encoding="utf-8-sig"
)

# Mostrar resultados
print("\n==============================================")
print("VELOCIDAD DEL VIENTO POR ESTACION Y DIRECCION")
print("==============================================")

print(estadistica_temporal_direccion.to_string())

print("\nTabla guardada en:")
print(ruta_resultado)

# 20. MAPAS DE CALOR DE VELOCIDAD ESTACIONAL POR DIRECCION

localidades = [
    "Constitucion",
    "San_Clemente",
    "Talca"
]

temporadas = [
    "Verano",
    "Otono",
    "Invierno",
    "Primavera"
]

sectores = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

# Crear figura con tres gráficos (se mantiene o expande el figsize si es necesario)
fig, ejes = plt.subplots(
    nrows=3,
    ncols=1,
    figsize=(12, 16)  # Se aumentó ligeramente la altura de 15 a 16
)

for eje, localidad in zip(ejes, localidades):

    # Seleccionar los datos de la localidad
    datos_localidad = (
        estadistica_temporal_direccion
        .loc[localidad]
    )

    # Crear matriz de velocidades medias
    matriz_media = datos_localidad["media"].unstack("sector")

    # Crear matriz de cantidad de observaciones
    matriz_observaciones = (
        datos_localidad["observaciones"].unstack("sector")
    )

    # Ordenar filas y columnas
    matriz_media = matriz_media.reindex(
        index=temporadas,
        columns=sectores
    )

    matriz_observaciones = matriz_observaciones.reindex(
        index=temporadas,
        columns=sectores
    )

       # Preparar etiquetas con velocidad media y observaciones
    etiquetas = matriz_media.copy().astype(str)

    for temporada in temporadas:
        for sector in sectores:

            velocidad = matriz_media.loc[temporada, sector]
            cantidad = matriz_observaciones.loc[temporada, sector]

            if pd.isna(velocidad) or pd.isna(cantidad):
                etiquetas.loc[temporada, sector] = ""
            else:
                etiquetas.loc[temporada, sector] = (
                    f"{velocidad:.2f}\n(n={int(cantidad)})"
                )

    # Crear mapa de calor
    sns.heatmap(
        matriz_media,
        ax=eje,
        annot=etiquetas,
        fmt="",
        cmap="YlOrRd",
        linewidths=0.5,
        vmin=0,
        vmax=6,
        cbar_kws={"label": "Velocidad media (m/s)"}
    )

    # --- MODIFICACIÓN DE LAS ETIQUETAS DEL EJE Y (IZQUIERDO) ---
    eje.set_yticklabels(
        eje.get_yticklabels(), 
        rotation=0,            # Forzar a que el texto sea completamente horizontal
        horizontalalignment='right', # Alinear el texto a la derecha para que no toque el mapa
        fontsize=10            # Controlar el tamaño de la fuente si es necesario
    )
    # -----------------------------------------------------------

    eje.set_title(localidad.replace("_", " "))
    eje.set_xlabel("Dirección del viento")
    eje.set_ylabel("Estación del año")

# Ajustar automáticamente los márgenes para que nada se solape ni quede fuera
plt.tight_layout(h_pad=6.0) 
ruta_figura = (
    BASE / "Figuras" / "ERA5_2014_2025"
    / "mapas_calor_velocidad_estacional.png"
)

plt.savefig(
    ruta_figura,
    dpi=300,
    bbox_inches="tight"
)

print("\nMapas de calor estacionales guardados en:")
print(ruta_figura)
plt.show()


# 21. ROSETAS DE VIENTO POR LOCALIDAD (2014-2025)

# Localidades y orden de los sectores
localidades = [
    "Constitucion",
    "San_Clemente",
    "Talca"
]

sectores = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

# Intervalos de velocidad
rangos_velocidad = [
    "0.5-2",
    "2-4",
    "4-6",
    "6-8",
    ">=8"
]

# Preparar una copia de los datos válidos
datos_roseta = datos.dropna(
    subset=["wind_speed_10m", "wind_direction_10m"]
).copy()

# Aplicar el mismo filtro utilizado en los análisis direccionales
datos_roseta = datos_roseta[
    datos_roseta["wind_speed_10m"] >= 0.5
].copy()

# Clasificar la dirección del viento en ocho sectores
indice_sector = (
    (datos_roseta["wind_direction_10m"] + 22.5) % 360 // 45
).astype(int)

datos_roseta["sector"] = [
    sectores[indice] for indice in indice_sector
]

# Clasificar las velocidades en cinco intervalos
datos_roseta["rango_velocidad"] = pd.cut(
    datos_roseta["wind_speed_10m"],
    bins=[0.5, 2, 4, 6, 8, float("inf")],
    labels=rangos_velocidad,
    right=False,
    include_lowest=True
)

# Contar observaciones por localidad, dirección y velocidad
tabla_roseta = pd.crosstab(
    index=[
        datos_roseta["sitio"],
        datos_roseta["sector"]
    ],
    columns=datos_roseta["rango_velocidad"]
)

tabla_roseta = tabla_roseta.reindex(
    columns=rangos_velocidad,
    fill_value=0
)

# Calcular frecuencias relativas para cada localidad
matrices_por_sitio = {}
maximo_sector = 0

for localidad in localidades:

    matriz = tabla_roseta.loc[localidad].reindex(
        index=sectores,
        columns=rangos_velocidad,
        fill_value=0
    )

    total = matriz.to_numpy().sum()

    matriz_porcentual = matriz / total * 100

    matrices_por_sitio[localidad] = matriz_porcentual

    maximo_sector = max(
        maximo_sector,
        matriz_porcentual.sum(axis=1).max()
    )

# Definir una escala radial común para los tres gráficos
limite_radial = np.ceil(maximo_sector / 5) * 5

# Preparar los tres diagramas polares
fig, ejes = plt.subplots(
    nrows=1,
    ncols=3,
    figsize=(16, 6),
    subplot_kw={"projection": "polar"}
)

# Ángulos centrales de los ocho sectores
angulos = np.deg2rad(np.arange(0, 360, 45))

# Ancho angular de cada sector
ancho = np.deg2rad(45)

# Colores para los intervalos de velocidad
colores = plt.cm.YlOrRd(
    np.linspace(0.20, 0.90, len(rangos_velocidad))
)

# Construir cada roseta
for eje, localidad in zip(ejes, localidades):

    matriz = matrices_por_sitio[localidad]

    acumulado = np.zeros(len(sectores))

    for rango, color in zip(rangos_velocidad, colores):

        valores = matriz[rango].to_numpy()

        eje.bar(
            angulos,
            valores,
            width=ancho,
            bottom=acumulado,
            color=color,
            edgecolor="white",
            linewidth=0.5,
            label=rango
        )

        acumulado += valores

    # Orientación geográfica
    eje.set_theta_zero_location("N")
    eje.set_theta_direction(-1)

    # Etiquetas de los sectores
    eje.set_xticks(angulos)
    eje.set_xticklabels(sectores)

    # Escala radial común
    eje.set_ylim(0, limite_radial)
    eje.set_rlabel_position(225)

    # Título
    eje.set_title(
        localidad.replace("_", " "),
        pad=20
    )

# Leyenda compartida
fig.legend(
    rangos_velocidad,
    title="Velocidad del viento (m/s)",
    loc="lower center",
    ncol=5,
    frameon=False
)

fig.suptitle(
    "Distribución direccional y velocidad del viento (ERA5, 2014-2025)",
    fontsize=14,
    y=1.02
)

plt.tight_layout(rect=[0, 0.12, 1, 0.96])

# Guardar figura
ruta_figura = (
    BASE / "Figuras" / "ERA5_2014_2025"
    / "rosetas_viento_2014_2025.png"
)

plt.savefig(
    ruta_figura,
    dpi=300,
    bbox_inches="tight"
)

print("\nRosetas de viento guardadas en:")
print(ruta_figura)

# Guardar tabla de frecuencias porcentuales
tabla_porcentual = pd.concat(
    matrices_por_sitio,
    names=["sitio", "sector"]
)
# CONTROL DE FRECUENCIAS DE LAS ROSETAS

for localidad, matriz in matrices_por_sitio.items():

    print(f"\n{localidad}")

    print("\nFrecuencia total por dirección (%):")
    print(matriz.sum(axis=1).round(2))

    print("\nFrecuencia total por intervalo de velocidad (%):")
    print(matriz.sum(axis=0).round(2))

    print("\nSuma total:")
    print(round(matriz.to_numpy().sum(), 2), "%")
ruta_tabla = (
    BASE / "Datos" / "resultados" / "ERA5_2014_2025"
    / "frecuencia_rosetas_viento.csv"
)

tabla_porcentual.to_csv(ruta_tabla)

print("\nTabla porcentual de rosetas guardada en:")
print(ruta_tabla)

plt.show()

# %% 22. Analisis de sensibilidad del umbral de velocidad

print("\n==============================================")
print("ANALISIS DE SENSIBILIDAD DEL UMBRAL DE VIENTO")
print("==============================================")

# Umbrales de velocidad que vamos a comparar
umbrales = [0.5, 1.0, 2.0]

# Orden de localidades y sectores
orden = ["Constitucion", "Talca", "San_Clemente"]
sectores = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

# Listas donde almacenaremos los resultados
resultados_sensibilidad = []
resultados_retencion = []

for umbral in umbrales:

    # Filtrar registros según el umbral de velocidad
    datos_umbral = datos.dropna(
        subset=["wind_speed_10m", "wind_direction_10m"]
    ).copy()

    datos_umbral = datos_umbral[
        datos_umbral["wind_speed_10m"] >= umbral
    ].copy()

    # Clasificar las direcciones en ocho sectores
    indice_sector = (
        (datos_umbral["wind_direction_10m"] + 22.5) % 360 // 45
    ).astype(int)

    datos_umbral["sector"] = [
        sectores[i] for i in indice_sector
    ]

    # Contar observaciones por localidad y sector
    conteos = pd.crosstab(
        datos_umbral["sitio"],
        datos_umbral["sector"]
    ).reindex(
        index=orden,
        columns=sectores,
        fill_value=0
    )

    # Calcular frecuencias y registros retenidos
    for localidad in orden:

        total = conteos.loc[localidad].sum()

        total_original = (datos["sitio"] == localidad).sum()

        resultados_retencion.append({
            "sitio": localidad,
            "umbral_m_s": umbral,
            "observaciones": total,
            "retencion_pct": total / total_original * 100
        })

        for sector in sectores:

            observaciones = conteos.loc[localidad, sector]

            frecuencia = (
                observaciones / total * 100
                if total > 0 else 0
            )

            resultados_sensibilidad.append({
                "sitio": localidad,
                "umbral_m_s": umbral,
                "sector": sector,
                "observaciones": observaciones,
                "frecuencia_pct": frecuencia
            })


# Convertir los resultados en DataFrames
tabla_sensibilidad = pd.DataFrame(resultados_sensibilidad)
tabla_retencion = pd.DataFrame(resultados_retencion)

# Guardar resultados
tabla_sensibilidad.to_csv(
    RESULTADOS / "sensibilidad_frecuencia_direccional.csv",
    index=False
)

tabla_retencion.to_csv(
    RESULTADOS / "retencion_por_umbral_viento.csv",
    index=False
)

# Mostrar resultados
print("\nRETENCION DE OBSERVACIONES POR UMBRAL:")
print(tabla_retencion.round(2).to_string(index=False))

print("\nFRECUENCIA DIRECCIONAL POR UMBRAL (%):")

tabla_pivot = tabla_sensibilidad.pivot(
    index=["sitio", "umbral_m_s"],
    columns="sector",
    values="frecuencia_pct"
)

print(tabla_pivot.round(2).to_string())

print("\nArchivos guardados correctamente.")

# %% 23. Visualizacion de sensibilidad direccional

print("\n==============================================")
print("MAPAS DE CALOR: SENSIBILIDAD DIRECCIONAL")
print("==============================================")

# Crear figura con tres paneles
fig, axes = plt.subplots(1, 3, figsize=(17, 6))

for ax, localidad in zip(axes, orden):

    # Seleccionar los resultados de una localidad
    datos_localidad = tabla_sensibilidad[
        tabla_sensibilidad["sitio"] == localidad
    ]

    # Organizar los datos como matriz
    matriz = datos_localidad.pivot(
        index="umbral_m_s",
        columns="sector",
        values="frecuencia_pct"
    ).reindex(
        index=umbrales,
        columns=sectores
    )

    # Dibujar mapa de calor
    imagen = ax.imshow(
        matriz,
        aspect="auto",
        vmin=0,
        vmax=60
    )

    # Configurar ejes
    ax.set_title(localidad.replace("_", " "))
    ax.set_xticks(range(len(sectores)))
    ax.set_xticklabels(sectores)
    ax.set_yticks(range(len(umbrales)))
    ax.set_yticklabels(umbrales)

    ax.set_xlabel("Direccion del viento")
    ax.set_ylabel("Umbral de velocidad (m/s)")

    # Mostrar los porcentajes dentro de las celdas
    for fila in range(len(umbrales)):
        for columna in range(len(sectores)):

            valor = matriz.iloc[fila, columna]

            ax.text(
                columna,
                fila,
                f"{valor:.1f}",
                ha="center",
                va="center"
            )

# Barra de color común
fig.colorbar(
    imagen,
    ax=axes,
    label="Frecuencia direccional (%)",
    shrink=0.85
)

fig.suptitle(
    "Sensibilidad de la frecuencia direccional a distintos umbrales",
    fontsize=13
)

plt.tight_layout()

# Guardar figura
carpeta_figuras = BASE / "Figuras" / "ERA5_2014_2025"
carpeta_figuras.mkdir(parents=True, exist_ok=True)

plt.savefig(
    carpeta_figuras / "sensibilidad_direccional_umbral.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

print("\nFigura de sensibilidad guardada correctamente.")