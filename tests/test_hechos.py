"""Vigila que los hechos de partida lleven siempre su fuente."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "docs" / "hechos-verificados.md"

SECCIONES = [
    "## 1. Pagos",
    "## 2. Cargo en el CTA",
    "## 3. Estado procesal",
    "## 4. Entrada del VAR",
    "## 5. Equipos por liga",
    "## 6. Tasas base",
    "## 7. Lo ya visto",
]


def filas(texto: str) -> list[str]:
    """Filas de datos de las tablas: ni cabeceras ni separadores."""
    lineas = texto.splitlines()
    datos = []
    for i, linea in enumerate(lineas):
        if not linea.startswith("|"):
            continue
        if set(linea.replace("|", "").strip()) <= set("-: "):
            continue
        if i + 1 < len(lineas) and lineas[i + 1].startswith("|---"):
            continue
        datos.append(linea)
    return datos


def test_secciones_obligatorias():
    texto = DOC.read_text(encoding="utf-8")
    for seccion in SECCIONES:
        assert seccion in texto, seccion


def test_toda_fila_tiene_fuente():
    texto = DOC.read_text(encoding="utf-8")
    sin_fuente = [f for f in filas(texto) if "http" not in f]
    assert not sin_fuente, sin_fuente


def test_lo_ya_visto_tiene_entre_10_y_15_cifras():
    texto = DOC.read_text(encoding="utf-8")
    seccion = texto.split("## 7. Lo ya visto")[1].split("\n## ")[0]
    assert 10 <= len(filas(seccion)) <= 15
