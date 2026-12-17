"""Una celda, el suelo y la corrección sobre la rejilla (plan 6b, tarea 3)."""

import math

import numpy as np
import pandas as pd
import pytest
from metodo import (
    DESTACADA,
    NO_DESTACADA,
    Opciones,
    SinTemporadas,
    a_la_vez,
    celda,
    comparables_de,
    corregir,
    suelo,
)

from arbitraje import correccion, placebos


def _universo(semilla=1, clubes=30, temporadas=range(2010, 2016), icc_alta=False):
    """Club-temporadas sintéticas, como las da `placebos.por_club_temporada`, y su dominio."""
    rng = np.random.default_rng(semilla)
    filas, dominios = [], []
    for c in range(clubes):
        equipo = f"E-{c:010d}"
        propio = rng.normal(0, 3) if icc_alta else 0.0
        for t in temporadas:
            partidos = 30
            varianza = float(rng.uniform(20, 40))
            filas.append(("ES1", t, equipo, partidos, propio + rng.normal(0, np.sqrt(varianza)), varianza))
            dominios.append(("ES1", t, equipo, float(rng.normal(0, 50))))
    club_temporadas = pd.DataFrame(filas, columns=["liga", "temporada", "equipo", "partidos", "suma", "varianza"])
    return club_temporadas, pd.DataFrame(dominios, columns=["liga", "temporada", "equipo", "dominio"])


E0 = "E-0000000000"


@pytest.mark.parametrize(("desde", "hasta"), [(2011, 2011), (2011, 2013), (2010, 2014)])
def test_una_celda_da_lo_mismo_que_el_contraste_del_006(desde, hasta):
    club_temporadas, dominios = _universo()
    suya = celda(club_temporadas, dominios, E0, desde, hasta, opciones=Opciones(n=500))
    del_006 = placebos.contraste(club_temporadas, dominios, E0, range(desde, hasta + 1), n=500)
    for clave in ("partidos", "temporadas", "efecto", "p", "p_clubes", "puesto", "comparables", "banda"):
        assert suya[clave] == del_006[clave], clave
    assert suya["estadistico"] == del_006["tipificado"]
    assert suya["clubes"] == del_006["clubes"] - 1
    assert math.isclose(suya["icc"], del_006["icc"])


def test_las_club_temporadas_del_club_quedan_fuera_todas():
    club_temporadas, dominios = _universo()
    elegidas, _ = comparables_de(club_temporadas, dominios, E0, 2012, 2012)
    assert E0 not in set(elegidas["equipo"])
    # Ninguna del club, tampoco las de fuera de la ventana; las de los demás, de cualquier temporada.
    assert set(elegidas["temporada"]) == set(range(2010, 2016))


def test_decide_el_valor_p_por_clubes_si_la_correlacion_pasa_de_0_2():
    club_temporadas, dominios = _universo(icc_alta=True)
    suya = celda(club_temporadas, dominios, E0, 2011, 2013, opciones=Opciones(n=200))
    assert suya["icc"] > placebos.ICC_LIMITE
    assert suya["por_clubes"] and suya["p_decide"] == suya["p_clubes"]
    assert suya["minimo"] == 1 / (suya["clubes"] + 1)


def test_decide_el_de_los_conjuntos_si_no_pasa():
    club_temporadas, dominios = _universo()
    suya = celda(club_temporadas, dominios, E0, 2011, 2013, opciones=Opciones(n=200))
    assert suya["icc"] <= placebos.ICC_LIMITE
    assert not suya["por_clubes"] and suya["p_decide"] == suya["p"]
    assert suya["minimo"] == 1 / 201


def test_una_correlacion_sin_definir_decide_por_clubes():
    # Si ningún club comparable repite temporada, la correlación no está definida.
    club_temporadas, dominios = _universo(temporadas=[2010])
    sola = club_temporadas[club_temporadas["equipo"] != E0]
    propias = pd.DataFrame([("ES1", 2011, E0, 30, 1.0, 30.0)], columns=club_temporadas.columns)
    dominio = pd.concat([dominios, pd.DataFrame([("ES1", 2011, E0, 0.0)], columns=dominios.columns)])
    suya = celda(pd.concat([sola, propias], ignore_index=True), dominio, E0, 2011, 2011, opciones=Opciones(n=200))
    assert np.isnan(suya["icc"]) and suya["por_clubes"]


def test_con_una_temporada_no_hay_intervalo_y_con_tres_si():
    club_temporadas, dominios = _universo()
    una = celda(club_temporadas, dominios, E0, 2012, 2012, opciones=Opciones(n=200))
    tres = celda(club_temporadas, dominios, E0, 2011, 2013, opciones=Opciones(n=200))
    assert una["ic_bajo"] is None and una["ic_alto"] is None
    assert tres["ic_bajo"] < tres["efecto"] < tres["ic_alto"]


def test_menos_comparables_que_temporadas_da_sin_contraste():
    club_temporadas, dominios = _universo(clubes=2, temporadas=[2010, 2011, 2012])
    otro = club_temporadas[club_temporadas["equipo"] != E0].iloc[:2]
    suyas = club_temporadas[club_temporadas["equipo"] == E0]
    suya = celda(pd.concat([otro, suyas], ignore_index=True), dominios, E0, 2010, 2012, opciones=Opciones(n=200))
    assert suya["veredicto"] == "sin contraste"
    assert suya["motivo"] == "SinComparables"
    assert suya["p_decide"] is None


