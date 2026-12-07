"""Investigación estadística sobre arbitraje en las cinco grandes ligas europeas."""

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
