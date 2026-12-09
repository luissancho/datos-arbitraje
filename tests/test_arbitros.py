"""Identidad de los árbitros: se casan por los partidos que dirigieron, no por el nombre."""

import pandas as pd

from arbitraje.arbitros import casar_por_partidos, situaciones


def _tabla(filas):
    return pd.DataFrame(filas, columns=["id_partido", "arbitro"])


def test_cada_partido_con_arbitro_en_las_dos_tablas_da_un_voto():
    fuente = _tabla([("p1", "A. Uno"), ("p2", "A. Uno"), ("p3", "B. Dos"), ("p4", "A. Uno"), ("p5", None)])
    referencia = _tabla([("p1", "ES-uno"), ("p2", "ES-uno"), ("p3", "ES-dos"), ("p5", "ES-dos"), ("p9", "ES-uno")])
    votos = casar_por_partidos(fuente, referencia)
    assert list(votos.columns) == ["nombre", "clave", "votos", "partidos"]
    # p4 no está en la referencia y p5 no trae árbitro en la fuente: no votan.
    assert votos.values.tolist() == [["A. Uno", "ES-uno", 2, 3], ["B. Dos", "ES-dos", 1, 1]]


def test_un_nombre_que_la_referencia_reparte_entre_dos_claves_da_dos_filas():
    fuente = _tabla([("p1", "X"), ("p2", "X"), ("p3", "X")])
    referencia = _tabla([("p1", "ES-uno"), ("p2", "ES-uno"), ("p3", "ES-dos")])
    assert casar_por_partidos(fuente, referencia).values.tolist() == [
        ["X", "ES-uno", 2, 3], ["X", "ES-dos", 1, 3]]


def test_situaciones_separa_seguros_escasos_y_repartidos():
    votos = pd.DataFrame(
        [
            ("Seguro", "k1", 19, 20), ("Seguro", "k2", 1, 20),
            ("Escaso", "k3", 4, 4),
            ("Repartido", "k4", 12, 20), ("Repartido", "k5", 8, 20),
        ],
        columns=["nombre", "clave", "votos", "partidos"],
    )
    s = situaciones(votos)
    assert dict(zip(s["nombre"], s["situacion"], strict=True)) == {
        "Seguro": "seguro", "Escaso": "escaso", "Repartido": "repartido"}
    assert dict(zip(s["nombre"], s["clave"], strict=True)) == {
        "Seguro": "k1", "Escaso": "k3", "Repartido": "k4"}
