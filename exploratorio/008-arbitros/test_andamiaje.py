"""Lo que se fija antes de ejecutar: el README, la carpeta fuera de lo congelado y las cabeceras (plan 5)."""

from pathlib import Path

from arbitraje import congelado, contiene_vetado

CARPETA = Path(__file__).resolve().parent
README = CARPETA / "README.md"
FUSIONES = CARPETA / "fusiones.csv"
YA_VISTO = CARPETA / "ya_visto.csv"
SECCIONES = (
    "## Pregunta", "## Clasificación", "## Datos", "## Método", "## Lectura fijada", "## Resultado",
)


def test_el_readme_fija_el_metodo_antes_del_resultado():
    texto = README.read_text(encoding="utf-8")
    posiciones = [texto.index(f"\n{seccion}\n") for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)
    assert not contiene_vetado(texto)


def test_el_readme_dice_que_es_exploratorio():
    texto = README.read_text(encoding="utf-8")
    assert "Exploratorio" in texto.split("## Clasificación")[1].split("\n## ")[0]


def test_exploratorio_no_esta_en_lo_congelado():
    assert not any(ruta.startswith("exploratorio") for ruta in congelado.CONGELADO)


def test_fusiones_y_ya_visto_tienen_su_cabecera():
    assert FUSIONES.read_text().splitlines()[0] == "liga,codigo,codigo_al_que_se_une,motivo"
    assert YA_VISTO.read_text().splitlines()[0] == "numero,liga,clave_arbitro,clave_equipo,medida"


def test_las_reglas_de_correccion_valen_para_los_arbitros():
    raiz = CARPETA.parents[1]
    texto = (raiz / "DESVIACIONES.md").read_text(encoding="utf-8")
    reglas = texto.split("## Correcciones posteriores al desvelado")[1].split("\n## Desviación 1")[0]
    for frase in ("Corrección N (árbitros)", "metodo-arbitros-v1.0.N", "RESULTADOS-ARBITROS.md"):
        assert frase in reglas
