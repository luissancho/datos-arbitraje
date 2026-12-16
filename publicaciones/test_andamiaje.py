"""El índice de los hilos y el registro de lo publicado (plan 6, tarea 1)."""

from pathlib import Path

from arbitraje import contiene_vetado

CARPETA = Path(__file__).resolve().parent
HILOS = (
    "000-las-reglas.md",
    "001-contrastes-confirmatorios.md",
    "002-contrastes-secundarios.md",
    "003-cotejo-de-terceros.md",
    "004-arbitros.md",
)


def test_el_indice_lista_los_cinco_hilos_por_orden():
    texto = (CARPETA / "README.md").read_text(encoding="utf-8")
    posiciones = [texto.index(f"`{hilo}`") for hilo in HILOS]
    assert posiciones == sorted(posiciones)
    assert not contiene_vetado(texto)


def test_el_registro_tiene_su_cabecera():
    lineas = (CARPETA / "publicados.csv").read_text(encoding="utf-8").splitlines()
    assert lineas[0] == "hilo,fecha,url,filas"


def test_las_pruebas_de_la_carpeta_corren_en_github():
    flujo = (CARPETA.parent / ".github/workflows/pruebas.yml").read_text(encoding="utf-8")
    assert "pytest -v publicaciones" in flujo
