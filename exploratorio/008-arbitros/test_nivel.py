"""Nivel, potencia, suelo y equilibrio de la asignación, con ligas sintéticas (plan 5, tarea 6)."""

import metodo
import nivel
import numpy as np
import pandas as pd
import pytest
from datos_de_prueba import A1, E1, liga_simulable, sinteticos
from nivel import (
    Motor,
    aislada_posible,
    detectable_colectivo,
    detectable_individual,
    en_el_suelo,
    equilibrio,
    p_aproximado,
    potencia_colectivo,
    simular_liga,
    tasa_colectivo,
    tasas_individual,
)


def _de_la_pareja(filas, arbitro=A1, equipo=E1):
    return ((filas["arbitro"] == arbitro) & (filas["equipo"] == equipo)).to_numpy()


def test_el_partido_se_simula_una_vez_y_el_rival_lleva_el_signo_contrario():
    filas = liga_simulable(1)
    s = simular_liga(filas, "penaltis", "poisson", 0.0, np.random.default_rng(0))
    assert len(s) == len(filas) and (s["id_partido"] == filas["id_partido"]).all()
    assert (s.groupby("id_partido")["anomalia"].sum().abs() < 1e-12).all()
    assert s["anomalia"].abs().sum() > 0


def test_la_simulacion_tiene_la_varianza_del_modelo():
    filas = liga_simulable(1, temporadas=range(2000, 2030))
    poisson = simular_liga(filas, "penaltis", "poisson", 0.0, np.random.default_rng(0))
    assert poisson["anomalia"].var() == pytest.approx(0.5, rel=0.08)
    binomial = simular_liga(filas, "penaltis", "binomial negativa", 1.0, np.random.default_rng(0))
    assert binomial["anomalia"].var() == pytest.approx(0.5 + 0.09 + 0.04, rel=0.08)


def test_un_partido_con_una_sola_fila_se_simula_igual():
    filas = liga_simulable(1)
    solo_e1 = filas[filas["equipo"] == E1]
    s = simular_liga(solo_e1, "penaltis", "poisson", 0.0, np.random.default_rng(0))
    assert len(s) == len(solo_e1) and s["anomalia"].abs().sum() > 0


@pytest.mark.parametrize("medida", ["penaltis", "expulsiones", "amarillas_por_falta"])
def test_la_razon_va_al_recuento_que_favorece_al_equipo(medida):
    filas = liga_simulable(1, temporadas=range(2000, 2030))
    con_efecto = (filas["equipo"] == E1).to_numpy()
    rng = np.random.default_rng(0)
    s = simular_liga(filas, medida, "poisson", 0.0, rng, con_efecto=con_efecto, razon=3.0)
    del_equipo = s.loc[con_efecto, "anomalia"].mean()
    sin = simular_liga(filas, medida, "poisson", 0.0, np.random.default_rng(0))
    assert del_equipo > 0.3 and abs(sin.loc[con_efecto, "anomalia"].mean()) < 0.1


def test_la_razon_en_las_dos_filas_de_un_partido_se_compensa():
    filas = liga_simulable(1, temporadas=range(2000, 2030))
    todas = np.ones(len(filas), dtype=bool)
    s = simular_liga(filas, "penaltis", "poisson", 0.0, np.random.default_rng(0),
                     con_efecto=todas, razon=3.0)
    assert (s.groupby("id_partido")["anomalia"].sum().abs() < 1e-12).all()


def test_el_motor_da_lo_mismo_que_metodo():
    filas = liga_simulable(2)
    motor = Motor(filas, n_perm=300, semilla=2026)
    rng = np.random.default_rng(5)
    simuladas = np.vstack([
        simular_liga(filas, "penaltis", "poisson", 0.0, rng)["anomalia"].to_numpy()
        for _ in range(3)
    ])
    resultado = motor.evaluar(simuladas)
    for s in range(3):
        con_estas = filas.assign(anomalia=simuladas[s])
        assert resultado.p_colectivo[s] == metodo.colectivo(con_estas, n=300)["p"]
        individual = metodo.individual(con_estas, n=300)
        assert resultado.p_individual[s].tolist() == individual["p"].tolist()
        assert resultado.replica[s].tolist() == individual["replica"].tolist()
    assert motor.partidos_por_pareja.tolist() == individual["partidos"].tolist()


