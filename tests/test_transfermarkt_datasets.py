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


def test_un_gol_tras_el_rechace_de_un_penalti_no_es_un_gol_de_penalti():
    assert clasificar("Goals", ", Penalty rebound, 2. Goal of the Season") is None
    con_asistencia = ", Penalty rebound, 1. Tournament Goal Assist: , Shot on goal, 1. Tournament Assist"
    assert clasificar("Goals", con_asistencia) is None


def test_un_penalti_en_la_asistencia_no_hace_del_gol_un_gol_de_penalti():
    assert clasificar("Goals", ", Header, 4. Goal of the Season Assist: , Penalty: , 1. Assist of the Season") is None
    assert clasificar("Goals", ", Penalty, 4. Goal of the Season Assist: , Penalty: ") == "gol_penalti"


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


# --- Adaptador al esquema común (tarea 9c) ---

from datetime import date

from arbitraje.equipos import EquipoDesconocido
from arbitraje.esquema import COLUMNAS_PARTIDOS, COLUMNAS_RECUENTOS
from arbitraje.fuentes.transfermarkt_datasets import leer, partidos_de, votos

COLUMNAS_GAMES = [
    "game_id", "competition_id", "season", "date", "home_club_id", "away_club_id",
    "home_club_goals", "away_club_goals", "referee",
]
COLUMNAS_EVENTS = ["game_id", "type", "club_id", "description"]
TABLA = pd.DataFrame(
    [("ES-alfa", "ES1", "transfermarkt_datasets", "tm-10"), ("ES-beta", "ES1", "transfermarkt_datasets", "tm-20"),
     ("ES-gama", "ES1", "transfermarkt_datasets", "tm-30")],
    columns=["clave", "liga", "fuente", "nombre"],
)


def _liga():
    games = pd.DataFrame(
        [
            (1, "ES1", 2020, "2020-09-12", 10, 20, 2, 1, "Árbitro Uno"),
            (2, "ES1", 2020, "2020-09-19", 20, 30, 0, 0, " "),
            (3, "ES1", 2019, "2019-09-12", 10, 20, 1, 1, "Otro"),
            (4, "CDR", 2020, "2020-12-01", 10, 30, 3, 0, "Otro"),
        ],
        columns=COLUMNAS_GAMES,
    )
    events = pd.DataFrame(
        [
            (1, "Goals", 10, ", Penalty, 1. Tournament Goal"),
            (1, "Goals", 10, ", Header, 2. Tournament Goal"),
            (1, "Cards", 20, "1. Yellow card , Foul"),
            (1, "Cards", 20, "1. Second yellow , Foul"),
            (1, "Cards", 20, "1. Red card , Serious foul"),
            (1, "Cards", 10, "2. Yellow card , Foul"),
            (1, "Substitutions", 10, ", Tactical"),
            (3, "Cards", 10, "1. Red card , Foul"),
            (4, "Goals", 10, ", Penalty, 1. Tournament Goal"),
        ],
        columns=COLUMNAS_EVENTS,
    )
    return games, events


def _valor(recuentos, equipo, medida, partido="ES1-2020-ES-alfa-ES-beta"):
    fila = recuentos[
        (recuentos["id_partido"] == partido) & (recuentos["equipo"] == equipo) & (recuentos["medida"] == medida)
    ]
    assert len(fila) == 1
    return int(fila["valor"].iloc[0])


def test_partidos_de_usa_el_identificador_del_club_con_prefijo_como_nombre():
    # El prefijo evita que un identificador se confunda con una cifra cualquiera de una tabla.
    games, _ = _liga()
    p = partidos_de(games, "ES1", 2020)
    assert list(p.columns) == [
        "id_fuente", "fecha", "local", "visitante", "goles_local", "goles_visitante", "arbitro"]
    assert p.values.tolist() == [
        [1, date(2020, 9, 12), "tm-10", "tm-20", 2, 1, "Árbitro Uno"],
        [2, date(2020, 9, 19), "tm-20", "tm-30", 0, 0, None],
    ]


