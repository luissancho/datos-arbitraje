"""Hipótesis C: veteranos frente a nuevos (protocolo, sección 7; plan 3, precisión 10).

Con los partidos de un club en La Liga desde 2018/19, cada partido se clasifica por su árbitro de
campo: veterano, si su primer partido de La Liga en los datos es anterior al 1 de julio de 2018, o
nuevo. El estadístico es la anomalía media con veteranos menos la anomalía media con nuevos, y el
valor p sale de permutar las etiquetas entre los partidos de una misma temporada. Los partidos sin
árbitro quedan fuera y se cuentan.
"""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

CORTE = date(2018, 7, 1)
DESDE = 2018
MIN_POR_GRUPO = 30
N = 10_000
SEMILLA = 2026


class SinGrupo(Exception):
    """Falta uno de los dos grupos: no hay diferencia que calcular."""


def veteranos(partidos: pd.DataFrame, liga: str = "ES1") -> set[str]:
    """Árbitros cuyo primer partido jugado de la liga en los datos es anterior al corte."""
    suyos = partidos[(partidos["liga"] == liga) & (partidos["estado"] == "jugado") & partidos["arbitro"].notna()]
    primero = pd.to_datetime(suyos["fecha"]).groupby(suyos["arbitro"]).min()
    return set(primero[primero < pd.Timestamp(CORTE)].index)


def clasificar(saldos_del_club: pd.DataFrame, veteranos: set[str]) -> tuple[pd.DataFrame, int]:
    """Los partidos con árbitro, con su `grupo`, y cuántos quedan fuera por no tenerlo."""
    con_arbitro = saldos_del_club[saldos_del_club["arbitro"].notna()].copy()
    con_arbitro["grupo"] = np.where(con_arbitro["arbitro"].isin(veteranos), "veterano", "nuevo")
    return con_arbitro, len(saldos_del_club) - len(con_arbitro)


def diferencia(clasificados: pd.DataFrame) -> float:
    """Anomalía media con veteranos menos anomalía media con nuevos."""
    medias = clasificados.groupby("grupo")["anomalia"].mean()
    if not {"veterano", "nuevo"} <= set(medias.index):
        raise SinGrupo("hacen falta partidos con veteranos y con nuevos")
    return float(medias["veterano"] - medias["nuevo"])


def diferencias_permutadas(
    anomalia: np.ndarray, veterano: np.ndarray, temporada: np.ndarray, n: int, rng: np.random.Generator
) -> np.ndarray:
    """La diferencia en `n` permutaciones de las etiquetas dentro de cada temporada."""
    orden = np.argsort(temporada, kind="stable")
    anomalia, veterano = anomalia[orden].astype(float), veterano[orden].astype(float)
    _, bloque = np.unique(temporada[orden], return_inverse=True)
    # Ordenar por temporada y, dentro, por un número al azar baraja cada temporada por separado.
    barajado = np.argsort(bloque + rng.random((n, len(anomalia))), axis=1)
    con_veterano = (anomalia[barajado] * veterano).sum(axis=1)
    cuantos = veterano.sum()
    return con_veterano / cuantos - (anomalia.sum() - con_veterano) / (len(anomalia) - cuantos)


def valor_p(clasificados: pd.DataFrame, *, n: int = N, semilla: int = SEMILLA) -> float:
    """Valor p bilateral de la diferencia, por permutación dentro de cada temporada."""
    observada = diferencia(clasificados)
    permutadas = diferencias_permutadas(
        clasificados["anomalia"].to_numpy(),
        (clasificados["grupo"] == "veterano").to_numpy(),
        clasificados["temporada"].to_numpy(),
        n,
        np.random.default_rng(semilla),
    )
    # Tolerancia para que una permutación idéntica a lo observado cuente como tan extrema.
    extremas = np.abs(permutadas) >= abs(observada) - 1e-12
    return float((1 + extremas.sum()) / (n + 1))


def _intervalo(clasificados: pd.DataFrame, n: int, semilla: int) -> tuple[float, float]:
    """Intervalo del 95 % de la diferencia, remuestreando las temporadas del club."""
    por_temporada = clasificados.pivot_table(
        index="temporada", columns="grupo", values="anomalia", aggfunc=["sum", "size"], fill_value=0
    )
    sumas, cuantos = por_temporada["sum"], por_temporada["size"]
    elegidas = np.random.default_rng(semilla).integers(0, len(por_temporada), size=(n, len(por_temporada)))
    with np.errstate(divide="ignore", invalid="ignore"):
        medias = {
            g: sumas[g].to_numpy(dtype=float)[elegidas].sum(axis=1) / cuantos[g].to_numpy()[elegidas].sum(axis=1)
            for g in ("veterano", "nuevo")
        }
    bajo, alto = np.nanpercentile(medias["veterano"] - medias["nuevo"], [2.5, 97.5])
    return float(bajo), float(alto)


def _del_club(saldos: pd.DataFrame, club: str, liga: str) -> pd.DataFrame:
    return saldos[(saldos["equipo"] == club) & (saldos["liga"] == liga) & (saldos["temporada"] >= DESDE)]


def contraste(
    saldos: pd.DataFrame, partidos: pd.DataFrame, club: str, *, liga: str = "ES1", n: int = N, semilla: int = SEMILLA
) -> dict:
    """El contraste de mecanismo de un club: partidos por grupo, diferencia, intervalo y valor p."""
    clasificados, sin_arbitro = clasificar(_del_club(saldos, club, liga), veteranos(partidos, liga))
    observada = diferencia(clasificados)
    bajo, alto = _intervalo(clasificados, n, semilla)
    return {
        "veteranos": int((clasificados["grupo"] == "veterano").sum()),
        "nuevos": int((clasificados["grupo"] == "nuevo").sum()),
        "sin_arbitro": sin_arbitro,
        "diferencia": observada,
        "ic_bajo": bajo,
        "ic_alto": alto,
        "p": valor_p(clasificados, n=n, semilla=semilla),
    }


def descriptivo(saldos: pd.DataFrame, partidos: pd.DataFrame, liga: str = "ES1") -> pd.DataFrame:
    """La misma diferencia para cada club de la liga con `MIN_POR_GRUPO` partidos en cada grupo.

    Va por club: no se muestra antes del desvelado.
    """
    de_liga = saldos[(saldos["liga"] == liga) & (saldos["temporada"] >= DESDE)]
    clasificados, _ = clasificar(de_liga, veteranos(partidos, liga))
    filas = []
    for club, suyos in clasificados.groupby("equipo"):
        cuantos = suyos["grupo"].value_counts()
        if cuantos.get("veterano", 0) >= MIN_POR_GRUPO and cuantos.get("nuevo", 0) >= MIN_POR_GRUPO:
            filas.append((club, int(cuantos["veterano"]), int(cuantos["nuevo"]), diferencia(suyos)))
    return pd.DataFrame(filas, columns=["equipo", "veteranos", "nuevos", "diferencia"])
