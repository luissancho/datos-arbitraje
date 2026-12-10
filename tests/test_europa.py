"""Control europeo: diferencia entre la anomalía de liga y la europea."""

import numpy as np
import pandas as pd
import pytest

from arbitraje.europa import VENTANAS_AMARILLAS, contraste, diferencias, intervalo

PERIODO = tuple(range(2018, 2026))


def _saldos(filas):
    """(equipo, temporada, anomalía, cuántos partidos)."""
    datos = [(equipo, temporada, anomalia) for equipo, temporada, anomalia, n in filas for _ in range(n)]
    return pd.DataFrame(datos, columns=["equipo", "temporada", "anomalia"])


def _dif(comparables, del_club=1.0, partidos_del_club=40):
    """Tabla de diferencias con un club `c` y `comparables` clubes de diferencia creciente."""
    filas = [("c", 300, del_club, partidos_del_club, 0.0, del_club)]
    filas += [(f"o{i}", 300, i / 100, 30, 0.0, i / 100) for i in range(comparables)]
    columnas = ["equipo", "partidos_liga", "anomalia_liga", "partidos_europa", "anomalia_europa", "diferencia"]
    return pd.DataFrame(filas, columns=columnas)


def test_diferencia_es_liga_menos_europa():
    liga = _saldos([("a", 2018, 0.3, 38), ("a", 2019, 0.1, 38), ("b", 2018, 0.0, 38), ("solo_liga", 2018, 1.0, 38)])
    europa = _saldos([("a", 2018, -0.2, 10), ("b", 2018, 0.5, 6), ("de_fuera", 2018, 1.0, 8)])
    d = diferencias(liga, europa, PERIODO)
    assert list(d.columns) == [
        "equipo", "partidos_liga", "anomalia_liga", "partidos_europa", "anomalia_europa", "diferencia"]
    assert list(d["equipo"]) == ["a", "b"]
    a = d.set_index("equipo").loc["a"]
    assert (a["partidos_liga"], a["partidos_europa"]) == (76, 10)
    assert a["anomalia_liga"] == pytest.approx(0.2) and a["diferencia"] == pytest.approx(0.4)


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
