"""Identidad de los equipos: equivalencias entre el nombre de cada fuente y una clave.

La tabla `datos/equivalencias/equipos.csv` dice, para cada fuente y liga, a qué
clave canónica corresponde cada nombre. Un nombre que no esté en la tabla
detiene la ingesta: nunca se crea un equipo nuevo ni se adivina por parecido.
Una clave no se renombra nunca, porque de ella sale el código del ciego; solo
se añaden alias.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from arbitraje.manifiesto import RAIZ

EQUIVALENCIAS = RAIZ / "datos" / "equivalencias" / "equipos.csv"
COLUMNAS = ["clave", "liga", "fuente", "nombre"]
# Una equivalencia se propone sola si su clave reúne esta parte de los votos del nombre,
# con este mínimo de votos. Lo demás se decide a mano.
UMBRAL_VOTOS = 0.9
VOTOS_MINIMOS = 10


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


def casar_por_resultados(de_la_fuente: pd.DataFrame, de_referencia: pd.DataFrame) -> pd.DataFrame:
    """Casa los nombres de una fuente con las claves de otra por los resultados de los partidos.

    Las dos tablas son de una misma liga y temporada y traen `fecha`, `local`, `visitante`,
    `goles_local` y `goles_visitante`; la de la fuente con nombres y la de referencia con
    claves. Un partido de la fuente vota si la referencia tiene exactamente un partido con su
    marcador en su fecha o a un día de distancia, y ningún otro partido de la fuente reclama ese
    mismo partido: su local vota por la clave del local y su visitante por la del visitante. No
    se mira ningún parecido entre nombres.
    """
    referencia = list(de_referencia.itertuples(index=False))
    por_marcador: dict[tuple[int, int], list[int]] = {}
    for i, r in enumerate(referencia):
        por_marcador.setdefault((int(r.goles_local), int(r.goles_visitante)), []).append(i)
    jugados: dict[str, int] = {}
    reclamos: list[tuple[str, str, int]] = []
    for f in de_la_fuente.itertuples(index=False):
        for nombre in (f.local, f.visitante):
            jugados[nombre] = jugados.get(nombre, 0) + 1
        candidatos = [
            i
            for i in por_marcador.get((int(f.goles_local), int(f.goles_visitante)), [])
            if abs((referencia[i].fecha - f.fecha).days) <= 1
        ]
        if len(candidatos) == 1:
            reclamos.append((f.local, f.visitante, candidatos[0]))
    veces = Counter(i for _, _, i in reclamos)
    votos: dict[tuple[str, str], int] = {}
    for local, visitante, i in reclamos:
        if veces[i] != 1:
            continue
        for nombre, clave in ((local, referencia[i].local), (visitante, referencia[i].visitante)):
            votos[(nombre, clave)] = votos.get((nombre, clave), 0) + 1
    filas = [(nombre, clave, n, jugados[nombre]) for (nombre, clave), n in votos.items()]
    filas.sort(key=lambda fila: (fila[0], -fila[2], fila[1]))
    return pd.DataFrame(filas, columns=["nombre", "clave", "votos", "partidos"])


def propuestas(votos: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separa las equivalencias que se proponen solas de las que hay que decidir a mano.

    `votos` trae `nombre`, `clave`, `votos` y `partidos`, ya sumados para toda la liga.
    """
    totales = votos.groupby("nombre")["votos"].transform("sum")
    primera = votos["votos"] == votos.groupby("nombre")["votos"].transform("max")
    segura = primera & (votos["votos"] >= VOTOS_MINIMOS) & (votos["votos"] / totales >= UMBRAL_VOTOS)
    seguras = votos[segura].reset_index(drop=True)
    dudosas = votos[~votos["nombre"].isin(seguras["nombre"])].reset_index(drop=True)
    return seguras, dudosas
