#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Anexo A. Limpieza inicial, consolidación de incidentes únicos y creación
          de la variable tiempo_resolucion_horas.

Objetivo:
    Transformar el registro original de eventos en una base de incidentes únicos,
    usando la columna number como identificador del incidente. Además, construir
    la variable tiempo_resolucion_horas a partir de opened_at y resolved_at.

Entrada esperada:
    incident_event_log.xlsx o incident_event_log.csv

Salida esperada:
    incidentes_unicos.csv
"""

from pathlib import Path
import pandas as pd


def leer_base(ruta_archivo: str) -> pd.DataFrame:
    """Lee archivos Excel o CSV y limpia espacios en nombres de columnas."""
    ruta = Path(ruta_archivo)
    if ruta.suffix.lower() in [".xlsx", ".xls"]:
        df = pd.read_excel(ruta)
    elif ruta.suffix.lower() == ".csv":
        df = pd.read_csv(ruta, sep=None, engine="python")
    else:
        raise ValueError("Formato no soportado. Use .xlsx, .xls o .csv")
    df.columns = [c.replace("\ufeff", "").strip() for c in df.columns]
    return df


def primer_no_nulo(serie):
    """Devuelve el primer valor no nulo de una serie."""
    serie = serie.dropna()
    return serie.iloc[0] if len(serie) else pd.NA


def ultimo_no_nulo(serie):
    """Devuelve el último valor no nulo de una serie."""
    serie = serie.dropna()
    return serie.iloc[-1] if len(serie) else pd.NA


def consolidar_incidentes(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa la base original por number para obtener incidentes únicos."""
    if "number" not in df.columns:
        raise ValueError("La base debe contener la columna number")

    for col in ["opened_at", "resolved_at", "closed_at", "sys_updated_at"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)

    if "sys_updated_at" in df.columns:
        df = df.sort_values(["number", "sys_updated_at"])
    else:
        df = df.sort_values(["number"])

    reglas = {}
    for col in ["opened_at"]:
        if col in df.columns:
            reglas[col] = primer_no_nulo
    for col in ["resolved_at", "closed_at", "priority", "impact", "urgency", "incident_state",
                "category", "subcategory", "contact_type", "made_sla"]:
        if col in df.columns:
            reglas[col] = ultimo_no_nulo
    for col in ["reassignment_count", "reopen_count", "sys_mod_count"]:
        if col in df.columns:
            reglas[col] = "max"

    incidentes = df.groupby("number", as_index=False).agg(reglas)

    if "opened_at" in incidentes.columns and "resolved_at" in incidentes.columns:
        delta = incidentes["resolved_at"] - incidentes["opened_at"]
        incidentes["tiempo_resolucion_horas"] = delta.dt.total_seconds() / 3600

    return incidentes


def main():
    archivo_entrada = "incident_event_log.xlsx"
    archivo_salida = "incidentes_unicos.csv"
    df = leer_base(archivo_entrada)
    incidentes = consolidar_incidentes(df)
    incidentes.to_csv(archivo_salida, index=False, encoding="utf-8-sig")
    print("Consolidación completada")
    print(f"Incidentes únicos: {len(incidentes)}")
    print(f"Archivo generado: {archivo_salida}")


if __name__ == "__main__":
    main()
