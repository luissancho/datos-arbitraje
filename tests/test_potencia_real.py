"""Potencia por inyección de efecto sobre placebos."""

import numpy as np
import pandas as pd
import pytest

from arbitraje.modelo import Ajuste, varianza_del_saldo
from arbitraje.potencia_real import (
    PocosClubes,
    detectable,
    falsos_positivos,
    permanentes,
    potencia,
    potencia_c,
    potencia_europa,
    rango,
    simular,
    tasas_sin_efecto,
    umbral,
    umbral_europeo,
)
from arbitraje.tabla import MEDIDAS

PENALTIS, EXPULSIONES, POR_TIRO = (
    MEDIDAS["penaltis"],
    MEDIDAS["expulsiones"],
    MEDIDAS["penaltis_por_tiro"],
)
TEMPORADAS = 8


def _ajuste(alfa=0.0):
    vacia = pd.Series(dtype=float)
    return Ajuste("binomial negativa" if alfa else "poisson", alfa, 1.0, True, 0, vacia, vacia, ())


def _esperados(partidos, mu=0.15):
    return pd.DataFrame(
        {"esperado_propio": np.full(partidos, mu), "esperado_rival": np.full(partidos, mu)}
    )


def _comparables(n=300, semilla=11, medida=PENALTIS, mu=0.15):
    """Club-temporadas de 38 partidos simuladas sin efecto, con su varianza esperada."""
    esperados = _esperados(38, mu)
    anomalias = simular(esperados, 1.0, medida, _ajuste(), np.random.default_rng(semilla), n)
    varianza = varianza_del_saldo(
        esperados["esperado_propio"], esperados["esperado_rival"], medida, 0.0
    ).sum()
    return pd.DataFrame({"partidos": 38, "suma": anomalias.sum(axis=1), "varianza": varianza})


CLUB = _esperados(TEMPORADAS * 38)
UMBRAL = umbral(_comparables(), TEMPORADAS, n=4000)


def test_sin_efecto_la_potencia_ronda_alfa():
    assert 0.02 <= potencia(CLUB, UMBRAL, 1.0, PENALTIS, _ajuste()) <= 0.10


def test_la_potencia_crece_con_la_razon():
    p12, p16, p25 = (potencia(CLUB, UMBRAL, r, PENALTIS, _ajuste()) for r in (1.2, 1.6, 2.5))
    assert p12 < p16 < p25 and p25 > 0.95


def test_el_efecto_va_al_recuento_favorable():
    rng = np.random.default_rng(1)
    for medida in (PENALTIS, EXPULSIONES, POR_TIRO):
        con_efecto = simular(CLUB, 2.0, medida, _ajuste(), rng, 200)
        sin_efecto = simular(CLUB, 1.0, medida, _ajuste(), rng, 200)
        assert con_efecto.shape == (200, TEMPORADAS * 38)
        assert con_efecto.mean() == pytest.approx(0.15, abs=0.02), (
            medida.nombre
        )  # sube el saldo, no baja
        assert sin_efecto.mean() == pytest.approx(0.0, abs=0.02), medida.nombre


def test_la_binomial_negativa_dispersa_mas():
    rng = np.random.default_rng(2)
    poisson = simular(_esperados(5000, mu=2.0), 1.0, POR_TIRO, _ajuste(), rng).var()
    nb = simular(_esperados(5000, mu=2.0), 1.0, POR_TIRO, _ajuste(alfa=1.0), rng).var()
    assert poisson == pytest.approx(2.0, rel=0.15) and nb == pytest.approx(6.0, rel=0.2)


def test_detectable_es_la_menor_razon_de_la_rejilla():
    razon = detectable(CLUB, UMBRAL, PENALTIS, _ajuste(), 0.8)
    assert 1.2 < razon < 2.0 and round(razon * 20) == pytest.approx(razon * 20)
    assert potencia(CLUB, UMBRAL, razon, PENALTIS, _ajuste()) >= 0.8
    assert potencia(CLUB, UMBRAL, round(razon - 0.05, 2), PENALTIS, _ajuste()) < 0.8
    assert detectable(CLUB, UMBRAL, PENALTIS, _ajuste(), 0.5) <= razon


