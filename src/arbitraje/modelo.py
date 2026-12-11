"""Modelo de lo esperable y anomalías (protocolo, secciones 6 y 14; plan 3, precisión 3).

Para cada recuento, un modelo de conteo con enlace logarítmico: liga y temporada como efecto fijo
conjunto, jugar en casa, Elo del equipo y Elo del rival. En Europa, además, la fase y el campo
neutral. La familia es binomial negativa NB2 (varianza μ + αμ²) si la razón de verosimilitudes
frente a Poisson rechaza α = 0 con el valor p partido por dos; si no, o si no converge, Poisson.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import optimize, special, stats

from arbitraje.tabla import Medida

ALFA_DISPERSION = 0.05
# Límites de α al buscar su máximo de verosimilitud y vueltas entre α y los coeficientes.
LIMITES_ALFA = (1e-8, 1e3)
VUELTAS = 50
TOLERANCIA = 1e-8
COLUMNAS_SALDOS = (
    "id_partido", "liga", "temporada", "fecha", "equipo", "rival", "arbitro",
    "anomalia", "esperado_propio", "esperado_rival", "varianza",
)  # fmt: skip


class SinVariacion(Exception):
    """Una liga y temporada con todos los valores a cero: su efecto fijo no tiene estimación."""


class GrupoDesconocido(Exception):
    """Se pide lo esperado de una liga y temporada que no estaba en el ajuste."""


class NoConverge(Exception):
    """El ajuste de Poisson no converge: no hay modelo del que sacar lo esperado."""


@dataclass(frozen=True)
class Ajuste:
    """Un modelo ajustado: la familia elegida, su dispersión y sus coeficientes."""

    familia: Literal["binomial negativa", "poisson"]
    alfa: float
    p_dispersion: float
    # Si convergió la binomial negativa. El de Poisson converge siempre: si no, `ajustar` se detiene.
    converge: bool
    n: int
    coeficientes: pd.Series
    errores: pd.Series
    grupos: tuple[str, ...]


def _diseno(tabla: pd.DataFrame, grupos: tuple[str, ...], variables: tuple[str, ...]) -> np.ndarray:
    """Matriz del modelo: un indicador por liga y temporada y, detrás, las variables."""
    codigos = pd.Index(grupos).get_indexer(tabla["grupo"])
    if (codigos < 0).any():
        raise GrupoDesconocido(f"sin efecto fijo: {sorted(set(tabla.loc[codigos < 0, 'grupo']))}")
    matriz = np.zeros((len(tabla), len(grupos) + len(variables)))
    matriz[np.arange(len(tabla)), codigos] = 1.0
    valores = {
        "local": lambda: tabla["campo"] == "local",
        "neutral": lambda: tabla["campo"] == "neutral",
        "eliminatorias": lambda: tabla["fase"] == "eliminatorias",
        "elo": lambda: tabla["elo"] / 100.0,
        "elo_rival": lambda: tabla["elo_rival"] / 100.0,
        "tiros": lambda: tabla["tiros"],
        "tiros_rival": lambda: tabla["tiros_rival"],
    }
    for posicion, variable in enumerate(variables, len(grupos)):
        matriz[:, posicion] = valores[variable]().to_numpy(dtype=float)
    return matriz


def _variables(tabla: pd.DataFrame, con_tiros: bool, sin_elo: bool) -> tuple[str, ...]:
    variables = ["local"]
    if (tabla["campo"] == "neutral").any():
        variables.append("neutral")
    if "fase" in tabla.columns and tabla["fase"].nunique() > 1:
        variables.append("eliminatorias")
    if not sin_elo:
        variables += ["elo", "elo_rival"]
    if con_tiros:
        variables += ["tiros", "tiros_rival"]
    return tuple(variables)


def _exposicion(tabla: pd.DataFrame) -> np.ndarray | None:
    if tabla["exposicion"].isna().all():
        return None
    if tabla["exposicion"].isna().any() or (tabla["exposicion"] <= 0).any():
        raise ValueError("la exposición tiene que venir en todas las filas y ser mayor que cero")
    return tabla["exposicion"].to_numpy(dtype=float)


def _verosimilitud_poisson(y: np.ndarray, mu: np.ndarray) -> float:
    return float(np.sum(y * np.log(mu) - mu - special.gammaln(y + 1)))


def _verosimilitud_nb(y: np.ndarray, mu: np.ndarray, alfa: float) -> float:
    """Logaritmo de la verosimilitud NB2 de unos recuentos enteros.

    Con r = 1/α, lnΓ(y + r) − lnΓ(r) es −y·ln α más la suma de ln(1 + jα) para j < y. Escrito
    así no pierde precisión con α cerca de cero, donde la resta de los dos lnΓ se la come.
    """
    enteros = y.astype(int)
    acumulado = np.concatenate([[0.0], np.cumsum(np.log1p(alfa * np.arange(enteros.max())))])
    terminos = (
        acumulado[enteros] - special.gammaln(y + 1)
        + y * np.log(mu) - (y + 1.0 / alfa) * np.log1p(alfa * mu)
    )  # fmt: skip
    return float(np.sum(terminos))


def _alfa_dada_la_media(y: np.ndarray, mu: np.ndarray) -> float:
    """El α de máxima verosimilitud con la media fija."""
    limites = tuple(np.log(LIMITES_ALFA))
    optimo = optimize.minimize_scalar(
        lambda log_alfa: -_verosimilitud_nb(y, mu, float(np.exp(log_alfa))),
        bounds=limites,
        method="bounded",
    )
    return float(np.exp(optimo.x))


def _binomial_negativa(y: np.ndarray, matriz: np.ndarray, exposicion: np.ndarray | None, poisson):
    """Ajuste NB2 alternando α y coeficientes, como `glm.nb`.

    Devuelve (α, resultado, logaritmo de la verosimilitud) o None si no converge. Para cuando la
    verosimilitud deja de mejorar: parar por el cambio de α no vale, porque el optimizador solo lo
    da con su propia precisión. Si α cae en su límite inferior no hay sobredispersión que estimar
    y el ajuste es el de Poisson, con α = 0; el GLM binomial negativo con un α así no es fiable.
    """
    mu, inicio, previa = poisson.mu, poisson.params, None
    for _ in range(VUELTAS):
        alfa = _alfa_dada_la_media(y, mu)
        if alfa < 2 * LIMITES_ALFA[0]:
            return 0.0, poisson, _verosimilitud_poisson(y, poisson.mu)
        familia = sm.families.NegativeBinomial(alpha=alfa)
        resultado = sm.GLM(y, matriz, family=familia, exposure=exposicion).fit(
            start_params=inicio, tol=1e-10, maxiter=100
        )
        if not resultado.converged or not np.all(np.isfinite(resultado.params)):
            return None
        logaritmo = _verosimilitud_nb(y, resultado.mu, alfa)
        if previa is not None and abs(logaritmo - previa) <= TOLERANCIA * (1 + abs(logaritmo)):
            return alfa, resultado, logaritmo
        mu, inicio, previa = resultado.mu, resultado.params, logaritmo
    return None


def ajustar(
    tabla: pd.DataFrame,
    *,
    con_tiros: bool = False,
    sin_elo: bool = False,
    sin_club: str | None = None,
) -> Ajuste:
    """Ajusta el modelo de un recuento sobre la tabla de `tabla.tabla_de_equipos`.

    `con_tiros` añade los tiros de los dos equipos; `sin_elo` quita los dos Elo; `sin_club` ajusta
    sin los partidos de ese club. Son las especificaciones alternativas del protocolo.
    """
    if sin_club is not None:
        tabla = tabla[(tabla["equipo"] != sin_club) & (tabla["rival"] != sin_club)]
    totales = tabla.groupby("grupo")["valor"].sum()
    if (totales == 0).any():
        raise SinVariacion(f"sin ningún suceso: {', '.join(sorted(totales[totales == 0].index))}")
    grupos = tuple(sorted(totales.index))
    variables = _variables(tabla, con_tiros, sin_elo)
    matriz = _diseno(tabla, grupos, variables)
    y = tabla["valor"].to_numpy(dtype=float)
    exposicion = _exposicion(tabla)

    poisson = sm.GLM(y, matriz, family=sm.families.Poisson(), exposure=exposicion).fit(
        tol=1e-10, maxiter=100
    )
    if not poisson.converged:
        raise NoConverge(f"el ajuste de Poisson no converge con {len(tabla)} filas")
    elegido, familia, alfa, p_dispersion = poisson, "poisson", 0.0, 1.0
    nb = _binomial_negativa(y, matriz, exposicion, poisson)
    if nb is not None:
        razon = 2 * (nb[2] - _verosimilitud_poisson(y, poisson.mu))
        # α = 0 está en la frontera: el valor p es la mitad del de una ji cuadrado con un grado.
        p_dispersion = 0.5 * float(stats.chi2.sf(max(razon, 0.0), 1))
        if p_dispersion < ALFA_DISPERSION:
            elegido, familia, alfa = nb[1], "binomial negativa", nb[0]
    nombres = [f"grupo[{g}]" for g in grupos] + list(variables)
    return Ajuste(
        familia=familia,
        alfa=alfa,
        p_dispersion=p_dispersion,
        converge=nb is not None,
        n=len(tabla),
        coeficientes=pd.Series(elegido.params, index=nombres),
        errores=pd.Series(elegido.bse, index=nombres),
        grupos=grupos,
    )


def esperado(ajuste: Ajuste, tabla: pd.DataFrame) -> np.ndarray:
    """Lo esperado por el modelo en cada fila de la tabla."""
    variables = tuple(ajuste.coeficientes.index[len(ajuste.grupos) :])
    lineal = _diseno(tabla, ajuste.grupos, variables) @ ajuste.coeficientes.to_numpy()
    exposicion = _exposicion(tabla)
    return np.exp(lineal) * (1.0 if exposicion is None else exposicion)


def varianza_del_saldo(propio, rival, medida: Medida, alfa: float) -> np.ndarray:
    """Varianza que el modelo espera de la anomalía del saldo en cada partido.

    Protocolo, sección 7, desde la versión 1.5. La de un recuento es lo esperado, con Poisson, y
    lo esperado más `alfa` por su cuadrado, con la binomial negativa. La del saldo es la suma de
    las de sus dos recuentos, tomados como independientes; en una medida sin saldo, la del propio.
    """

    def de_un_recuento(esperado) -> np.ndarray:
        esperado = np.asarray(esperado, dtype=float)
        return esperado + alfa * esperado**2

    if medida.saldo == "sin_saldo":
        return de_un_recuento(propio)
    return de_un_recuento(propio) + de_un_recuento(rival)


def saldos(tabla: pd.DataFrame, esperados: np.ndarray, medida: Medida, alfa: float) -> pd.DataFrame:
    """La anomalía del saldo de cada equipo en cada partido, con su varianza esperada.

    La anomalía de un recuento es lo observado menos lo esperado; la del saldo, la diferencia de
    las de sus dos recuentos, en el sentido de `medida.saldo`. En una medida sin saldo es la del
    recuento propio. `alfa` es la dispersión del ajuste, cero si es de Poisson, y no tiene valor por
    defecto: sin la de una binomial negativa la varianza esperada se queda corta.
    """
    base = tabla[["id_partido", "liga", "temporada", "fecha", "equipo", "rival", "arbitro"]].copy()
    base["propia"] = tabla["valor"].to_numpy() - esperados
    base["esperado_propio"] = esperados
    del_rival = base[["id_partido", "equipo", "propia", "esperado_propio"]].rename(
        columns={"equipo": "rival", "propia": "ajena", "esperado_propio": "esperado_rival"}
    )
    base = base.merge(del_rival, on=["id_partido", "rival"], how="left")
    if medida.saldo == "sin_saldo":
        base["anomalia"] = base["propia"]
    else:
        if base["ajena"].isna().any():
            raise ValueError("a un partido le falta la fila del rival")
        signo = 1.0 if medida.saldo == "propio_menos_rival" else -1.0
        base["anomalia"] = signo * (base["propia"] - base["ajena"])
    base["varianza"] = varianza_del_saldo(
        base["esperado_propio"], base["esperado_rival"], medida, alfa
    )
    return base[list(COLUMNAS_SALDOS)]
