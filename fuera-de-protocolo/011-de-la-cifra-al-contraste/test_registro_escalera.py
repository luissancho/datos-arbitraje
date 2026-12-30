"""El registro del análisis 011: la anotación, el índice y el README, antes de ejecutar nada."""

from pathlib import Path

from arbitraje import contiene_vetado

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
SECCIONES = (
    "## Pregunta", "## Clasificación", "## Lo que se sabía antes de diseñarlo", "## Datos",
    "## Método", "## Las familias", "## Límites", "## Resultado",
)  # fmt: skip
MARCAS = ("<!-- escalera:inicio -->", "<!-- escalera:fin -->")
CAMPOS = (
    "Qué se pide", "Por qué queda fuera", "Se decidió antes o después de ver resultados",
    "Qué no cambia", "Lo que el autor ya conocía", "Plan", "Dónde está",
)  # fmt: skip


def test_desviaciones_lleva_la_anotacion():
    desviaciones = (RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8")
    assert "## Fuera de protocolo 3 — 2026-12-30" in desviaciones
    entrada = desviaciones[desviaciones.index("## Fuera de protocolo 3") :]
    for campo in CAMPOS:
        assert f"- **{campo}:**" in entrada, campo
    assert "No es un contraste" in entrada
    assert "docs/planes/plan-06c.md" in entrada
    assert "fuera-de-protocolo/011-de-la-cifra-al-contraste/" in entrada
    assert contiene_vetado(entrada) == []


def test_el_indice_lleva_la_carpeta():
    indice = (RAIZ / "fuera-de-protocolo" / "README.md").read_text(encoding="utf-8")
    assert "`011-de-la-cifra-al-contraste/`" in indice


def test_el_readme_dice_que_no_es_ciego():
    readme = (CARPETA / "README.md").read_text(encoding="utf-8")
    posiciones = [readme.index(seccion) for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)
    assert all(readme.count(marca) == 1 for marca in MARCAS)
    assert readme.index("## Resultado") < readme.index(MARCAS[0]) < readme.index(MARCAS[1])
    sabido = readme[readme.index(SECCIONES[2]) : readme.index(SECCIONES[3])]
    assert "no es ciego a nada" in sabido
    assert "Fuera de protocolo 3" in readme
    assert contiene_vetado(readme) == []
