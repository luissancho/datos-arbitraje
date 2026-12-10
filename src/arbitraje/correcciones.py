"""Datos metidos a mano a partir de un documento primario.

Dos motivos, y ninguno más: dos fuentes discrepan en un partido, o un partido
jugado falta en la fuente principal. Cada fila lleva el documento del que sale el
dato y la fecha en que se consultó. Un partido que faltaba lleva sus cuatro datos
de penaltis, también los ceros: un cero es un dato.

Hoy solo se aplican los penaltis de un partido que faltaba en Sportmonks (`SE_APLICAN`).
Cualquier otra fila se rechaza al validar, hasta que un adaptador la aplique.

Aparte va la lista de partidos resueltos en los despachos que la fuente da por jugados
(`datos/despachos.csv`): cada uno con el documento que lo acredita y la fecha en que se
consultó. Solo la lee el adaptador de Sportmonks (`APLICAN_DESPACHOS`).

Los partidos se identifican por el identificador de la fuente y el lado (local o
visitante), sin nombres de equipo.
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from arbitraje.manifiesto import FUENTES, RAIZ, fuente_autorizada

CORRECCIONES = RAIZ / "datos" / "correcciones.csv"
COLUMNAS = (
    "fuente",
    "id_partido_fuente",
    "lado",
    "medida",
    "valor",
    "motivo",
    "documento",
    "fecha_consulta",
    "nota",
)
LADOS = ("local", "visitante")
MEDIDAS_PENALTIS = ("goles_penalti", "penaltis_fallados")
MEDIDAS = (*MEDIDAS_PENALTIS, "rojas", "segundas_amarillas")
FALTA, DISCREPANCIA = "falta en la fuente", "discrepancia entre fuentes"
MOTIVOS = (FALTA, DISCREPANCIA)
# Lo único que un adaptador aplica hoy: los penaltis de un partido que faltaba en Sportmonks
# (`sportmonks._a_mano`). Una corrección admitida y sin aplicar no cambiaría nada sin avisar.
SE_APLICAN = {"sportmonks": MEDIDAS_PENALTIS}

DESPACHOS = RAIZ / "datos" / "despachos.csv"
COLUMNAS_DESPACHOS = ("fuente", "id_partido_fuente", "documento", "fecha_consulta", "nota")
# Las fuentes cuyo adaptador lee la lista de despachos (`sportmonks.leer`).
APLICAN_DESPACHOS = ("sportmonks",)


class CorreccionInvalida(Exception):
    """Una fila de correcciones está mal formada, repetida o deja un partido a medias."""


def _validar_documento(fila: dict[str, str], donde: str) -> None:
    if not fila["documento"].startswith("https://"):
        raise CorreccionInvalida(f"{donde}: el documento tiene que ser una dirección https")
    try:
        date.fromisoformat(fila["fecha_consulta"])
    except ValueError as error:
        raise CorreccionInvalida(f"{donde}: fecha de consulta mal escrita") from error


def _validar_fila(fila: dict[str, str], fuentes: Path) -> None:
    donde = f"{fila.get('fuente')} {fila.get('id_partido_fuente')}"
    if not fuente_autorizada(fila["fuente"], fuentes=fuentes):
        raise CorreccionInvalida(f"{donde}: fuente sin veredicto favorable")
    if not fila["id_partido_fuente"].strip():
        raise CorreccionInvalida(f"{donde}: falta el identificador del partido")
    if fila["lado"] not in LADOS:
        raise CorreccionInvalida(f"{donde}: lado desconocido: {fila['lado']}")
    if fila["medida"] not in MEDIDAS:
        raise CorreccionInvalida(f"{donde}: medida desconocida: {fila['medida']}")
    if not fila["valor"].isdigit():
        raise CorreccionInvalida(f"{donde}: el valor no es un entero no negativo: {fila['valor']}")
    if fila["motivo"] not in MOTIVOS:
        raise CorreccionInvalida(f"{donde}: motivo desconocido: {fila['motivo']}")
    _validar_documento(fila, donde)
    if fila["motivo"] != FALTA or fila["medida"] not in SE_APLICAN.get(fila["fuente"], ()):
        raise CorreccionInvalida(
            f"{donde}: ningún adaptador aplica una corrección de {fila['medida']} por {fila['motivo']}"
        )


def validar(filas: list[dict[str, str]], fuentes: Path = FUENTES) -> None:
    """Lanza `CorreccionInvalida` ante la primera fila o el primer partido que no valga."""
    vistas: set[tuple[str, str, str, str]] = set()
    penaltis: dict[tuple[str, str], set[tuple[str, str]]] = {}
    for fila in filas:
        _validar_fila(fila, fuentes)
        clave = (fila["fuente"], fila["id_partido_fuente"], fila["lado"], fila["medida"])
        if clave in vistas:
            raise CorreccionInvalida(f"fila repetida: {' '.join(clave)}")
        vistas.add(clave)
        if fila["motivo"] == FALTA:
            datos = penaltis.setdefault(clave[:2], set())
            if fila["medida"] in MEDIDAS_PENALTIS:
                datos.add(clave[2:])
    for partido, datos in penaltis.items():
        if len(datos) != len(LADOS) * len(MEDIDAS_PENALTIS):
            raise CorreccionInvalida(f"partido incompleto: {' '.join(partido)}")


def cargar(ruta: Path = CORRECCIONES, fuentes: Path = FUENTES) -> list[dict[str, str]]:
    """Filas de `datos/correcciones.csv`, ya validadas."""
    with ruta.open(encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    validar(filas, fuentes)
    return filas


def partidos_completados(filas: list[dict[str, str]], fuente: str) -> set[str]:
    """Identificadores de los partidos de una fuente completados a mano porque faltaban."""
    return {f["id_partido_fuente"] for f in filas if f["fuente"] == fuente and f["motivo"] == FALTA}


def validar_despachos(filas: list[dict[str, str]], fuentes: Path = FUENTES) -> None:
    """Lanza `CorreccionInvalida` ante la primera fila de la lista de despachos que no valga."""
    vistos: set[tuple[str, str]] = set()
    for fila in filas:
        donde = f"{fila.get('fuente')} {fila.get('id_partido_fuente')}"
        if not fuente_autorizada(fila["fuente"], fuentes=fuentes):
            raise CorreccionInvalida(f"{donde}: fuente sin veredicto favorable")
        if fila["fuente"] not in APLICAN_DESPACHOS:
            raise CorreccionInvalida(f"{donde}: ningún adaptador aplica la lista de despachos a esa fuente")
        if not fila["id_partido_fuente"].isdigit():
            raise CorreccionInvalida(f"{donde}: el identificador del partido no es un número")
        _validar_documento(fila, donde)
        if (fila["fuente"], fila["id_partido_fuente"]) in vistos:
            raise CorreccionInvalida(f"partido repetido: {donde}")
        vistos.add((fila["fuente"], fila["id_partido_fuente"]))


def cargar_despachos(ruta: Path = DESPACHOS, fuentes: Path = FUENTES) -> list[dict[str, str]]:
    """Filas de `datos/despachos.csv`, ya validadas."""
    with ruta.open(encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    validar_despachos(filas, fuentes)
    return filas


def resueltos_en_despachos(filas, fuente: str) -> set[int]:
    """Identificadores de los partidos de una fuente que la lista da por resueltos en los despachos."""
    return {int(f["id_partido_fuente"]) for f in filas if f["fuente"] == fuente}
