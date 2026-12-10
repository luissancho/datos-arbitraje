"""Tasas base: agregados por liga y temporada, sin equipos."""

import pandas as pd

from arbitraje.esquema import COLUMNAS_RECUENTOS
from arbitraje.viabilidad import tasas


def test_tasas_por_liga_y_temporada_sin_equipos():
    partidos = pd.DataFrame(
        [("p1", "ES1", 2010, "jugado"), ("p2", "ES1", 2010, "jugado"), ("p3", "ES1", 2010, "despachos"),
         ("p4", "EN1", 2011, "jugado")],
        columns=["id_partido", "liga", "temporada", "estado"])
    recuentos = pd.DataFrame(
        [("p1", "x", "expulsiones", 1, "f"), ("p1", "y", "expulsiones", 0, "f"),
         # p2 solo trae el dato de un equipo y p3 no se jugó: no cuentan
         ("p2", "x", "expulsiones", 2, "f"), ("p3", "x", "expulsiones", 5, "f"), ("p3", "y", "expulsiones", 5, "f"),
         ("p4", "z", "expulsiones", 0, "f"), ("p4", "w", "expulsiones", 3, "f"),
         ("p4", "z", "amarillas", 7, "f"), ("p4", "w", "amarillas", 7, "f")],
        columns=list(COLUMNAS_RECUENTOS))
    t = tasas(partidos, recuentos, "expulsiones")
    assert "equipo" not in t.columns
    assert [tuple(f) for f in t.itertuples(index=False)] == [
        ("EN1", 2011, 1, 1, True, 3, 3.0), ("ES1", 2010, 2, 1, False, 1, 1.0)]
