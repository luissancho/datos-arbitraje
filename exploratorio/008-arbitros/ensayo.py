"""Ensayo mudo de la ejecución única del análisis de árbitros (plan 5, precisión 21, tarea 14).

Corre el cálculo entero sobre los datos reales con árbitros de mentira: los códigos de árbitro se
barajan entre los partidos de cada liga y temporada con la semilla 1, así que ninguna pareja es
real. No exige la etiqueta ni lee la sal: los equipos van con su código y nada se escribe salvo
recuentos, por la guardia de `arbitraje.agregados`.

Uso:
    python exploratorio/008-arbitros/ensayo.py
"""

from __future__ import annotations

import argparse
import dataclasses
import time
from pathlib import Path

import numpy as np
import pandas as pd
from ejecucion import CARPETA, Datos, calcular_con, cargar
from metodo import MEDIDAS, N_INDIVIDUAL, N

from arbitraje import agregados
from arbitraje.manifiesto import RAIZ

COLUMNAS = [
    "medida", "ligas", "terminan", "errores", "incoherencias", "parejas_10_14", "parejas_15_24",
    "parejas_25", "segundos",
]


def barajar(datos: Datos, semilla: int = 1) -> Datos:
    """Los mismos datos con los árbitros barajados entre los partidos de cada liga y temporada.

    Un partido conserva un solo árbitro en todas sus filas y en todas las tablas de saldos.
    """
    rng = np.random.default_rng(semilla)
    con_arbitro = datos.partidos[datos.partidos["arbitro"].notna()]
    con_arbitro = con_arbitro.sort_values(["liga", "temporada", "id_partido"], kind="stable")
    nuevo: dict[str, str] = {}
    for _, grupo in con_arbitro.groupby(["liga", "temporada"], sort=True):
        nuevo.update(zip(grupo["id_partido"], rng.permutation(grupo["arbitro"].to_numpy()), strict=True))

    def cambiar(tabla: pd.DataFrame) -> pd.DataFrame:
        otro = tabla["id_partido"].map(nuevo)
        return tabla.assign(arbitro=otro.where(tabla["arbitro"].notna(), None))

    return dataclasses.replace(
        datos,
        saldos={clave: cambiar(tabla) for clave, tabla in datos.saldos.items()},
        partidos=cambiar(datos.partidos),
        ya_visto=datos.ya_visto.iloc[0:0],
    )


def _incoherencias(tabla: pd.DataFrame) -> int:
    """Filas con un valor p fuera de (0, 1], un efecto no finito o una p corregida menor que la
    suya sin corregir. Las que quedan sin contraste no cuentan."""
    if tabla.empty:
        return 0
    con_p = tabla[pd.to_numeric(tabla["p"], errors="coerce").notna()]
    p = pd.to_numeric(con_p["p"])
    corregida = pd.to_numeric(con_p["p_corregida"], errors="coerce")
    efecto = pd.to_numeric(con_p["efecto"], errors="coerce")
    malas = (p <= 0) | (p > 1) | ~np.isfinite(efecto) | (corregida < p - 1e-12) | corregida.isna()
    return int(malas.sum())


def ensayar(datos: Datos, *, semilla: int = 1, n: int = N, n_individual: int = N_INDIVIDUAL) -> pd.DataFrame:
    """Recuentos del ensayo, una fila por medida."""
    barajados = barajar(datos, semilla)
    codigos = set()
    for tabla in barajados.saldos.values():
        codigos |= set(tabla["equipo"])
    nombres = {codigo: codigo for codigo in codigos}
    inicio = time.perf_counter()
    try:
        salidas = calcular_con(barajados, nombres, None, commit="ensayo", fecha="ensayo", n=n,
                               n_individual=n_individual)
        error = ""
    except Exception as excepcion:  # noqa: BLE001 - el ensayo cuenta el error por su nombre
        salidas, error = None, type(excepcion).__name__
    segundos = round(time.perf_counter() - inicio, 1)
    filas = []
    for medida in MEDIDAS:
        if salidas is None:
            filas.append({"medida": medida, "ligas": 0, "terminan": False, "errores": error,
                          "incoherencias": 0, "parejas_10_14": 0, "parejas_15_24": 0,
                          "parejas_25": 0, "segundos": segundos})
            continue
        colectivo = salidas["colectivo"][salidas["colectivo"]["medida"] == medida]
        parejas = salidas["parejas"][salidas["parejas"]["medida"] == medida]
        principal = colectivo[colectivo["repeticion"] == "principal"]
        filas.append({
            "medida": medida,
            "ligas": int(pd.to_numeric(principal["p"], errors="coerce").notna().sum()),
            "terminan": True, "errores": "",
            "incoherencias": _incoherencias(colectivo) + _incoherencias(parejas),
            "parejas_10_14": int(parejas["partidos"].between(10, 14).sum()),
            "parejas_15_24": int(parejas["partidos"].between(15, 24).sum()),
            "parejas_25": int((parejas["partidos"] >= 25).sum()), "segundos": segundos,
        })
    return agregados.exigir_agregado(pd.DataFrame(filas, columns=COLUMNAS))


def main(argv: list[str] | None = None, raiz: Path = RAIZ) -> int:
    argparse.ArgumentParser(description="Ensayo mudo del análisis de árbitros").parse_args(argv)
    tabla = ensayar(cargar(raiz))
    agregados.escribir(tabla, raiz / CARPETA / "ensayo.csv")
    agregados.imprimir(tabla)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
