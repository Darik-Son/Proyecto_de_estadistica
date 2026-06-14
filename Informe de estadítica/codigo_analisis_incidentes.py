#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Anexo C. Análisis estadístico descriptivo de incidentes informáticos.

Genera tablas de frecuencia, medidas de tendencia central, dispersión,
medidas de forma y gráficos.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(".")
FIG = BASE / "figuras"
FIG.mkdir(exist_ok=True)

archivo = BASE / "muestra_aleatoria_simple_400.csv"
df = pd.read_csv(archivo, sep=None, engine="python")
df.columns = [c.replace("\ufeff", "").strip() for c in df.columns]

df["reassignment_count"] = pd.to_numeric(df["reassignment_count"], errors="coerce")
df["tiempo_resolucion_horas"] = pd.to_numeric(df["tiempo_resolucion_horas"], errors="coerce")

def tabla_frecuencia(serie, orden=None):
    fi = serie.value_counts(dropna=False)
    if orden is not None:
        fi = fi.reindex(orden).fillna(0).astype(int)
    else:
        fi = fi.sort_index()
    n = int(fi.sum())
    tabla = pd.DataFrame({"fi": fi})
    tabla["Fi"] = tabla["fi"].cumsum()
    tabla["hi"] = tabla["fi"] / n
    tabla["Hi"] = tabla["hi"].cumsum()
    tabla["hi_%"] = tabla["hi"] * 100
    tabla["Hi_%"] = tabla["Hi"] * 100
    tabla = tabla.reset_index()
    tabla = tabla.rename(columns={tabla.columns[0]: "categoria"})
    return tabla


def resumen_variable(serie):
    serie = serie.dropna().astype(float)
    positivos = serie[serie > 0]
    media = serie.mean()
    sd = serie.std(ddof=1)
    return pd.DataFrame({
        "Medida": [
            "Número de datos", "Número de valores positivos", "Media aritmética",
            "Mediana", "Moda", "Mínimo", "Máximo", "Media geométrica (positivos)",
            "Media armónica (positivos)", "Varianza muestral", "Desviación estándar",
            "Coeficiente de variación (%)", "Asimetría", "Curtosis"
        ],
        "Valor": [
            len(serie), len(positivos), media, serie.median(), serie.mode().iloc[0],
            serie.min(), serie.max(),
            np.exp(np.log(positivos).mean()) if len(positivos) else np.nan,
            len(positivos) / np.sum(1 / positivos) if len(positivos) else np.nan,
            serie.var(ddof=1), sd, (sd / media) * 100 if media != 0 else np.nan,
            serie.skew(), serie.kurt()
        ]
    })

orden_prioridad = ["1 - Critical", "2 - High", "3 - Moderate", "4 - Low"]
tab_priority = tabla_frecuencia(df["priority"], orden_prioridad)
tab_reassignment = tabla_frecuencia(df["reassignment_count"])

tiempo = df["tiempo_resolucion_horas"].dropna()
bins = [0, 1, 8, 24, 72, 168, 336, 720, np.inf]
labels = ["0 - 1", "1 - 8", "8 - 24", "24 - 72", "72 - 168", "168 - 336", "336 - 720", "Más de 720"]
intervalos = pd.cut(tiempo, bins=bins, labels=labels, right=False, include_lowest=True)
tab_tiempo = tabla_frecuencia(intervalos, labels)
tab_tiempo.insert(1, "Xi", [0.5, 4.5, 16, 48, 120, 252, 528, np.nan])

med_reassignment = resumen_variable(df["reassignment_count"])
med_tiempo = resumen_variable(df["tiempo_resolucion_horas"])

for nombre, tabla in [
    ("tabla_priority.csv", tab_priority),
    ("tabla_reassignment.csv", tab_reassignment),
    ("tabla_tiempo.csv", tab_tiempo),
    ("medidas_reassignment.csv", med_reassignment),
    ("medidas_tiempo.csv", med_tiempo),
]:
    tabla.to_csv(BASE / nombre, index=False, encoding="utf-8-sig")

