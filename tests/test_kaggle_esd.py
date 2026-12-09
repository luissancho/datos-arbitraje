"""European Soccer Database (Kaggle): esquema y vocabulario de eventos, sin nombres."""

import sqlite3

import pytest

from arbitraje.fuentes.kaggle_esd import (
    BaseInesperada,
    etiquetas_xml,
    ligas,
    tablas,
    temporada,
    valores_frecuentes,
)

XML_GOL = (
    "<goal><value><comment>n</comment><elapsed>22</elapsed><player1>123</player1>"
    "<team>9</team><type>goal</type><subtype>header</subtype></value>"
    "<value><comment>p</comment><elapsed>70</elapsed><player1>456</player1>"
    "<team>8</team><type>goal</type></value></goal>"
)


@pytest.fixture
def base():
    con = sqlite3.connect(":memory:")
    con.executescript(
        """
        CREATE TABLE Country (id INTEGER, name TEXT);
        CREATE TABLE League (id INTEGER, country_id INTEGER, name TEXT);
        CREATE TABLE Match (id INTEGER, league_id INTEGER, season TEXT, goal TEXT);
        INSERT INTO Country VALUES (1,'Spain'),(2,'England'),(3,'Germany'),(4,'Italy'),
                                   (5,'France'),(6,'Portugal');
        INSERT INTO League VALUES (10,1,'a'),(20,2,'b'),(30,3,'c'),(40,4,'d'),(50,5,'e'),(60,6,'f');
        """
    )
    return con


def test_tablas(base):
    t = tablas(base)
    assert t["Match"] == ["id", "league_id", "season", "goal"]
    assert set(t) == {"Country", "League", "Match"}


def test_ligas(base):
    assert ligas(base) == {10: "ES1", 20: "EN1", 30: "DE1", 40: "IT1", 50: "FR1"}


def test_base_sin_una_liga(base):
    base.execute("DELETE FROM League WHERE id = 40")
    with pytest.raises(BaseInesperada):
        ligas(base)


def test_temporada():
    assert temporada("2008/2009") == 2008


def test_etiquetas_xml():
    assert etiquetas_xml([XML_GOL, None, ""]) == {
        "comment": 2, "elapsed": 2, "player1": 2, "team": 2, "type": 2, "subtype": 1}


def test_valores_frecuentes_omite_las_etiquetas_con_muchos_valores():
    v = valores_frecuentes([XML_GOL, XML_GOL], maximo=2)
    assert v["comment"] == {"n": 2, "p": 2}
    assert v["type"] == {"goal": 4}
    assert "player1" not in v or len(v["player1"]) <= 2
    assert "elapsed" in v
    assert "player1" in valores_frecuentes([XML_GOL], maximo=2)
    assert "comment" not in valores_frecuentes([XML_GOL], maximo=1)
