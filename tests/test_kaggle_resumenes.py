"""Resúmenes por liga y temporada de los dos conjuntos de Kaggle con eventos."""

import sqlite3

import pandas as pd

from arbitraje.fuentes import kaggle_esd, kaggle_football_events
from arbitraje.viabilidad import CABECERA_MATRIZ


def _xml(etiqueta, hijos):
    cuerpo = "".join(
        "<value>" + "".join(f"<{k}>{v}</{k}>" for k, v in h.items()) + "</value>" for h in hijos
    )
    return f"<{etiqueta}>{cuerpo}</{etiqueta}>"


def test_resumen_del_european_soccer_database():
    con = sqlite3.connect(":memory:")
    con.executescript(
        """
        CREATE TABLE Country (id INTEGER, name TEXT);
        CREATE TABLE League (id INTEGER, country_id INTEGER, name TEXT);
        CREATE TABLE Match (id INTEGER, league_id INTEGER, season TEXT, goal TEXT, card TEXT);
        INSERT INTO Country VALUES (1,'Spain'),(2,'England'),(3,'Germany'),(4,'Italy'),(5,'France');
        INSERT INTO League VALUES (10,1,'a'),(20,2,'b'),(30,3,'c'),(40,4,'d'),(50,5,'e');
        """
    )
    goles = _xml("goal", [{"comment": "p"}, {"comment": "npm"}, {"comment": "n"},
                          {"comment": "rp"}, {"comment": "p", "del": "1"}])
    tarjetas = _xml("card", [{"card_type": "y"}, {"card_type": "y2"}, {"card_type": "r"},
                             {"comment": "r"}])
    con.execute("INSERT INTO Match VALUES (1, 10, '2008/2009', ?, ?)", (goles, tarjetas))
    con.execute("INSERT INTO Match VALUES (2, 10, '2008/2009', '<goal />', '<card />')")
    con.execute("INSERT INTO Match VALUES (3, 10, '2008/2009', NULL, NULL)")
    r = kaggle_esd.resumen_por_temporada(con)
    fila = r.iloc[0]
    assert (fila["liga"], int(fila["temporada"])) == ("ES1", 2008)
    assert (int(fila["partidos"]), int(fila["esperados"]), int(fila["con_eventos"])) == (3, 380, 2)
    assert (int(fila["goles_penalti"]), int(fila["penaltis_fallados"])) == (1, 1)
    assert int(fila["penaltis_repetidos"]) == 1
    assert (int(fila["rojas"]), int(fila["segundas_amarillas"]), int(fila["amarillas"])) == (2, 1, 1)
    m = kaggle_esd.filas_matriz(r)
    assert ",".join(m.columns) == CABECERA_MATRIZ and set(m["fuente"]) == {"kaggle_esd"}
    assert set(m["medida"]) == {"expulsiones", "penaltis_favor", "penaltis_fallados"}
    assert int(m.iloc[0]["partidos_jugados"]) == 380 and int(m.iloc[0]["partidos_con_dato"]) == 2


def test_resumen_de_football_events():
    ginf = pd.DataFrame(
        [("a", "2012-08-20", "spain", True), ("b", "2013-03-02", "spain", True),
         ("c", "2013-05-02", "spain", False), ("d", "2012-09-01", "portugal", True)],
        columns=["id_odsp", "date", "country", "adv_stats"],
    )
    events = pd.DataFrame(
        [("a", 11, None, 0), ("a", 1, 14, 1), ("a", 1, 3, 1), ("a", 6, None, 0),
         ("b", 11, None, 0), ("b", 1, 14, 0), ("b", 5, None, 0), ("b", 4, None, 0),
         ("d", 1, 14, 1)],
        columns=["id_odsp", "event_type", "location", "is_goal"],
    )
    r = kaggle_football_events.resumen_por_temporada(ginf, events)
    assert len(r) == 1
    fila = r.iloc[0]
    assert (fila["liga"], int(fila["temporada"])) == ("ES1", 2012)
    assert (int(fila["partidos"]), int(fila["con_eventos"])) == (3, 2)
    assert int(fila["penaltis_senalados"]) == 2
    assert (int(fila["goles_penalti"]), int(fila["penaltis_fallados"])) == (1, 1)
    assert (int(fila["rojas"]), int(fila["segundas_amarillas"]), int(fila["amarillas"])) == (1, 1, 1)
    m = kaggle_football_events.filas_matriz(r)
    assert set(m["fuente"]) == {"kaggle_football_events"}
    assert int(m.iloc[0]["partidos_jugados"]) == 380


def test_temporada_por_fecha():
    assert kaggle_football_events.temporada_de("2012-08-20") == 2012
    assert kaggle_football_events.temporada_de("2013-05-02") == 2012
    assert kaggle_football_events.temporada_de("2013-07-01") == 2013
