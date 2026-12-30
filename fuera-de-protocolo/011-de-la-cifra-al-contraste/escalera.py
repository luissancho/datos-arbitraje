"""De la cifra al contraste (análisis 011, fuera de protocolo 3 y exploratorio).

Qué le pasa a una cifra en bruto del club contrastado cuando pasa por cada paso del método: lo que
hubo, la media de la liga, lo que espera el modelo congelado y lo que ya está publicado de sus
comparables. Son sumas sobre los partidos de cada cifra: no se ajusta ningún modelo, no se saca
ningún conjunto de comparables y no se calcula el valor p de ningún contraste. Lo que aquí se fija
(hechos, lados, medias y comprobaciones) se fijó antes de leer ningún dato.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

_DEL_007 = str(Path(__file__).resolve().parents[1] / "007-cotejo-de-terceros")
if _DEL_007 not in sys.path:
    sys.path.insert(0, _DEL_007)
import terceros

REFERENCIAS = ("celda", "contraste", "ninguna")
MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")
# Donde el modelo está calibrado también por lado (README del análisis 004).
POR_LADO = ("penaltis",)
COTEJOS = ("007", "010")
HECHOS = [
    "hecho", "tercero", "descripcion", "medida", "desde", "hasta", "corte", "referencia",
    "contraste", "cotejo", "clave_del_cotejo",
]  # fmt: skip


class HechoInvalido(Exception):
    """El fichero de hechos no se puede calcular tal como está escrito."""


@dataclass(frozen=True)
class Hecho:
    """Una cifra de un tercero: su medida, su ventana y con qué publicado se compara."""

    hecho: str
    tercero: str
    descripcion: str
    medida: str
    ventana: terceros.Ventana
    referencia: str
    contraste: str | None
    cotejo: str
    clave_del_cotejo: str


def _ventana(fila: object) -> terceros.Ventana:
    try:
        desde, hasta = int(fila.desde), int(fila.hasta)
        corte = date.fromisoformat(fila.corte) if fila.corte else None
    except ValueError as error:
        raise HechoInvalido(f"{fila.hecho}: {error}") from error
    if hasta < desde:
        raise HechoInvalido(f"{fila.hecho}: la ventana acaba antes de empezar")
    if corte is not None and corte.year not in (hasta, hasta + 1):
        raise HechoInvalido(f"{fila.hecho}: el corte no cae en la última temporada")
    return terceros.Ventana(desde, hasta, corte)


def cargar_hechos(ruta: Path) -> list[Hecho]:
    """Los hechos, en su orden; se detiene si alguno está mal escrito."""
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if list(tabla.columns) != HECHOS:
        raise HechoInvalido(f"las columnas no son {', '.join(HECHOS)}")
    hechos = []
    for fila in tabla.itertuples(index=False):
        if not all((fila.hecho, fila.tercero, fila.descripcion, fila.clave_del_cotejo)):
            raise HechoInvalido(f"{fila.hecho or 'una fila'}: le falta un campo")
        if fila.medida not in MEDIDAS:
            raise HechoInvalido(f"{fila.hecho}: la medida «{fila.medida}» no es del análisis")
        if fila.referencia not in REFERENCIAS:
            raise HechoInvalido(f"{fila.hecho}: la referencia «{fila.referencia}» no existe")
        if (fila.referencia == "contraste") != bool(fila.contraste):
            raise HechoInvalido(f"{fila.hecho}: lleva contraste solo si esa es su referencia")
        if fila.cotejo not in COTEJOS:
            raise HechoInvalido(f"{fila.hecho}: el cotejo «{fila.cotejo}» no existe")
        comunes = (fila.hecho, fila.tercero, fila.descripcion, fila.medida, _ventana(fila))
        contraste = fila.contraste or None
        hechos.append(
            Hecho(*comunes, fila.referencia, contraste, fila.cotejo, fila.clave_del_cotejo)
        )
    nombres = [hecho.hecho for hecho in hechos]
    if len(set(nombres)) != len(nombres):
        raise HechoInvalido("hay hechos repetidos")
    return hechos
