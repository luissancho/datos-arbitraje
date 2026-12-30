"""Tablas hechas a mano para las pruebas del análisis 011. Nada sale de `datos/`.

Tres partidos por liga y temporada, entre tres equipos. El mismo recuento sirve de penaltis a
favor, de expulsiones y de amarillas, y la tabla del modelo se hace con `modelo.saldos`, para que
la anomalía sea la del código congelado.
"""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

from arbitraje import modelo, tabla

# Partido, (año tras el inicio de la temporada, mes, día), local, visitante, recuento del local y
# del visitante, y lo que espera el modelo del local y del visitante.
BASE = (
    ("p1", (0, 9, 1), "X", "Y", 2, 0, 0.6, 0.2),
    ("p2", (1, 2, 3), "Z", "X", 1, 1, 0.3, 0.4),
    ("p3", (1, 2, 4), "Y", "Z", 1, 0, 0.5, 0.5),
)
RECUENTOS = ("penaltis_favor", "expulsiones", "amarillas", "faltas")


def _filas(ligas: tuple[str, ...], temporadas: tuple[int, ...], equipos: dict[str, str]) -> list:
    filas = []
    for liga in ligas:
        for temporada in temporadas:
            for nombre, (mas, mes, dia), local, visitante, *cifras in BASE:
                unico = nombre if (ligas, temporadas) == (("ES1",), (2015,)) else None
                filas.append((
                    unico or f"{liga}-{temporada}-{nombre}", liga, temporada,
                    date(temporada + mas, mes, dia), equipos.get(local, local),
                    equipos.get(visitante, visitante), *cifras,
                ))  # fmt: skip
    return filas


def partidos(
    ligas: tuple[str, ...] = ("ES1",),
    temporadas: tuple[int, ...] = (2015,),
    equipos: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Los partidos, todos jugados, con las columnas de `datos/ciego/partidos.parquet`."""
    filas = [
        (unico, liga, temporada, fecha, local, visitante, 1, 0, "jugado", "A-0", "a_mano")
        for unico, liga, temporada, fecha, local, visitante, *_ in _filas(
            ligas, temporadas, equipos or {}
        )
    ]
    columnas = [
        "id_partido", "liga", "temporada", "fecha", "local", "visitante", "goles_local",
        "goles_visitante", "estado", "arbitro", "fuente",
    ]  # fmt: skip
    return pd.DataFrame(filas, columns=columnas)


def _por_equipo(
    ligas: tuple[str, ...], temporadas: tuple[int, ...], equipos: dict[str, str], factores: dict
) -> pd.DataFrame:
    """Una fila por partido y equipo, con su recuento y lo que espera el modelo."""
    filas = []
    for unico, liga, temporada, fecha, local, visitante, v_l, v_v, e_l, e_v in _filas(
        ligas, temporadas, equipos
    ):
        factor = factores.get(liga, 1)
        filas.append((unico, liga, temporada, fecha, local, visitante, "A-0", v_l * factor, e_l))
        filas.append((unico, liga, temporada, fecha, visitante, local, "A-0", v_v * factor, e_v))
    columnas = [
        "id_partido", "liga", "temporada", "fecha", "equipo", "rival", "arbitro", "valor",
        "esperado",
    ]  # fmt: skip
    return pd.DataFrame(filas, columns=columnas)


def recuentos(
    ligas: tuple[str, ...] = ("ES1",),
    temporadas: tuple[int, ...] = (2015,),
    equipos: dict[str, str] | None = None,
    factores: dict[str, int] | None = None,
) -> pd.DataFrame:
    """Los recuentos, con las columnas de `datos/ciego/recuentos.parquet`."""
    base = _por_equipo(ligas, temporadas, equipos or {}, factores or {})
    trozos = [
        base[["id_partido", "equipo", "valor"]].assign(medida=medida, fuente="a_mano")
        for medida in RECUENTOS
    ]
    columnas = ["id_partido", "equipo", "medida", "valor", "fuente"]
    return pd.concat(trozos, ignore_index=True)[columnas]


def saldos(
    medida: str,
    ligas: tuple[str, ...] = ("ES1",),
    temporadas: tuple[int, ...] = (2015,),
    equipos: dict[str, str] | None = None,
    factores: dict[str, int] | None = None,
) -> pd.DataFrame:
    """La tabla del modelo de una medida, hecha con el código congelado."""
    base = _por_equipo(ligas, temporadas, equipos or {}, factores or {})
    esperados = np.asarray(base["esperado"], dtype=float)
    return modelo.saldos(base.drop(columns="esperado"), esperados, tabla.MEDIDAS[medida], 0.0)
