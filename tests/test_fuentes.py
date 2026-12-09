"""El registro de fuentes está bien formado y ninguna candidata queda sin veredicto."""

import csv
import re

from arbitraje.manifiesto import FUENTES

VEREDICTOS = {
    "permitido",
    "permitido con condiciones",
    "permiso concedido",
    "pendiente",
    "no permitido",
}
ORIGENES = {"propio", "licenciado", "volcado de terceros"}
# "no aplica": API con clave o fichero bajo licencia. "no leído": el lector no pudo abrirlo.
ROBOTS = {"permite", "prohíbe", "sin robots.txt", "no aplica", "no leído"}


def _filas():
    with FUENTES.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_fuentes_bien_formadas():
    for f in _filas():
        assert f["veredicto"] in VEREDICTOS, f["fuente"]
        assert f["origen"] in ORIGENES, f["fuente"]
        if f["veredicto"] != "pendiente":
            assert f["condiciones_url"].startswith("https://"), f["fuente"]
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["fecha_lectura"]), f["fuente"]
            assert f["robots"] in ROBOTS, f["fuente"]


def test_fuentes_sin_repetir():
    nombres = [f["fuente"] for f in _filas()]
    assert len(nombres) == len(set(nombres))


def test_las_once_candidatas_tienen_veredicto():
    filas = _filas()
    assert len(filas) >= 11
    assert all(f["veredicto"] != "pendiente" for f in filas), [
        f["fuente"] for f in filas if f["veredicto"] == "pendiente"
    ]
