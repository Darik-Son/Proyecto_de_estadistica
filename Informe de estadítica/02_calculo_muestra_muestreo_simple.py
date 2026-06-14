#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Programa: calcular_muestra_incidentes.py

Objetivo:
Calcular el tamaño de muestra para una población finita a partir de una base
de incidentes únicos. Opcionalmente, también puede extraer una muestra aleatoria simple.

Fórmula utilizada:
    n = (N * Z^2 * p * q) / (e^2 * (N - 1) + Z^2 * p * q)

Donde:
    N = tamaño de la población
    Z = valor crítico según el nivel de confianza
    p = probabilidad esperada
    q = 1 - p
    e = margen de error
    n = tamaño de muestra
"""

import argparse
import math
from pathlib import Path

import pandas as pd


def obtener_z(confianza: float) -> float:
    """
    Devuelve el valor Z según el nivel de confianza más usado.
    El usuario puede usar 90, 95 o 99.
    """
    valores_z = {
        90: 1.645,
        95: 1.960,
        99: 2.576
    }

    if confianza not in valores_z:
        raise ValueError("Nivel de confianza no válido. Usa 90, 95 o 99.")

    return valores_z[confianza]


def calcular_muestra_poblacion_finita(N: int, Z: float, p: float, e: float) -> tuple[float, int]:
    """
    Calcula el tamaño de muestra para población finita.

    Parámetros:
        N: tamaño de población
        Z: valor crítico del nivel de confianza
        p: probabilidad esperada
        e: margen de error

    Retorna:
        n_decimal: tamaño de muestra con decimales
        n_redondeado: tamaño de muestra redondeado hacia arriba
    """
    q = 1 - p

    numerador = N * (Z ** 2) * p * q
    denominador = (e ** 2) * (N - 1) + (Z ** 2) * p * q

    n_decimal = numerador / denominador
    n_redondeado = math.ceil(n_decimal)

    return n_decimal, n_redondeado


def leer_base(ruta_archivo: str) -> pd.DataFrame:
    """
    Lee una base en formato CSV o Excel.
    """
    ruta = Path(ruta_archivo)

    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {ruta_archivo}")

    if ruta.suffix.lower() == ".csv":
        df = pd.read_csv(ruta)
    elif ruta.suffix.lower() in [".xlsx", ".xls"]:
        df = pd.read_excel(ruta)
    else:
        raise ValueError("Formato no soportado. Usa un archivo .csv, .xlsx o .xls.")

    # Limpia espacios en nombres de columnas
    df.columns = df.columns.str.strip()

    return df


def guardar_reporte(
    ruta_salida: Path,
    N: int,
    confianza: float,
    Z: float,
    p: float,
    e: float,
    n_decimal: float,
    n_redondeado: int
) -> None:
    """
    Guarda un reporte en TXT con el cálculo de la muestra.
    """
    q = 1 - p

    contenido = f"""
REPORTE DE CÁLCULO DEL TAMAÑO DE MUESTRA
========================================

Población:
N = {N:,} incidentes únicos

Parámetros utilizados:
Nivel de confianza = {confianza}%
Z = {Z}
p = {p}
q = {q}
Margen de error = {e}

Fórmula aplicada:
n = (N * Z^2 * p * q) / (e^2 * (N - 1) + Z^2 * p * q)

Sustitución:
n = ({N} * {Z}^2 * {p} * {q}) / ({e}^2 * ({N} - 1) + {Z}^2 * {p} * {q})

Resultado:
n sin redondear = {n_decimal:.4f}
n redondeado hacia arriba = {n_redondeado}

Interpretación:
La muestra mínima recomendada es de {n_redondeado} incidentes informáticos únicos.


""".strip()

    ruta_salida.write_text(contenido, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Calcula el tamaño de muestra para una población finita de incidentes únicos."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Ruta del archivo de incidentes únicos. Puede ser .csv, .xlsx o .xls."
    )

    parser.add_argument(
        "--confianza",
        type=float,
        default=95,
        choices=[90, 95, 99],
        help="Nivel de confianza. Opciones: 90, 95 o 99. Por defecto: 95."
    )

    parser.add_argument(
        "--error",
        type=float,
        default=0.05,
        help="Margen de error permitido. Por defecto: 0.05."
    )

    parser.add_argument(
        "--p",
        type=float,
        default=0.5,
        help="Probabilidad esperada. Por defecto: 0.5."
    )

    parser.add_argument(
        "--output-dir",
        default="salida_muestra",
        help="Carpeta donde se guardará el reporte y la muestra, si se solicita."
    )

    parser.add_argument(
        "--extraer-muestra",
        action="store_true",
        help="Si se activa, extrae una muestra aleatoria simple usando n calculado."
    )

    parser.add_argument(
        "--n-muestra",
        type=int,
        default=None,
        help="Tamaño de muestra manual. Por ejemplo, 400. Si no se indica, usa n calculado."
    )

    parser.add_argument(
        "--random-state",
        type=int,
        default=123,
        help="Semilla aleatoria para reproducir la muestra. Por defecto: 123."
    )

    args = parser.parse_args()

    # Crear carpeta de salida
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Leer la base de incidentes únicos
    df = leer_base(args.input)

    # El tamaño de población corresponde al número de filas de la base de incidentes únicos
    N = len(df)

    if N <= 1:
        raise ValueError("La población debe tener más de un registro.")

    # Obtener valor Z
    Z = obtener_z(args.confianza)

    # Calcular muestra
    n_decimal, n_redondeado = calcular_muestra_poblacion_finita(
        N=N,
        Z=Z,
        p=args.p,
        e=args.error
    )

    # Guardar reporte
    ruta_reporte = output_dir / "reporte_calculo_muestra.txt"
    guardar_reporte(
        ruta_salida=ruta_reporte,
        N=N,
        confianza=args.confianza,
        Z=Z,
        p=args.p,
        e=args.error,
        n_decimal=n_decimal,
        n_redondeado=n_redondeado
    )

    print("CÁLCULO DEL TAMAÑO DE MUESTRA")
    print("============================")
    print(f"Población N: {N:,}")
    print(f"Nivel de confianza: {args.confianza}%")
    print(f"Z: {Z}")
    print(f"p: {args.p}")
    print(f"q: {1 - args.p}")
    print(f"Margen de error: {args.error}")
    print(f"n sin redondear: {n_decimal:.4f}")
    print(f"n redondeado: {n_redondeado}")
    print(f"Reporte guardado en: {ruta_reporte}")

    # Extraer muestra aleatoria simple si el usuario lo solicita
    if args.extraer_muestra:
        n_final = args.n_muestra if args.n_muestra is not None else n_redondeado

        if n_final > N:
            raise ValueError("El tamaño de muestra no puede ser mayor que la población.")

        muestra = df.sample(n=n_final, random_state=args.random_state)

        ruta_muestra = output_dir / f"muestra_aleatoria_simple_{n_final}.csv"
        muestra.to_csv(ruta_muestra, index=False, encoding="utf-8-sig")

        print(f"Muestra aleatoria simple guardada en: {ruta_muestra}")


if __name__ == "__main__":
    main()
