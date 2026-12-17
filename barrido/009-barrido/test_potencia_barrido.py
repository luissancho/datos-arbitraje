"""Potencia del barrido: efecto detectable por medida, ventana y liga, en los dos sentidos (plan 6b, tarea 5)."""

import math

import numpy as np
import pandas as pd
import pytest
from calibracion import decidir, familia_de
from datos_de_prueba import tasas
from metodo import Opciones
from potencia import (
    COLUMNAS,
    REJILLA,
    detectable,
    elegir,
    potencia,
    potencia_de_la_rejilla,
    simular,
    umbral,
)
from rejilla import celdas

from arbitraje import agregados, placebos


def _esperados(filas=40, propio=0.3, rival=0.2):
    return pd.DataFrame({"esperado_propio": [propio] * filas, "esperado_rival": [rival] * filas, "varianza": 0.5})


@pytest.mark.parametrize(
    ("medida", "sentido", "media"),
    [
        ("penaltis", "favor", (2.0 - 1) * 0.3),      # propio menos rival: más penaltis a favor
        ("penaltis", "contra", -(2.0 - 1) * 0.2),    # más penaltis en contra
        ("expulsiones", "favor", (2.0 - 1) * 0.2),   # rival menos propio: más expulsiones del rival
        ("expulsiones", "contra", -(2.0 - 1) * 0.3), # más expulsiones propias
        ("penaltis_por_tiro", "favor", (2.0 - 1) * 0.3),
    ],
)
def test_el_efecto_multiplica_solo_el_recuento_que_se_pide(medida, sentido, media):
    simuladas = simular(_esperados(), medida, "poisson", 0.0, 2.0, sentido, np.random.default_rng(1), 4_000)
    assert simuladas.mean() == pytest.approx(media, abs=0.01)


def test_sin_efecto_la_media_es_cero():
    simuladas = simular(_esperados(), "faltas", "binomial negativa", 0.05, 1.0, "favor", np.random.default_rng(1), 4_000)
    assert simuladas.mean() == pytest.approx(0.0, abs=0.01)


def test_los_penaltis_por_tiro_no_tienen_sentido_en_contra():
    with pytest.raises(ValueError):
        simular(_esperados(), "penaltis_por_tiro", "poisson", 0.0, 2.0, "contra", np.random.default_rng(1), 10)


def test_la_razon_detectable_es_la_primera_de_la_rejilla_que_llega_a_0_8():
    vistas = []

    def de_la_razon(razon):
        vistas.append(razon)
        return 0.9 if razon >= 2.0 else 0.1

    assert detectable(de_la_razon) == 2.0
    assert vistas == [r for r in REJILLA if r <= 2.0]
    assert REJILLA[0] == 1.25 and REJILLA[-1] == 5.0 and len(REJILLA) == 16


def test_sin_ninguna_razon_que_llegue_no_hay_detectable():
    assert detectable(lambda razon: 0.79) is None


def test_con_un_umbral_infinito_la_potencia_es_nula():
    assert potencia(_esperados(), math.inf, 5.0, "penaltis", "poisson", 0.0, "favor", n_sim=50) == 0.0


def _rejilla_falsa(clubes=30):
    filas = [("ES1", f"E-{c:010d}", "penaltis", 3, 2010 + t, 2012 + t) for c in range(clubes) for t in range(2)]
    return pd.DataFrame(filas, columns=["liga", "equipo", "medida", "ventana", "desde", "hasta"])


def test_las_celdas_se_eligen_por_su_codigo_sin_mirar_ninguna_medida():
    rejilla = _rejilla_falsa()
    elegidas = elegir(rejilla)
    assert len(elegidas) == 20
    # Solo depende de las filas de la rejilla, no de su orden.
    assert elegidas.equals(elegir(rejilla.sample(frac=1.0, random_state=3)))
    assert list(elegidas.columns) == list(rejilla.columns)
    # Con menos de 20, todas.
    assert len(elegir(rejilla.head(7))) == 7


