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
