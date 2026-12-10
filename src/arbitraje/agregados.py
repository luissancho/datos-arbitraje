"""Guardia de salida de la fase 3: al terminal y a los ficheros versionados solo llegan agregados.

Hasta el desvelado no se muestra nada por equipo, árbitro o partido, tampoco con código: un club
muy dominante se reconoce por sus cifras (protocolo, sección 10; plan 3, precisión 7).
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from arbitraje.ciego import LONGITUD, PREFIJOS

COLUMNAS_VETADAS = frozenset({"equipo", "rival", "club", "local", "visitante", "arbitro", "id_partido"})
_CODIGO = re.compile(rf"\b[{''.join(PREFIJOS.values())}]-[0-9a-f]{{{LONGITUD}}}\b")


class NoEsAgregado(Exception):
    """La tabla o el texto llevan filas por equipo, árbitro o partido."""


def _lleva_codigo(valores: pd.Index | pd.Series) -> bool:
    return any(_CODIGO.search(v) for v in valores if isinstance(v, str))


def exigir_agregado(tabla: pd.DataFrame) -> pd.DataFrame:
    """Devuelve la tabla si no lleva columnas vetadas ni valores con forma de código."""
    vetadas = sorted(COLUMNAS_VETADAS & {str(c) for c in tabla.columns})
    if vetadas:
        raise NoEsAgregado(f"columnas por equipo, árbitro o partido: {', '.join(vetadas)}")
    if _lleva_codigo(tabla.index) or _lleva_codigo(tabla.columns):
        raise NoEsAgregado("el índice o la cabecera llevan códigos")
    for columna in tabla.columns:
        if _lleva_codigo(tabla[columna]):
            raise NoEsAgregado(f"la columna {columna} lleva códigos")
    return tabla


def escribir(tabla: pd.DataFrame, ruta: Path) -> None:
    """Escribe un agregado como CSV."""
    exigir_agregado(tabla).to_csv(ruta, index=False, lineterminator="\n")


def imprimir(tabla: pd.DataFrame) -> None:
    """Muestra un agregado en el terminal."""
    print(exigir_agregado(tabla).to_string(index=False))


def decir(texto: str) -> None:
    """Muestra un mensaje en el terminal, si no lleva códigos."""
    if _CODIGO.search(texto):
        raise NoEsAgregado("el mensaje lleva códigos")
    print(texto)
