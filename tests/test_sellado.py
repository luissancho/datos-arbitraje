"""Vigila que el protocolo sellado no cambie sin dejar rastro."""

import hashlib
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

HUELLA = re.compile(r"^[0-9a-f]{64}$")
ENTRADA = re.compile(r"(?m)^## Desviación \d+ — \d{4}-\d{2}-\d{2}")
CLASES_DE_CORRECCION = ("Fallo de ejecución", "Error de código", "Cambio de método")
CAMPOS_DE_CORRECCION = (
    "Qué falló",
    "Qué se había visto cuando se decidió",
    "Clase",
    "Frase del protocolo o de las precisiones que el código contradecía",
    "Prueba",
    "Etiqueta nueva",
    "Filas de `RESULTADOS.md` afectadas",
)


def _huellas() -> list[str]:
    return (RAIZ / "PROTOCOLO.sha256").read_text(encoding="utf-8").split()


def test_huella_vigente():
    actual = hashlib.sha256((RAIZ / "PROTOCOLO.md").read_bytes()).hexdigest()
    assert actual == _huellas()[-1]


def test_cada_cambio_tiene_su_desviacion():
    entradas = ENTRADA.findall((RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8"))
    assert len(entradas) == len(_huellas()) - 1


def test_una_correccion_no_cuenta_como_desviacion():
    registro = "## Corrección 1 — 2026-12-12\n\n## Desviación 7 — 2026-12-12\n"
    assert ENTRADA.findall(registro) == ["## Desviación 7 — 2026-12-12"]


def test_las_reglas_de_correccion_estan_escritas():
    texto = (RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8")
    assert "## Corrección N — AAAA-MM-DD" in texto
    # Van antes del sellado de la versión 1.0, con las tres clases de fallo y los campos de la entrada.
    reglas = texto[texto.index("## Correcciones posteriores al desvelado") : texto.index("Protocolo v1.0 sellado")]
    for clase in CLASES_DE_CORRECCION:
        assert f"**{clase}.**" in reglas, clase
    for campo in CAMPOS_DE_CORRECCION:
        assert f"- **{campo}:**" in reglas, campo


def test_huellas_bien_formadas():
    for huella in _huellas():
        assert HUELLA.match(huella), huella
    sal = (RAIZ / "datos" / "sal.sha256").read_text(encoding="utf-8").strip()
    assert HUELLA.match(sal), sal
