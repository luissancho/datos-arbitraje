"""Script del análisis 005: tareas por club sin código, rangos entre clubes y tabla de árbitros."""

import importlib.util

import numpy as np
import pandas as pd
import pytest

from arbitraje import potencia_real
from arbitraje.manifiesto import RAIZ


@pytest.fixture(scope="module")
def script():
    ruta = RAIZ / "analisis" / "005-potencia-real" / "potencia.py"
    espec = importlib.util.spec_from_file_location("potencia_005", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def test_ajuste_de_toma_la_fila_principal_y_base(script):
    ajustes = pd.DataFrame({
        "ambito": ["liga", "liga", "liga", "europa"],
        "medida": ["faltas"] * 4,
        "variante": ["sin_publico", "principal", "principal", "principal"],
        "especificacion": ["base", "con_tiros", "base", "base"],
        "familia": ["poisson", "poisson", "binomial negativa", "poisson"],
        "alfa": [0.0, 0.0, 0.0159, 0.0],
    })  # fmt: skip
    assert script.ajuste_de(ajustes, "liga", "faltas") == ("binomial negativa", 0.0159)
    assert script.ajuste_de(ajustes, "europa", "faltas") == ("poisson", 0.0)


def _clubes() -> list[dict]:
    return [
        {"partidos": 300, "comparables": 120, "banda": 0.5, "detectable": {0.5: 1.3, 0.8: 1.6}},
        {"partidos": 280, "comparables": 100, "banda": 0.7, "detectable": {0.5: 1.4, 0.8: None}},
        {"partidos": 304, "comparables": 150, "banda": 0.5, "detectable": {0.5: 1.25, 0.8: 1.5}},
    ]


def test_filas_de_potencia_da_el_rango_entre_clubes(script):
    filas = script.filas_de_potencia("A", "penaltis", "2006-2017", _clubes())
    assert [fila["potencia"] for fila in filas] == [0.5, 0.8]
    primera = filas[0]
    assert (primera["contraste"], primera["medida"], primera["periodo"]) == (
        "A",
        "penaltis",
        "2006-2017",
    )
    assert primera["clubes"] == 3
    assert (primera["partidos_min"], primera["partidos_max"]) == (280, 304)
    assert (primera["comparables_min"], primera["comparables_max"]) == (100, 150)
    assert primera["banda_max"] == 0.7
    assert (primera["detectable_min"], primera["detectable_max"]) == (1.25, 1.4)
    # Un club con el efecto fuera de la rejilla deja el máximo sin valor.
    assert filas[1]["detectable_min"] == 1.5
    assert filas[1]["detectable_max"] is None


def test_filas_de_potencia_no_da_rangos_de_menos_de_tres_clubes(script):
    with pytest.raises(potencia_real.PocosClubes):
        script.filas_de_potencia("A", "penaltis", "2006-2017", _clubes()[:2])


def test_filas_de_potencia_sin_comparables_ni_banda(script):
    clubes = [{**club, "comparables": None, "banda": None} for club in _clubes()]
    fila = script.filas_de_potencia("C", "penaltis", "2018-2025", clubes)[0]
    assert fila["comparables_min"] is None
    assert fila["comparables_max"] is None
    assert fila["banda_max"] is None


def test_partidos_por_arbitro_cuenta_los_jugados_de_la_liga_en_la_ventana(script):
    partidos = pd.DataFrame({
        "liga": ["ES1", "ES1", "ES1", "ES1", "ES1", "EN1", "ES1"],
        "temporada": [2018, 2018, 2018, 2019, 2019, 2018, 2017],
        "estado": ["jugado", "jugado", "aplazado", "jugado", "jugado", "jugado", "jugado"],
        "arbitro": ["v", "n", "v", None, "v", "v", "v"],
    })  # fmt: skip
    tabla = script.partidos_por_arbitro(partidos, {"v"}, "ES1", (2018, 2025)).set_index("temporada")
    assert list(tabla.index) == [2018, 2019]
    assert tabla.loc[2018].to_dict() == {
        "partidos": 2,
        "con_veterano": 1,
        "con_nuevo": 1,
        "sin_arbitro": 0,
    }
    assert tabla.loc[2019].to_dict() == {
        "partidos": 2,
        "con_veterano": 1,
        "con_nuevo": 0,
        "sin_arbitro": 1,
    }


def test_resolver_no_necesita_el_codigo_del_club(script):
    esperados = pd.DataFrame(
        {"esperado_propio": np.full(400, 0.15), "esperado_rival": np.full(400, 0.12)}
    )
    tarea = script.Tarea("A", "penaltis", 0, esperados, umbral=1.96, ajuste=("poisson", 0.0))
    assert "equipo" not in esperados.columns
    resultado = script.resolver(tarea)
    assert set(resultado["detectable"]) == set(potencia_real.POTENCIAS)
    # Con más potencia pedida, el efecto detectable no baja.
    assert resultado["detectable"][0.5] <= resultado["detectable"][0.8]
    # Sin efecto, un umbral muy alto no se supera nunca.
    alto = script.Tarea("A", "penaltis", 0, esperados, umbral=1000.0, ajuste=("poisson", 0.0))
    assert script.resolver(alto)["detectable"] == {0.5: None, 0.8: None}
