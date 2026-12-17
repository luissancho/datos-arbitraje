"""Potencia del barrido: qué efecto se destacaría en una celda (plan 6b, precisión 16).

Como en el 005 y el 008. Hasta 20 celdas por medida, ventana y liga, elegidas por su código con la
semilla 2026 y sin mirar ninguna medida. A los partidos de cada una se les simulan los recuentos
con lo que espera el modelo, multiplicando por una razón el recuento que favorece al club y,
aparte, el que lo perjudica (el sentido «contra» que Luis pidió en el plan 5), con la rejilla de
1,25 a 5 de 0,25 en 0,25 y 200 simulaciones por punto. Los comparables son los reales, reunidos
en un umbral: el de los conjuntos o, donde decide el valor p por clubes, el de los clubes. Se
destaca si su valor p queda por debajo de 0,05/m, como si fuera la única celda. Con el suelo de
10.000 conjuntos, si m pasa de 500 el umbral es infinito y la potencia, nula.

Los penaltis por tiro no tienen saldo: solo hay un recuento, el que favorece al club, y no tienen
sentido en contra.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from functools import partial

import numpy as np
import pandas as pd
from calibracion import CLAVES_CELDA, _decide, recuentos
from metodo import PROTOCOLO, SEMILLA, Opciones, Q
from rejilla import VENTANAS

from arbitraje import placebos
from arbitraje.esquema import LIGAS
from arbitraje.potencia_real import _umbral
from arbitraje.tabla import MEDIDAS

REJILLA = tuple(float(r) for r in np.round(np.arange(1.25, 5.0 + 1e-9, 0.25), 2))
N_SIM = 200
MAX_CELDAS = 20
MIN_CELDAS = 3
PEDIDA = 0.8
SENTIDOS = ("favor", "contra")
CORRIENTE = 2
COLUMNAS = ("medida", "ventana", "liga", "sentido", "celdas", "con_detectable", "detectable_min", "detectable_max")


def sentidos(medida: str) -> tuple[str, ...]:
    return SENTIDOS[:1] if MEDIDAS[medida].saldo == "sin_saldo" else SENTIDOS


def elegir(rejilla: pd.DataFrame, max_celdas: int = MAX_CELDAS, semilla: int = SEMILLA) -> pd.DataFrame:
    """Hasta `max_celdas` celdas por medida, ventana y liga, por su código y con la semilla.

    Solo mira las filas de la rejilla: ni anomalías ni resultados. El orden de las filas no cambia
    la elección.
    """
    partes = []
    for (medida, ventana, liga), suyas in rejilla.groupby(["medida", "ventana", "liga"], sort=False):
        ordenadas = suyas.sort_values(["equipo", "desde"], kind="stable").reset_index(drop=True)
        if len(ordenadas) > max_celdas:
            clave = (CORRIENTE, list(MEDIDAS).index(medida), int(ventana), list(LIGAS).index(liga))
            rng = np.random.default_rng(np.random.SeedSequence(semilla, spawn_key=clave))
            ordenadas = ordenadas.iloc[np.sort(rng.choice(len(ordenadas), size=max_celdas, replace=False))]
        partes.append(ordenadas)
    elegidas = pd.concat(partes, ignore_index=True)
    clave = pd.DataFrame({
        "medida": elegidas["medida"].map(list(MEDIDAS).index), "ventana": elegidas["ventana"],
        "liga": elegidas["liga"].map(list(LIGAS).index), "equipo": elegidas["equipo"], "desde": elegidas["desde"],
    })  # fmt: skip
    return elegidas.loc[clave.sort_values(list(clave.columns), kind="stable").index].reset_index(drop=True)


def umbral(
    tabla: pd.DataFrame,
    dominios: pd.DataFrame,
    equipo: str,
    desde: int,
    hasta: int,
    alfa: float,
    *,
    por_clubes: bool,
    opciones: Opciones = PROTOCOLO,
) -> float:
    """El valor absoluto del estadístico a partir del cual el valor p de la celda baja de `alfa`.

    Con los comparables reales de la celda, reunidos como en el 005: los conjuntos, los clubes o,
    con la opción (iii) en una temporada, las club-temporadas. Infinito si ni el más extremo baja.
    """
    temporadas = range(desde, hasta + 1)
    elegidas, _ = placebos.comparables(tabla, dominios, equipo, temporadas)
    tamano = len(temporadas)
    if por_clubes:
        por_club = elegidas.groupby("equipo")[["suma", "varianza"]].sum()
        valores = np.abs(por_club["suma"] / np.sqrt(por_club["varianza"])).to_numpy()
    elif tamano == 1 and opciones.puesto_en_una:
        valores = np.abs(elegidas["suma"] / np.sqrt(elegidas["varianza"])).to_numpy()
    else:
        valores = np.abs(placebos.conjuntos(elegidas, tamano, n=opciones.n))
    return _umbral(valores, alfa)


def simular(
    esperados: pd.DataFrame,
    medida: str,
    familia: str,
    alfa: float,
    razon: float,
    sentido: str,
    rng: np.random.Generator,
    n_sim: int,
) -> np.ndarray:
    """Anomalías simuladas de los partidos de una celda, (n_sim, partidos).

    `razon` multiplica lo esperado del recuento que favorece al club (`favor`) o del que lo
    perjudica (`contra`). La anomalía se mide frente a lo esperado sin efecto.
    """
    saldo = MEDIDAS[medida].saldo
    propio = esperados["esperado_propio"].to_numpy(float)
    if saldo == "sin_saldo":
        if sentido != "favor":
            raise ValueError("una medida sin saldo no tiene recuento en contra")
        return recuentos(np.broadcast_to(propio * razon, (n_sim, len(propio))), familia, alfa, rng) - propio
    rival = esperados["esperado_rival"].to_numpy(float)
    favorece_el_propio = saldo == "propio_menos_rival"
    al_propio = favorece_el_propio == (sentido == "favor")
    por_propio, por_rival = (razon, 1.0) if al_propio else (1.0, razon)
    del_propio = recuentos(np.broadcast_to(propio * por_propio, (n_sim, len(propio))), familia, alfa, rng) - propio
    del_rival = recuentos(np.broadcast_to(rival * por_rival, (n_sim, len(rival))), familia, alfa, rng) - rival
    return (del_propio - del_rival) if favorece_el_propio else (del_rival - del_propio)


def potencia(
    esperados: pd.DataFrame,
    umbral_: float,
    razon: float,
    medida: str,
    familia: str,
    alfa: float,
    sentido: str,
    *,
    n_sim: int = N_SIM,
    semilla: int = SEMILLA,
) -> float:
    """Proporción de simulaciones en que la celda se destacaría: |estadístico| por encima del umbral."""
    if math.isinf(umbral_):
        return 0.0
    simuladas = simular(esperados, medida, familia, alfa, razon, sentido, np.random.default_rng(semilla), n_sim)
    estadistico = simuladas.sum(axis=1) / np.sqrt(esperados["varianza"].sum())
    return float((np.abs(estadistico) > umbral_).mean())


def detectable(potencia_de: Callable[[float], float], pedida: float = PEDIDA) -> float | None:
    """La primera razón de `REJILLA` que llega a la potencia pedida, en su orden; None si ninguna."""
    for razon in REJILLA:
        if potencia_de(razon) >= pedida:
            return razon
    return None


def potencia_de_la_rejilla(
    rejilla: pd.DataFrame,
    saldos: Mapping[str, pd.DataFrame],
    tablas: Mapping[str, pd.DataFrame],
    dominios: pd.DataFrame,
    decide: pd.DataFrame,
    familias: Mapping[str, tuple[str, float]],
    *,
    m: int,
    opciones: Opciones = PROTOCOLO,
    n_sim: int = N_SIM,
    max_celdas: int = MAX_CELDAS,
    avisar: Callable[[str], None] | None = None,
) -> pd.DataFrame:
    """La tabla `potencia.csv`: por medida, ventana, liga y sentido, el rango de la razón detectable.

    `tablas` es `placebos.por_club_temporada` de los saldos reales, para el umbral; de los saldos
    solo se usa lo que espera el modelo en los partidos de cada celda. El rango sale solo si hay
    tres celdas o más con razón detectable.
    """
    por_celda = decide.set_index(CLAVES_CELDA)
    elegidas = elegir(rejilla[rejilla["medida"].isin(list(saldos))], max_celdas)
    filas = []
    for (medida, ventana, liga), suyas in elegidas.groupby(["medida", "ventana", "liga"], sort=False):
        familia, alfa = familias[medida]
        detectables: dict[str, list[float | None]] = {s: [] for s in sentidos(medida)}
        for celda in suyas.itertuples(index=False):
            decision = por_celda.loc[tuple(getattr(celda, c) for c in CLAVES_CELDA)]
            if bool(decision["sin_contraste"]):
                continue
            del_club = saldos[medida]
            esperados = del_club[(del_club["equipo"] == celda.equipo) & del_club["temporada"].between(celda.desde, celda.hasta)]
            suyo = umbral(
                tablas[medida], dominios, celda.equipo, celda.desde, celda.hasta, Q / m,
                por_clubes=_decide(bool(decision["por_clubes"]), int(celda.ventana), opciones) == "clubes",
                opciones=opciones,
            )  # fmt: skip
            for sentido, valores in detectables.items():
                de_la_razon = partial(
                    potencia, esperados, suyo, medida=medida, familia=familia, alfa=alfa, sentido=sentido, n_sim=n_sim
                )
                valores.append(detectable(lambda razon, f=de_la_razon: f(razon=razon)))
        for sentido, valores in detectables.items():
            con = [v for v in valores if v is not None]
            rango = (min(con), max(con)) if len(con) >= MIN_CELDAS else (None, None)
            filas.append((medida, int(ventana), liga, sentido, len(valores), len(con), *rango))
        if avisar:
            avisar(f"potencia de {medida}, ventana de {ventana}, {liga}")
    tabla = pd.DataFrame(filas, columns=list(COLUMNAS))
    orden = pd.DataFrame({
        "medida": tabla["medida"].map(list(MEDIDAS).index), "ventana": tabla["ventana"].map(list(VENTANAS).index),
        "liga": tabla["liga"].map(list(LIGAS).index), "sentido": tabla["sentido"].map(SENTIDOS.index),
    })  # fmt: skip
    return tabla.loc[orden.sort_values(list(orden.columns), kind="stable").index].reset_index(drop=True)
