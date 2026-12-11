"""Script del análisis 005: tasa sin efecto por club y dispersión por tercios de dominio."""

import importlib.util

import numpy as np
import pandas as pd
import pytest

from arbitraje.manifiesto import RAIZ
from arbitraje.potencia_real import PocosClubes


@pytest.fixture(scope="module")
def script():
    ruta = RAIZ / "analisis" / "005-potencia-real" / "por_club.py"
    espec = importlib.util.spec_from_file_location("por_club_005", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def _club_temporadas(clubes=60, temporadas=10, semilla=3, ruido=lambda dominio: 1.0):
    """Club-temporadas cuya suma tiene de desviación típica `ruido(dominio)` veces la esperada."""
    rng = np.random.default_rng(semilla)
    filas, dominios = [], []
    for club in range(clubes):
        for temporada in range(2005, 2005 + temporadas):
            dominio = float(rng.normal(0, 50))
            varianza = float(rng.uniform(5, 15))
            suma = float(rng.normal(0, np.sqrt(varianza)) * ruido(dominio))
            filas.append(("ES1", temporada, f"c{club}", 38, suma, varianza))
            dominios.append(("ES1", temporada, f"c{club}", dominio))
    return (
        pd.DataFrame(filas, columns=["liga", "temporada", "equipo", "partidos", "suma", "varianza"]),
        pd.DataFrame(dominios, columns=["liga", "temporada", "equipo", "dominio"]),
    )


def test_por_tercios_da_tres_filas_y_dispersion_uno_si_el_ruido_es_el_esperado(script):
    # Mil club-temporadas por tercio: el error típico de cada dispersión ronda 0,045.
    t = script.por_tercios(*_club_temporadas(temporadas=50))
    assert list(t.columns) == ["tercio", "club_temporadas", "clubes", "dispersion"]
    assert list(t["tercio"]) == [1, 2, 3]
    assert list(t["club_temporadas"]) == [1000, 1000, 1000]
    assert (t["clubes"] == 60).all()
    assert t["dispersion"].between(0.8, 1.2).all()


def test_por_tercios_ordena_por_dominio_y_ve_donde_sobra_ruido(script):
    # Las club-temporadas de más dominio llevan el doble de ruido: su dispersión ronda cuatro.
    club_temporadas, dominios = _club_temporadas(temporadas=50, ruido=lambda dominio: 2.0 if dominio > 30 else 1.0)
    t = script.por_tercios(club_temporadas, dominios)
    assert t["dispersion"].iloc[0] < 1.3 and t["dispersion"].iloc[1] < 1.3
    assert t["dispersion"].iloc[2] > 2.5


def test_por_tercios_con_menos_de_tres_clubes_en_un_tercio_detiene(script):
    club_temporadas, dominios = _club_temporadas(clubes=2, temporadas=30)
    with pytest.raises(PocosClubes):
        script.por_tercios(club_temporadas, dominios)


def test_la_fila_de_tasas_da_el_rango_entre_clubes(script):
    fila = script.fila_de_tasas("A", "penaltis", (2006, 2017), [0.051, 0.0385, 0.0475], 2000)
    assert fila == {
        "contraste": "A", "medida": "penaltis", "periodo": "2006-2017", "clubes": 3,
        "simulaciones": 2000, "tasa_min": 0.0385, "tasa_max": 0.051,
    }  # fmt: skip


def test_el_rango_entre_dos_clubes_detiene(script):
    with pytest.raises(PocosClubes):
        script.fila_de_tasas("A", "penaltis", (2006, 2017), [0.05, 0.04], 2000)
