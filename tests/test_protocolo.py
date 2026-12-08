"""Vigila que el protocolo esté completo antes de sellarlo."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

SECCIONES = [
    "1. Declaración del autor",
    "2. Hechos de partida",
    "3. Hipótesis",
    "4. Datos y fuentes",
    "5. Medidas",
    "6. Modelo de lo esperable",
    "7. Comparables y placebos",
    "8. Barrido ciego",
    "9. Árbitros",
    "10. Análisis a ciegas",
    "11. Reglas de publicación",
    "12. Lo ya visto",
    "13. Desviaciones y versiones",
]

PENDIENTES = ("[[LUIS]]", "TBD", "por decidir", "por precisar", "Borrador sin sellar")


def test_secciones():
    texto = (RAIZ / "PROTOCOLO.md").read_text(encoding="utf-8")
    for seccion in SECCIONES:
        assert f"## {seccion}" in texto, seccion


def test_sin_pendientes():
    texto = (RAIZ / "PROTOCOLO.md").read_text(encoding="utf-8")
    for marca in PENDIENTES:
        assert marca not in texto, marca
