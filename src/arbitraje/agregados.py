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
# Un código, también pegado a un guion bajo o a comillas: no lo precede una letra ni una cifra y
# no lo sigue otra cifra hexadecimal. Con `\b` se colaba «club_E-0123456789_x».
_CODIGO = re.compile(
    rf"(?<![0-9A-Za-z])[{''.join(PREFIJOS.values())}]-[0-9a-f]{{{LONGITUD}}}(?![0-9a-f])"
)


class NoEsAgregado(Exception):
    """La tabla o el texto llevan filas por equipo, árbitro o partido."""


def _lleva_codigo(valores: pd.Index | pd.Series) -> bool:
    """Si algún valor lleva un código. Lo que no es texto (listas, tuplas, diccionarios) se mira
    por su representación; los números no pueden llevarlo."""
    if pd.api.types.is_numeric_dtype(valores.dtype):
        return False
    return any(_CODIGO.search(v if isinstance(v, str) else str(v)) for v in valores)


def _nombres_de_la_cabecera(columnas: pd.Index) -> set[str]:
    """Las etiquetas de todos los niveles de la cabecera y los nombres de esos niveles."""
    etiquetas = {str(nombre) for nombre in columnas.names if nombre is not None}
    for columna in columnas:
        etiquetas |= {str(parte) for parte in (columna if isinstance(columna, tuple) else (columna,))}
    return etiquetas


def exigir_agregado(tabla: pd.DataFrame) -> pd.DataFrame:
    """Devuelve la tabla si no lleva columnas vetadas ni valores con forma de código."""
    vetadas = sorted(COLUMNAS_VETADAS & _nombres_de_la_cabecera(tabla.columns))
    if vetadas:
        raise NoEsAgregado(f"columnas por equipo, árbitro o partido: {', '.join(vetadas)}")
    if _lleva_codigo(tabla.index) or _lleva_codigo(tabla.columns):
        raise NoEsAgregado("el índice o la cabecera llevan códigos")
    for posicion, columna in enumerate(tabla.columns):
        if _lleva_codigo(tabla.iloc[:, posicion]):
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
