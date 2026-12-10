"""Modelo de conteo: elección de familia, coeficientes, lo esperado y anomalías de saldo."""

import warnings

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from arbitraje import modelo
from arbitraje.modelo import (
    GrupoDesconocido,
    NoConverge,
    SinVariacion,
    ajustar,
    esperado,
    saldos,
)
from arbitraje.tabla import MEDIDAS

GRUPOS = [f"ES1-{2005 + i}" for i in range(10)]


def simulada(alfa=0.0, local=0.30, partidos=10_000, semilla=1, con_exposicion=False, europa=False):
    """Tabla de equipos simulada: dos filas por partido, con una tasa parecida a la de las amarillas."""
    rng = np.random.default_rng(semilla)
    grupo = rng.integers(0, len(GRUPOS), partidos)
    efecto = np.linspace(0.2, 0.6, len(GRUPOS))[grupo]
    casa, fuera = rng.integers(0, 20, partidos), rng.integers(20, 40, partidos)
    elo_casa, elo_fuera = rng.normal(1500, 100, partidos), rng.normal(1500, 100, partidos)
    neutral = rng.random(partidos) < 0.05 if europa else np.zeros(partidos, dtype=bool)
    eliminatoria = rng.random(partidos) < 0.3 if europa else np.zeros(partidos, dtype=bool)
    filas = []
    lados = (
        (casa, fuera, elo_casa, elo_fuera, "local"),
        (fuera, casa, elo_fuera, elo_casa, "visitante"),
    )
    for propio, rival, elo, elo_rival, campo in lados:
        en_casa = (campo == "local") & ~neutral
        lineal = (
            efecto + local * en_casa + 0.2 * (elo - 1500) / 100 - 0.1 * (elo_rival - 1500) / 100
        )
        lineal = lineal + 0.15 * eliminatoria
        exposicion = rng.uniform(5, 25, partidos) if con_exposicion else np.full(partidos, np.nan)
        mu = np.exp(lineal) * (exposicion / 10 if con_exposicion else 1.0)
        valor = (
            rng.poisson(mu) if alfa == 0 else rng.negative_binomial(1 / alfa, 1 / (1 + alfa * mu))
        )
        trozo = pd.DataFrame({
            "id_partido": [f"p{i}" for i in range(partidos)], "liga": "ES1", "temporada": 2005 + grupo,
            "grupo": np.array(GRUPOS)[grupo], "fecha": "2010-01-01",
            "equipo": [f"e{i}" for i in propio], "rival": [f"e{i}" for i in rival],
            "campo": np.where(neutral, "neutral", campo), "arbitro": None,
            "elo": elo, "elo_rival": elo_rival, "valor": valor, "exposicion": exposicion,
            "tiros": rng.poisson(12, partidos), "tiros_rival": rng.poisson(12, partidos),
        })  # fmt: skip
        if europa:
            trozo["fase"] = np.where(eliminatoria, "eliminatorias", "grupos")
        filas.append(trozo)
    return pd.concat(filas, ignore_index=True)


def test_poisson_si_no_hay_sobredispersion():
    a = ajustar(simulada(alfa=0))
    assert a.familia == "poisson" and a.alfa == 0.0 and a.p_dispersion >= 0.05 and a.converge


@pytest.mark.parametrize(
    ("semilla", "con_exposicion"), [(6, False), (9, False), (9, True), (12, True)]
)
def test_la_binomial_negativa_converge_con_datos_de_poisson(semilla, con_exposicion):
    """Con α en el límite la alternancia tiene que parar; antes agotaba las vueltas."""
    a = ajustar(simulada(alfa=0, semilla=semilla, con_exposicion=con_exposicion))
    assert a.converge and a.familia == "poisson" and a.alfa == 0.0
    assert 0.05 <= a.p_dispersion <= 0.5


def test_con_alfa_en_el_limite_el_ajuste_es_el_de_poisson(monkeypatch):
    """Con α en su límite inferior no hay binomial negativa que ajustar: su GLM es frágil ahí."""
    de_verdad = modelo.sm.families.NegativeBinomial

    def vigilada(alpha=1.0, **resto):
        assert alpha >= 2 * modelo.LIMITES_ALFA[0], "se ajustó una binomial negativa con α en el límite"
        return de_verdad(alpha=alpha, **resto)

    monkeypatch.setattr(modelo.sm.families, "NegativeBinomial", vigilada)
    a = ajustar(simulada(alfa=0, semilla=6))
    assert a.converge and a.familia == "poisson" and a.p_dispersion == 0.5