colores = ["#2E86AB", "#F18F01", "#C73E1D", "#6A994E", "#7B2CBF", "#0081A7", "#F07167", "#6D6875", "#00A896", "#B56576"]

# Gráfico de prioridad
priority_labels = ["Crítica", "Alta", "Moderada", "Baja"]
fig, ax = plt.subplots(figsize=(7.5, 4.7))
vals = tab_priority["fi"].values
bars = ax.bar(priority_labels, vals, color=colores[:4], edgecolor="black", linewidth=0.6)
ax.set_title("Distribución de incidentes según prioridad", fontsize=13, fontweight="bold")
ax.set_xlabel("Prioridad")
ax.set_ylabel("Frecuencia")
ax.grid(axis="y", alpha=0.25)
for b, v, p in zip(bars, vals, tab_priority["hi_%"].values):
    ax.text(b.get_x()+b.get_width()/2, v+max(vals)*0.015, f"{int(v)}\n({p:.2f}%)", ha="center", va="bottom", fontsize=9)
plt.tight_layout()
plt.savefig(FIG/"fig_priority.png", dpi=300)
plt.close()

# Gráfico de reasignaciones
x = tab_reassignment["categoria"].astype(str).tolist()
y = tab_reassignment["fi"].values
fig, ax = plt.subplots(figsize=(7.8, 4.8))
bars = ax.bar(x, y, color=(colores * 3)[:len(x)], edgecolor="black", linewidth=0.6)
ax.set_title("Distribución del número de reasignaciones", fontsize=13, fontweight="bold")
ax.set_xlabel("Número de reasignaciones")
ax.set_ylabel("Frecuencia")
ax.grid(axis="y", alpha=0.25)
for b, v, p in zip(bars, y, tab_reassignment["hi_%"].values):
    ax.text(b.get_x()+b.get_width()/2, v+max(y)*0.015, f"{int(v)}\n({p:.2f}%)", ha="center", va="bottom", fontsize=8)
plt.tight_layout()
plt.savefig(FIG/"fig_reassignment.png", dpi=300)
plt.close()

# Gráfico de tiempo
labels_plot = tab_tiempo["categoria"].tolist()
y = tab_tiempo["fi"].values
fig, ax = plt.subplots(figsize=(8, 5.2))
bars = ax.barh(labels_plot, y, color=(colores * 2)[:len(labels_plot)], edgecolor="black", linewidth=0.6)
ax.set_title("Distribución del tiempo de resolución por intervalos", fontsize=13, fontweight="bold")
ax.set_xlabel("Frecuencia")
ax.set_ylabel("Intervalo de tiempo (horas)")
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.25)
for b, v, p in zip(bars, y, tab_tiempo["hi_%"].values):
    ax.text(v + max(y)*0.015, b.get_y()+b.get_height()/2, f"{int(v)} ({p:.2f}%)", va="center", fontsize=8)
plt.tight_layout()
plt.savefig(FIG/"fig_tiempo.png", dpi=300)
plt.close()

# Diagrama de caja
fig, ax = plt.subplots(figsize=(7.8, 3.8))
box = ax.boxplot(tiempo, vert=False, patch_artist=True, showfliers=True)
box["boxes"][0].set(facecolor="#2E86AB", edgecolor="black")
box["medians"][0].set(color="#F18F01", linewidth=2)
ax.set_title("Diagrama de caja del tiempo de resolución", fontsize=13, fontweight="bold")
ax.set_xlabel("Tiempo de resolución (horas)")
ax.grid(axis="x", alpha=0.25)
plt.tight_layout()
plt.savefig(FIG/"fig_tiempo_boxplot.png", dpi=300)
plt.close()

print("Análisis estadístico completado.")
print(f"Registros totales: {len(df)}")
print(f"Registros válidos para tiempo: {len(tiempo)}")
