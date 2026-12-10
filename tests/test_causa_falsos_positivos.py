"""Comprobación de la causa de los falsos positivos (análisis 005): escala y dispersión."""

import importlib.util

import pandas as pd
import pytest

from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS


@pytest.fixture(scope="module")
def causa():
    ruta = RAIZ / "analisis" / "005-potencia-real" / "causa.py"
    espec = importlib.util.spec_from_file_location("causa_005", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def _saldos() -> pd.DataFrame:
    return pd.DataFrame({"esperado_propio": [0.2, 0.1], "esperado_rival": [0.3, 0.5]})


def test_la_varianza_esperada_del_saldo_suma_la_de_los_dos_recuentos(causa):
    varianza = causa.varianza_esperada(_saldos(), MEDIDAS["expulsiones"], "poisson", 0.0)
    assert list(varianza) == pytest.approx([0.5, 0.6])


def test_sin_saldo_la_varianza_es_la_del_recuento_propio(causa):
    varianza = causa.varianza_esperada(_saldos(), MEDIDAS["penaltis_por_tiro"], "poisson", 0.0)
    assert list(varianza) == pytest.approx([0.2, 0.1])


def test_la_binomial_negativa_anade_su_dispersion(causa):
    varianza = causa.varianza_esperada(_saldos(), MEDIDAS["faltas"], "binomial negativa", 0.5)
    # 0,2 + 0,5·0,2² + 0,3 + 0,5·0,3² y 0,1 + 0,5·0,1² + 0,5 + 0,5·0,5².
    assert list(varianza) == pytest.approx([0.565, 0.73])


def test_por_club_temporada_lleva_la_varianza_esperada(causa):
    saldos = pd.DataFrame({
        "liga": ["ES1"] * 3,
        "temporada": [2005, 2005, 2006],
        "equipo": ["a", "a", "a"],
        "anomalia": [0.5, -0.2, 0.1],
    })  # fmt: skip
    tabla = causa.por_club_temporada(saldos, pd.Series([0.4, 0.6, 0.5]))
    primera = tabla[tabla["temporada"] == 2005].iloc[0]
    assert primera["partidos"] == 2
    assert primera["suma"] == pytest.approx(0.3)
    assert primera["varianza"] == pytest.approx(1.0)


def test_la_razon_de_escala_compara_el_estadistico_del_club_con_el_de_sus_comparables(causa):
    # El club: 2 temporadas de 38 partidos con 0,6 de varianza por partido.
    del_club = pd.DataFrame({"partidos": [38, 38], "varianza": [22.8, 22.8]})
    # Sus comparables: 34 partidos por temporada con 0,3 de varianza por partido.
    comparables = pd.DataFrame({"partidos": [34, 34, 34], "varianza": [10.2, 10.2, 10.2]})
    # (0,6 / 76) entre (0,3 / 68): el doble de varianza por partido y algo más de partidos.
    assert causa.razon_de_escala(del_club, comparables, tamano=2) == pytest.approx(
        (0.6 / 76) / (0.3 / 68)
    )


def test_la_dispersion_es_uno_cuando_las_anomalias_tienen_el_tamano_esperado(causa):
    club_temporadas = pd.DataFrame({"suma": [2.0, -3.0], "varianza": [4.0, 9.0]})
    assert causa.dispersion(club_temporadas) == pytest.approx(1.0)
    mayores = pd.DataFrame({"suma": [4.0, -6.0], "varianza": [4.0, 9.0]})
    assert causa.dispersion(mayores) == pytest.approx(4.0)
