"""Identidad de los equipos: equivalencias entre el nombre de cada fuente y una clave.

La tabla `datos/equivalencias/equipos.csv` dice, para cada fuente y liga, a qué
clave canónica corresponde cada nombre. Un nombre que no esté en la tabla
detiene la ingesta: nunca se crea un equipo nuevo ni se adivina por parecido.
Una clave no se renombra nunca, porque de ella sale el código del ciego; solo
se añaden alias.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from arbitraje.manifiesto import RAIZ

EQUIVALENCIAS = RAIZ / "datos" / "equivalencias" / "equipos.csv"
COLUMNAS = ["clave", "liga", "fuente", "nombre"]


class EquipoDesconocido(Exception):
    """El nombre no tiene equivalencia para esa fuente y esa liga."""


class EquivalenciasInvalidas(Exception):
    """La tabla de equivalencias está mal formada o es ambigua."""


def cargar_equivalencias(ruta: Path = EQUIVALENCIAS) -> pd.DataFrame:
    """Lee la tabla y comprueba que cada nombre lleva a una sola clave."""
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False, encoding="utf-8")
    if list(tabla.columns) != COLUMNAS:
        raise EquivalenciasInvalidas(f"columnas {list(tabla.columns)}; se esperaban {COLUMNAS}")
    if (tabla == "").any().any():
        raise EquivalenciasInvalidas("hay casillas vacías")
    repetidos = tabla[tabla.duplicated(["fuente", "liga", "nombre"], keep=False)]
    if not repetidos.empty:
        raise EquivalenciasInvalidas(
            f"nombres con más de una fila: {sorted(set(repetidos['nombre']))}"
        )
    return tabla


def _indice(tabla: pd.DataFrame, fuente: str, liga: str) -> dict[str, str]:
    filas = tabla[(tabla["fuente"] == fuente) & (tabla["liga"] == liga)]
    return dict(zip(filas["nombre"], filas["clave"], strict=True))


def clave_de(nombre: str, fuente: str, liga: str, tabla: pd.DataFrame) -> str:
    """Clave canónica de un nombre. Solo se ignoran los espacios de alrededor."""
    indice = _indice(tabla, fuente, liga)
    limpio = nombre.strip()
    if limpio not in indice:
        raise EquipoDesconocido(f"{fuente} / {liga}: {limpio!r}")
    return indice[limpio]


def pendientes(nombres: Iterable[str], fuente: str, liga: str, tabla: pd.DataFrame) -> list[str]:
    """Nombres, sin repetir y ordenados, que todavía no tienen equivalencia."""
    indice = _indice(tabla, fuente, liga)
    return sorted({n.strip() for n in nombres} - set(indice))
