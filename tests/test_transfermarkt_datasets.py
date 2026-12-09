"""Volcado abierto de Transfermarkt: qué se descarga y qué trae, sin nombres."""

import gzip

from arbitraje.fuentes.transfermarkt_datasets import (
    BRUTO,
    columnas,
    objetivos,
    tipos_de_evento,
)


def _gz(tmp_path, nombre, texto):
    ruta = tmp_path / nombre
    with gzip.open(ruta, "wt", encoding="utf-8") as f:
        f.write(texto)
    return ruta


def test_objetivos():
    base = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"
    assert objetivos() == [
        (f"{base}/competitions.csv.gz", BRUTO / "competitions.csv.gz"),
        (f"{base}/games.csv.gz", BRUTO / "games.csv.gz"),
        (f"{base}/game_events.csv.gz", BRUTO / "game_events.csv.gz"),
    ]


def test_columnas(tmp_path):
    ruta = _gz(tmp_path, "games.csv.gz", "game_id,season,referee\n1,2012,X\n")
    assert columnas(ruta) == ["game_id", "season", "referee"]


def test_tipos_de_evento(tmp_path):
    ruta = _gz(
        tmp_path,
        "game_events.csv.gz",
        "game_id,type,description\n1,Goals,a\n1,Cards,b\n2,Goals,c\n",
    )
    assert tipos_de_evento(ruta) == {"Goals": 2, "Cards": 1}


import pandas as pd
import pytest

from arbitraje.fuentes.transfermarkt_datasets import (
    VolcadoInesperado,
    clasificar,
    filas_matriz,
    ligas_del_volcado,
    resumen_por_temporada,
)
from arbitraje.viabilidad import CABECERA_MATRIZ

COMPETICIONES = pd.DataFrame(
    [
        ("ES1", "laliga", "first_tier", "domestic_league", "Spain"),
        ("GB1", "premier-league", "first_tier", "domestic_league", "England"),
        ("L1", "bundesliga", "first_tier", "domestic_league", "Germany"),
        ("IT1", "serie-a", "first_tier", "domestic_league", "Italy"),
        ("FR1", "ligue-1", "first_tier", "domestic_league", "France"),
        ("CDR", "copa-del-rey", "domestic_cup", "domestic_cup", "Spain"),
        ("PO1", "liga-portugal", "first_tier", "domestic_league", "Portugal"),
    ],
    columns=["competition_id", "name", "sub_type", "type", "country_name"],
)


def test_ligas_del_volcado():
    assert ligas_del_volcado(COMPETICIONES) == {
        "ES1": "ES1", "GB1": "EN1", "L1": "DE1", "IT1": "IT1", "FR1": "FR1"}


def test_volcado_sin_una_de_las_cinco_ligas():
    with pytest.raises(VolcadoInesperado):
        ligas_del_volcado(COMPETICIONES[COMPETICIONES["country_name"] != "Italy"])


def test_clasificar():
    assert clasificar("Goals", ", Penalty, 3. Tournament Goal") == "gol_penalti"
    assert clasificar("Goals", ", Header, 1. Tournament Goal") is None
    assert clasificar("Cards", "1. Yellow card , Foul") == "amarilla"
    assert clasificar("Cards", "1. Second yellow , Foul") == "segunda_amarilla"
    assert clasificar("Cards", "1. Red card , Serious foul") == "roja"
    assert clasificar("Goals", "Missed penalty") == "penalti_fallado"
    assert clasificar("Shootout", "Penalty scored") is None
    assert clasificar("Cards", None) is None


