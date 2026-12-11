"""Dominio, comparables y contraste por placebos (protocolo, sección 7; plan 3, precisiones 1 y 2).

Desde la versión 1.5 del protocolo (Desviación 5) el estadístico es la anomalía tipificada del
saldo, para un club y un periodo: la suma de sus anomalías entre la raíz de la suma de sus
varianzas esperadas. Se compara con el de conjuntos de club-temporadas de dominio parecido, del
mismo tamaño que el periodo. Valen las club-temporadas de cualquier temporada en que la medida
entra, salvo las del club contrastado. El efecto se sigue dando como anomalía media por partido.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd

SEMILLA = 2026
N = 10_000
BANDA = 0.5
PASO = 0.1
MIN_COMPARABLES = 100
ICC_LIMITE = 0.2
CLAVES = ["liga", "temporada", "equipo"]


class SinComparables(Exception):
    """Hay menos club-temporadas comparables que temporadas tiene el club en el periodo."""


def dominio(equipos: pd.DataFrame) -> pd.DataFrame:
    """Elo medio del club en la temporada menos Elo medio de su liga esa temporada.

    `equipos` lleva una fila por partido y equipo con su Elo previo (`tabla.equipos_con_elo`).
    """
    del_club = equipos.groupby(CLAVES, as_index=False)["elo"].mean()
    de_liga = equipos.groupby(["liga", "temporada"])["elo"].mean().rename("de_liga")
    del_club = del_club.join(de_liga, on=["liga", "temporada"])
    del_club["dominio"] = del_club["elo"] - del_club["de_liga"]
    return del_club[[*CLAVES, "dominio"]]


def por_club_temporada(saldos: pd.DataFrame) -> pd.DataFrame:
    """Por club y temporada, sus partidos y las sumas de la anomalía de su saldo y de su varianza."""
    return saldos.groupby(CLAVES, as_index=False).agg(
        partidos=("anomalia", "size"), suma=("anomalia", "sum"), varianza=("varianza", "sum")
    )


def estadistico(filas: pd.DataFrame) -> float:
    """Anomalía media por partido de un conjunto de club-temporadas: el tamaño del efecto."""
    return float(filas["suma"].sum() / filas["partidos"].sum())


def tipificado(filas: pd.DataFrame) -> float:
    """Estadístico del contraste: la suma de las anomalías entre la raíz de la suma de sus varianzas."""
    return float(filas["suma"].sum() / np.sqrt(filas["varianza"].sum()))


def _del_club(club_temporadas: pd.DataFrame, club: str, temporadas: Sequence[int]) -> pd.DataFrame:
    suyas = club_temporadas[
        (club_temporadas["equipo"] == club) & club_temporadas["temporada"].isin(list(temporadas))
    ]
    if suyas.empty:
        raise ValueError("el club no tiene ninguna temporada en el periodo")
    return suyas


def comparables(
    club_temporadas: pd.DataFrame, dominios: pd.DataFrame, club: str, temporadas: Sequence[int]
) -> tuple[pd.DataFrame, float]:
    """Las club-temporadas comparables de un club en un periodo y la banda con que se eligieron.

    Son las de cualquier otro club cuyo dominio esté a menos de `BANDA` desviaciones típicas del
    dominio medio del club en el periodo. Si no llegan a `MIN_COMPARABLES`, la banda se ensancha
    de `PASO` en `PASO`; si ni con todas llegan, se usan todas.
    """
    universo = club_temporadas.merge(dominios, on=CLAVES)
    suyas = _del_club(universo, club, temporadas)
    referencia = suyas["dominio"].mean()
    tipica = universo["dominio"].std()
    otras = universo[universo["equipo"] != club]
    banda, elegidas = BANDA, otras
    if tipica > 0:
        distancia = (otras["dominio"] - referencia).abs() / tipica
        pasos = 0
        while True:
            banda = BANDA + pasos * PASO
            elegidas = otras[distancia < banda]
            if len(elegidas) >= MIN_COMPARABLES or len(elegidas) == len(otras):
                break
            pasos += 1
    if len(elegidas) < len(suyas):
        raise SinComparables(f"{len(elegidas)} comparables para {len(suyas)} temporadas")
    return elegidas.reset_index(drop=True), round(banda, 1)


def conjuntos(
    comparables: pd.DataFrame,
    tamano: int,
    *,
    n: int = N,
    semilla: int = SEMILLA,
    por_partido: bool = False,
) -> np.ndarray:
    """El estadístico de `n` conjuntos de `tamano` club-temporadas comparables, sin reemplazo.

    Es el tipificado. Con `por_partido` es la anomalía media por partido, el estadístico de la
    versión 1.4 del protocolo, que solo se usa para reproducir por qué se cambió.
    """
    if tamano > len(comparables):
        raise SinComparables(f"{len(comparables)} comparables para conjuntos de {tamano}")
    rng = np.random.default_rng(semilla)
    sumas = comparables["suma"].to_numpy(dtype=float)
    if por_partido:
        divisor, raiz = comparables["partidos"].to_numpy(dtype=float), False
    else:
        divisor, raiz = comparables["varianza"].to_numpy(dtype=float), True
    valores = np.empty(n)
    for i in range(n):
        elegidas = rng.choice(len(sumas), size=tamano, replace=False)
        total = divisor[elegidas].sum()
        valores[i] = sumas[elegidas].sum() / (np.sqrt(total) if raiz else total)
    return valores


def _finito(observado: float) -> float:
    """Un estadístico sin valor no puede contrastarse: no es ni el más extremo ni el menos."""
    if not np.isfinite(observado):
        raise ValueError("el estadístico del club no es finito: no hay contraste")
    return float(observado)


def valor_p(
    observado: float, comparables: pd.DataFrame, tamano: int, *, n: int = N, semilla: int = SEMILLA
) -> float:
    """Valor p bilateral: proporción de conjuntos tan extremos o más, sumando uno arriba y abajo."""
    observado = _finito(observado)
    extremos = np.abs(conjuntos(comparables, tamano, n=n, semilla=semilla)) >= abs(observado)
    return float((1 + extremos.sum()) / (n + 1))


def _de_cada_club(comparables: pd.DataFrame) -> pd.Series:
    """El estadístico tipificado de cada club comparable, con sus club-temporadas comparables."""
    por_club = comparables.groupby("equipo")[["suma", "varianza"]].sum()
    return por_club["suma"] / np.sqrt(por_club["varianza"])


def puesto(observado: float, comparables: pd.DataFrame) -> tuple[int, int]:
    """Puesto del club entre los clubes comparables, por el estadístico de cada uno, y cuántos son con él."""
    observado = _finito(observado)
    de_cada_club = _de_cada_club(comparables)
    return int(1 + (de_cada_club > observado).sum()), len(de_cada_club) + 1


def p_por_clubes(observado: float, comparables: pd.DataFrame) -> float:
    """Valor p bilateral por clubes: la conclusión «por el puesto» de la salvaguarda de dependencia.

    Proporción de clubes comparables con un estadístico tan extremo o más que el observado, en
    valor absoluto, sumando uno arriba y abajo (plan 4, precisión 8). Se publica siempre; decide
    solo si la correlación intraclase del contraste supera `ICC_LIMITE`.
    """
    observado = _finito(observado)
    de_cada_club = _de_cada_club(comparables)
    return float((1 + (de_cada_club.abs() >= abs(observado)).sum()) / (len(de_cada_club) + 1))


def icc(comparables: pd.DataFrame) -> float:
    """Correlación intraclase de las anomalías tipificadas de temporada dentro de cada club.

    Análisis de la varianza de un factor con grupos desiguales, sobre la anomalía tipificada de
    cada club-temporada. No baja de cero; no está definida si ningún club repite temporada.
    """
    valores = comparables["suma"] / np.sqrt(comparables["varianza"])
    grupos = valores.groupby(comparables["equipo"])
    total, clubes = len(valores), grupos.ngroups
    if clubes < 2 or total == clubes:
        return float("nan")
    tamanos, medias = grupos.size(), grupos.mean()
    entre = float((tamanos * (medias - valores.mean()) ** 2).sum() / (clubes - 1))
    dentro = float(((valores - grupos.transform("mean")) ** 2).sum() / (total - clubes))
    k = (total - (tamanos**2).sum() / total) / (clubes - 1)
    denominador = entre + (k - 1) * dentro
    return max(0.0, (entre - dentro) / denominador) if denominador > 0 else 0.0


def intervalo(
    filas_del_club: pd.DataFrame, *, n: int = N, semilla: int = SEMILLA
) -> tuple[float, float]:
    """Intervalo de confianza del 95 % del efecto, remuestreando las temporadas del club."""
    rng = np.random.default_rng(semilla)
    sumas = filas_del_club["suma"].to_numpy(dtype=float)
    partidos = filas_del_club["partidos"].to_numpy(dtype=float)
    elegidas = rng.integers(0, len(sumas), size=(n, len(sumas)))
    efectos = sumas[elegidas].sum(axis=1) / partidos[elegidas].sum(axis=1)
    bajo, alto = np.percentile(efectos, [2.5, 97.5])
    return float(bajo), float(alto)


def contraste(
    club_temporadas: pd.DataFrame,
    dominios: pd.DataFrame,
    club: str,
    temporadas: Sequence[int],
    *,
    n: int = N,
    semilla: int = SEMILLA,
) -> dict:
    """El contraste de un club en un periodo: efecto, intervalo, estadístico, valor p, puesto y salvaguardas.

    El tamaño de los conjuntos es el número de temporadas que el club tiene en el periodo. Si la
    correlación intraclase supera `ICC_LIMITE`, el valor p es optimista y la conclusión se toma del
    puesto entre clubes.
    """
    suyas = _del_club(club_temporadas, club, temporadas)
    elegidas, banda = comparables(club_temporadas, dominios, club, temporadas)
    efecto, observado = estadistico(suyas), tipificado(suyas)
    bajo, alto = intervalo(suyas, n=n, semilla=semilla)
    lugar, clubes = puesto(observado, elegidas)
    intraclase = icc(elegidas)
    return {
        "partidos": int(suyas["partidos"].sum()),
        "temporadas": len(suyas),
        "efecto": efecto,
        "ic_bajo": bajo,
        "ic_alto": alto,
        "tipificado": observado,
        "p": valor_p(observado, elegidas, len(suyas), n=n, semilla=semilla),
        "p_clubes": p_por_clubes(observado, elegidas),
        "puesto": lugar,
        "clubes": clubes,
        "comparables": len(elegidas),
        "banda": banda,
        "icc": intraclase,
        "optimista": not intraclase <= ICC_LIMITE,
    }
