"""Método del análisis de árbitros (protocolo, sección 9; plan 5, precisiones 1 a 13).

Funciones puras sobre las tablas de saldos congeladas del análisis 004: una fila por equipo y
partido, con la anomalía del saldo, lo que espera el modelo, su varianza y el código del árbitro.
No ajusta ningún modelo ni lee ningún fichero salvo `fusiones.csv`.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import pandas as pd

from arbitraje import arbitros

MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")
MIN_COLECTIVO = 5
MIN_INDIVIDUAL = 10
N = 10_000
N_INDIVIDUAL = 10_000
SEMILLA = 2026
Q = 0.05
ALFA = 0.05
INICIO = arbitros.INICIO_ARBITRO

CAMPOS_FUSION = ("liga", "codigo", "codigo_al_que_se_une", "motivo")


class FusionInvalida(Exception):
    """`fusiones.csv` no se puede aplicar tal como está."""


def cargar_fusiones(ruta: Path) -> dict[tuple[str, str], str]:
    """De (liga, código) al código al que se une, según `fusiones.csv` (decisión D3).

    Se detiene si falta un campo, si un código se une a sí mismo, si aparece dos veces o si la
    fusión se encadena (el código al que se une se une a su vez a otro).
    """
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if tuple(tabla.columns) != CAMPOS_FUSION:
        raise FusionInvalida(f"cabecera distinta de {','.join(CAMPOS_FUSION)}")
    fusiones: dict[tuple[str, str], str] = {}
    for numero, fila in enumerate(tabla.itertuples(index=False), start=2):
        if any(not str(valor).strip() for valor in fila):
            raise FusionInvalida(f"línea {numero}: falta un campo")
        clave = (fila.liga, fila.codigo)
        if fila.codigo == fila.codigo_al_que_se_une:
            raise FusionInvalida(f"línea {numero}: un código no se une a sí mismo")
        if clave in fusiones:
            raise FusionInvalida(f"línea {numero}: el código ya se une a otro")
        fusiones[clave] = fila.codigo_al_que_se_une
    for (liga, _), destino in fusiones.items():
        if (liga, destino) in fusiones:
            raise FusionInvalida("una fusión se encadena con otra")
    return fusiones


def de_la_liga(
    saldos: pd.DataFrame, liga: str, fusiones: Mapping[tuple[str, str], str]
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Las filas de la liga que entran (precisión 1), con las fusiones aplicadas.

    Devuelve también los recuentos: `filas` (las que entran, dos por partido), y los partidos
    que quedan fuera, `antes_del_inicio` (en la Premier League, antes de 2009/10) y
    `sin_arbitro`.
    """
    de_la_liga_entera = saldos[saldos["liga"] == liga]
    antes = de_la_liga_entera["temporada"] < INICIO.get(liga, 0)
    suyas = de_la_liga_entera[~antes]
    sin_arbitro = suyas["arbitro"].isna() | (suyas["arbitro"].astype("string").str.strip() == "")
    filas = suyas[~sin_arbitro].copy()
    propias = {codigo: destino for (de, codigo), destino in fusiones.items() if de == liga}
    filas["arbitro"] = filas["arbitro"].map(lambda codigo: propias.get(codigo, codigo))
    filas = filas.reset_index(drop=True)
    cuenta = {
        "filas": len(filas),
        "antes_del_inicio": de_la_liga_entera.loc[antes, "id_partido"].nunique(),
        "sin_arbitro": suyas.loc[sin_arbitro, "id_partido"].nunique(),
    }
    return filas, cuenta


def parejas(filas: pd.DataFrame, minimo: int) -> pd.DataFrame:
    """Parejas de árbitro y equipo con `minimo` partidos o más (precisión 4).

    `temporadas` es cuántas temporadas distintas reúne la pareja; `suma` y `varianza`, las de
    las anomalías y de sus varianzas esperadas; `media`, la anomalía media.
    """
    grupos = filas.groupby(["arbitro", "equipo"], sort=True)
    tabla = grupos.agg(
        partidos=("anomalia", "size"),
        temporadas=("temporada", "nunique"),
        suma=("anomalia", "sum"),
        varianza=("varianza", "sum"),
    ).reset_index()
    tabla["media"] = tabla["suma"] / tabla["partidos"]
    return tabla[tabla["partidos"] >= minimo].reset_index(drop=True)