def test_la_verosimilitud_nb_tiende_a_la_de_poisson():
    rng = np.random.default_rng(3)
    mu = rng.uniform(0.05, 3.0, 20_000)
    y = rng.poisson(mu).astype(float)
    de_poisson = modelo._verosimilitud_poisson(y, mu)
    for alfa in (1e-8, 2e-8, 5e-8, 1e-6):
        nb = modelo._verosimilitud_nb(y, mu, alfa)
        assert nb == pytest.approx(de_poisson, abs=1e3 * alfa + 1e-7)


def test_la_verosimilitud_nb_es_la_de_scipy():
    rng = np.random.default_rng(4)
    mu = rng.uniform(0.05, 20.0, 5_000)
    for alfa in (0.0159, 0.3, 1.0):
        y = rng.negative_binomial(1 / alfa, 1 / (1 + alfa * mu)).astype(float)
        de_scipy = stats.nbinom.logpmf(y, 1 / alfa, 1 / (1 + alfa * mu)).sum()
        assert modelo._verosimilitud_nb(y, mu, alfa) == pytest.approx(de_scipy, rel=1e-10)


def test_binomial_negativa_si_la_hay():
    a = ajustar(simulada(alfa=1.0))
    assert a.familia == "binomial negativa" and 0.7 < a.alfa < 1.3 and a.p_dispersion < 0.05


def test_recupera_los_coeficientes():
    a = ajustar(simulada(local=0.30))
    assert a.coeficientes["local"] == pytest.approx(0.30, abs=0.05)
    assert a.coeficientes["elo"] == pytest.approx(0.20, abs=0.03)
    assert a.coeficientes["elo_rival"] == pytest.approx(-0.10, abs=0.03)
    assert a.n == 20_000 and list(a.grupos) == GRUPOS
    assert a.errores["local"] > 0


def test_las_anomalias_suman_cero_en_cada_grupo():
    tabla = simulada(alfa=0)
    anomalias = tabla["valor"] - esperado(ajustar(tabla), tabla)
    assert anomalias.groupby(tabla["grupo"]).sum().abs().max() < 1e-6


def test_la_exposicion_multiplica_lo_esperado():
    tabla = simulada(con_exposicion=True)
    a = ajustar(tabla)
    assert a.coeficientes["local"] == pytest.approx(0.30, abs=0.05)
    doble = tabla.assign(exposicion=tabla["exposicion"] * 2)
    np.testing.assert_allclose(esperado(a, doble), 2 * esperado(a, tabla))


def test_grupo_todo_ceros_detiene_y_lo_nombra():
    tabla = simulada()
    tabla.loc[tabla["grupo"] == "ES1-2010", "valor"] = 0
    with pytest.raises(SinVariacion, match="ES1-2010"):
        ajustar(tabla)


def test_si_la_binomial_negativa_no_converge_cae_a_poisson(monkeypatch):
    monkeypatch.setattr(modelo, "_binomial_negativa", lambda *a, **k: None)
    a = ajustar(simulada(alfa=1.0))
    assert a.familia == "poisson" and a.converge is False
    assert np.isfinite(esperado(a, simulada(alfa=1.0))).all()


def test_poisson_que_no_converge_detiene(monkeypatch):
    """Sin Poisson no hay modelo: ni coeficientes fiables ni familia con la que comparar."""
    de_verdad = modelo.sm.GLM

    class DeUnaVuelta(de_verdad):
        def fit(self, **opciones):
            return super().fit(**{**opciones, "maxiter": 1})

    monkeypatch.setattr(modelo.sm, "GLM", DeUnaVuelta)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(NoConverge):
            ajustar(simulada())


def test_grupo_que_no_estaba_en_el_ajuste_detiene():
    tabla = simulada()
    a = ajustar(tabla[tabla["grupo"] != "ES1-2010"])
    with pytest.raises(GrupoDesconocido, match="ES1-2010"):
        esperado(a, tabla)


def test_sin_club_no_usa_sus_partidos_pero_predice_para_todos():
    tabla = simulada()
    a = ajustar(tabla, sin_club="e0")
    assert a.n == int(((tabla["equipo"] != "e0") & (tabla["rival"] != "e0")).sum()) < len(tabla)
    assert len(esperado(a, tabla)) == len(tabla)


def test_especificaciones_alternativas():
    tabla = simulada()
    variables = lambda a: list(a.coeficientes.index[len(a.grupos) :])
    assert variables(ajustar(tabla)) == ["local", "elo", "elo_rival"]
    assert variables(ajustar(tabla, con_tiros=True)) == [
        "local",
        "elo",
        "elo_rival",
        "tiros",
        "tiros_rival",
    ]
    assert variables(ajustar(tabla, sin_elo=True)) == ["local"]


