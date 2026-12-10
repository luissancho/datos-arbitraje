"""Comprobación de la causa de los falsos positivos (análisis 005): escala y dispersión."""

import importlib.util

import pandas as pd
import pytest

from arbitraje.manifiesto import RAIZ


@pytest.fixture(scope="module")
def causa():
    ruta = RAIZ / "analisis" / "005-potencia-real" / "causa.py"
    espec = importlib.util.spec_from_file_location("causa_005", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def test_la_razon_de_escala_compara_el_estadistico_del_club_con_el_de_sus_comparables(causa):
    # El club: 2 temporadas de 38 partidos con 0,6 de varianza por partido.
    del_club = pd.DataFrame({"partidos": [38, 38], "varianza": [22.8, 22.8]})
    # Sus comparables: 34 partidos por temporada con 0,3 de varianza por partido.
    comparables = pd.DataFrame({"partidos": [34, 34, 34], "varianza": [10.2, 10.2, 10.2]})
    # (0,6 / 76) entre (0,3 / 68): el doble de varianza por partido y algo más de partidos.
    esperada = (0.6 / 76) / (0.3 / 68)
    assert causa.razon_de_escala(del_club, comparables, tamano=2) == pytest.approx(esperada)


def test_la_dispersion_es_uno_cuando_las_anomalias_tienen_el_tamano_esperado(causa):
    club_temporadas = pd.DataFrame({"suma": [2.0, -3.0], "varianza": [4.0, 9.0]})
    assert causa.dispersion(club_temporadas) == pytest.approx(1.0)
    mayores = pd.DataFrame({"suma": [4.0, -6.0], "varianza": [4.0, 9.0]})
    assert causa.dispersion(mayores) == pytest.approx(4.0)