def test_un_club_sin_temporadas_en_la_ventana_se_detiene_con_su_motivo():
    club_temporadas, dominios = _universo()
    with pytest.raises(SinTemporadas):
        celda(club_temporadas[club_temporadas["temporada"] != 2012], dominios, E0, 2012, 2012)


def test_el_suelo_y_podia_destacar_salen_de_m():
    filas = pd.DataFrame({
        "p_decide": [0.5, 0.3, None],
        "minimo": [1 / 10_001, 1 / 18, None],
    })  # fmt: skip
    con_suelo = suelo(filas)
    assert con_suelo["m"].tolist() == [2, 2, 2]
    # 1/10.001 < 0,05/2; 1/18 no. La fila sin valor p no cuenta en m ni lleva suelo.
    assert con_suelo["podia_destacar"].tolist() == [True, False, None]


def test_podia_destacar_es_estricto():
    filas = pd.DataFrame({"p_decide": [0.5] * 1_000, "minimo": [0.05 / 1_000] * 1_000})
    assert not suelo(filas)["podia_destacar"].any()


def test_cuantas_tienen_que_estar_a_la_vez_en_el_minimo():
    assert a_la_vez(m=100, minimo=1 / 10_001) == 1
    # 10.000/(10.001 · 0,05) = 19,998: hacen falta 20 a la vez.
    assert a_la_vez(m=10_000, minimo=1 / 10_001) == 20
    # 1.000/(101 · 0,05) = 198,02: con 199 en el mínimo, su p corregida es 1.000/(101 · 199) < 0,05.
    assert a_la_vez(m=1_000, minimo=1 / 101) == 199
    # Con 1/18 y 20 celdas harían falta 23: más de las que hay.
    assert a_la_vez(m=20, minimo=1 / 18) is None


def test_a_la_vez_coincide_con_benjamini_hochberg():
    m, minimo = 5_000, 1 / 10_001
    j = a_la_vez(m=m, minimo=minimo)
    justo = correccion.benjamini_hochberg([minimo] * j + [1.0] * (m - j))
    corto = correccion.benjamini_hochberg([minimo] * (j - 1) + [1.0] * (m - j + 1))
    assert min(justo) < 0.05 <= min(corto)


def test_la_correccion_es_benjamini_hochberg_sobre_todas_las_celdas_con_valor_p():
    filas = pd.DataFrame({
        "p_decide": [0.001, 0.02, None, 0.04, 0.9],
        "efecto": [0.3, -0.1, 0.0, 0.2, -0.4],
    })  # fmt: skip
    corregidas = corregir(filas)
    esperadas = correccion.benjamini_hochberg([0.001, 0.02, 0.04, 0.9])
    assert corregidas["p_corregida"].dropna().tolist() == esperadas
    # Corregidas: 0,004, 0,04, 0,0533 y 0,9.
    assert corregidas["destacada"].tolist() == [True, True, None, False, False]
    assert corregidas["sentido"].tolist() == ["favorable", "desfavorable", None, None, None]


def test_una_destacada_con_efecto_negativo_es_desfavorable():
    corregidas = corregir(pd.DataFrame({"p_decide": [0.0001, 0.9], "efecto": [-0.3, 0.1]}))
    assert corregidas["sentido"].tolist() == ["desfavorable", None]


def test_opcion_iii_valor_p_por_puesto_en_las_ventanas_de_una_temporada():
    club_temporadas, dominios = _universo()
    suya = celda(club_temporadas, dominios, E0, 2012, 2012, opciones=Opciones(n=200, puesto_en_una=True))
    elegidas, _ = comparables_de(club_temporadas, dominios, E0, 2012, 2012)
    tipificadas = (elegidas["suma"] / np.sqrt(elegidas["varianza"])).abs()
    esperado = (1 + (tipificadas >= abs(suya["estadistico"])).sum()) / (len(elegidas) + 1)
    assert suya["p"] == pytest.approx(esperado)
    assert suya["minimo"] == 1 / (len(elegidas) + 1) or suya["por_clubes"]
    # En tres temporadas no cambia nada.
    tres = celda(club_temporadas, dominios, E0, 2011, 2013, opciones=Opciones(n=200, puesto_en_una=True))
    assert tres["p"] == celda(club_temporadas, dominios, E0, 2011, 2013, opciones=Opciones(n=200))["p"]


def test_opcion_iv_sin_la_regla_de_la_correlacion_en_las_de_una_temporada():
    club_temporadas, dominios = _universo(icc_alta=True)
    una = celda(club_temporadas, dominios, E0, 2012, 2012, opciones=Opciones(n=200, sin_icc_en_una=True))
    tres = celda(club_temporadas, dominios, E0, 2011, 2013, opciones=Opciones(n=200, sin_icc_en_una=True))
    assert not una["por_clubes"] and una["p_decide"] == una["p"]
    assert tres["por_clubes"]


def test_corregir_pone_el_veredicto_y_respeta_sin_contraste():
    filas = pd.DataFrame({
        "p_decide": [0.0001, None, 0.9],
        "efecto": [0.3, None, 0.1],
        "veredicto": [None, "sin contraste", None],
    })  # fmt: skip
    corregidas = corregir(filas)
    assert corregidas["veredicto"].tolist() == [DESTACADA, "sin contraste", NO_DESTACADA]
