"""Corrección por comparaciones múltiples (protocolo, secciones 3, 5 y 14; plan 4, tarea 3).

Holm para los seis contrastes primarios y Benjamini-Hochberg para las secundarias y para el control
europeo. Un contraste sin valor p, porque quedó como dato descriptivo o no pudo calcularse, no
entra en su familia: ni se corrige ni cuenta en su tamaño.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from statsmodels.stats.multitest import multipletests


def _falta(valor: float | None) -> bool:
    return valor is None or math.isnan(valor)


def _corregir(valores: Sequence[float | None], metodo: str) -> list[float | None]:
    presentes = [float(v) for v in valores if not _falta(v)]
    if not presentes:
        return [None] * len(valores)
    corregidos = iter(multipletests(presentes, method=metodo)[1])
    return [None if _falta(v) else float(next(corregidos)) for v in valores]


def holm(valores: Sequence[float | None]) -> list[float | None]:
    """Valores p corregidos con Holm, en el orden de entrada."""
    return _corregir(valores, "holm")


def benjamini_hochberg(valores: Sequence[float | None]) -> list[float | None]:
    """Valores p corregidos con Benjamini-Hochberg, en el orden de entrada."""
    return _corregir(valores, "fdr_bh")


def extremos_necesarios(comparables: Sequence[int], q: float = 0.05) -> int | None:
    """En cuántos contrastes tiene que ser el club el más extremo para que se rechace alguno.

    Con `c` comparables el valor p no baja de 1/(c + 1). Devuelve el menor número de contrastes
    de una familia de Benjamini-Hochberg que, con ese valor p mínimo y los demás en 1, deja algún
    valor p corregido por debajo de `q`. Se prueban primero los de más comparables. None si no se
    puede rechazar ninguno.

    Solo vale si ser el segundo más extremo no basta en ningún contraste, es decir, si 2/(c + 1)
    no baja de `q`: con `q` = 0,05, hasta 39 comparables. Con más se niega, porque la cuenta de
    contrastes en que el club es el más extremo ya no diría cuándo se rechaza.
    """
    if any(2.0 / (c + 1) < q for c in comparables):
        raise ValueError("con tantos comparables ser el segundo más extremo ya basta: la cuenta no vale")
    minimos = sorted(1.0 / (c + 1) for c in comparables)
    for cuantos in range(1, len(minimos) + 1):
        valores = minimos[:cuantos] + [1.0] * (len(minimos) - cuantos)
        if min(benjamini_hochberg(valores)) < q:
            return cuantos
    return None
