"""El cotejo entre fuentes: concordancia por liga y temporada, nunca por equipo."""

import pandas as pd
import pytest

from arbitraje.cotejo import (
    CONCORDANCIA_MINIMA,
    DIFERENCIA_MAXIMA,
    cotejar,
    de_otro_proveedor,
    diferencia,
    discrepancias,
    fallan,
    por_debajo,
)
from arbitraje.esquema import COLUMNAS_RECUENTOS

PARTIDOS = pd.DataFrame(
    [("p1", "ES1", 2010), ("p2", "ES1", 2010), ("p3", "ES1", 2010), ("p4", "EN1", 2011)],
    columns=["id_partido", "liga", "temporada"],
)


def _recuentos(fuente, *filas, medida="expulsiones"):
    return pd.DataFrame(
        [(partido, equipo, medida, valor, fuente) for partido, equipo, valor in filas],
        columns=list(COLUMNAS_RECUENTOS),
    )


def _dos_fuentes():
    """Cuatro recuentos comunes, uno de ellos distinto, y un quinto que solo está en la primera."""
    a = _recuentos("uno", ("p1", "x", 0), ("p1", "y", 1), ("p2", "x", 2), ("p2", "y", 0), ("p3", "x", 1))
    b = _recuentos("dos", ("p1", "x", 0), ("p1", "y", 1), ("p2", "x", 1), ("p2", "y", 0))
    return a, b


def test_concordancia():
    c = cotejar(*_dos_fuentes(), PARTIDOS, "expulsiones")
    assert int(c.loc[0, "comunes"]) == 4 and int(c.loc[0, "iguales"]) == 3
    assert c.loc[0, "concordancia"] == 0.75


def test_solo_en_una_fuente_no_cuenta_como_discrepancia():
    a, b = _dos_fuentes()
    c = cotejar(a, b, PARTIDOS, "expulsiones")
    assert (int(c.loc[0, "solo_a"]), int(c.loc[0, "solo_b"])) == (1, 0)
    d = discrepancias(a, b, "expulsiones")
    assert len(d) == 1
    assert list(d.iloc[0]) == ["p2", "x", 2, 1]


def test_sin_columnas_de_equipo():
    c = cotejar(*_dos_fuentes(), PARTIDOS, "expulsiones")
    assert "equipo" not in c.columns
    assert list(c.columns) == [
        "liga", "temporada", "comunes", "solo_a", "solo_b", "iguales", "concordancia", "suma_a", "suma_b"]


def test_una_fila_por_liga_y_temporada_y_solo_la_medida_pedida():
    a, b = _dos_fuentes()
    a = pd.concat([a, _recuentos("uno", ("p4", "z", 1)), _recuentos("uno", ("p1", "x", 9), medida="amarillas")])
    b = pd.concat([b, _recuentos("dos", ("p4", "z", 1))])
    c = cotejar(a, b, PARTIDOS, "expulsiones")
    assert [(f.liga, f.temporada, f.comunes, f.concordancia) for f in c.itertuples()] == [
        ("EN1", 2011, 1, 1.0), ("ES1", 2010, 4, 0.75)]
    # Las sumas son las de los recuentos comunes: dicen qué fuente cuenta más.
    assert (int(c.loc[1, "suma_a"]), int(c.loc[1, "suma_b"])) == (3, 2)


def test_por_debajo_del_umbral():
    a, b = _dos_fuentes()
    assert CONCORDANCIA_MINIMA == 0.97
    assert list(por_debajo(cotejar(a, b, PARTIDOS, "expulsiones"))["liga"]) == ["ES1"]
    assert por_debajo(cotejar(a, a, PARTIDOS, "expulsiones")).empty


def test_un_recuento_de_un_partido_desconocido_detiene_el_cotejo():
    a, b = _dos_fuentes()
    with pytest.raises(ValueError):
        cotejar(a, b, PARTIDOS[PARTIDOS["id_partido"] != "p2"], "expulsiones")


def test_falla_la_liga_y_temporada_en_que_una_fuente_cuenta_un_diez_por_ciento_menos():
    tabla = pd.DataFrame({
        "liga": ["ES1"] * 4, "temporada": [2010, 2011, 2012, 2013],
        "suma_a": [100, 90, 91, 0], "suma_b": [95, 100, 100, 0]})
    assert DIFERENCIA_MAXIMA == 0.10
    assert [round(v, 2) for v in diferencia(tabla)[:3]] == [0.05, 0.1, 0.09]
    falla = fallan(tabla)
    # Con los dos totales a cero no hay nada que comparar: no falla.
    assert list(falla["temporada"]) == [2011]
    assert list(falla["cuenta_menos"]) == ["a"]
    otra = tabla.assign(suma_a=[100, 100, 100, 0], suma_b=[95, 80, 100, 0])
    assert list(fallan(otra)["cuenta_menos"]) == ["b"]


def test_una_fuente_solo_falla_frente_a_otra_de_un_proveedor_distinto():
    # Protocolo v1.4: los eventos y las estadísticas de Sportmonks no son fuentes independientes.
    tabla = pd.DataFrame({
        "fuente_a": ["sportmonks", "sportmonks", "football_data"],
        "fuente_b": ["sportmonks_estadisticas", "transfermarkt_datasets", "sportmonks"]})
    assert list(de_otro_proveedor(tabla)) == [False, True, True]
    with pytest.raises(KeyError):
        de_otro_proveedor(tabla.assign(fuente_b="desconocida"))
