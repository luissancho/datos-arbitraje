"""Control europeo: diferencia entre la anomalía de liga y la europea."""

import numpy as np
import pandas as pd
import pytest

from arbitraje import europa
from arbitraje.europa import (
    VENTANAS_AMARILLAS,
    SinPartidos,
    contraste,
    diferencias,
    intervalo,
    periodo,
    solo_grupos,
)
from arbitraje.tabla import MEDIDAS

PERIODO = tuple(range(2018, 2026))


def _saldos(filas):
    """(equipo, temporada, anomalía, cuántos partidos). Cada partido lleva una varianza esperada de 0,25."""
    datos = [(equipo, temporada, anomalia, 0.25) for equipo, temporada, anomalia, n in filas for _ in range(n)]
    return pd.DataFrame(datos, columns=["equipo", "temporada", "anomalia", "varianza"])


def _dif(comparables, del_club=1.0, partidos_del_club=40, varianza_del_club=1.0):
    """Tabla de diferencias con un club `c` y `comparables` clubes de diferencia creciente.

    Los comparables llevan varianza uno: su diferencia tipificada es su diferencia.
    """
    filas = [("c", 300, del_club, partidos_del_club, 0.0, del_club, varianza_del_club)]
    filas += [(f"o{i}", 300, i / 100, 30, 0.0, i / 100, 1.0) for i in range(comparables)]
    columnas = [
        "equipo", "partidos_liga", "anomalia_liga", "partidos_europa", "anomalia_europa", "diferencia", "varianza"]
    tabla = pd.DataFrame(filas, columns=columnas)
    return tabla.assign(tipificada=tabla["diferencia"] / np.sqrt(tabla["varianza"]))


def test_diferencia_es_liga_menos_europa():
    liga = _saldos([("a", 2018, 0.3, 38), ("a", 2019, 0.1, 38), ("b", 2018, 0.0, 38), ("solo_liga", 2018, 1.0, 38)])
    europa = _saldos([("a", 2018, -0.2, 10), ("b", 2018, 0.5, 6), ("de_fuera", 2018, 1.0, 8)])
    d = diferencias(liga, europa, PERIODO)
    assert list(d.columns) == [
        "equipo", "partidos_liga", "anomalia_liga", "partidos_europa", "anomalia_europa", "diferencia",
        "varianza", "tipificada"]
    assert list(d["equipo"]) == ["a", "b"]
    a = d.set_index("equipo").loc["a"]
    assert (a["partidos_liga"], a["partidos_europa"]) == (76, 10)
    assert a["anomalia_liga"] == pytest.approx(0.2) and a["diferencia"] == pytest.approx(0.4)
    # Protocolo v1.6, sección 14: la varianza de cada media es la suma de las de sus partidos entre n².
    assert a["varianza"] == pytest.approx(76 * 0.25 / 76**2 + 10 * 0.25 / 10**2)
    assert a["tipificada"] == pytest.approx(0.4 / np.sqrt(0.25 / 76 + 0.25 / 10))


def test_la_liga_usa_el_periodo_entero_aunque_falte_una_temporada_europea():
    # 2024 salió de la medida en Europa: el club no tiene filas europeas de ese año, pero sí de liga.
    liga = _saldos([("a", t, 0.1, 38) for t in PERIODO])
    europa = _saldos([("a", t, 0.0, 8) for t in PERIODO if t != 2024])
    a = diferencias(liga, europa, PERIODO).iloc[0]
    assert (a["partidos_liga"], a["partidos_europa"]) == (8 * 38, 7 * 8)
    # y solo cuentan las temporadas del periodo
    assert diferencias(liga, europa, (2018, 2019)).iloc[0]["partidos_liga"] == 76


def test_club_con_29_partidos_europeos_no_es_comparable():
    dif = _dif(20)
    assert contraste(dif, "c")["comparables"] == 20
    dif.loc[dif["equipo"] == "o0", "partidos_europa"] = 29
    r = contraste(dif, "c")
    assert r["comparables"] == 19 and r["descriptivo"] is True


def test_menos_de_20_comparables_queda_descriptivo():
    r = contraste(_dif(19), "c")
    assert r["p"] is None and r["descriptivo"] is True and r["diferencia"] == 1.0


def test_p_con_20_comparables():
    r = contraste(_dif(20), "c")
    assert r["p"] == pytest.approx(1 / 21) and r["puesto"] == 1 and r["descriptivo"] is False
    # bilateral: una diferencia negativa igual de grande da lo mismo; una pequeña, no
    assert contraste(_dif(20, del_club=-1.0), "c")["p"] == pytest.approx(1 / 21)
    medio = contraste(_dif(20, del_club=0.095), "c")
    assert medio["p"] == pytest.approx(11 / 21) and medio["puesto"] == 11


def test_el_club_contrastado_tambien_necesita_30():
    r = contraste(_dif(25, partidos_del_club=29), "c")
    assert r["p"] is None and r["descriptivo"] is True and r["partidos_europa"] == 29
    with pytest.raises(ValueError):
        contraste(_dif(25), "no_esta")