def test_detectable_devuelve_none_si_la_rejilla_no_llega():
    assert detectable(CLUB, 50.0, PENALTIS, _ajuste(), 0.8) is None


def test_umbral_es_el_valor_que_deja_p_por_debajo_de_alfa():
    assert (
        umbral_europeo([0.1, -0.5, 0.3] + [0.0] * 17) == 0.5
    )  # 20 comparables: hay que superar a todos
    assert umbral_europeo([0.1] * 18) == float("inf")  # con 18 no se puede rechazar
    assert umbral_europeo([0.4, -0.5, 0.3] + [0.0] * 37) == 0.4  # 40: puede haber uno más extremo


def test_permanentes_excluye_al_que_falta_una_temporada():
    filas = [("ES1", t, c) for t in (2018, 2019, 2020) for c in "abcd"] + [
        ("EN1", t, "z") for t in (2018, 2019, 2020)
    ]
    tabla = pd.DataFrame(filas, columns=["liga", "temporada", "equipo"])
    tabla = tabla[~((tabla["equipo"] == "d") & (tabla["temporada"] == 2019))]
    assert permanentes(tabla, "ES1", (2018, 2019, 2020)) == ["a", "b", "c"]
    with pytest.raises(PocosClubes):
        permanentes(tabla[tabla["equipo"] != "a"], "ES1", (2018, 2019, 2020))


def test_rango_con_dos_clubes_detiene():
    with pytest.raises(PocosClubes):
        rango([1.3, 1.5])
    assert rango([1.5, 1.3, 1.4]) == (1.3, 1.5)
    assert rango([1.5, None, 1.4]) == (1.4, None)
    assert rango([None, None, None]) == (None, None)


def test_falsos_positivos_cerca_de_alfa():
    clubes = {f"c{i}": CLUB for i in range(10)}
    tasa = falsos_positivos(clubes, dict.fromkeys(clubes, UMBRAL), PENALTIS, _ajuste())
    assert 0.02 <= tasa <= 0.10


def test_falsos_positivos_es_la_media_de_las_tasas_por_club():
    clubes = {f"c{i}": CLUB for i in range(4)}
    umbrales = {"c0": -1.0, "c1": UMBRAL, "c2": UMBRAL, "c3": float("inf")}
    tasas = tasas_sin_efecto(clubes, umbrales, PENALTIS, _ajuste(), n_sim=50)
    assert falsos_positivos(clubes, umbrales, PENALTIS, _ajuste(), n_sim=50) == pytest.approx(np.mean(tasas))


def test_tasas_sin_efecto_van_en_el_orden_de_los_codigos_y_con_su_semilla():
    # Dados en desorden: con un umbral negativo rechaza siempre y con uno infinito, nunca.
    clubes = {"c2": CLUB, "c0": CLUB, "c1": CLUB}
    umbrales = {"c0": -1.0, "c1": UMBRAL, "c2": float("inf")}
    tasas = tasas_sin_efecto(clubes, umbrales, PENALTIS, _ajuste(), n_sim=50, semilla=7)
    assert tasas[0] == 1.0 and tasas[2] == 0.0
    # La del segundo club es la potencia sin efecto con la semilla que le toca por su puesto.
    assert tasas[1] == potencia(CLUB, UMBRAL, 1.0, PENALTIS, _ajuste(), n_sim=50, semilla=8)


def test_potencia_c_usa_solo_los_partidos_con_veterano():
    partidos = pd.DataFrame({
        "temporada": np.repeat(np.arange(2018, 2026), 38), "grupo": np.tile(["veterano", "nuevo"], 8 * 19),
        "esperado_propio": 0.15, "esperado_rival": 0.15,
    })  # fmt: skip
    opciones = {"n_sim": 200, "n_perm": 300}
    assert potencia_c(partidos, 1.0, PENALTIS, _ajuste(), **opciones) <= 0.12
    assert potencia_c(partidos, 3.0, PENALTIS, _ajuste(), **opciones) > 0.8
    # con un solo partido con veterano, el mismo efecto casi no se nota
    casi_sin = partidos.assign(grupo=["veterano"] + ["nuevo"] * (len(partidos) - 1))
    assert potencia_c(casi_sin, 3.0, PENALTIS, _ajuste(), **opciones) < 0.3


