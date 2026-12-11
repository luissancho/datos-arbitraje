"""Control europeo: la anomalía de un club en su liga menos la que tiene en Europa.

Protocolo, sección 14; plan 3, precisión 8. Es un contraste secundario. El lado de liga usa el
periodo entero de la medida; el europeo, los partidos de las competiciones y temporadas que entran
en ella. Los comparables son los demás clubes con 30 partidos europeos o más en el periodo; con
menos de 20 comparables, la diferencia queda como dato descriptivo, sin valor p.
Desde la versión 1.6 del protocolo el estadístico es la diferencia tipificada: dividida por su
desviación típica esperada. El efecto sigue siendo la diferencia por partido.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd

from arbitraje.tabla import Medida
from arbitraje.tabla import temporadas as temporadas_de_la_liga

# Medidas del control (protocolo, sección 14): las dos principales y las amarillas por falta.
MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")
MIN_PARTIDOS = 30
MIN_COMPARABLES = 20
N = 10_000
SEMILLA = 2026
# En las amarillas por falta el periodo A es más corto, y la liga usa esas mismas temporadas.
VENTANAS_AMARILLAS: dict[str, tuple[int, int]] = {"A": (2013, 2017), "B": (2018, 2025)}
COLUMNAS = (
    "equipo", "partidos_liga", "anomalia_liga", "partidos_europa", "anomalia_europa", "diferencia",
    "varianza", "tipificada",
)  # fmt: skip


class SinPartidos(ValueError):
    """El club no tiene partidos en la liga y en Europa en el periodo: no hay diferencia."""


def periodo(
    hipotesis: str, medida: Medida, entran: set[tuple[str, int]], liga: str = "ES1"
) -> tuple[int, ...]:
    """Temporadas de un contraste del control: las del periodo de la hipótesis que entran en la liga.

    En las amarillas por falta, recortadas a `VENTANAS_AMARILLAS`: el lado de liga usa las mismas
    temporadas que el europeo (protocolo, sección 14).
    """
    del_periodo = temporadas_de_la_liga(hipotesis, entran, liga)
    if medida.nombre == "amarillas_por_falta":
        desde, hasta = VENTANAS_AMARILLAS[hipotesis]
        del_periodo = tuple(t for t in del_periodo if desde <= t <= hasta)
    return del_periodo


def solo_grupos(tabla: pd.DataFrame) -> pd.DataFrame:
    """La tabla de equipos europea sin las eliminatorias: robustez «solo fase de grupos o de liga»."""
    return tabla[tabla["fase"] == "grupos"].reset_index(drop=True)


def _por_club(saldos: pd.DataFrame, temporadas: Sequence[int], sufijo: str) -> pd.DataFrame:
    """Partidos, anomalía media y varianza esperada de esa media, por club."""
    suyos = saldos[saldos["temporada"].isin(list(temporadas))]
    por_club = suyos.groupby("equipo").agg(
        partidos=("anomalia", "size"), anomalia=("anomalia", "mean"), varianza=("varianza", "sum")
    )
    por_club["varianza"] = por_club["varianza"] / por_club["partidos"] ** 2
    return por_club.add_suffix(f"_{sufijo}")


def diferencias(saldos_liga: pd.DataFrame, saldos_europa: pd.DataFrame, temporadas: Sequence[int]) -> pd.DataFrame:
    """Por club con partidos en los dos sitios: las dos anomalías medias, su diferencia y la tipificada.

    La varianza esperada de la diferencia es la suma de las de sus dos medias; la tipificada, que es
    el estadístico del contraste desde la versión 1.6 del protocolo, la diferencia entre su raíz.
    """
    tabla = _por_club(saldos_liga, temporadas, "liga").join(_por_club(saldos_europa, temporadas, "europa"), how="inner")
    tabla["diferencia"] = tabla["anomalia_liga"] - tabla["anomalia_europa"]
    tabla["varianza"] = tabla["varianza_liga"] + tabla["varianza_europa"]
    tabla["tipificada"] = tabla["diferencia"] / np.sqrt(tabla["varianza"])
    return tabla.reset_index()[list(COLUMNAS)]


def _con_suficientes(dif: pd.DataFrame) -> set[str]:
    return set(dif.loc[dif["partidos_europa"] >= MIN_PARTIDOS, "equipo"])


def aptos(dif: pd.DataFrame) -> set[str]:
    """Clubes con partidos europeos suficientes en el periodo para entrar en el contraste."""
    return _con_suficientes(dif)


def contraste(dif: pd.DataFrame, club: str, *, aptos: set[str] | None = None) -> dict:
    """El contraste de un club frente a los demás clubes con partidos europeos suficientes.

    El valor p bilateral es la proporción de comparables con una diferencia tipificada tan extrema o
    más, sumando uno arriba y abajo, y el puesto es el del club por esa diferencia. Si el club o los
    comparables no llegan al mínimo, no hay valor p. El efecto es la diferencia por partido. Como
    robustez van el valor p con la diferencia sin tipificar y la dispersión de las diferencias
    tipificadas de los comparables, que es la media de sus cuadrados.

    Con `aptos`, los clubes con partidos suficientes son esos y no se vuelven a contar: es la
    robustez «solo fase de grupos», cuyos clubes son los del contraste principal aunque en esa
    fase no lleguen al mínimo (plan 4, decisión b).
    """
    suya = dif[dif["equipo"] == club]
    if suya.empty:
        raise SinPartidos("el club no tiene partidos en la liga y en Europa en el periodo")
    observada, tipificada = float(suya["diferencia"].iloc[0]), float(suya["tipificada"].iloc[0])
    partidos = int(suya["partidos_europa"].iloc[0])
    if not np.isfinite(tipificada):
        raise ValueError("la diferencia tipificada del club no es finita: no hay contraste")
    suficientes = _con_suficientes(dif) if aptos is None else set(aptos)
    otros = dif[(dif["equipo"] != club) & dif["equipo"].isin(suficientes)]
    descriptivo = club not in suficientes or len(otros) < MIN_COMPARABLES

    def valor_p(columna: str, suyo: float) -> float | None:
        if descriptivo:
            return None
        return (1 + int((otros[columna].abs() >= abs(suyo)).sum())) / (len(otros) + 1)

    return {
        "partidos_europa": partidos,
        "diferencia": observada,
        "tipificada": tipificada,
        "p": valor_p("tipificada", tipificada),
        "p_sin_tipificar": valor_p("diferencia", observada),
        "puesto": int(1 + (otros["tipificada"] > tipificada).sum()),
        "comparables": len(otros),
        "dispersion": float((otros["tipificada"] ** 2).mean()) if len(otros) else None,
        "descriptivo": descriptivo,
    }


def intervalo(
    saldos_liga: pd.DataFrame,
    saldos_europa: pd.DataFrame,
    club: str,
    temporadas: Sequence[int],
    *,
    n: int = N,
    semilla: int = SEMILLA,
) -> tuple[float, float]:
    """Intervalo del 95 % de la diferencia de un club, remuestreando sus temporadas."""
    por_temporada = {}
    for sufijo, saldos in (("liga", saldos_liga), ("europa", saldos_europa)):
        suyos = saldos[(saldos["equipo"] == club) & saldos["temporada"].isin(list(temporadas))]
        por_temporada[sufijo] = suyos.groupby("temporada")["anomalia"].agg(["sum", "size"])
    indice = por_temporada["liga"].index.union(por_temporada["europa"].index)
    elegidas = np.random.default_rng(semilla).integers(0, len(indice), size=(n, len(indice)))
    medias = {}
    with np.errstate(divide="ignore", invalid="ignore"):
        for sufijo, tabla in por_temporada.items():
            tabla = tabla.reindex(indice, fill_value=0)
            sumas, cuantos = tabla["sum"].to_numpy(dtype=float), tabla["size"].to_numpy()
            medias[sufijo] = sumas[elegidas].sum(axis=1) / cuantos[elegidas].sum(axis=1)
    bajo, alto = np.nanpercentile(medias["liga"] - medias["europa"], [2.5, 97.5])
    return float(bajo), float(alto)
