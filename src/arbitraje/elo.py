"""Elo propio, calculado solo con resultados (protocolo, secciones 6 y 14; plan 3, precisiones 4 y 8).

Valor inicial 1500, K = 20 y ventaja local de 60 puntos. Solo cuenta si se gana, se empata o se
pierde: no hay margen de goles ni regresión entre temporadas. Los partidos se recorren por fecha
y, a igual fecha, por `id_partido`. Solo entran los jugados.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np
import pandas as pd

from arbitraje.esquema import TEMPORADA_MIN_ELO

INICIAL = 1500.0
K = 20.0
VENTAJA_LOCAL = 60.0
ESCALA = 400.0
# Un recién ascendido entra con la media de los últimos clasificados de la temporada anterior.
ULTIMOS = 3

COLUMNAS_ELO = ("id_partido", "elo_local", "elo_visitante")
COLUMNAS_FINAL = ("liga", "temporada", "equipo", "elo")


class TemporadaSinAnterior(Exception):
    """A una liga le falta una temporada entre dos que sí tiene."""


class ArranqueTardio(Exception):
    """Una liga no empieza en la temporada en que arranca el Elo."""


def exigir_arranque(partidos: pd.DataFrame, desde: int = TEMPORADA_MIN_ELO) -> None:
    """Se detiene si la primera temporada de alguna liga no es `desde`.

    El Elo de liga arranca en 1993/94 (protocolo, sección 6). Con otra primera temporada todos
    los Elo posteriores cambian sin que nada más lo avise.
    """
    primeras = partidos.groupby("liga")["temporada"].min()
    mal = primeras[primeras != desde]
    if not mal.empty:
        detalle = ", ".join(f"{liga} empieza en {int(temporada)}" for liga, temporada in mal.items())
        raise ArranqueTardio(f"{detalle}; el Elo arranca en {desde}")


def esperado(elo_local: float, elo_visitante: float, ventaja: float = VENTAJA_LOCAL) -> float:
    """Resultado esperado del local, entre 0 y 1."""
    return 1.0 / (1.0 + 10.0 ** (-(elo_local + ventaja - elo_visitante) / ESCALA))


def _jugados(partidos: pd.DataFrame) -> pd.DataFrame:
    jugados = partidos[partidos["estado"] == "jugado"]
    if jugados[["goles_local", "goles_visitante"]].isna().any(axis=None):
        raise ValueError("hay partidos jugados sin goles: no tienen resultado para el Elo")
    return jugados.sort_values(["fecha", "id_partido"], kind="stable")


def _resultado(goles_local: int, goles_visitante: int) -> float:
    if goles_local > goles_visitante:
        return 1.0
    return 0.5 if goles_local == goles_visitante else 0.0


def clasificacion(partidos: pd.DataFrame) -> pd.DataFrame:
    """Clasificación de una liga y temporada, de primero a último.

    Tres puntos por victoria y uno por empate; después, diferencia de goles, goles a favor y
    código del equipo. No conoce las sanciones.
    """
    jugados = _jugados(partidos)
    lados = (("local", "goles_local", "goles_visitante"), ("visitante", "goles_visitante", "goles_local"))
    trozos = [
        pd.DataFrame({"equipo": jugados[lado], "favor": jugados[favor], "contra": jugados[contra]})
        for lado, favor, contra in lados
    ]
    largo = pd.concat(trozos, ignore_index=True)
    largo["puntos"] = np.where(largo["favor"] > largo["contra"], 3, np.where(largo["favor"] == largo["contra"], 1, 0))
    tabla = largo.groupby("equipo", as_index=False).agg(
        puntos=("puntos", "sum"), goles_favor=("favor", "sum"), contra=("contra", "sum")
    )
    tabla["diferencia"] = tabla["goles_favor"] - tabla["contra"]
    tabla = tabla.sort_values(
        ["puntos", "diferencia", "goles_favor", "equipo"], ascending=[False, False, False, True]
    )
    return tabla[["equipo", "puntos", "diferencia", "goles_favor"]].reset_index(drop=True)


def _jugar(elo: dict[str, float], fila, ventaja: float) -> tuple[str, float, float]:
    """Anota el Elo previo de un partido y actualiza el de los dos equipos."""
    previo_local, previo_visitante = elo[fila.local], elo[fila.visitante]
    cambio = K * (
        _resultado(fila.goles_local, fila.goles_visitante) - esperado(previo_local, previo_visitante, ventaja)
    )
    elo[fila.local] = previo_local + cambio
    elo[fila.visitante] = previo_visitante - cambio
    return fila.id_partido, previo_local, previo_visitante


def _recorrer(partidos: pd.DataFrame) -> tuple[list[tuple], list[tuple]]:
    previos, finales = [], []
    for liga, de_liga in _jugados(partidos).groupby("liga", sort=True):
        elo: dict[str, float] = {}
        anterior: pd.DataFrame | None = None
        for temporada, de_temporada in de_liga.groupby("temporada", sort=True):
            equipos = set(de_temporada["local"]) | set(de_temporada["visitante"])
            if anterior is None:
                elo = dict.fromkeys(equipos, INICIAL)
            else:
                if int(temporada) != int(anterior["temporada"].iloc[0]) + 1:
                    raise TemporadaSinAnterior(f"{liga}: falta la temporada anterior a {temporada}")
                ultimos = clasificacion(anterior)["equipo"].tail(ULTIMOS)
                entrada = float(np.mean([elo[equipo] for equipo in ultimos]))
                # Quien no jugó la temporada anterior entra como ascendido, aunque tuviera Elo de antes.
                elo = {equipo: elo.get(equipo, entrada) for equipo in equipos}
            previos.extend(_jugar(elo, fila, VENTAJA_LOCAL) for fila in de_temporada.itertuples(index=False))
            finales.extend((liga, int(temporada), equipo, elo[equipo]) for equipo in sorted(equipos))
            anterior = de_temporada
    return previos, finales


def elo_de_liga(partidos: pd.DataFrame) -> pd.DataFrame:
    """Elo de los dos equipos antes de cada partido jugado. Cada liga se calcula por separado."""
    return pd.DataFrame(_recorrer(partidos)[0], columns=list(COLUMNAS_ELO))


def elo_final(partidos: pd.DataFrame) -> pd.DataFrame:
    """Elo de cada equipo tras su último partido de cada liga y temporada."""
    return pd.DataFrame(_recorrer(partidos)[1], columns=list(COLUMNAS_FINAL))


def elo_europeo(partidos_europa: pd.DataFrame) -> pd.DataFrame:
    """Elo europeo de los dos equipos antes de cada partido jugado.

    Un solo Elo para las tres competiciones, en orden de fecha. Un club entra con 1500 en su primer
    partido y en campo neutral no hay ventaja local. El resultado es el marcador de la fuente: un
    empate que se resolvió por penaltis cuenta como empate.
    """
    elo: defaultdict[str, float] = defaultdict(lambda: INICIAL)
    previos = [
        _jugar(elo, fila, 0.0 if fila.neutral else VENTAJA_LOCAL)
        for fila in _jugados(partidos_europa).itertuples(index=False)
    ]
    return pd.DataFrame(previos, columns=list(COLUMNAS_ELO))