def test_sin_efecto_la_tasa_del_colectivo_esta_cerca_de_cinco_por_ciento():
    tasa = tasa_colectivo(liga_simulable(3), "penaltis", "poisson", 0.0, n_sim=400, n_perm=300)
    assert 0.02 <= tasa <= 0.10


def test_con_un_efecto_enorme_el_colectivo_rechaza_casi_siempre():
    filas = liga_simulable(3)
    motor = Motor(filas, n_perm=200, semilla=2026)
    potencia = potencia_colectivo(
        motor, "penaltis", "poisson", 0.0, con_efecto=_de_la_pareja(filas), razon=10.0,
        umbral=0.05, n_sim=100,
    )
    assert potencia > 0.9


def test_el_efecto_detectable_del_colectivo():
    filas = liga_simulable(3)
    al_50, al_80 = detectable_colectivo(
        filas, "penaltis", "poisson", 0.0, escenario="diez_por_ciento", umbral=0.05,
        n_sim=100, n_perm=200,
    )
    assert al_50 is not None and al_80 is not None and 1.25 <= al_50 <= al_80 <= 5
    assert detectable_colectivo(
        filas, "penaltis", "poisson", 0.0, escenario="una", umbral=1e-9, n_sim=20, n_perm=50,
    ) == (None, None)


def test_el_p_aproximado_se_parece_al_de_las_permutaciones():
    filas = sinteticos(7, desvio=0.5, temporadas=range(2010, 2016))
    permutado = metodo.individual(filas, n=20_000).query("arbitro == @A1 and equipo == @E1")
    assert p_aproximado(filas, _de_la_pareja(filas)) == pytest.approx(
        permutado["p"].iloc[0], abs=0.02
    )


def test_el_p_aproximado_sin_variacion_es_uno():
    filas = liga_simulable(2).assign(anomalia=0.0)
    assert p_aproximado(filas, _de_la_pareja(filas)) == 1.0


def test_el_motor_aproxima_como_p_aproximado():
    filas = sinteticos(7, desvio=0.5, temporadas=range(2010, 2016))
    motor = Motor(filas, n_perm=10, semilla=2026)
    aproximados = motor.evaluar(filas["anomalia"].to_numpy()[None, :]).p_aproximado[0]
    individual = metodo.individual(filas, n=10)
    for posicion, fila in enumerate(individual.itertuples()):
        mascara = _de_la_pareja(filas, fila.arbitro, fila.equipo)
        assert aproximados[posicion] == pytest.approx(p_aproximado(filas, mascara))


def test_tasas_individual():
    filas = liga_simulable(3, temporadas=range(2010, 2020))
    tabla = tasas_individual(filas, "penaltis", "poisson", 0.0, m=100, n_sim=50, n_perm=200)
    assert list(tabla.columns) == ["tramo", "parejas", "tasa", "alguna_destacada"]
    assert tabla["tramo"].tolist() == ["10-14", "15-24", "25+"]
    assert tabla["parejas"].sum() == len(metodo.parejas(filas, 10))
    con_parejas = tabla[tabla["parejas"] > 0]
    assert ((con_parejas["tasa"] >= 0) & (con_parejas["tasa"] <= 0.15)).all()


def test_el_efecto_detectable_del_individual():
    filas = liga_simulable(3, temporadas=range(2010, 2020))
    al_50, al_80 = detectable_individual(
        filas, "penaltis", "poisson", 0.0, tramo="25+", sentido="mas", m=10, n_sim=100,
    )
    assert al_50 is not None and al_50 <= (al_80 or np.inf) and al_50 <= 10
    menos = detectable_individual(
        filas, "penaltis", "poisson", 0.0, tramo="25+", sentido="menos", m=10, n_sim=100,
    )
    assert all(r is None or 0.1 <= r <= 0.8 for r in menos)


