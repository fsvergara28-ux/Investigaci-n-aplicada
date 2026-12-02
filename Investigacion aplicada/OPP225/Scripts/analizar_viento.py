# %% Inicialización


import sys  
print(sys.executable)




# %%
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
BASE = Path(__file__).resolve().parents[1]
FIG = BASE / "figuras"
FIG.mkdir(exist_ok=True)
archivos = sorted((BASE / "datos").glob("viento_*.csv"))





# %% Trabajo con los datos descargados, resumen de velocidades y graficos de serie temporal y direcciones como ejemplo. Segunda parte: frecuencia de procedencia del viento en porcentaje por sitio.




if len(archivos) != 3:
    raise RuntimeError("Primero ejecute descargar_viento.py")
df = pd.concat([pd.read_csv(p) for p in archivos], ignore_index=True)
df["fecha_hora_utc"] = pd.to_datetime(df["fecha_hora_utc"], utc=True)
vel = "wind_speed_10m"
dir_ = "wind_direction_10m"
if df[[vel, dir_]].isna().any().any():
    raise ValueError("Hay datos faltantes: revisar CSV")
print("Resumen de velocidades en m/s:")
print(df.groupby("sitio")[vel].agg(["count", "mean", "max"]))
resumen = df.groupby("sitio")[vel].agg(["count", "mean", "max"])
resumen.to_csv(BASE / "datos" / "resumen_viento.csv")
for sitio, parte in df.groupby("sitio"):
    plt.plot(parte["fecha_hora_utc"], parte[vel], label=sitio,
        linewidth=0.7, alpha=0.8)
plt.ylabel("Velocidad a 10 m (m/s)")
plt.xlabel("Fecha (UTC)")
plt.title("Viento horario ERA5, septiembre 2025")
plt.legend()
plt.gcf().autofmt_xdate()
plt.tight_layout()
plt.savefig(FIG / "serie_temporal.png", dpi=160)
plt.close()
# Sectores de PROCEDENCIA del viento, no de destino.
sectores = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]
fig, axes = plt.subplots(1, 3, figsize=(12, 3.5), sharey=True)
for ax, (sitio, parte) in zip(axes, df.groupby("sitio")):
    indice = (((parte[dir_] % 360) + 22.5) // 45).astype(int) % 8
    frecuencia = indice.value_counts(normalize=True).reindex(range(8), fill_value=0)
    ax.bar(sectores, 100 * frecuencia)
    ax.set_title(sitio)
    ax.set_xlabel("Viento desde")
axes[0].set_ylabel("Frecuencia ( %)")
fig.suptitle("Procedencia del viento ERA5, septiembre 2025")
fig.tight_layout()
fig.savefig(FIG / "direcciones.png", dpi=160)
plt.close(fig)
print("Listo: ver carpeta figuras")

# %%Primera parte: resumen de velocidades y graficos de serie temporal y direcciones como ejemplo. Segunda parte: frecuencia de procedencia del viento en porcentaje por sitio.



print("\nFrecuencia de procedencia del viento:")




for sitio, parte in df.groupby("sitio"):

    indice = (
        (((parte[dir_] % 360) + 22.5) // 45)
        .astype(int) % 8
    )

    frecuencia = (
        indice.value_counts(normalize=True)
        .reindex(range(8), fill_value=0)
    )

    porcentajes = frecuencia * 100



    print("\n", sitio)
    print(porcentajes.round(2))
# %% Cambio final de línea para que el archivo termine con una línea vacía
#Cambios realizados:
#- Se agregó un comentario al final del archivo para indicar que se realizó un cambio final de línea

# Cambios2

# %%
