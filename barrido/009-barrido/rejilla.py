"""La rejilla del barrido: clubes, temporadas que entran y ventanas (plan 6b, precisiones 1 a 5).

Una celda es un club, una medida y una ventana de 1, 3 o 5 temporadas consecutivas del
calendario, todas del club en esa liga y todas dentro de la medida. Un descenso o una temporada
que no entra en la medida cortan la ventana: no se salta. Las ventanas se toman todas,
deslizando de una en una, así que se solapan.

Los clubes y sus temporadas salen de las tablas de saldos congeladas del análisis 004, y las
temporadas que entran en cada medida, de `analisis/003-tasas-base/tasas.csv`. Aquí no se lee
ninguna anomalía.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

import pandas as pd

from arbitraje.esquema import LIGAS
from arbitraje.tabla import MEDIDAS, que_entran

VENTANAS = (1, 3, 5)
COLUMNAS = ("liga", "equipo", "medida", "ventana", "desde", "hasta")


def ventanas(temporadas: Iterable[int], k: int) -> list[tuple[int, int]]:
    """Las ventanas de `k` temporadas consecutivas del calendario, como (primera, última)."""
    suyas = set(temporadas)
    return [(t, t + k - 1) for t in sorted(suyas) if all(t + i in suyas for i in range(k))]


def temporadas_del_club(saldos: pd.DataFrame, tasas: pd.DataFrame, medida: str) -> dict[tuple[str, str], list[int]]:
    """De (liga, club) a las temporadas que tiene en los saldos y que entran en la medida."""
    entran = que_entran(tasas, MEDIDAS[medida])
    del_club = saldos[["liga", "equipo", "temporada"]].drop_duplicates()
    salida: dict[tuple[str, str], list[int]] = {}
    for (liga, equipo), suyas in del_club.groupby(["liga", "equipo"], sort=True):
        temporadas = sorted(int(t) for t in suyas["temporada"] if (liga, int(t)) in entran)
        if temporadas:
            salida[(liga, equipo)] = temporadas
    return salida


def celdas(saldos_por_medida: Mapping[str, pd.DataFrame], tasas: pd.DataFrame) -> pd.DataFrame:
    """Todas las celdas de la rejilla, en su orden: liga, club, medida, ventana y primera temporada."""
    filas = []
    for medida, saldos in saldos_por_medida.items():
        MEDIDAS[medida]  # una medida que no es del protocolo se detiene aquí
        for (liga, equipo), temporadas in temporadas_del_club(saldos, tasas, medida).items():
            for k in VENTANAS:
                filas += [(liga, equipo, medida, k, desde, hasta) for desde, hasta in ventanas(temporadas, k)]
    tabla = pd.DataFrame(filas, columns=list(COLUMNAS))
    orden = pd.DataFrame({
        "liga": tabla["liga"].map(list(LIGAS).index),
        "equipo": tabla["equipo"],
        "medida": tabla["medida"].map(list(MEDIDAS).index),
        "ventana": tabla["ventana"],
        "desde": tabla["desde"],
    })  # fmt: skip
    return tabla.loc[orden.sort_values(list(orden.columns), kind="stable").index].reset_index(drop=True)


def recuentos(rejilla: pd.DataFrame) -> pd.DataFrame:
    """Celdas y clubes por liga, medida y ventana: un agregado, sin códigos."""
    tabla = rejilla.groupby(["liga", "medida", "ventana"], sort=False).agg(
        celdas=("equipo", "size"), clubes=("equipo", "nunique")
    )
    return tabla.reset_index()