def test_el_suelo():
    assert aislada_posible(500, 10_000) and not aislada_posible(501, 10_000)
    assert en_el_suelo(9_000, 10_000) == 18
    assert en_el_suelo(500, 10_000) == 1
    assert aislada_posible(50_000, 1_000_000) and not aislada_posible(50_001, 1_000_000)


def test_el_equilibrio_ve_una_asignacion_que_no_es_al_azar():
    assert equilibrio(liga_simulable(4, sesgo=True), "penaltis", n=500)["p"] < 0.01


def test_el_equilibrio_con_asignacion_al_azar_no_ve_nada():
    assert equilibrio(liga_simulable(4), "penaltis", n=500)["p"] > 0.05


def test_equilibrio_usa_el_saldo_esperado_en_su_sentido():
    filas = liga_simulable(4, sesgo=True)
    assert equilibrio(filas, "expulsiones", n=200)["dispersion"] == pytest.approx(
        equilibrio(filas, "penaltis", n=200)["dispersion"]
    )
    assert isinstance(equilibrio(filas, "penaltis", n=50), dict)
    assert pd.notna(equilibrio(filas, "penaltis", n=50)["efecto"])


def test_el_motor_se_detiene_con_un_valor_no_finito():
    filas = liga_simulable(1)
    motor = nivel.Motor(filas, n_perm=20)
    anomalias = np.zeros((2, len(filas)))
    anomalias[1, 3] = np.nan
    with pytest.raises(metodo.NoFinito):
        motor.evaluar(anomalias)


def test_primera_es_la_primera_de_la_rejilla_aunque_la_potencia_no_crezca():
    potencias = {1.0: 0.1, 2.0: 0.85, 3.0: 0.5, 4.0: 0.6, 5.0: 0.9}
    vistas = []

    def potencia_de(razon):
        vistas.append(razon)
        return potencias[razon]

    assert nivel._primera(potencia_de, [1.0, 2.0, 3.0, 4.0, 5.0], (0.5, 0.8)) == (2.0, 2.0)
    assert vistas == [1.0, 2.0]
    assert nivel._primera(lambda r: 0.0, [1.0, 2.0], (0.5, 0.8)) == (None, None)
    assert nivel._primera(lambda r: {1.0: 0.6, 2.0: 0.9}[r], [1.0, 2.0], (0.5, 0.8)) == (1.0, 2.0)


@pytest.mark.parametrize("medida", ["penaltis", "expulsiones"])
def test_en_contra_la_razon_va_al_recuento_que_perjudica(medida):
    filas = liga_simulable(3)
    equipo = min(filas["equipo"].unique())
    mascara = (filas["equipo"] == equipo).to_numpy()
    a_favor = nivel._simular(filas, medida, "poisson", 0.0, np.random.default_rng(0), 400, mascara, 4.0)
    contra = nivel._simular(filas, medida, "poisson", 0.0, np.random.default_rng(0), 400, mascara, 4.0,
                            a_favor=False)
    assert a_favor[:, mascara].mean() > 0.05 and contra[:, mascara].mean() < -0.05
    por_partido = pd.DataFrame(contra.T).groupby(filas["id_partido"].to_numpy()).sum()
    assert (por_partido.abs().to_numpy() < 1e-9).all()


def test_el_detectable_en_contra_usa_la_rejilla_de_mas_y_el_recuento_que_perjudica(monkeypatch):
    vistas = {}
    simular = nivel._simular

    def espia(*args, a_favor=True, **kwargs):
        vistas.setdefault("a_favor", a_favor)
        return simular(*args, a_favor=a_favor, **kwargs)

    def primera(potencia_de, rejilla, pedidas):
        vistas["rejilla"] = tuple(rejilla)
        potencia_de(rejilla[0])
        return (None, None)

    monkeypatch.setattr(nivel, "_simular", espia)
    monkeypatch.setattr(nivel, "_primera", primera)
    for tramo, _, _ in nivel.TRAMOS:
        nivel.detectable_individual(liga_simulable(1), "penaltis", "poisson", 0.0, tramo=tramo,
                                    sentido="contra", m=1, n_sim=5)
    assert vistas == {"rejilla": nivel.REJILLA_MAS, "a_favor": False}
