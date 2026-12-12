"""Seudónimos de los árbitros y guardia de las salidas con nombre (plan 5, D4, precisiones 17 y 18).

El seudónimo es `{liga}-{nn}`: el número de orden del código del árbitro entre los de su liga que
entran en el análisis, ordenados por código. Cualquiera puede repetirlo con la sal publicada: no
protege a nadie, y lo único que garantiza es que no depende de ningún resultado.

Las cuatro salidas con nombre de equipo y seudónimo pasan por `escribir`, que se detiene si
encuentra un código de la capa ciega, una clave o un nombre de árbitro, sin repetir en el error lo
que encontró.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from pathlib import Path

import pandas as pd

from arbitraje.ciego import LONGITUD, PREFIJOS

TABLAS: dict[str, tuple[str, ...]] = {
    "colectivo": (
        "id", "fecha", "tipo", "liga", "medida", "repeticion", "periodo", "partidos", "parejas",
        "equipos", "arbitros", "efecto", "p", "p_corregida", "detectable_una", "detectable_diez",
        "veredicto", "robustez", "motivo", "commit", "publicado",
    ),
    "parejas": (
        "tipo", "liga", "medida", "seudonimo", "equipo", "partidos", "temporadas", "veterano",
        "efecto", "efecto_sin_contraer", "p", "p_corregida", "mitad_1", "mitad_2", "replica",
        "destacada", "commit",
    ),
    "robustez": (
        "tipo", "liga", "medida", "seudonimo", "equipo", "repeticion", "partidos", "efecto", "p",
        "p_corregida", "replica", "destacada", "robustez", "commit",
    ),
}
_CODIGO = re.compile(
    rf"(?<![0-9A-Za-z])[{''.join(PREFIJOS.values())}]-[0-9a-f]{{{LONGITUD}}}(?![0-9a-f])"
)


class LlevaIdentidad(Exception):
    """La salida lleva un código, una clave o un nombre de árbitro, o no tiene sus columnas."""


def seudonimos(codigos_por_liga: Mapping[str, Iterable[str]]) -> dict[tuple[str, str], str]:
    """De (liga, código) al seudónimo `{liga}-{nn}`, con dos cifras o tres si la liga pasa de 99."""
    resultado = {}
    for liga, codigos in codigos_por_liga.items():
        ordenados = sorted(set(codigos))
        cifras = 3 if len(ordenados) > 99 else 2
        for numero, codigo in enumerate(ordenados, start=1):
            resultado[(liga, codigo)] = f"{liga}-{numero:0{cifras}d}"
    return resultado


def prohibidos_de(*rutas: Path) -> frozenset[str]:
    """Todas las claves y nombres de árbitro de las tablas de equivalencias dadas."""
    textos: set[str] = set()
    for ruta in rutas:
        tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
        for columna in ("clave", "nombre"):
            if columna in tabla.columns:
                textos |= {v.strip() for v in tabla[columna] if v.strip()}
    return frozenset(textos)


def _texto(tabla: pd.DataFrame | str, tipo: str | None) -> str:
    if isinstance(tabla, str):
        if tipo is not None:
            raise LlevaIdentidad("un texto no lleva tipo de tabla")
        return tabla
    if tipo not in TABLAS:
        raise LlevaIdentidad("una tabla tiene que decir cuál de las tres es")
    if tuple(tabla.columns) != TABLAS[tipo]:
        raise LlevaIdentidad(f"las columnas no son las de la tabla {tipo}")
    return tabla.to_csv(index=False, lineterminator="\n")


def exigir(tabla: pd.DataFrame | str, tipo: str | None, prohibidos: frozenset[str]) -> str:
    """El texto que se escribiría, si no lleva códigos, claves ni nombres de árbitro."""
    texto = _texto(tabla, tipo)
    if _CODIGO.search(texto):
        raise LlevaIdentidad("la salida lleva un código de la capa ciega")
    if any(prohibido in texto for prohibido in prohibidos):
        raise LlevaIdentidad("la salida lleva una clave o un nombre de árbitro")
    return texto


def escribir(
    tabla: pd.DataFrame | str, ruta: Path, tipo: str | None, prohibidos: frozenset[str]
) -> None:
    """Escribe una de las tres tablas (`tipo`) o un texto (`tipo` None), tras `exigir`."""
    ruta.write_text(exigir(tabla, tipo, prohibidos), encoding="utf-8")