def test_intervalo_contiene_la_diferencia_y_es_reproducible():
    rng = np.random.default_rng(3)
    liga = _saldos([("a", t, rng.normal(0.2, 0.1), 38) for t in PERIODO])
    europa = _saldos([("a", t, rng.normal(0.0, 0.1), 8) for t in PERIODO])
    bajo, alto = intervalo(liga, europa, "a", PERIODO)
    assert bajo < diferencias(liga, europa, PERIODO).iloc[0]["diferencia"] < alto
    assert intervalo(liga, europa, "a", PERIODO) == (bajo, alto)


def test_ventanas_de_las_amarillas_por_falta():
    assert VENTANAS_AMARILLAS == {"A": (2013, 2017), "B": (2018, 2025)}


def test_una_diferencia_sin_valor_detiene():
    with pytest.raises(ValueError, match="finita"):
        contraste(_dif(20, del_club=float("nan")), "c")


def test_el_valor_p_y_el_puesto_salen_de_la_diferencia_tipificada():
    """Una diferencia pequeña pero muy precisa es la más extrema; sin tipificar no lo sería."""
    r = contraste(_dif(20, del_club=0.05, varianza_del_club=0.0001), "c")
    assert r["diferencia"] == 0.05 and r["tipificada"] == pytest.approx(5.0)
    assert r["p"] == pytest.approx(1 / 21) and r["puesto"] == 1
    assert r["p_sin_tipificar"] == pytest.approx(16 / 21)
    assert r["dispersion"] == pytest.approx(np.mean([(i / 100) ** 2 for i in range(20)]))
    # y al revés: una diferencia grande pero imprecisa no es extrema una vez tipificada
    al_reves = contraste(_dif(20, del_club=1.0, varianza_del_club=10_000.0), "c")
    assert al_reves["p"] == pytest.approx(20 / 21) and al_reves["p_sin_tipificar"] == pytest.approx(1 / 21)


def test_descriptivo_tampoco_lleva_el_valor_p_sin_tipificar():
    r = contraste(_dif(19), "c")
    assert r["p"] is None and r["p_sin_tipificar"] is None


def test_las_medidas_europeas_son_las_tres_del_protocolo():
    assert europa.MEDIDAS == ("penaltis", "expulsiones", "amarillas_por_falta")


def test_periodo_de_las_amarillas_es_el_recortado():
    """Protocolo, sección 14: en las amarillas por falta el periodo A va de 2013/14 a 2017/18."""
    entran = {("ES1", t) for t in range(2005, 2026)}
    assert periodo("A", MEDIDAS["amarillas_por_falta"], entran) == (2013, 2014, 2015, 2016, 2017)
    assert periodo("B", MEDIDAS["amarillas_por_falta"], entran) == tuple(range(2018, 2026))
    assert periodo("A", MEDIDAS["expulsiones"], entran) == tuple(range(2005, 2018))


def test_periodo_solo_lleva_las_temporadas_que_entran_en_la_liga():
    entran = {("ES1", t) for t in range(2006, 2026)} | {("EN1", 2005)}
    assert periodo("A", MEDIDAS["penaltis"], entran) == tuple(range(2006, 2018))
    assert periodo("A", MEDIDAS["penaltis"], entran, liga="EN1") == (2005,)


def test_solo_grupos_quita_las_eliminatorias_y_reinicia_el_indice():
    tabla = pd.DataFrame({"fase": ["grupos", "eliminatorias", "grupos"], "valor": [1, 2, 3]})
    de_grupos = solo_grupos(tabla)
    assert list(de_grupos["valor"]) == [1, 3] and list(de_grupos.index) == [0, 1]


def test_club_sin_partidos_europeos_lanza_sin_partidos():
    """Un motivo previsto, con su propia excepción: la ejecución lo anota y sigue."""
    with pytest.raises(SinPartidos):
        contraste(_dif(25), "no-esta")



def test_aptos_son_los_clubes_con_30_partidos_europeos():
    dif = _dif(3).assign(partidos_europa=[40, 30, 29, 12])
    assert europa.aptos(dif) == {"c", "o0"}


def test_con_los_aptos_dados_no_se_vuelve_a_exigir_el_minimo_de_partidos():
    # «Solo fase de grupos»: los clubes aptos son los del contraste principal, aunque en esta fase
    # no lleguen a 30 partidos (plan 4, decisión b).
    dif = _dif(25, partidos_del_club=18).assign(partidos_europa=18)
    assert contraste(dif, "c")["descriptivo"]
    aptos = {"c"} | {f"o{i}" for i in range(22)}
    r = contraste(dif, "c", aptos=aptos)
    assert not r["descriptivo"] and r["comparables"] == 22
    assert r["p"] == pytest.approx(1 / 23)
    # Si el club no era apto en el principal, tampoco aquí.
    assert contraste(dif, "c", aptos=aptos - {"c"})["descriptivo"]
    # Y con menos de 20 aptos no hay valor p.
    assert contraste(dif, "c", aptos={"c"} | {f"o{i}" for i in range(19)})["p"] is None
