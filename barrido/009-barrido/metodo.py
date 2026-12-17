"""Una celda del barrido, su suelo y la corrección sobre la rejilla (plan 6b, precisiones 6 a 10).

Cada celda se calcula con las funciones congeladas de `arbitraje.placebos`, sin cambiarlas: es el
contraste del 006 con el club y las temporadas de la ventana. Lo único que se añade es qué valor
p decide, su valor mínimo posible (el suelo) y la corrección de Benjamini-Hochberg sobre todas
las celdas con valor p.

`Opciones` lleva, hasta la puerta 2 del plan, las opciones candidatas de la Desviación 8, para
calibrarlas a ciegas antes de sellar ninguna: (ii) más conjuntos, con `n`; (iii) en las ventanas
de una temporada, el valor p por puesto entre las club-temporadas comparables, con
`puesto_en_una`; y (iv) en esas ventanas, sin la regla de la correlación intraclase, con
`sin_icc_en_una`. Por defecto es el protocolo tal como está escrito.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from arbitraje import correccion, placebos

N = placebos.N
SEMILLA = placebos.SEMILLA
Q = 0.05
ICC_LIMITE = placebos.ICC_LIMITE
SIN_CONTRASTE = "sin contraste"
DESTACADA = "se destaca"
NO_DESTACADA = "no se destaca"
SENTIDOS = ("favorable", "desfavorable")


@dataclass(frozen=True)
class Opciones:
    """Conjuntos y opciones candidatas de la Desviación 8. Por defecto, el protocolo v1.7."""

    n: int = N
    puesto_en_una: bool = False
    sin_icc_en_una: bool = False


# Las opciones del protocolo tal como está escrito.
PROTOCOLO = Opciones()
# Las columnas con que `calibracion.csv`, `nivel.csv` y `potencia.csv` dicen con qué opciones se
# hicieron; la ejecución se detiene si no son las suyas.
COLUMNAS_OPCIONES = ("n", "puesto_en_una", "sin_icc_en_una")


def con_opciones(tabla: pd.DataFrame, opciones: Opciones) -> pd.DataFrame:
    """La tabla con las columnas de `COLUMNAS_OPCIONES` al final."""
    return tabla.assign(n=opciones.n, puesto_en_una=opciones.puesto_en_una, sin_icc_en_una=opciones.sin_icc_en_una)


class SinTemporadas(Exception):
    """A la celda no le queda ninguna temporada: pasa en una repetición que quita las suyas."""


def comparables_de(
    club_temporadas: pd.DataFrame, dominios: pd.DataFrame, equipo: str, desde: int, hasta: int
) -> tuple[pd.DataFrame, float]:
    """Las club-temporadas comparables de una celda y su banda, con `placebos.comparables`."""
    return placebos.comparables(club_temporadas, dominios, equipo, range(desde, hasta + 1))


def _del_club(club_temporadas: pd.DataFrame, equipo: str, desde: int, hasta: int) -> pd.DataFrame:
    suyas = club_temporadas[
        (club_temporadas["equipo"] == equipo) & club_temporadas["temporada"].between(desde, hasta)
    ]
    if suyas.empty:
        raise SinTemporadas("a la celda no le queda ninguna temporada")
    return suyas


def p_por_puesto(observado: float, elegidas: pd.DataFrame) -> float:
    """Opción (iii): uno más las comparables tan extremas o más, entre las comparables más uno."""
    tipificadas = np.abs(elegidas["suma"].to_numpy(float) / np.sqrt(elegidas["varianza"].to_numpy(float)))
    return float((1 + (tipificadas >= abs(observado)).sum()) / (len(elegidas) + 1))


def celda(
    club_temporadas: pd.DataFrame,
    dominios: pd.DataFrame,
    equipo: str,
    desde: int,
    hasta: int,
    *,
    opciones: Opciones = PROTOCOLO,
) -> dict:
    """El contraste de una celda, con el valor p que decide y su suelo.

    `club_temporadas` es `placebos.por_club_temporada` de la tabla de saldos de la medida. Si la
    celda tiene menos comparables que temporadas, sale «sin contraste» con su motivo; si no le
    queda ninguna temporada, se detiene con `SinTemporadas`.
    """
    suyas = _del_club(club_temporadas, equipo, desde, hasta)
    temporadas = range(desde, hasta + 1)
    try:
        suyo = placebos.contraste(club_temporadas, dominios, equipo, temporadas, n=opciones.n)
    except placebos.SinComparables as error:
        return {
            "partidos": int(suyas["partidos"].sum()), "temporadas": len(suyas), "comparables": None,
            "clubes": None, "banda": None, "efecto": None, "ic_bajo": None, "ic_alto": None,
            "estadistico": None, "p": None, "p_clubes": None, "puesto": None, "icc": None,
            "por_clubes": None, "p_decide": None, "minimo": None,
            "veredicto": SIN_CONTRASTE, "motivo": type(error).__name__,
        }  # fmt: skip
    una = len(suyas) == 1
    por_clubes = bool(suyo["optimista"]) and not (una and opciones.sin_icc_en_una)
    clubes = suyo["clubes"] - 1
    p, minimo_conjuntos = suyo["p"], 1 / (opciones.n + 1)
    if una and opciones.puesto_en_una:
        elegidas, _ = placebos.comparables(club_temporadas, dominios, equipo, temporadas)
        p, minimo_conjuntos = p_por_puesto(suyo["tipificado"], elegidas), 1 / (len(elegidas) + 1)
    return {
        "partidos": suyo["partidos"],
        "temporadas": suyo["temporadas"],
        "comparables": suyo["comparables"],
        "clubes": clubes,
        "banda": suyo["banda"],
        "efecto": suyo["efecto"],
        "ic_bajo": None if una else suyo["ic_bajo"],
        "ic_alto": None if una else suyo["ic_alto"],
        "estadistico": suyo["tipificado"],
        "p": p,
        "p_clubes": suyo["p_clubes"],
        "puesto": suyo["puesto"],
        "icc": suyo["icc"],
        "por_clubes": por_clubes,
        "p_decide": suyo["p_clubes"] if por_clubes else p,
        "minimo": 1 / (clubes + 1) if por_clubes else minimo_conjuntos,
        "veredicto": None,
        "motivo": None,
    }


def _con_valor(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(serie, errors="coerce").notna()


def suelo(celdas: pd.DataFrame, q: float = Q) -> pd.DataFrame:
    """Añade `m`, las celdas con valor p, y `podia_destacar`: si el suelo es menor que q/m."""
    con_p = _con_valor(celdas["p_decide"])
    m = int(con_p.sum())
    minimo = pd.to_numeric(celdas["minimo"], errors="coerce")
    podia = [bool(valor < q / m) if tiene else None for valor, tiene in zip(minimo, con_p, strict=True)]
    return celdas.assign(m=m, podia_destacar=pd.Series(podia, index=celdas.index, dtype=object))


def a_la_vez(m: int, minimo: float, q: float = Q) -> int | None:
    """Cuántas celdas tendrían que estar a la vez en el suelo para que se destaque alguna.

    Con j celdas en `minimo` y las demás en 1, Benjamini-Hochberg les da minimo·m/j: se destacan si
    es menor que q. None si ni con las m se llega.
    """
    j = math.floor(minimo * m / q) + 1
    return j if j <= m else None


def corregir(celdas: pd.DataFrame, q: float = Q) -> pd.DataFrame:
    """Añade la p corregida de Benjamini-Hochberg, si se destaca y en qué sentido.

    Una sola familia con todas las celdas con valor p. Se destaca si la p corregida es menor que
    q; el sentido es el signo del efecto. Una celda sin valor p no lleva ninguna de las tres y
    conserva su veredicto («sin contraste»); las demás llevan `DESTACADA` o `NO_DESTACADA`.
    """
    valores = [None if pd.isna(v) else float(v) for v in celdas["p_decide"]]
    corregidas = correccion.benjamini_hochberg(valores)
    destacada, sentido = [], []
    for corregida, efecto in zip(corregidas, celdas["efecto"], strict=True):
        if corregida is None:
            destacada.append(None)
            sentido.append(None)
            continue
        se_destaca = corregida < q
        destacada.append(se_destaca)
        sentido.append((SENTIDOS[0] if float(efecto) > 0 else SENTIDOS[1]) if se_destaca else None)
    veredicto = celdas["veredicto"] if "veredicto" in celdas else pd.Series(None, index=celdas.index)
    veredicto = [
        anterior if marca is None else (DESTACADA if marca else NO_DESTACADA)
        for anterior, marca in zip(veredicto, destacada, strict=True)
    ]
    return celdas.assign(
        veredicto=pd.Series(veredicto, index=celdas.index, dtype=object),
        p_corregida=[np.nan if c is None else c for c in corregidas],
        destacada=pd.Series(destacada, index=celdas.index, dtype=object),
        sentido=pd.Series(sentido, index=celdas.index, dtype=object),
    )
