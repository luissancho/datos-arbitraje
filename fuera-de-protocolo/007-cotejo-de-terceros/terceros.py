"""Cotejo de cifras de terceros con nuestros recuentos (plan 4b, fuera de protocolo).

Recuentos en bruto por club y ventana, sin modelo, sin comparables y sin valor p: no es un
contraste. Lo que aquí se fija (ventanas, magnitudes, regla de coincidencia y texto) se fijó
antes de leer ningún dato.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class Ventana:
    """Temporadas de `desde` a `hasta`, por su año de inicio; de la última, hasta `corte` incluido."""

    desde: int
    hasta: int
    corte: date | None = None


VENTANAS: dict[str, Ventana] = {
    "2013_2019_hasta_2020_02_03": Ventana(2013, 2019, date(2020, 2, 3)),
    "2015_2017": Ventana(2015, 2017),
    "2018_2020": Ventana(2018, 2020),
    "2016_2025": Ventana(2016, 2025),
}

# De cada magnitud, la medida del esquema común y de quién es la fila: del club o de su rival.
MAGNITUDES: dict[str, tuple[str, str]] = {
    "expulsiones_propias": ("expulsiones", "equipo"),
    "expulsiones_rival": ("expulsiones", "rival"),
    "penaltis_favor": ("penaltis_favor", "equipo"),
    "penaltis_contra": ("penaltis_favor", "rival"),
}
DE_LIGA = "penaltis_liga"
RACHA = "racha_sin_penalti_en_contra"
APROXIMADOS = frozenset({"video2"})

OBJETIVOS = [
    "objetivo", "tercero", "url", "ventana", "liga", "clave", "etiqueta", "magnitud",
    "cifra", "partidos_esperados", "ya_visto",
]
ENTEROS = ["cifra", "partidos_esperados", "ya_visto"]
CELDA = ["objetivo", "liga", "clave", "magnitud", "ventana"]


class ObjetivoInvalido(Exception):
    """El fichero de cifras de terceros no se puede cotejar tal como está escrito."""


def _entero(valor: str) -> object:
    return pd.NA if valor == "" else int(valor)


def cargar_objetivos(ruta: Path, claves: set[str]) -> pd.DataFrame:
    """Las cifras de terceros, una fila por celda; se detiene si alguna está mal escrita."""
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if list(tabla.columns) != OBJETIVOS:
        raise ObjetivoInvalido(f"las columnas no son {', '.join(OBJETIVOS)}")
    for columna in ENTEROS:
        try:
            tabla[columna] = tabla[columna].map(_entero).astype("Int64")
        except ValueError as error:
            raise ObjetivoInvalido(f"{columna} lleva algo que no es un entero: {error}") from error
    repetidas = tabla[tabla.duplicated(CELDA, keep=False)]
    if not repetidas.empty:
        raise ObjetivoInvalido(f"celdas repetidas: {repetidas[CELDA].drop_duplicates().values.tolist()}")
    fallos = []
    for fila in tabla.itertuples(index=False):
        donde = f"{fila.objetivo}, {fila.etiqueta}, {fila.magnitud}"
        if fila.ventana not in VENTANAS:
            fallos.append(f"{donde}: la ventana {fila.ventana} no existe")
        if fila.magnitud not in (*MAGNITUDES, DE_LIGA, RACHA):
            fallos.append(f"{donde}: la magnitud no existe")
        elif fila.magnitud == DE_LIGA and fila.clave:
            fallos.append(f"{donde}: un total de liga no lleva clave")
        elif fila.magnitud != DE_LIGA and fila.clave not in claves:
            fallos.append(f"{donde}: la clave «{fila.clave}» no está en las equivalencias")
        if pd.isna(fila.cifra) or fila.cifra < 0:
            fallos.append(f"{donde}: falta la cifra o es negativa")
    if fallos:
        raise ObjetivoInvalido("; ".join(fallos))
    return tabla