def test_leer_da_el_esquema_comun_solo_de_esa_liga_y_temporada():
    partidos, recuentos = leer(*_liga(), "ES1", "ES1", 2020, TABLA)
    assert list(partidos.columns) == list(COLUMNAS_PARTIDOS)
    assert list(recuentos.columns) == list(COLUMNAS_RECUENTOS)
    assert partidos["id_partido"].tolist() == ["ES1-2020-ES-alfa-ES-beta", "ES1-2020-ES-beta-ES-gama"]
    assert set(partidos["estado"]) == {"jugado"} and set(partidos["fuente"]) == {"transfermarkt_datasets"}
    assert partidos["arbitro"].tolist() == ["Árbitro Uno", None]
    assert partidos["fecha"].tolist() == [date(2020, 9, 12), date(2020, 9, 19)]


def test_un_partido_con_eventos_lleva_las_tres_medidas_de_los_dos_equipos_con_sus_ceros():
    _, recuentos = leer(*_liga(), "ES1", "ES1", 2020, TABLA)
    assert _valor(recuentos, "ES-alfa", "goles_penalti") == 1
    assert _valor(recuentos, "ES-beta", "goles_penalti") == 0
    assert _valor(recuentos, "ES-alfa", "expulsiones") == 0
    assert _valor(recuentos, "ES-beta", "expulsiones") == 2  # una roja directa y una doble amarilla
    assert _valor(recuentos, "ES-alfa", "amarillas") == 1
    assert _valor(recuentos, "ES-beta", "amarillas") == 1
    assert set(recuentos["medida"]) == {"goles_penalti", "expulsiones", "amarillas"}


def test_un_partido_sin_eventos_no_lleva_recuentos():
    _, recuentos = leer(*_liga(), "ES1", "ES1", 2020, TABLA)
    assert "ES1-2020-ES-beta-ES-gama" not in set(recuentos["id_partido"])


def test_un_evento_de_un_club_que_no_juega_el_partido_detiene_la_lectura():
    games, events = _liga()
    events.loc[len(events)] = (1, "Cards", 30, "3. Yellow card , Foul")
    with pytest.raises(VolcadoInesperado, match="partido 1"):
        leer(games, events, "ES1", "ES1", 2020, TABLA)


def test_una_tarjeta_sin_clasificar_detiene_la_lectura():
    games, events = _liga()
    events.loc[len(events)] = (1, "Cards", 10, "Algo nuevo")
    with pytest.raises(VolcadoInesperado, match="sin clasificar"):
        leer(games, events, "ES1", "ES1", 2020, TABLA)


def test_un_club_sin_equivalencia_detiene_la_lectura():
    with pytest.raises(EquipoDesconocido):
        leer(*_liga(), "ES1", "ES1", 2020, TABLA[TABLA["nombre"] != "tm-30"])


def test_un_emparejamiento_repetido_detiene_la_lectura_y_dice_cuales():
    games, events = _liga()
    games.loc[len(games)] = (9, "ES1", 2020, "2021-06-01", 10, 20, 0, 0, "Otro")
    with pytest.raises(VolcadoInesperado, match="1 y 9"):
        leer(games, events, "ES1", "ES1", 2020, TABLA)


def test_un_partido_sin_marcador_detiene_la_lectura():
    games, events = _liga()
    games.loc[games["game_id"] == 2, "home_club_goals"] = None
    with pytest.raises(VolcadoInesperado, match="sin marcador"):
        leer(games, events, "ES1", "ES1", 2020, TABLA)


def test_votos_casa_los_clubes_por_resultados_sumando_temporadas():
    games, _ = _liga()
    referencia = pd.DataFrame(
        [
            ("ES1", 2020, date(2020, 9, 13), "ES-alfa", "ES-beta", 2, 1),
            ("ES1", 2020, date(2020, 9, 19), "ES-beta", "ES-gama", 0, 0),
            ("ES1", 2019, date(2019, 9, 12), "ES-alfa", "ES-beta", 1, 1),
        ],
        columns=["liga", "temporada", "fecha", "local", "visitante", "goles_local", "goles_visitante"],
    )
    v = votos(games, "ES1", referencia)
    assert v.values.tolist() == [
        ["tm-10", "ES-alfa", 2, 2], ["tm-20", "ES-beta", 3, 3], ["tm-30", "ES-gama", 1, 1]]
