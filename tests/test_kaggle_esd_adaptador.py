"""European Soccer Database: partidos y recuentos en el esquema común."""

import sqlite3
from datetime import date

import pandas as pd

from arbitraje.fuentes.kaggle_esd import leer, partidos_en_bruto, votos


def _gol(equipo, codigo, borrado=False):
    marca = "<del>1</del>" if borrado else ""
    equipo = f"<team>{equipo}</team>" if equipo else ""
    return f"<value><comment>{codigo}</comment>{equipo}{marca}<type>goal</type></value>"


def _tarjeta(equipo, codigo):
    return f"<value><comment>{codigo}</comment><card_type>{codigo}</card_type><team>{equipo}</team></value>"


def _base():
    con = sqlite3.connect(":memory:")
    con.executescript(
        """
        CREATE TABLE Country (id INTEGER, name TEXT);
        CREATE TABLE League (id INTEGER, country_id INTEGER, name TEXT);
        CREATE TABLE Match (match_api_id INTEGER, league_id INTEGER, season TEXT, date TEXT,
            home_team_api_id INTEGER, away_team_api_id INTEGER, home_team_goal INTEGER,
            away_team_goal INTEGER, goal TEXT, card TEXT);
        INSERT INTO Country VALUES (1,'Spain'),(2,'England'),(3,'Germany'),(4,'Italy'),(5,'France');
        INSERT INTO League VALUES (10,1,'a'),(20,2,'b'),(30,3,'c'),(40,4,'d'),(50,5,'e');
        """
    )
    goles = "<goal>" + _gol(11, "p") + _gol(11, "npm") + _gol(12, "p") + _gol(12, "n") + _gol(12, "p", borrado=True) + _gol(None, "p") + "</goal>"
    tarjetas = "<card>" + _tarjeta(12, "r") + _tarjeta(12, "y2") + _tarjeta(11, "y") + _tarjeta(99, "r") + "</card>"
    con.executemany(
        "INSERT INTO Match VALUES (?,?,?,?,?,?,?,?,?,?)",
        [
            (1, 10, "2010/2011", "2010-09-01 00:00:00", 11, 12, 2, 1, goles, tarjetas),
            (2, 10, "2010/2011", "2010-09-08 00:00:00", 12, 11, 0, 0, None, None),
            (3, 10, "2011/2012", "2011-09-01 00:00:00", 11, 12, 1, 0, "<goal />", "<card />"),
            (4, 20, "2010/2011", "2010-09-01 00:00:00", 21, 22, 1, 1, "<goal />", "<card />"),
        ],
    )
    return con


TABLA = pd.DataFrame(
    [("ES-alfa", "ES1", "kaggle_esd", "esd-11"), ("ES-beta", "ES1", "kaggle_esd", "esd-12")],
    columns=["clave", "liga", "fuente", "nombre"])


def test_partidos_en_bruto_de_una_liga_sin_nombres():
    bruto = partidos_en_bruto(_base(), "ES1")
    assert list(bruto["temporada"]) == [2010, 2010, 2011]
    assert list(bruto["local"]) == ["esd-11", "esd-12", "esd-11"]
    assert bruto.loc[0, "fecha"] == date(2010, 9, 1)


def test_leer_lleva_una_temporada_al_esquema_comun():
    partidos, recuentos = leer(partidos_en_bruto(_base(), "ES1"), "ES1", 2010, TABLA)
    assert list(partidos["id_partido"]) == ["ES1-2010-ES-alfa-ES-beta", "ES1-2010-ES-beta-ES-alfa"]
    assert set(partidos["estado"]) == {"jugado"} and partidos["arbitro"].isna().all()
    # El partido sin eventos no lleva recuentos. Un evento borrado, sin equipo o de otro equipo no cuenta.
    valores = {(r.equipo, r.medida): r.valor for r in recuentos.itertuples()}
    assert set(recuentos["id_partido"]) == {"ES1-2010-ES-alfa-ES-beta"}
    assert valores == {
        ("ES-alfa", "penaltis_favor"): 2, ("ES-alfa", "goles_penalti"): 1, ("ES-alfa", "expulsiones"): 0,
        ("ES-alfa", "amarillas"): 1, ("ES-beta", "penaltis_favor"): 1, ("ES-beta", "goles_penalti"): 1,
        ("ES-beta", "expulsiones"): 2, ("ES-beta", "amarillas"): 0,
    }


def test_votos_por_los_resultados():
    referencia = pd.DataFrame(
        [(2010, date(2010, 9, 1), "ES-alfa", "ES-beta", 2, 1), (2010, date(2010, 9, 8), "ES-beta", "ES-alfa", 0, 0),
         (2011, date(2011, 9, 1), "ES-alfa", "ES-beta", 1, 0)],
        columns=["temporada", "fecha", "local", "visitante", "goles_local", "goles_visitante"])
    v = votos(partidos_en_bruto(_base(), "ES1"), referencia)
    assert [tuple(f) for f in v.itertuples(index=False)] == [("esd-11", "ES-alfa", 3, 3), ("esd-12", "ES-beta", 3, 3)]
