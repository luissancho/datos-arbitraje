"""Comprobación de la escala en el control europeo (análisis 005): diferencia tipificada y nivel."""

import importlib.util

import pandas as pd
import pytest

from arbitraje.manifiesto import RAIZ


@pytest.fixture(scope="module")
def causa():
    ruta = RAIZ / "analisis" / "005-potencia-real" / "causa_europa.py"
    espec = importlib.util.spec_from_file_location("causa_europa_005", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def _saldos(filas):
    """Una fila por partido: equipo, temporada, anomalía del saldo y su varianza esperada."""
    return pd.DataFrame(filas, columns=["equipo", "temporada", "anomalia", "varianza"])


def test_la_diferencia_tipificada_divide_por_su_desviacion_esperada(causa):
    liga = _saldos(
        [("a", 2018, 0.5, 0.25)] * 4 + [("b", 2018, 0.0, 0.25)] * 4 + [("a", 2030, 9.0, 9.0)]
    )
    europa = _saldos([("a", 2018, -0.5, 1.0)] * 2 + [("b", 2018, 0.0, 1.0)] * 2)
    t = causa.tipificadas(liga, europa, (2018,)).set_index("equipo")
    # a: en la liga, media 0,5 con varianza 4 · 0,25 / 16; en Europa, −0,5 con varianza 2 · 1 / 4
    assert t.loc["a", "diferencia"] == pytest.approx(1.0)
    assert t.loc["a", "varianza"] == pytest.approx(0.0625 + 0.5)
    assert t.loc["a", "tipificada"] == pytest.approx(1.0 / 0.75)
    assert t.loc["a", "partidos_europa"] == 2
    assert t.loc["b", "tipificada"] == 0.0


def test_solo_cuentan_los_clubes_con_partidos_en_los_dos_sitios(causa):
    liga = _saldos([("a", 2018, 0.1, 0.2), ("c", 2018, 0.1, 0.2)])
    europa = _saldos([("a", 2018, 0.1, 0.2)])
    assert list(causa.tipificadas(liga, europa, (2018,))["equipo"]) == ["a"]


def test_nivel_del_contraste_segun_los_comparables(causa):
    """Con n comparables el valor p es (1 + extremos) / (n + 1): entre 20 y 39 solo rechaza el más extremo."""
    assert causa.nivel(35) == pytest.approx(1 / 36)
    assert causa.nivel(33) == pytest.approx(1 / 34)
    assert causa.nivel(39) == pytest.approx(1 / 40)
    assert causa.nivel(40) == pytest.approx(2 / 41)
    assert causa.nivel(19) == 0.0 and causa.nivel(8) == 0.0


def test_la_dispersion_es_la_media_de_los_cuadrados(causa):
    assert causa.dispersion(pd.Series([1.0, -1.0, 2.0, 0.0])) == pytest.approx(1.5)
