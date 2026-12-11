"""Potencia con el método real: qué efecto detectaría cada contraste (plan 3, precisión 6).

Se simulan los recuentos de los partidos de un club con lo esperado por el modelo, multiplicando
por una razón el recuento que le favorece, y se mira cuántas veces el contraste rechazaría frente a
la distribución real de placebos. Antes del desvelado no se sabe qué código lleva el club
contrastado: se calcula para cada club de La Liga presente en todo el periodo y se publica solo el
rango entre ellos, sin códigos y solo si son tres o más.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
import pandas as pd

from arbitraje import mecanismo, placebos
from arbitraje.modelo import Ajuste, varianza_del_saldo
from arbitraje.tabla import Medida

POTENCIAS = (0.5, 0.8)
REJILLA = np.round(np.arange(1.05, 3.0001, 0.05), 2)
MIN_CLUBES = 3
ALFA = 0.05
SEMILLA = 2026


class PocosClubes(Exception):
    """Menos de tres clubes: un rango entre uno o dos los señalaría."""


def permanentes(club_temporadas: pd.DataFrame, liga: str, temporadas: Sequence[int]) -> list[str]:
    """Clubes de la liga con todas las temporadas del periodo."""
    suyas = club_temporadas[
        (club_temporadas["liga"] == liga) & club_temporadas["temporada"].isin(list(temporadas))
    ]
    cuantas = suyas.groupby("equipo")["temporada"].nunique()
    clubes = sorted(cuantas[cuantas == len(set(temporadas))].index)
    if len(clubes) < MIN_CLUBES:
        raise PocosClubes(f"solo {len(clubes)} clubes con todas las temporadas")
    return clubes


def _umbral(absolutos: np.ndarray, alfa: float) -> float:
    """El valor que hay que superar para que (1 + extremos) / (n + 1) quede por debajo de alfa."""
    permitidos = math.ceil(alfa * (len(absolutos) + 1) - 1) - 1
    if permitidos < 0:
        return float("inf")
    return float(np.sort(absolutos)[::-1][permitidos])


def umbral(
    comparables: pd.DataFrame,
    tamano: int,
    *,
    alfa: float = ALFA,
    n: int = placebos.N,
    semilla: int = SEMILLA,
    por_partido: bool = False,
) -> float:
    """Valor absoluto del estadístico a partir del cual el contraste por placebos rechaza.

    El estadístico es el tipificado; con `por_partido`, el de la versión 1.4 del protocolo.
    """
    de_los_conjuntos = placebos.conjuntos(
        comparables, tamano, n=n, semilla=semilla, por_partido=por_partido
    )
    return _umbral(np.abs(de_los_conjuntos), alfa)


def umbral_europeo(diferencias_de_comparables: Sequence[float], *, alfa: float = ALFA) -> float:
    """Lo mismo para el control europeo. Con menos de 20 comparables no se puede rechazar: infinito."""
    return _umbral(np.abs(np.asarray(diferencias_de_comparables, dtype=float)), alfa)


def _recuentos(mu: np.ndarray, ajuste: Ajuste, rng: np.random.Generator, n_sim: int) -> np.ndarray:
    if ajuste.familia == "poisson":
        return rng.poisson(mu, size=(n_sim, len(mu)))
    return rng.negative_binomial(1 / ajuste.alfa, 1 / (1 + ajuste.alfa * mu), size=(n_sim, len(mu)))


def simular(
    esperados: pd.DataFrame,
    razon: float,
    medida: Medida,
    ajuste: Ajuste,
    rng: np.random.Generator,
    n_sim: int = 1,
) -> np.ndarray:
    """Anomalías de saldo simuladas de los partidos de un club: una fila por simulación.

    `esperados` trae `esperado_propio` y `esperado_rival` de cada partido. `razon` multiplica lo
    esperado del recuento que favorece al club: el propio en los penaltis a favor, el del rival en
    las medidas cuyo saldo es rival menos propio. La anomalía se mide frente a lo esperado sin efecto.
    """
    propio = esperados["esperado_propio"].to_numpy(dtype=float)
    if medida.saldo == "sin_saldo":
        return _recuentos(propio * razon, ajuste, rng, n_sim) - propio
    rival = esperados["esperado_rival"].to_numpy(dtype=float)
    if medida.saldo == "propio_menos_rival":
        return (_recuentos(propio * razon, ajuste, rng, n_sim) - propio) - (
            _recuentos(rival, ajuste, rng, n_sim) - rival
        )
    return (_recuentos(rival * razon, ajuste, rng, n_sim) - rival) - (
        _recuentos(propio, ajuste, rng, n_sim) - propio
    )


def potencia(
    esperados: pd.DataFrame,
    umbral: float,
    razon: float,
    medida: Medida,
    ajuste: Ajuste,
    *,
    n_sim: int = 2000,
    semilla: int = SEMILLA,
) -> float:
    """Proporción de simulaciones en que el contraste por placebos rechazaría.

    El estadístico simulado es el tipificado: la suma de las anomalías entre la raíz de la suma de
    las varianzas que el modelo espera, sin efecto, en los partidos del club.
    """
    simuladas = simular(esperados, razon, medida, ajuste, np.random.default_rng(semilla), n_sim)
    rival = None if medida.saldo == "sin_saldo" else esperados["esperado_rival"]
    varianza = varianza_del_saldo(esperados["esperado_propio"], rival, medida, ajuste.alfa).sum()
    return float((np.abs(simuladas.sum(axis=1)) / np.sqrt(varianza) > umbral).mean())


def _primera(potencia_de, pedida: float) -> float | None:
    """La menor razón de `REJILLA` que alcanza la potencia pedida, por bisección; None si ninguna."""
    if potencia_de(float(REJILLA[-1])) < pedida:
        return None
    bajo, alto = 0, len(REJILLA) - 1
    while bajo < alto:
        medio = (bajo + alto) // 2
        if potencia_de(float(REJILLA[medio])) >= pedida:
            alto = medio
        else:
            bajo = medio + 1
    return float(REJILLA[bajo])


def detectable(
    esperados: pd.DataFrame,
    umbral: float,
    medida: Medida,
    ajuste: Ajuste,
    potencia_pedida: float,
    *,
    n_sim: int = 2000,
    semilla: int = SEMILLA,
) -> float | None:
    """La menor razón que el contraste por placebos detecta con la potencia pedida."""
    return _primera(
        lambda razon: potencia(
            esperados, umbral, razon, medida, ajuste, n_sim=n_sim, semilla=semilla
        ),
        potencia_pedida,
    )


def tasas_sin_efecto(
    esperados_por_club: dict[str, pd.DataFrame],
    umbrales: dict[str, float],
    medida: Medida,
    ajuste: Ajuste,
    *,
    n_sim: int = 200,
    semilla: int = SEMILLA,
) -> list[float]:
    """Proporción de rechazos sin ningún efecto de cada club, en el orden de sus códigos."""
    return [
        potencia(esperados, umbrales[club], 1.0, medida, ajuste, n_sim=n_sim, semilla=semilla + i)
        for i, (club, esperados) in enumerate(sorted(esperados_por_club.items()))
    ]


def falsos_positivos(
    esperados_por_club: dict[str, pd.DataFrame],
    umbrales: dict[str, float],
    medida: Medida,
    ajuste: Ajuste,
    *,
    n_sim: int = 200,
    semilla: int = SEMILLA,
) -> float:
    """Proporción de rechazos sin ningún efecto, entre clubes y simulaciones."""
    tasas = tasas_sin_efecto(
        esperados_por_club, umbrales, medida, ajuste, n_sim=n_sim, semilla=semilla
    )
    return float(np.mean(tasas))


def potencia_c(
    clasificados: pd.DataFrame,
    razon: float,
    medida: Medida,
    ajuste: Ajuste,
    *,
    n_sim: int = 500,
    n_perm: int = 1000,
    semilla: int = SEMILLA,
) -> float:
    """Potencia del contraste de mecanismo con el efecto solo en los partidos con árbitro veterano.

    `clasificados` trae, de cada partido del club, `temporada`, `grupo`, `esperado_propio` y
    `esperado_rival`.
    """
    rng = np.random.default_rng(semilla)
    veterano = (clasificados["grupo"] == "veterano").to_numpy()
    temporada = clasificados["temporada"].to_numpy()
    con_efecto = simular(clasificados, razon, medida, ajuste, rng, n_sim)
    sin_efecto = simular(clasificados, 1.0, medida, ajuste, rng, n_sim)
    anomalias = np.where(veterano, con_efecto, sin_efecto)
    rechazos = 0
    for fila in anomalias:
        observada = fila[veterano].mean() - fila[~veterano].mean()
        permutadas = mecanismo.diferencias_permutadas(fila, veterano, temporada, n_perm, rng)
        extremas = (np.abs(permutadas) >= abs(observada) - 1e-12).sum()
        rechazos += (1 + extremas) / (n_perm + 1) < ALFA
    return rechazos / n_sim


def detectable_c(
    clasificados: pd.DataFrame, medida: Medida, ajuste: Ajuste, potencia_pedida: float, **opciones
) -> float | None:
    """La menor razón que el contraste de mecanismo detecta con la potencia pedida."""
    return _primera(
        lambda razon: potencia_c(clasificados, razon, medida, ajuste, **opciones), potencia_pedida
    )


def _varianza_de_la_media(esperados: pd.DataFrame, medida: Medida, ajuste: Ajuste) -> float:
    """Varianza esperada, sin efecto, de la anomalía media del saldo en unos partidos."""
    rival = None if medida.saldo == "sin_saldo" else esperados["esperado_rival"]
    varianza = varianza_del_saldo(esperados["esperado_propio"], rival, medida, ajuste.alfa)
    return float(np.sum(varianza)) / len(esperados) ** 2


def potencia_europa(
    esperados_liga: pd.DataFrame,
    esperados_europa: pd.DataFrame,
    umbral: float,
    razon: float,
    medida: Medida,
    ajuste_liga: Ajuste,
    ajuste_europa: Ajuste,
    *,
    n_sim: int = 2000,
    semilla: int = SEMILLA,
    por_partido: bool = False,
) -> float:
    """Potencia del control europeo con el efecto solo en los partidos de liga.

    El estadístico simulado es la diferencia tipificada: la de las dos anomalías medias entre la
    desviación típica que el modelo le espera sin efecto. Con `por_partido`, el de la versión 1.5.
    """
    rng = np.random.default_rng(semilla)
    en_liga = simular(esperados_liga, razon, medida, ajuste_liga, rng, n_sim).mean(axis=1)
    en_europa = simular(esperados_europa, 1.0, medida, ajuste_europa, rng, n_sim).mean(axis=1)
    diferencia = np.abs(en_liga - en_europa)
    if not por_partido:
        diferencia = diferencia / np.sqrt(
            _varianza_de_la_media(esperados_liga, medida, ajuste_liga)
            + _varianza_de_la_media(esperados_europa, medida, ajuste_europa)
        )
    return float((diferencia > umbral).mean())


def detectable_europa(
    esperados_liga: pd.DataFrame,
    esperados_europa: pd.DataFrame,
    umbral: float,
    medida: Medida,
    ajuste_liga: Ajuste,
    ajuste_europa: Ajuste,
    potencia_pedida: float,
    **opciones,
) -> float | None:
    """La menor razón que el control europeo detecta con la potencia pedida."""
    return _primera(
        lambda razon: potencia_europa(
            esperados_liga,
            esperados_europa,
            umbral,
            razon,
            medida,
            ajuste_liga,
            ajuste_europa,
            **opciones,
        ),
        potencia_pedida,
    )


def rango(valores: Sequence[float | None]) -> tuple[float | None, float | None]:
    """Mínimo y máximo entre clubes. Un None (efecto fuera de la rejilla) deja el máximo en None."""
    if len(valores) < MIN_CLUBES:
        raise PocosClubes(f"un rango entre {len(valores)} clubes los señalaría")
    conocidos = [v for v in valores if v is not None]
    minimo = min(conocidos) if conocidos else None
    return minimo, (max(conocidos) if len(conocidos) == len(valores) else None)