def _datos():
    games = pd.DataFrame(
        [
            (1, "ES1", 2012, "Árbitro Uno"), (2, "ES1", 2012, None), (3, "ES1", 2012, " "),
            (4, "GB1", 2012, "Otro"), (5, "CDR", 2012, "Otro"), (6, "ES1", 1999, "Otro"),
        ],
        columns=["game_id", "competition_id", "season", "referee"],
    )
    events = pd.DataFrame(
        [
            (1, "Goals", ", Penalty, 1. Tournament Goal"), (1, "Cards", "1. Red card , Foul"),
            (1, "Cards", "1. Yellow card , Foul"), (2, "Cards", "2. Second yellow , Foul"),
            (4, "Substitutions", ", Tactical"), (5, "Goals", ", Penalty, 1. Tournament Goal"),
        ],
        columns=["game_id", "type", "description"],
    )
    return games, events


def test_resumen_por_temporada():
    r = resumen_por_temporada(*_datos(), COMPETICIONES)
    assert list(zip(r["liga"], r["temporada"], strict=True)) == [("EN1", 2012), ("ES1", 2012)]
    es = r[r["liga"] == "ES1"].iloc[0]
    assert (int(es["partidos"]), int(es["esperados"]), int(es["con_arbitro"])) == (3, 380, 1)
    assert int(es["con_eventos"]) == 2
    assert (int(es["goles_penalti"]), int(es["penaltis_fallados"])) == (1, 0)
    assert (int(es["rojas"]), int(es["segundas_amarillas"]), int(es["amarillas"])) == (1, 1, 1)
    assert int(es["sin_clasificar"]) == 0
    en = r[r["liga"] == "EN1"].iloc[0]
    assert (int(en["partidos"]), int(en["con_eventos"]), int(en["goles_penalti"])) == (1, 1, 0)


def test_filas_matriz_del_volcado():
    m = filas_matriz(resumen_por_temporada(*_datos(), COMPETICIONES))
    assert ",".join(m.columns) == CABECERA_MATRIZ
    assert set(m["fuente"]) == {"transfermarkt_datasets"}
    assert set(m["medida"]) == {"arbitro", "expulsiones", "penaltis_favor", "penaltis_fallados"}
    fila = m[(m["liga"] == "ES1") & (m["medida"] == "arbitro")].iloc[0]
    assert (int(fila["partidos_jugados"]), int(fila["partidos_con_dato"])) == (380, 1)
    eventos = m[(m["liga"] == "ES1") & (m["medida"] == "expulsiones")].iloc[0]
    assert int(eventos["partidos_con_dato"]) == 2 and bool(eventos["apta"]) is False
    fallados = m[(m["liga"] == "ES1") & (m["medida"] == "penaltis_fallados")].iloc[0]
    assert int(fallados["partidos_con_dato"]) == 0
    assert "Árbitro" not in m.to_csv()


def test_penaltis_marcados_por_fecha_y_lado():
    import pandas as pd

    from arbitraje.fuentes.transfermarkt_datasets import penaltis_por_fecha

    games = pd.DataFrame(
        [(1, "GB1", 2020, "2021-01-01", 10, 20), (2, "GB1", 2020, "2021-01-01", 30, 40),
         (3, "GB1", 2020, "2021-01-02", 20, 10), (4, "GB1", 2019, "2020-01-01", 10, 20),
         (5, "ES1", 2020, "2021-01-01", 50, 60)],
        columns=["game_id", "competition_id", "season", "date", "home_club_id", "away_club_id"])
    events = pd.DataFrame(
        [(1, "Goals", 10, ", Penalty, 1. Tournament Goal"), (1, "Goals", 20, ", Penalty, 2. Goal"),
         (1, "Goals", 10, ", Header"), (2, "Cards", 30, "1. Yellow card"),
         (3, "Goals", 10, ", Penalty"), (4, "Goals", 10, ", Penalty"), (5, "Goals", 50, ", Penalty")],
        columns=["game_id", "type", "club_id", "description"])
    r = penaltis_por_fecha(games, events, "GB1", 2020)
    assert list(r.columns) == ["fecha", "partidos", "goles_penalti_local", "goles_penalti_visitante"]
    assert r.values.tolist() == [["2021-01-01", 2, 1, 1], ["2021-01-02", 1, 0, 1]]
