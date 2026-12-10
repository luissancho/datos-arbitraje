"""Resumen del análisis 004: comprobaciones del Elo, del modelo y de la calibración."""

import importlib.util

import pandas as pd
import pytest

from arbitraje.manifiesto import RAIZ


@pytest.fixture(scope="module")
def resumen():
    ruta = RAIZ / "analisis" / "004-elo-y-modelo" / "resumen.py"
    espec = importlib.util.spec_from_file_location("resumen_004", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def test_resumen_del_elo_por_liga(resumen):
    elo = pd.DataFrame({
        "liga": ["ES1", "ES1", "EN1"],
        "temporada": [2005, 2006, 2005],
        "clubes": [20, 20, 20],
        "media": [1500.0, 1498.5, 1501.2],
        "desviacion": [80.0, 90.0, 70.0],
    })  # fmt: skip
    salida = resumen.del_elo(elo).set_index("liga")
    assert salida.loc["ES1", "temporadas"] == 2
    assert salida.loc["ES1", "media_minima"] == 1498.5
    assert salida.loc["ES1", "media_maxima"] == 1500.0
    assert salida.loc["ES1", "desviacion_minima"] == 80.0
    assert salida.loc["EN1", "desviacion_maxima"] == 70.0


def test_resumen_del_modelo_cuenta_familias_y_signos(resumen):
    modelo = pd.DataFrame({
        "ambito": ["liga"] * 5,
        "medida": ["penaltis", "penaltis", "penaltis", "expulsiones", "faltas"],
        "especificacion": ["base", "con_tiros", "base", "base", "base"],
        "familia": ["poisson", "poisson", "binomial negativa", "poisson", "binomial negativa"],
        "converge": [True, False, True, True, True],
        "coef_local": [0.37, 0.28, -0.01, -0.27, -0.03],
    })  # fmt: skip
    salida = resumen.del_modelo(modelo).set_index(["ambito", "medida"])
    penaltis = salida.loc[("liga", "penaltis")]
    assert penaltis["ajustes"] == 3
    assert penaltis["poisson"] == 2
    assert penaltis["sin_converger"] == 1
    assert penaltis["coef_local_min"] == -0.01
    assert penaltis["coef_local_max"] == 0.37
    # En penaltis a favor se espera un coeficiente positivo; en expulsiones propias, negativo.
    assert penaltis["con_signo_esperado"] == 2
    assert salida.loc[("liga", "expulsiones"), "con_signo_esperado"] == 1
    # Donde el plan no espera un signo, no se cuenta.
    assert pd.isna(salida.loc[("liga", "faltas"), "con_signo_esperado"])


def test_el_ajuste_de_la_misma_fuente_se_resume_aparte(resumen):
    # Añadir ese ajuste no puede cambiar la fila que ya resumía los demás de su medida.
    modelo = pd.DataFrame({
        "ambito": ["liga"] * 4,
        "medida": ["amarillas_por_falta", "amarillas_por_falta", "amarillas_por_falta", "faltas"],
        "especificacion": ["base", "misma_fuente", "base", "base"],
        "familia": ["poisson"] * 4,
        "converge": [True] * 4,
        "coef_local": [-0.12, -0.10, -0.13, -0.03],
    })  # fmt: skip
    salida = resumen.del_modelo(modelo)
    assert list(salida["medida"]) == ["amarillas_por_falta", "amarillas_por_falta_misma_fuente", "faltas"]
    de = salida.set_index("medida")
    assert de.loc["amarillas_por_falta", "ajustes"] == 2 and de.loc["amarillas_por_falta", "coef_local_max"] == -0.12
    assert de.loc["amarillas_por_falta_misma_fuente", "ajustes"] == 1
    assert de.loc["amarillas_por_falta_misma_fuente", "coef_local_min"] == -0.10


def test_resumen_de_la_calibracion(resumen):
    calibracion = pd.DataFrame({
        "ambito": ["liga"] * 3,
        "medida": ["penaltis"] * 3,
        "campo": ["local", "visitante", "local"],
        "decil_elo": [1, 1, 2],
        "n": [100, 100, 100],
        "observado": [110, 45, 130],
        "esperado": [100.0, 50.0, 100.0],
    })  # fmt: skip
    fila = resumen.de_la_calibracion(calibracion).iloc[0]
    assert fila["celdas"] == 3
    assert fila["observado"] == 285
    assert fila["esperado"] == 250.0
    # |130 - 100| / 100 es el mayor desvío relativo, en tanto por ciento.
    assert fila["desvio_maximo"] == 30.0
    # 10²/100 + 5²/50 + 30²/100 = 1 + 0,5 + 9.
    assert fila["pearson"] == 10.5
    # Solo la tercera celda se aleja más de dos raíces de lo esperado (30 > 20).
    assert fila["celdas_fuera"] == 1


def _celdas(medida: str) -> pd.DataFrame:
    return pd.DataFrame({
        "ambito": ["liga"] * 4,
        "medida": [medida] * 4,
        "campo": ["local", "visitante", "visitante", "local"],
        "decil_elo": [10, 1, 10, 1],
        "n": [100] * 4,
        "observado": [5, 10, 9, 12],
        "esperado": [8.0, 14.0, 10.0, 11.0],
    })  # fmt: skip


def test_la_anomalia_del_saldo_usa_la_celda_espejo_del_rival(resumen):
    # Al local del decil 10 le faltan 3 expulsiones propias y a su rival, el visitante del
    # decil 1, le faltan 4: el saldo, rival menos propio, queda en -1 en 100 partidos.
    salida = resumen.del_saldo(_celdas("expulsiones")).set_index(["campo", "decil_elo"])
    assert salida.loc[("local", 10), "anomalia"] == pytest.approx(-0.01)
    assert salida.loc[("visitante", 1), "anomalia"] == pytest.approx(0.01)
    assert salida.loc[("visitante", 10), "anomalia"] == pytest.approx(0.02)
    assert salida.loc[("local", 1), "anomalia"] == pytest.approx(-0.02)
    # El error es el de la diferencia de dos recuentos de Poisson: raíz de 8 + 14, entre 100.
    assert salida.loc[("local", 10), "error"] == pytest.approx(22**0.5 / 100)


def test_la_anomalia_del_saldo_sigue_el_sentido_de_la_medida(resumen):
    penaltis = resumen.del_saldo(_celdas("penaltis")).set_index(["campo", "decil_elo"])
    assert penaltis.loc[("local", 10), "anomalia"] == pytest.approx(0.01)
    # Sin saldo, la anomalía es la del recuento propio.
    por_tiro = resumen.del_saldo(_celdas("penaltis_por_tiro")).set_index(["campo", "decil_elo"])
    assert por_tiro.loc[("local", 10), "anomalia"] == pytest.approx(-0.03)
    assert por_tiro.loc[("local", 10), "error"] == pytest.approx(8**0.5 / 100)


def test_el_campo_neutral_es_su_propio_espejo(resumen):
    celdas = _celdas("expulsiones").assign(ambito="europa", campo="neutral")
    celdas["decil_elo"] = [10, 1, 3, 8]
    salida = resumen.del_saldo(celdas).set_index(["campo", "decil_elo"])
    assert salida.loc[("neutral", 10), "anomalia"] == pytest.approx(-0.01)


def test_resumen_del_saldo_cuenta_las_celdas_fuera(resumen):
    saldo = pd.DataFrame({
        "ambito": ["liga"] * 3,
        "medida": ["expulsiones"] * 3,
        "campo": ["local"] * 3,
        "decil_elo": [1, 2, 3],
        "n": [100] * 3,
        "anomalia": [0.01, -0.05, 0.03],
        "error": [0.02, 0.02, 0.02],
    })  # fmt: skip
    fila = resumen.resumen_del_saldo(saldo).iloc[0]
    assert fila["saldo_maximo"] == 0.05
    assert fila["saldo_fuera"] == 1