def test_el_umbral_por_conjuntos_es_el_del_005():
    rng = np.random.default_rng(2)
    tabla = pd.DataFrame({
        "liga": "ES1", "temporada": np.tile(range(2010, 2016), 30),
        "equipo": np.repeat([f"E-{c:010d}" for c in range(30)], 6), "partidos": 30,
        "suma": rng.normal(0, 5, 180), "varianza": rng.uniform(20, 40, 180),
    })  # fmt: skip
    dominios = tabla[["liga", "temporada", "equipo"]].assign(dominio=rng.normal(0, 50, 180))
    elegidas, _ = placebos.comparables(tabla, dominios, "E-0000000000", range(2011, 2014))
    conjuntos = np.abs(placebos.conjuntos(elegidas, 3, n=500))
    suyo = umbral(tabla, dominios, "E-0000000000", 2011, 2013, 0.05, por_clubes=False, opciones=Opciones(n=500))
    # Por encima del umbral, el valor p queda por debajo de 0,05.
    assert (1 + (conjuntos >= suyo * 1.000001).sum()) / 501 < 0.05
    assert (1 + (conjuntos >= suyo).sum()) / 501 >= 0.05
    con_alfa_minimo = umbral(tabla, dominios, "E-0000000000", 2011, 2013, 1e-6, por_clubes=False, opciones=Opciones(n=500))
    assert con_alfa_minimo == math.inf


def test_la_tabla_de_potencia(capa):
    saldos = {m: pd.read_parquet(capa / "datos" / "modelo" / f"saldos_liga_{m}_principal.parquet") for m in ("penaltis", "penaltis_por_tiro")}
    rejilla = celdas(saldos, tasas())
    dominios = pd.read_parquet(capa / "datos" / "modelo" / "dominio.parquet")
    tablas = {m: placebos.por_club_temporada(s) for m, s in saldos.items()}
    decide = decidir(rejilla, tablas, dominios)
    modelo = pd.read_csv(capa / "analisis" / "004-elo-y-modelo" / "modelo.csv")
    familias = {m: familia_de(modelo, m) for m in saldos}
    tabla = potencia_de_la_rejilla(
        rejilla, saldos, tablas, dominios, decide, familias, m=50, opciones=Opciones(n=200), n_sim=20, max_celdas=3,
    )  # fmt: skip
    agregados.exigir_agregado(tabla)
    assert list(tabla.columns) == list(COLUMNAS)
    # Los penaltis por tiro no tienen sentido en contra.
    assert set(tabla.loc[tabla["medida"] == "penaltis_por_tiro", "sentido"]) == {"favor"}
    assert set(tabla.loc[tabla["medida"] == "penaltis", "sentido"]) == {"favor", "contra"}
    assert (tabla["celdas"] <= 3).all()
    # El rango solo sale entre tres celdas o más.
    pocas = tabla[tabla["con_detectable"] < 3]
    assert pocas["detectable_min"].isna().all() and pocas["detectable_max"].isna().all()


def test_con_la_opcion_iv_la_potencia_sigue_la_decision_de_la_ejecucion(capa, monkeypatch):
    """Con `sin_icc_en_una`, una celda de una temporada marcada por clubes decide por conjuntos."""
    import potencia as modulo

    saldos = {"penaltis": pd.read_parquet(capa / "datos" / "modelo" / "saldos_liga_penaltis_principal.parquet")}
    rejilla = celdas(saldos, tasas())
    dominios = pd.read_parquet(capa / "datos" / "modelo" / "dominio.parquet")
    tablas = {m: placebos.por_club_temporada(s) for m, s in saldos.items()}
    decide = decidir(rejilla, tablas, dominios).assign(por_clubes=True)
    modelo = pd.read_csv(capa / "analisis" / "004-elo-y-modelo" / "modelo.csv")
    vistas = []

    def espia(tabla, dominios, equipo, desde, hasta, alfa, *, por_clubes, opciones):
        vistas.append((hasta - desde + 1, por_clubes))
        return math.inf

    monkeypatch.setattr(modulo, "umbral", espia)
    potencia_de_la_rejilla(
        rejilla, saldos, tablas, dominios, decide, {"penaltis": familia_de(modelo, "penaltis")}, m=50,
        opciones=Opciones(n=200, sin_icc_en_una=True), n_sim=2, max_celdas=2,
    )  # fmt: skip
    assert {v for v, _ in vistas} == {1, 3, 5}
    assert all(por_clubes == (ventana > 1) for ventana, por_clubes in vistas)
