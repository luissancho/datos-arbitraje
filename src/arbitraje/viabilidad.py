"""Criterios de viabilidad de una fuente y matriz de cobertura.

Los umbrales se fijaron en el plan 2, antes de ver ningún dato, y no se
retocan. La matriz agrega por fuente, medida, liga y temporada: no lleva
equipos ni árbitros.
"""

from __future__ import annotations

import pandas as pd

from arbitraje.esquema import MEDIDAS, TEMPORADAS_INCOMPLETAS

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


def resumir(tabla: pd.DataFrame) -> pd.DataFrame:
    """Por fuente, medida y liga: primera y última temporada apta, cuántas lo son y los huecos.

    Un hueco es una temporada no apta entre la primera y la última apta.
    """
    filas = []
    for (fuente, medida, liga), grupo in tabla.groupby(["fuente", "medida", "liga"], sort=True):
        aptas = sorted(int(t) for t in grupo.loc[grupo["apta"].astype(bool), "temporada"])
        todas = sorted(int(t) for t in grupo["temporada"])
        huecos = [t for t in todas if aptas and aptas[0] < t < aptas[-1] and t not in aptas]
        filas.append(
            {
                "fuente": fuente,
                "medida": medida,
                "liga": liga,
                "primera_apta": aptas[0] if aptas else pd.NA,
                "ultima_apta": aptas[-1] if aptas else pd.NA,
                "aptas": len(aptas),
                "no_aptas": len(todas) - len(aptas),
                "huecos": " ".join(str(t) for t in huecos),
            }
        )
    return pd.DataFrame(
        filas,
        columns=[
            "fuente",
            "medida",
            "liga",
            "primera_apta",
            "ultima_apta",
            "aptas",
            "no_aptas",
            "huecos",
        ],
    )


def filas_de_eventos(resumen: pd.DataFrame, fuente: str) -> pd.DataFrame:
    """Filas de `matriz.csv` para una fuente de eventos, a partir de su resumen por temporada.

    El resumen trae `liga`, `temporada`, `partidos`, `esperados`, `con_eventos` y
    `penaltis_fallados`. Un partido sin eventos cuenta como sin dato, y el denominador
    es el número de partidos esperado salvo en las temporadas que no se completaron.
    """
    filas = []
    for r in resumen.itertuples(index=False):
        incompleta = (r.liga, r.temporada) in TEMPORADAS_INCOMPLETAS
        jugados = r.partidos if incompleta else r.esperados
        medidas = {
            "expulsiones": r.con_eventos,
            "penaltis_favor": r.con_eventos,
            "penaltis_fallados": r.con_eventos if r.penaltis_fallados > 0 else 0,
        }
        for medida, con_dato in medidas.items():
            filas.append(
                {
                    "fuente": fuente,
                    "medida": medida,
                    "liga": r.liga,
                    "temporada": r.temporada,
                    "partidos_jugados": jugados,
                    "partidos_con_dato": con_dato,
                    "cobertura": round(con_dato / jugados, 4) if jugados else 0.0,
                    "apta": es_apta(con_dato, jugados),
                }
            )
    return pd.DataFrame(filas, columns=CABECERA_MATRIZ.split(","))