def _tipo_europeo(liga, europa):
    """Desviación típica esperada de la diferencia entre las dos medias, con Poisson."""
    de_la_media = [
        varianza_del_saldo(e["esperado_propio"], e["esperado_rival"], PENALTIS, 0.0).sum() / len(e) ** 2
        for e in (liga, europa)
    ]
    return float(np.sqrt(sum(de_la_media)))


def test_potencia_europa_sin_efecto_ronda_alfa():
    liga, europa, rng = _esperados(304), _esperados(60), np.random.default_rng(4)
    en_liga = simular(liga, 1.0, PENALTIS, _ajuste(), rng, 40).mean(axis=1)
    en_europa = simular(europa, 1.0, PENALTIS, _ajuste(), rng, 40).mean(axis=1)
    argumentos = (PENALTIS, _ajuste(), _ajuste())
    # Protocolo v1.6: el umbral y lo simulado van tipificados.
    limite = umbral_europeo((en_liga - en_europa) / _tipo_europeo(liga, europa))
    assert potencia_europa(liga, europa, limite, 1.0, *argumentos) <= 0.15
    assert potencia_europa(liga, europa, limite, 3.0, *argumentos) > potencia_europa(
        liga, europa, limite, 1.0, *argumentos
    )
    assert potencia_europa(liga, europa, float("inf"), 3.0, *argumentos) == 0.0
    # Con `por_partido`, el estadístico de la versión 1.5: es el mismo contraste en otra escala.
    sin_tipificar = umbral_europeo(en_liga - en_europa)
    assert potencia_europa(liga, europa, sin_tipificar, 1.0, *argumentos, por_partido=True) == (
        potencia_europa(liga, europa, limite, 1.0, *argumentos)
    )


def test_potencia_europa_no_depende_de_los_partidos_europeos():
    """Un club con 30 partidos europeos frente a comparables con 138: tipificado no rechaza de más."""
    liga, pocos, muchos = _esperados(304), _esperados(30), _esperados(138)
    rng = np.random.default_rng(6)
    en_liga = simular(liga, 1.0, PENALTIS, _ajuste(), rng, 40).mean(axis=1)
    en_europa = simular(muchos, 1.0, PENALTIS, _ajuste(), rng, 40).mean(axis=1)
    de_los_comparables = en_liga - en_europa
    argumentos = (PENALTIS, _ajuste(), _ajuste())
    tipificado = potencia_europa(
        liga, pocos, umbral_europeo(de_los_comparables / _tipo_europeo(liga, muchos)), 1.0, *argumentos
    )
    por_partido = potencia_europa(
        liga, pocos, umbral_europeo(de_los_comparables), 1.0, *argumentos, por_partido=True
    )
    assert tipificado <= 0.15 and por_partido > 2 * tipificado and por_partido > 0.2


def test_sin_efecto_la_potencia_no_depende_de_la_escala_de_los_comparables():
    # Protocolo v1.5: comparables de una liga con la tercera parte de sucesos que la del club.
    escasos = _comparables(mu=0.05)
    assert (
        0.02
        <= potencia(CLUB, umbral(escasos, TEMPORADAS, n=4000), 1.0, PENALTIS, _ajuste())
        <= 0.10
    )


def test_el_umbral_por_partido_es_el_de_la_version_1_4():
    por_partido = umbral(_comparables(), TEMPORADAS, n=4000, por_partido=True)
    # Con club-temporadas iguales en partidos y varianza, los dos umbrales son proporcionales.
    varianza, partidos = TEMPORADAS * 38 * 0.30, TEMPORADAS * 38
    assert por_partido == pytest.approx(UMBRAL * np.sqrt(varianza) / partidos)
