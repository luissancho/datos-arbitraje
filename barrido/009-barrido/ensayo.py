"""Ensayo mudo de la ejecución única del barrido (plan 6b, precisión 21, tarea 13).

Corre el cálculo entero sobre la capa ciega con un conjunto simulado de la calibración en lugar de
las anomalías reales: en cada tabla de saldos, la principal y las de sus repeticiones, la anomalía
sale del modelo y sin ningún efecto (`calibracion.Simulador`), así que no se lee ninguna anomalía
real. No exige las etiquetas, no lee la sal y no comprueba la decisión por celda, que con datos
simulados no tiene por qué cuadrar. Los clubes van con un nombre de mentira y nada se escribe
salvo recuentos, por la guardia de `arbitraje.agregados`: si termina, el error por su nombre, las
filas incoherentes (un valor p fuera de (0, 1], un valor no finito, una p corregida menor que su
p sin corregir) y las celdas por medida y ventana. La memoria máxima se mide fuera, con
`/usr/bin/time -l`.

Uso:
    python barrido/009-barrido/ensayo.py
"""

from __future__ import annotations

import argparse
import time
from dataclasses import replace
from pathlib import Path

import ejecucion
import numpy as np
import pandas as pd
from calibracion import N_SIM, Simulador, familia_de, sustituir
from ejecucion import CARPETA, Datos
from metodo import DESTACADA, PROTOCOLO, SIN_CONTRASTE, Opciones

from arbitraje import agregados
from arbitraje.manifiesto import RAIZ

COLUMNAS = (
    "medida", "ventana", "celdas", "con_p", "sin_contraste", "destacadas", "repeticiones", "terminan",
    "errores", "incoherencias", "segundos",
)  # fmt: skip


def simular(datos: Datos, i: int = 0) -> Datos:
    """Los mismos datos con la anomalía del conjunto simulado `i` en cada tabla de saldos."""
    saldos = {}
    for (medida, repeticion), tabla in datos.saldos.items():
        simulador = Simulador(tabla, medida, *familia_de(datos.modelo, medida))
        saldos[(medida, repeticion)] = sustituir(tabla, simulador, i)
    return replace(datos, saldos=saldos, ya_visto=datos.ya_visto.iloc[0:0])


def _nombres_de_mentira(datos: Datos) -> dict[str, str]:
    codigos = sorted({e for tabla in datos.saldos.values() for e in tabla["equipo"]})
    return {codigo: f"Club {i:04d}" for i, codigo in enumerate(codigos)}


def incoherencias(tabla: pd.DataFrame) -> pd.Series:
    """Qué filas con valor p son incoherentes: un valor p fuera de (0, 1], un efecto o un valor p no
    finito, o una p corregida que falta o es menor que la suya sin corregir."""
    p = pd.to_numeric(tabla["p_decide"], errors="coerce")
    corregida = pd.to_numeric(tabla["p_corregida"], errors="coerce")
    efecto = pd.to_numeric(tabla["efecto"], errors="coerce")
    con_p = p.notna()
    malas = (p <= 0) | (p > 1) | ~np.isfinite(efecto.fillna(np.inf)) | corregida.isna() | (corregida < p - 1e-12)
    return con_p & malas


def ensayar(datos: Datos, *, i: int = 0, opciones: Opciones = PROTOCOLO, n_sim: int = N_SIM) -> pd.DataFrame:
    """Recuentos del ensayo, una fila por medida y ventana de la rejilla."""
    simulados = simular(datos, i)
    inicio = time.perf_counter()
    try:
        salidas = ejecucion.calcular_con(
            simulados, _nombres_de_mentira(simulados), None, commit="ensayo", fecha="ensayo",
            opciones=opciones, comprobar=False, n_sim=n_sim,
        )  # fmt: skip
        error = ""
    except Exception as excepcion:  # noqa: BLE001 - el ensayo cuenta el error por su nombre
        salidas, error = None, type(excepcion).__name__
    segundos = round(time.perf_counter() - inicio, 1)
    grupos = ejecucion.la_rejilla(datos).groupby(["medida", "ventana"], sort=False).size()
    filas = []
    for (medida, ventana), celdas in grupos.items():
        fila = dict.fromkeys(COLUMNAS, 0)
        fila.update(medida=medida, ventana=int(ventana), celdas=int(celdas), terminan=salidas is not None,
                    errores=error, segundos=segundos)  # fmt: skip
        if salidas is not None:
            suyas = salidas["celdas"][(salidas["celdas"]["medida"] == medida) & (salidas["celdas"]["ventana"] == ventana)]
            robustez = salidas["robustez"]
            robustez = robustez[(robustez["medida"] == medida) & (robustez["ventana"] == ventana)]
            fila.update(
                con_p=int(pd.to_numeric(suyas["p_decide"], errors="coerce").notna().sum()),
                sin_contraste=int((suyas["veredicto"] == SIN_CONTRASTE).sum()),
                destacadas=int((suyas["veredicto"] == DESTACADA).sum()),
                repeticiones=len(robustez),
                incoherencias=int(incoherencias(suyas).sum() + incoherencias(robustez).sum()),
            )  # fmt: skip
        filas.append(fila)
    return agregados.exigir_agregado(pd.DataFrame(filas, columns=list(COLUMNAS)))


def main(argv: list[str] | None = None, raiz: Path = RAIZ) -> int:
    argparse.ArgumentParser(description="Ensayo mudo del barrido").parse_args(argv)
    tabla = ensayar(ejecucion.cargar(raiz))
    agregados.escribir(tabla, raiz / CARPETA / "ensayo.csv")
    agregados.imprimir(tabla)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
