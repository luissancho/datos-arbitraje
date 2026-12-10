"""Tabla del modelo: una fila por partido y equipo, desde la capa ciega.

Define las medidas del protocolo (sección 5), qué ligas y temporadas entran en cada una, según la
columna `entra` de `analisis/003-tasas-base/tasas.csv`, y la tabla sobre la que se ajusta el modelo
de lo esperable (sección 6). Un dato ausente nunca se lee como cero: el partido queda fuera de la
medida y se cuenta.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd

from arbitraje.manifiesto import RAIZ

TASAS = RAIZ / "analisis" / "003-tasas-base" / "tasas.csv"
# Ventana de cada hipótesis, por el año en que empieza la temporada. Dentro de ella, el periodo de
# una medida son las temporadas en que entra en La Liga (plan 3, precisión 12).
VENTANAS: dict[str, tuple[int, int]] = {"A": (2005, 2017), "B": (2018, 2025)}

Saldo = Literal["propio_menos_rival", "rival_menos_propio", "sin_saldo"]


@dataclass(frozen=True)
class Medida:
    """Una medida del protocolo: su recuento, su exposición y cómo se forma su saldo."""

    nombre: str
    recuento: str
    exposicion: str | None
    saldo: Saldo
    principal: bool


MEDIDAS: dict[str, Medida] = {
    m.nombre: m
    for m in (
        Medida("penaltis", "penaltis_favor", None, "propio_menos_rival", True),
        Medida("expulsiones", "expulsiones", None, "rival_menos_propio", True),
        Medida("amarillas_por_falta", "amarillas", "faltas", "rival_menos_propio", False),
        Medida("faltas", "faltas", None, "rival_menos_propio", False),
        # Sin saldo: penaltis a favor con los tiros propios como exposición (plan 3, precisión 5).
        Medida("penaltis_por_tiro", "penaltis_favor", "tiros", "sin_saldo", False),
    )
}


class MedidaSinTasas(Exception):
    """La tabla de tasas no trae filas de un recuento: no se sabe qué temporadas entran."""


class PartidoSinElo(Exception):
    """Un partido jugado no tiene Elo."""


def que_entran(tasas: pd.DataFrame, medida: Medida) -> set[tuple[str, int]]:
    """Ligas o competiciones y temporadas en que entran el recuento y, si la hay, la exposición."""
    conjuntos = []
    for recuento in filter(None, (medida.recuento, medida.exposicion)):
        suyas = tasas[tasas["medida"] == recuento]
        if suyas.empty:
            raise MedidaSinTasas(f"sin filas de {recuento} en la tabla de tasas")
        entran = suyas[suyas["entra"].astype(bool)]
        conjuntos.append(set(zip(entran["liga"], entran["temporada"].astype(int), strict=True)))
    return set.intersection(*conjuntos)


def temporadas(hipotesis: str, entran: set[tuple[str, int]], liga: str = "ES1") -> tuple[int, ...]:
    """Temporadas del periodo de una hipótesis: las de su ventana que entran en la liga."""
    desde, hasta = VENTANAS[hipotesis]
    return tuple(t for t in range(desde, hasta + 1) if (liga, t) in entran)


def _lados(partidos: pd.DataFrame) -> pd.DataFrame:
    """Dos filas por partido: la del local y la del visitante, con el Elo de cada uno."""
    comunes = ["id_partido", "liga", "temporada", "fecha", "arbitro"]
    comunes += ["fase"] if "fase" in partidos.columns else []
    if "neutral" in partidos.columns:
        neutral = partidos["neutral"].astype(bool).to_numpy()
    else:
        neutral = np.zeros(len(partidos), dtype=bool)
    lados = []
    for propio, ajeno in (("local", "visitante"), ("visitante", "local")):
        lados.append(
            partidos[comunes].assign(
                equipo=partidos[propio].to_numpy(),
                rival=partidos[ajeno].to_numpy(),
                campo=np.where(neutral, "neutral", propio),
                elo=partidos[f"elo_{propio}"].to_numpy(),
                elo_rival=partidos[f"elo_{ajeno}"].to_numpy(),
            )
        )
    return pd.concat(lados, ignore_index=True)


def equipos_con_elo(partidos: pd.DataFrame, elo: pd.DataFrame) -> pd.DataFrame:
    """Dos filas por partido jugado, con el Elo previo del equipo y del rival.

    Es la base de la tabla de cada medida y, con todos los partidos, del dominio de cada club.
    """
    jugados = partidos[partidos["estado"] == "jugado"].merge(elo, on="id_partido", how="left")
    if jugados[["elo_local", "elo_visitante"]].isna().any().any():
        raise PartidoSinElo("hay partidos jugados sin Elo")
    return _lados(jugados)


def _con(lados: pd.DataFrame, recuentos: pd.DataFrame, recuento: str, columna: str, de: str = "equipo") -> pd.DataFrame:
    """Añade a cada fila el valor de un recuento, del equipo o del rival. Ausente queda ausente."""
    suyos = recuentos.loc[recuentos["medida"] == recuento, ["id_partido", "equipo", "valor"]]
    suyos = suyos.rename(columns={"equipo": de, "valor": columna})
    return lados.merge(suyos, on=["id_partido", de], how="left")


def tabla_de_equipos(
    partidos: pd.DataFrame,
    recuentos: pd.DataFrame,
    elo: pd.DataFrame,
    medida: Medida,
    entran: set[tuple[str, int]],
    *,
    con_tiros: bool = False,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """La tabla del modelo de una medida y cuántos partidos quedan fuera, por motivo.

    Solo entran los partidos jugados de las ligas y temporadas de `entran`. En una medida con
    saldo, un partido entra si los dos equipos traen el recuento y, si la hay, una exposición
    mayor que cero; en una sin saldo, cada equipo entra por su cuenta.
    """
    claves = pd.Series(list(zip(partidos["liga"], partidos["temporada"].astype(int), strict=True)), index=partidos.index)
    de_la_medida = partidos[claves.isin(entran)]
    lados = _con(equipos_con_elo(de_la_medida, elo), recuentos, medida.recuento, "valor")
    falta = lados["valor"].isna()
    cero = pd.Series(False, index=lados.index)
    if medida.exposicion:
        lados = _con(lados, recuentos, medida.exposicion, "exposicion")
        falta |= lados["exposicion"].isna()
        cero = ~falta & (lados["exposicion"] <= 0)
    else:
        lados["exposicion"] = np.nan
    if con_tiros:
        lados = _con(_con(lados, recuentos, "tiros", "tiros"), recuentos, "tiros", "tiros_rival", de="rival")
        falta |= lados["tiros"].isna() | lados["tiros_rival"].isna()

    sin_dato = set(lados.loc[falta, "id_partido"])
    sin_exposicion = set(lados.loc[cero, "id_partido"]) - sin_dato
    if medida.saldo == "sin_saldo":
        entra = ~(falta | cero)
    else:
        entra = ~lados["id_partido"].isin(sin_dato | sin_exposicion)
    tabla = lados[entra].copy()
    tabla["temporada"] = tabla["temporada"].astype(int)
    tabla["grupo"] = tabla["liga"] + "-" + tabla["temporada"].astype(str)
    tabla["valor"] = tabla["valor"].astype(int)
    columnas = ["id_partido", "liga", "temporada", "grupo", "fecha", "equipo", "rival", "campo", "arbitro"]
    columnas += ["elo", "elo_rival", "valor", "exposicion"]
    columnas += ["fase"] if "fase" in tabla.columns else []
    columnas += ["tiros", "tiros_rival"] if con_tiros else []
    tabla = tabla.sort_values(["liga", "temporada", "fecha", "id_partido", "equipo"], ignore_index=True)
    fuera = {
        "no_jugados": int((de_la_medida["estado"] != "jugado").sum()),
        "sin_dato": len(sin_dato),
        "sin_exposicion": len(sin_exposicion),
    }
    return tabla[columnas], fuera
