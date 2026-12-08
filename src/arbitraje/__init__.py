"""Investigación estadística sobre arbitraje en las cinco grandes ligas europeas."""

import re

__version__ = "0.1.0"

# Palabras y giros que atribuyen intención o dan por probado un delito.
# Ningún texto publicable puede contenerlos (ver tests/test_estructura.py).
VOCABULARIO_VETADO: tuple[str, ...] = (
    "favoreció",
    "perjudicó",
    "robo",
    "robaron",
    "atraco",
    "comprado",
    "compraron",
    "amaño",
    "amañado",
    "prueba de corrupción",
    "demuestra que",
)


def contiene_vetado(texto: str) -> list[str]:
    """Palabras y giros vetados que aparecen en el texto, como palabra completa.

    Se compara por palabra completa y sin distinguir mayúsculas: "tamaño" no
    contiene "amaño" ni "robots" contiene "robo".
    """
    return [
        palabra
        for palabra in VOCABULARIO_VETADO
        if re.search(rf"(?<!\w){re.escape(palabra)}(?!\w)", texto, flags=re.IGNORECASE)
    ]
