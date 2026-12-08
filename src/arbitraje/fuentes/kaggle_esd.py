"""European Soccer Database (Kaggle, Hugo Mathien): partidos de 2008/09 a 2015/16.

Volcado de terceros, aceptado por Luis el 8 de diciembre de 2026. Es un único
fichero SQLite que descarga Luis con su cuenta y se anota a mano en el
manifiesto. Los eventos de cada partido vienen como XML en columnas de texto.
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Iterable

from arbitraje.manifiesto import RAIZ, ruta_verificada

FUENTE = "kaggle_eventos"
URL = "https://www.kaggle.com/hugomathien/soccer"
FICHERO = "datos/raw/kaggle/european-soccer-database/database.sqlite"
PAISES = {"Spain": "ES1", "England": "EN1", "Germany": "DE1", "Italy": "IT1", "France": "FR1"}
COLUMNAS_XML = ("goal", "card", "foulcommit", "shoton", "shotoff", "cross", "corner", "possession")
# Columnas que no interesan al mirar el esquema: cuotas de apuestas y alineaciones.
RUIDO = re.compile(r"^(?:[A-Z0-9]{2,5}[HDA]|(?:home|away)_player_.*)$")


class BaseInesperada(Exception):
    """La base de datos no tiene la forma esperada."""


def tablas(con: sqlite3.Connection) -> dict[str, list[str]]:
    """Columnas de cada tabla."""
    nombres = [f[0] for f in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    return {n: [c[1] for c in con.execute(f'PRAGMA table_info("{n}")')] for n in sorted(nombres)}


def ligas(con: sqlite3.Connection) -> dict[int, str]:
    """Identificador de liga de la base para cada una de las cinco ligas."""
    filas = con.execute(
        "SELECT League.id, Country.name FROM League JOIN Country ON Country.id = League.country_id"
    ).fetchall()
    halladas = {int(i): PAISES[pais] for i, pais in filas if pais in PAISES}
    if sorted(halladas.values()) != sorted(PAISES.values()):
        raise BaseInesperada(f"ligas halladas: {sorted(halladas.values())}")
    return halladas


def temporada(texto: str) -> int:
    """Año de inicio de una temporada escrita como "2008/2009"."""
    return int(texto.split("/")[0])


def _valores(textos: Iterable[str | None]):
    """Cada elemento `value` de cada XML no vacío."""
    for texto in textos:
        if not texto:
            continue
        yield from ET.fromstring(texto).iter("value")


def etiquetas_xml(textos: Iterable[str | None]) -> dict[str, int]:
    """Cuántas veces aparece cada etiqueta hija en los eventos."""
    cuenta: Counter[str] = Counter()
    for valor in _valores(textos):
        cuenta.update(hijo.tag for hijo in valor)
    return dict(cuenta)


def valores_frecuentes(textos: Iterable[str | None], maximo: int = 15) -> dict[str, dict[str, int]]:
    """Valores de las etiquetas que toman pocos valores distintos, con su recuento.

    Las etiquetas con más de `maximo` valores (identificadores, minutos) se omiten.
    """
    cuentas: dict[str, Counter[str]] = {}
    for valor in _valores(textos):
        for hijo in valor:
            if len(hijo) == 0:
                cuentas.setdefault(hijo.tag, Counter())[hijo.text or ""] += 1
    return {tag: dict(c) for tag, c in cuentas.items() if len(c) <= maximo}


def conectar() -> sqlite3.Connection:
    """Conexión de solo lectura a la base anotada en el manifiesto."""
    ruta = ruta_verificada(FICHERO, raiz=RAIZ)
    return sqlite3.connect(f"file:{ruta}?mode=ro", uri=True)


def _esquema() -> int:
    con = conectar()
    for nombre, columnas in tablas(con).items():
        visibles = [c for c in columnas if not RUIDO.match(c)]
        print(f"{nombre} ({len(columnas)} columnas): {', '.join(visibles)}")
    de_liga = ligas(con)
    marcas = ",".join("?" * len(de_liga))
    print("liga temporada partidos con_goal con_card")
    for liga_id, temp, n, g, c in con.execute(
        f"SELECT league_id, season, COUNT(*), SUM(goal IS NOT NULL AND goal != ''), "
        f"SUM(card IS NOT NULL AND card != '') FROM Match WHERE league_id IN ({marcas}) "
        f"GROUP BY league_id, season ORDER BY league_id, season",
        list(de_liga),
    ):
        print(de_liga[liga_id], temporada(temp), n, g, c)
    for columna in ("goal", "card"):
        textos = [
            f[0]
            for f in con.execute(
                f"SELECT {columna} FROM Match WHERE league_id IN ({marcas})", list(de_liga)
            )
        ]
        print(f"{columna}: etiquetas {etiquetas_xml(textos)}")
        print(f"{columna}: valores {valores_frecuentes(textos)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="European Soccer Database")
    analizador.add_argument("orden", choices=("esquema",))
    analizador.parse_args(argv)
    return _esquema()


if __name__ == "__main__":
    raise SystemExit(main())
