"""Potencia de un contraste de Poisson, calculada sin ningún dato real.

Responde a una pregunta previa a cualquier análisis: con N partidos y una tasa
base conocida, ¿qué tamaño de efecto podría detectarse? Trabaja solo con los
números que recibe como argumentos; no consulta ninguna fuente del proyecto.

Es una cota optimista. Supone que la tasa esperada se conoce sin error y que
los recuentos siguen una Poisson sin sobredispersión. El modelo real estima la
tasa esperada y puede tener sobredispersión, así que los efectos detectables
de verdad serán algo mayores que los que salen de aquí.
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, stats


def _valida(tasa_base: float, n_partidos: int, alfa: float, potencia: float = 0.5) -> None:
    if tasa_base <= 0:
        raise ValueError("tasa_base debe ser mayor que cero")
    if n_partidos <= 0:
        raise ValueError("n_partidos debe ser mayor que cero")
    if not 0 < alfa < 1:
        raise ValueError("alfa debe estar entre 0 y 1")
    if not alfa < potencia < 1:
        raise ValueError("potencia debe estar entre alfa y 1")


def valores_criticos(media_nula: float, alfa: float) -> tuple[int, int]:
    """Límites del contraste bilateral exacto con colas iguales.

    Devuelve (inferior, superior): se rechaza la hipótesis nula si el recuento
    es menor o igual que `inferior` o mayor o igual que `superior`. Cada cola
    tiene probabilidad como mucho alfa/2 bajo la hipótesis nula. `inferior`
    vale -1 cuando ningún recuento bajo permite rechazar.
    """
    superior = int(stats.poisson.isf(alfa / 2, media_nula)) + 1
    k = int(stats.poisson.ppf(alfa / 2, media_nula))
    inferior = k if stats.poisson.cdf(k, media_nula) <= alfa / 2 else k - 1
    return inferior, superior


def potencia_exacta(tasa_base: float, n_partidos: int, razon: float, alfa: float = 0.05) -> float:
    """Probabilidad de rechazar cuando la tasa real es `razon` veces la base."""
    _valida(tasa_base, n_partidos, alfa)
    media_nula = tasa_base * n_partidos
    inferior, superior = valores_criticos(media_nula, alfa)
    media_real = media_nula * razon
    cola_alta = stats.poisson.sf(superior - 1, media_real)
    cola_baja = stats.poisson.cdf(inferior, media_real) if inferior >= 0 else 0.0
    return float(cola_alta + cola_baja)


def efecto_minimo_detectable(
    tasa_base: float, n_partidos: int, alfa: float = 0.05, potencia: float = 0.80
) -> float:
    """Razón de tasas mayor que 1 que se detecta con la potencia pedida.

    `tasa_base` es la tasa esperada por partido para un equipo. El contraste
    es bilateral y exacto, frente a una tasa conocida.
    """
    _valida(tasa_base, n_partidos, alfa, potencia)

    def exceso(razon: float) -> float:
        return potencia_exacta(tasa_base, n_partidos, razon, alfa) - potencia

    techo = 2.0
    while exceso(techo) < 0:
        techo *= 2
    return float(optimize.brentq(exceso, 1.0, techo, xtol=1e-6))


def potencia_simulada(
    tasa_base: float,
    n_partidos: int,
    razon: float,
    alfa: float = 0.05,
    n_sim: int = 10000,
    semilla: int = 0,
) -> float:
    """Fracción de simulaciones en las que el contraste rechaza."""
    _valida(tasa_base, n_partidos, alfa)
    media_nula = tasa_base * n_partidos
    inferior, superior = valores_criticos(media_nula, alfa)
    generador = np.random.default_rng(semilla)
    recuentos = generador.poisson(media_nula * razon, size=n_sim)
    return float(np.mean((recuentos <= inferior) | (recuentos >= superior)))
