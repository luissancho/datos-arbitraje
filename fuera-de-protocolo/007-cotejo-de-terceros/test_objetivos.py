"""Lo que se fija antes de ejecutar: el registro, el README y las cifras de terceros (plan 4b)."""

from pathlib import Path

from arbitraje import contiene_vetado

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
MARCAS = ("<!-- cotejo:inicio -->", "<!-- cotejo:fin -->")
SECCIONES = ("## Pregunta", "## Clasificación", "## Datos", "## Método", "## Límites", "## Resultado")


def test_el_readme_fija_el_metodo_antes_del_resultado():
    texto = (CARPETA / "README.md").read_text(encoding="utf-8")
    posiciones = [texto.index(seccion) for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)
    assert all(texto.count(marca) == 1 for marca in MARCAS)
    assert not contiene_vetado(texto)


def test_la_peticion_esta_anotada():
    registro = (RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8")
    assert "## Fuera de protocolo 1 — 2026-12-11" in registro
