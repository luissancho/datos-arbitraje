"""Criterios de viabilidad de una fuente y matriz de cobertura.

Los umbrales se fijaron en el plan 2, antes de ver ningún dato, y no se
retocan. La matriz agrega por fuente, medida, liga y temporada: no lleva
equipos ni árbitros.
"""

from __future__ import annotations

import pandas as pd

from arbitraje.esquema import MEDIDAS

COBERTURA_MINIMA = 0.98
CONVERSION_PENALTIS = (0.65, 0.90)
MUESTRA_TEMPORADAS = (2000, 2001, 2005, 2010, 2017, 2018, 2025)
CABECERA_MATRIZ = "fuente,medida,liga,temporada,partidos_jugados,partidos_con_dato,cobertura,apta"


def es_apta(con_dato: int, jugados: int) -> bool:
    """Si la medida llega a la cobertura mínima en esa liga y temporada."""
    return jugados > 0 and con_dato / jugados >= COBERTURA_MINIMA


def conversion_plausible(goles: int, senalados: int) -> bool:
    """Si la proporción de penaltis marcados indica que la fuente anota los fallados."""
    if senalados <= 0:
        return False
    minimo, maximo = CONVERSION_PENALTIS
    return minimo <= goles / senalados <= maximo


def cobertura(partidos: pd.DataFrame, recuentos: pd.DataFrame, medida: str) -> pd.DataFrame:
    """Por liga y temporada, cuántos partidos jugados traen el dato de los dos equipos.

    `medida` es una de `esquema.MEDIDAS` o "arbitro".
    """
    jugados = partidos[partidos["estado"] == "jugado"]
    if medida == "arbitro":
        con_dato = set(jugados.loc[jugados["arbitro"].notna(), "id_partido"])
    elif medida in MEDIDAS:
        de_la_medida = recuentos[recuentos["medida"] == medida]
        por_partido = de_la_medida.groupby("id_partido")["equipo"].nunique()
        con_dato = set(por_partido[por_partido >= 2].index)
    else:
        raise ValueError(f"medida desconocida: {medida}")
    filas = []
    for (liga, temporada), grupo in jugados.groupby(["liga", "temporada"], sort=True):
        n = len(grupo)
        k = int(grupo["id_partido"].isin(con_dato).sum())
        filas.append(
            {
                "liga": liga,
                "temporada": int(temporada),
                "partidos_jugados": n,
                "partidos_con_dato": k,
                "cobertura": round(k / n, 4),
                "apta": es_apta(k, n),
            }
        )
    return pd.DataFrame(
        filas,
        columns=["liga", "temporada", "partidos_jugados", "partidos_con_dato", "cobertura", "apta"],
    )


def matriz(
    partidos: pd.DataFrame, recuentos: pd.DataFrame, fuente: str, medidas: tuple[str, ...]
) -> pd.DataFrame:
    """Cobertura de una fuente para varias medidas, con la cabecera de `matriz.csv`."""
    partes = []
    for medida in medidas:
        parte = cobertura(partidos, recuentos, medida)
        parte.insert(0, "medida", medida)
        parte.insert(0, "fuente", fuente)
        partes.append(parte)
    return pd.concat(partes, ignore_index=True)[CABECERA_MATRIZ.split(",")]
