"""Tasas base: agregados por liga y temporada, sin equipos."""

import importlib.util

import pandas as pd
import pytest

from arbitraje.esquema import COLUMNAS_RECUENTOS
from arbitraje.manifiesto import RAIZ
from arbitraje.viabilidad import motivo_de_exclusion, tasas


@pytest.fixture(scope="module")
def script():
    ruta = RAIZ / "analisis" / "003-tasas-base" / "tasas.py"
    espec = importlib.util.spec_from_file_location("tasas_003", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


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


def test_motivos_de_exclusion_en_su_orden():
    assert motivo_de_exclusion("penaltis_favor", False, False, True, 0, 0) == "sin dato"
    assert motivo_de_exclusion("penaltis_favor", True, False, True, 90, 380) == "sin fallados"
    assert motivo_de_exclusion("penaltis_favor", True, True, True, 90, 380) == "cotejo"
    assert motivo_de_exclusion("penaltis_favor", True, True, False, 90, 380) == ""
    assert motivo_de_exclusion("expulsiones", True, False, False, 90, 380) == ""


def test_faltas_inverosimiles_no_entran():
    assert motivo_de_exclusion("faltas", True, True, False, total=159, con_dato=125) == "faltas inverosímiles"
    assert motivo_de_exclusion("faltas", True, True, False, total=3000, con_dato=125) == ""
    # el criterio es solo de las faltas
    assert motivo_de_exclusion("amarillas", True, True, False, total=159, con_dato=125) == ""


def _temporada(temporada, partidos=100, con_faltas=100, faltas=12):
    """Partidos de una temporada de ES1, todos con amarillas y `con_faltas` de ellos con faltas."""
    ids = [f"p{temporada}-{i}" for i in range(partidos)]
    de_partidos = [(i, "ES1", temporada, "jugado") for i in ids]
    recuentos = [(i, e, "amarillas", 2, "sportmonks") for i in ids for e in ("x", "y")]
    recuentos += [(i, e, "faltas", faltas, "sportmonks_estadisticas") for i in ids[:con_faltas] for e in ("x", "y")]
    return de_partidos, recuentos


def test_tasas_de_la_misma_fuente_exigen_cobertura_y_faltas_verosimiles(script):
    """Protocolo, sección 14: 98 % de los partidos con el dato y una media de 15 a 40 faltas."""
    casos = [_temporada(2018), _temporada(2019, con_faltas=97), _temporada(2020, faltas=3)]
    partidos = pd.DataFrame(
        [fila for de_partidos, _ in casos for fila in de_partidos],
        columns=["id_partido", "liga", "temporada", "estado"],
    )
    recuentos = pd.DataFrame(
        [fila for _, suyos in casos for fila in suyos], columns=list(COLUMNAS_RECUENTOS)
    )
    t = script.de_misma_fuente(partidos, recuentos)
    assert list(t.columns) == [
        "medida", "liga", "temporada", "partidos_jugados", "partidos_con_dato", "total", "por_partido",
        "entra", "motivo",
    ]  # fmt: skip
    assert "equipo" not in t.columns
    entra = {(f.medida, f.temporada): (f.entra, f.motivo) for f in t.itertuples()}
    assert entra == {
        ("amarillas", 2018): (True, ""), ("faltas", 2018): (True, ""),
        ("amarillas", 2019): (True, ""), ("faltas", 2019): (False, "sin dato"),
        ("amarillas", 2020): (True, ""), ("faltas", 2020): (False, "faltas inverosímiles"),
    }  # fmt: skip



def test_el_resumen_da_por_medida_y_liga_las_temporadas_que_entran_y_su_tasa(script):
    filas = [
        ("amarillas", "ES1", 2014, 380, 380, 1900, 5.0, True, ""),
        ("amarillas", "ES1", 2016, 380, 380, 1520, 4.0, True, ""),
        ("faltas", "ES1", 2016, 380, 380, 11400, 30.0, True, ""),
    ]
    resumen = script.resumir(pd.DataFrame(filas, columns=script.COLUMNAS))
    assert list(resumen.columns) == [
        "medida", "liga", "temporadas", "primera", "ultima", "partidos", "total", "minima", "maxima", "por_partido",
        "cuales",
    ]  # fmt: skip
    assert resumen.values.tolist() == [
        ["amarillas", "ES1", 2, 2014, 2016, 760, 3420, 4.0, 5.0, 4.5, "2014 2016"],
        ["faltas", "ES1", 1, 2016, 2016, 380, 11400, 30.0, 30.0, 30.0, "2016"],
    ]


def test_las_amarillas_por_falta_entran_donde_entran_las_amarillas_y_las_faltas(script):
    filas = [
        ("amarillas", "ES1", 2014, 380, 380, 1900, 5.0, True, ""),
        ("amarillas", "ES1", 2015, 380, 380, 1900, 5.0, True, ""),
        ("amarillas", "ES1", 2016, 380, 380, 1520, 4.0, True, ""),
        ("faltas", "ES1", 2014, 380, 380, 11400, 30.0, True, ""),
        ("faltas", "ES1", 2015, 380, 0, 0, None, False, "sin dato"),
        ("faltas", "ES1", 2016, 380, 380, 11400, 30.0, True, ""),
        ("amarillas", "EN1", 2016, 380, 0, 0, None, False, "sin dato"),
        ("faltas", "EN1", 2016, 380, 380, 8000, 21.05, True, ""),
    ]
    con_las_dos = script.con_las_dos(pd.DataFrame(filas, columns=script.COLUMNAS))
    assert con_las_dos.values.tolist() == [["ES1", 2, "2014 2016"]]
    assert list(con_las_dos.columns) == ["liga", "temporadas", "cuales"]
