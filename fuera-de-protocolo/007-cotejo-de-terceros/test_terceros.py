"""Los recuentos del cotejo de terceros, con tablas hechas a mano (plan 4b)."""

from datetime import date

import pandas as pd
import pytest
import terceros
from terceros import Recuento, Ventana


def partidos(*filas):
    columnas = ["id_partido", "liga", "temporada", "fecha", "local", "visitante", "estado"]
    return pd.DataFrame(filas, columns=columnas)


def recuentos(*filas):
    return pd.DataFrame(filas, columns=["id_partido", "equipo", "medida", "valor", "fuente"])


P = partidos(
    ("p1", "ES1", 2015, date(2015, 8, 22), "A", "B", "jugado"),
    ("p2", "ES1", 2015, date(2015, 8, 29), "C", "A", "jugado"),
    ("p3", "ES1", 2016, date(2016, 8, 20), "A", "C", "jugado"),
    ("p4", "ES1", 2016, date(2016, 8, 27), "B", "A", "despachos"),
    ("p5", "EN1", 2015, date(2015, 8, 22), "A", "B", "jugado"),
)
R = recuentos(
    ("p1", "A", "penaltis_favor", 2, "f"), ("p1", "B", "penaltis_favor", 0, "f"),
    ("p2", "C", "penaltis_favor", 1, "f"), ("p2", "A", "penaltis_favor", 0, "f"),
    ("p3", "A", "penaltis_favor", 1, "f"), ("p3", "C", "penaltis_favor", 3, "f"),
    ("p5", "A", "penaltis_favor", 9, "f"), ("p5", "B", "penaltis_favor", 9, "f"),
    ("p1", "A", "expulsiones", 0, "g"), ("p1", "B", "expulsiones", 1, "g"),
)
V = Ventana(2015, 2016)


def test_a_favor_y_en_contra_salen_de_cada_partido():
    assert terceros.recuento(P, R, "ES1", V, "A", "penaltis_favor") == Recuento(3, 3, 3)
    assert terceros.recuento(P, R, "ES1", V, "A", "penaltis_contra") == Recuento(4, 3, 3)


def test_un_partido_sin_dato_deja_la_celda_sin_cifra():
    assert terceros.recuento(P, R, "ES1", V, "A", "expulsiones_rival") == Recuento(None, 3, 1)


def test_el_corte_es_inclusivo_y_solo_toca_a_la_ultima_temporada():
    hasta_el_dia = Ventana(2015, 2016, date(2016, 8, 20))
    assert terceros.recuento(P, R, "ES1", hasta_el_dia, "A", "penaltis_favor") == Recuento(3, 3, 3)
    la_vispera = Ventana(2015, 2016, date(2016, 8, 19))
    assert terceros.recuento(P, R, "ES1", la_vispera, "A", "penaltis_favor") == Recuento(2, 2, 2)
    con_hora = P.assign(fecha=pd.to_datetime(P["fecha"]))
    assert terceros.recuento(con_hora, R, "ES1", hasta_el_dia, "A", "penaltis_favor").partidos == 3


def test_una_fila_repetida_detiene():
    doble = pd.concat([R, recuentos(("p1", "A", "penaltis_favor", 2, "otra"))])
    with pytest.raises(terceros.DatoRepetido):
        terceros.recuento(P, doble, "ES1", V, "A", "penaltis_favor")


def test_un_club_que_no_jugo_en_la_ventana_no_tiene_partidos():
    assert terceros.recuento(P, R, "ES1", Ventana(2019, 2020), "A", "penaltis_favor") == Recuento(0, 0, 0)


def test_los_partidos_del_club_van_por_fecha_y_con_su_rival():
    suyos = terceros.del_club(P, "ES1", V, "A")
    assert list(suyos.columns) == ["id_partido", "temporada", "fecha", "equipo", "rival"]
    assert suyos["id_partido"].tolist() == ["p1", "p2", "p3"]
    assert suyos["rival"].tolist() == ["B", "C", "C"]


def test_total_de_liga():
    assert terceros.total_de_liga(P, R, "ES1", V) == Recuento(7, 3, 3)
