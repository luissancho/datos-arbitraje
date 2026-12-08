"""Vigila que el protocolo sellado no cambie sin dejar rastro."""

import hashlib
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

HUELLA = re.compile(r"^[0-9a-f]{64}$")
ENTRADA = re.compile(r"(?m)^## Desviación \d+ — \d{4}-\d{2}-\d{2}")


def _huellas() -> list[str]:
    return (RAIZ / "PROTOCOLO.sha256").read_text(encoding="utf-8").split()


def test_huella_vigente():
    actual = hashlib.sha256((RAIZ / "PROTOCOLO.md").read_bytes()).hexdigest()
    assert actual == _huellas()[-1]


def test_cada_cambio_tiene_su_desviacion():
    entradas = ENTRADA.findall((RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8"))
    assert len(entradas) == len(_huellas()) - 1


def test_huellas_bien_formadas():
    for huella in _huellas():
        assert HUELLA.match(huella), huella
    sal = (RAIZ / "datos" / "sal.sha256").read_text(encoding="utf-8").strip()
    assert HUELLA.match(sal), sal
