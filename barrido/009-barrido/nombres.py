"""Nombres de club, guardia de salida y «Lo ya visto» (plan 6b, decisión D6 y precisión 18).

Todo el cálculo va con los códigos de la capa ciega. Los nombres salen de
`datos/equivalencias/equipos.csv` con la sal publicada (`arbitraje.desvelado.nombres`), solo al
escribir. Con nombre salen `RESULTADOS-BARRIDO.md`, `celdas.csv` y `robustez.csv`, y ninguna lleva
un código de la capa ciega: lo comprueba la guardia, también en sus mensajes, que no repiten el
código que encuentran.

Una celda toca una cifra ya vista si coinciden la liga, el club, la medida y exactamente las
temporadas: una que solo solapa, no. `ya_visto.csv` lleva la clave del club en las
equivalencias, que es su nombre, no su código cegado.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path

import pandas as pd

from arbitraje import agregados, ciego
from arbitraje.tabla import MEDIDAS

CABECERA_YA_VISTO = ("numero", "liga", "clave_equipo", "medida", "temporadas")
CELDAS = (
    "tipo", "liga", "club", "medida", "ventana", "temporadas", "desde", "hasta", "partidos",
    "comparables", "clubes", "banda", "efecto", "ic_bajo", "ic_alto", "estadistico", "p", "p_clubes",
    "icc", "por_clubes", "p_decide", "m", "p_corregida", "puesto", "minimo", "podia_destacar",
    "veredicto", "motivo", "ya_visto", "fecha", "commit", "publicado",
)  # fmt: skip
ROBUSTEZ = (
    "tipo", "liga", "club", "medida", "ventana", "temporadas", "repeticion", "quedan", "partidos",
    "comparables", "efecto", "p_decide", "p_corregida", "veredicto", "robustez", "motivo", "fecha",
    "commit", "publicado",
)  # fmt: skip
TABLAS: dict[str, tuple[str, ...]] = {"celdas": CELDAS, "robustez": ROBUSTEZ}


class SinNombre(Exception):
    """Algún club no tiene nombre en las equivalencias."""


class YaVistoMal(ValueError):
    """Una fila de `ya_visto.csv` no se puede usar. El mensaje dice su número, nunca un código."""


def nombrar(codigos: pd.Series, nombres: Mapping[str, str]) -> pd.Series:
    """El nombre de cada club. Se detiene si a alguno le falta, sin decir su código."""
    con_nombre = codigos.map(dict(nombres))
    faltan = int(con_nombre.isna().sum())
    if faltan:
        raise SinNombre(f"{faltan} filas con un club sin nombre en las equivalencias")
    return con_nombre


def exigir_sin_codigos(salida: pd.DataFrame | str) -> pd.DataFrame | str:
    """Devuelve la salida si no lleva ningún código de la capa ciega; si lo lleva, se detiene."""
    if isinstance(salida, str):
        if agregados._CODIGO.search(salida):
            raise agregados.NoEsAgregado("el texto lleva un código de la capa ciega")
        return salida
    if agregados._lleva_codigo(salida.columns) or agregados._lleva_codigo(salida.index):
        raise agregados.NoEsAgregado("la cabecera o el índice llevan un código de la capa ciega")
    for columna in salida.columns:
        if agregados._lleva_codigo(salida[columna]):
            raise agregados.NoEsAgregado(f"la columna {columna} lleva un código de la capa ciega")
    return salida


def escribir_tabla(tabla: pd.DataFrame, tipo: str) -> str:
    """El CSV de una tabla con nombre, si tiene las columnas de su tipo y ningún código."""
    if list(tabla.columns) != list(TABLAS[tipo]):
        raise agregados.NoEsAgregado(f"las columnas no son las de {tipo}")
    exigir_sin_codigos(tabla)
    return tabla.to_csv(index=False, lineterminator="\n")


def leer_ya_visto(ruta: Path) -> pd.DataFrame:
    """`ya_visto.csv`, como texto; se detiene si su cabecera no es la fijada."""
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if tuple(tabla.columns) != CABECERA_YA_VISTO:
        raise ValueError(f"la cabecera de {ruta.name} no es {','.join(CABECERA_YA_VISTO)}")
    return tabla


def _temporadas(texto: str) -> tuple[int, int]:
    """«2015-2017» o «2021»: la primera y la última temporada, por el año en que empiezan."""
    partes = texto.split("-")
    desde, hasta = int(partes[0]), int(partes[-1])
    if len(partes) > 2 or hasta < desde:
        raise YaVistoMal(f"temporadas mal escritas en ya_visto.csv: {texto}")
    return desde, hasta


def marcar_ya_visto(celdas: pd.DataFrame, ya_visto: pd.DataFrame, sal: str, claves: Iterable[str]) -> pd.Series:
    """El número de las cifras ya vistas que coinciden con cada celda, o None.

    Coinciden la liga, el club, la medida y exactamente la primera y la última temporada. Si dos
    cifras caen en la misma celda, van las dos, separadas por coma. Toda fila de `ya_visto.csv` es
    una celda de la rejilla (D6): se detiene si su clave no está en las equivalencias (`claves`) o
    si no coincide con ninguna celda, para que una cifra conocida no salga como hallazgo nuevo. Los
    mensajes dicen el número de la fila, nunca un código.
    """
    conocidas = set(claves)
    marcas: dict[tuple, list[str]] = {}
    for fila in ya_visto.itertuples(index=False):
        if fila.medida not in MEDIDAS:
            raise YaVistoMal(f"medida desconocida en ya_visto.csv: {fila.medida}")
        if fila.clave_equipo not in conocidas:
            raise YaVistoMal(f"la fila {fila.numero} de ya_visto.csv lleva una clave de equipo que no está en las equivalencias")
        clave = (fila.liga, ciego.codigo(fila.clave_equipo, "equipo", sal), fila.medida, *_temporadas(fila.temporadas))
        marcas.setdefault(clave, []).append(str(fila.numero))
    columnas = (celdas["liga"], celdas["equipo"], celdas["medida"], celdas["desde"], celdas["hasta"])
    salida, usadas = [], set()
    for liga, equipo, medida, desde, hasta in zip(*columnas, strict=True):
        clave = (liga, equipo, medida, int(desde), int(hasta))
        numeros = marcas.get(clave)
        if numeros:
            usadas.add(clave)
        salida.append(", ".join(numeros) if numeros else None)
    for clave, numeros in marcas.items():
        if clave not in usadas:
            raise YaVistoMal(f"la fila {numeros[0]} de ya_visto.csv no coincide con ninguna celda de la rejilla")
    return pd.Series(salida, index=celdas.index, dtype=object)