def test_en_europa_entran_la_fase_y_el_campo_neutral():
    a = ajustar(simulada(europa=True))
    assert list(a.coeficientes.index[len(a.grupos) :]) == [
        "local",
        "neutral",
        "eliminatorias",
        "elo",
        "elo_rival",
    ]
    assert a.coeficientes["eliminatorias"] == pytest.approx(0.15, abs=0.05)
    assert a.coeficientes["neutral"] == pytest.approx(0.0, abs=0.08)


def _un_partido():
    tabla = pd.DataFrame({
        "id_partido": ["p1", "p1"], "liga": "ES1", "temporada": 2010, "fecha": "2010-09-01",
        "equipo": ["a", "b"], "rival": ["b", "a"], "arbitro": "x", "valor": [2, 0],
    })  # fmt: skip
    return tabla, np.array([0.5, 0.25])


def test_saldo_de_penaltis_es_propio_menos_rival():
    s = saldos(*_un_partido(), MEDIDAS["penaltis"], alfa=0.0).set_index("equipo")
    assert list(s.columns) == [
        "id_partido",
        "liga",
        "temporada",
        "fecha",
        "rival",
        "arbitro",
        "anomalia",
        "esperado_propio",
        "esperado_rival",
        "varianza",
    ]
    assert s.loc["a", "anomalia"] == pytest.approx(1.75) and s.loc[
        "b", "anomalia"
    ] == pytest.approx(-1.75)
    assert tuple(s.loc["a", ["esperado_propio", "esperado_rival"]]) == (0.5, 0.25)


def test_saldo_de_expulsiones_es_rival_menos_propio():
    s = saldos(*_un_partido(), MEDIDAS["expulsiones"], alfa=0.0).set_index("equipo")
    assert s.loc["a", "anomalia"] == pytest.approx(-1.75) and s.loc[
        "b", "anomalia"
    ] == pytest.approx(1.75)


def test_sin_saldo_la_anomalia_es_la_del_recuento_propio():
    s = saldos(*_un_partido(), MEDIDAS["penaltis_por_tiro"], alfa=0.0).set_index("equipo")
    assert s.loc["a", "anomalia"] == pytest.approx(1.5) and s.loc["b", "anomalia"] == pytest.approx(
        -0.25
    )


def test_a_un_saldo_le_hacen_falta_los_dos_equipos():
    tabla, esperados = _un_partido()
    with pytest.raises(ValueError):
        saldos(tabla.iloc[:1], esperados[:1], MEDIDAS["penaltis"], alfa=0.0)


def test_la_varianza_del_saldo_suma_la_de_sus_dos_recuentos():
    # Protocolo v1.5, sección 7: con Poisson, la varianza de un recuento es lo esperado.
    s = saldos(*_un_partido(), MEDIDAS["expulsiones"], alfa=0.0).set_index("equipo")
    assert s.loc["a", "varianza"] == pytest.approx(0.75) and s.loc[
        "b", "varianza"
    ] == pytest.approx(0.75)
    sin_saldo = saldos(*_un_partido(), MEDIDAS["penaltis_por_tiro"], alfa=0.0).set_index("equipo")
    assert sin_saldo.loc["a", "varianza"] == pytest.approx(0.5)
    assert sin_saldo.loc["b", "varianza"] == pytest.approx(0.25)


def test_la_binomial_negativa_anade_su_dispersion_a_la_varianza():
    # 0,5 + 2·0,5² más 0,25 + 2·0,25².
    s = saldos(*_un_partido(), MEDIDAS["penaltis"], alfa=2.0).set_index("equipo")
    assert s.loc["a", "varianza"] == pytest.approx(1.375)
    suelta = modelo.varianza_del_saldo(np.array([0.5]), np.array([0.25]), MEDIDAS["penaltis"], 2.0)
    assert suelta[0] == pytest.approx(1.375)


def test_saldos_exige_la_dispersion():
    """Sin valor por defecto: quien olvide la del ajuste se queda con la varianza corta."""
    with pytest.raises(TypeError):
        saldos(*_un_partido(), MEDIDAS["faltas"])


def test_la_varianza_del_saldo_exige_la_dispersion():
    with pytest.raises(TypeError):
        modelo.varianza_del_saldo(np.array([0.5]), np.array([0.25]), MEDIDAS["faltas"])
