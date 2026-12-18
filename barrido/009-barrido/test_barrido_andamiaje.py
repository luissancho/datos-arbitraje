"""Lo que se fija antes de ejecutar: la carpeta fuera de lo congelado, el README y las cabeceras (plan 6b, tarea 1)."""

import importlib.util
from pathlib import Path

import pandas as pd

from arbitraje import congelado, contiene_vetado

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
README = CARPETA / "README.md"
YA_VISTO = CARPETA / "ya_visto.csv"
SECCIONES = (
    "## Pregunta", "## Clasificación", "## Datos", "## Método", "## Lectura fijada", "## Resultado",
)


def _congelado_arbitros():
    ruta = RAIZ / "exploratorio" / "008-arbitros" / "congelado_arbitros.py"
    espec = importlib.util.spec_from_file_location("congelado_arbitros_008", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def test_la_carpeta_esta_en_la_raiz_y_tiene_su_readme():
    assert CARPETA == RAIZ / "barrido" / "009-barrido"
    assert (RAIZ / "barrido" / "README.md").is_file()


def test_barrido_no_esta_en_lo_congelado_de_la_fase_4():
    assert not any(ruta.startswith("barrido") for ruta in congelado.CONGELADO)


def test_barrido_no_esta_en_lo_congelado_de_los_arbitros():
    vigilado = _congelado_arbitros().CONGELADO
    assert not any(ruta.startswith("barrido") for ruta in vigilado)
    assert "exploratorio" in vigilado


def test_el_readme_fija_el_metodo_antes_del_resultado():
    texto = README.read_text(encoding="utf-8")
    posiciones = [texto.index(f"\n{seccion}\n") for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)
    assert not contiene_vetado(texto)


def test_el_readme_dice_que_es_exploratorio_y_que_no_es_ciego_a_los_nombres():
    texto = README.read_text(encoding="utf-8")
    clasificacion = texto.split("## Clasificación")[1].split("\n## ")[0]
    assert "Exploratorio" in clasificacion
    assert "no es ciego a los nombres" in texto


def test_ya_visto_tiene_su_cabecera():
    assert YA_VISTO.read_text(encoding="utf-8").splitlines()[0] == (
        "numero,liga,clave_equipo,medida,temporadas"
    )


def test_github_ejecuta_las_pruebas_del_barrido():
    flujo = (RAIZ / ".github" / "workflows" / "pruebas.yml").read_text(encoding="utf-8")
    assert "pytest -v barrido" in flujo


def test_la_decision_por_celda_no_se_sube():
    assert "datos/barrido/" in (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_la_capa_sintetica_tiene_descensos_y_temporadas_fuera(capa):
    saldos = pd.read_parquet(capa / "datos" / "modelo" / "saldos_liga_faltas_principal.parquet")
    tasas = pd.read_csv(capa / "analisis" / "003-tasas-base" / "tasas.csv")
    por_club = saldos.groupby(["liga", "equipo"])["temporada"].agg(lambda t: sorted(set(t)))
    con_hueco = [t for t in por_club if t[-1] - t[0] + 1 > len(t)]
    assert con_hueco, "ningún club desciende y vuelve"
    fuera = tasas[(tasas["medida"] == "faltas") & ~tasas["entra"]]
    assert len(fuera) > 0
    assert set(saldos["liga"]) == {"ES1", "EN1"}


def test_las_reglas_de_correccion_valen_para_el_barrido():
    texto = (RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8")
    reglas = texto.split("## Correcciones posteriores al desvelado")[1].split("\n## Desviación 1")[0]
    for frase in ("Corrección N (barrido)", "metodo-barrido-v1.0.N", "congelado_barrido.ETIQUETA",
                  "RESULTADOS-BARRIDO.md", "celdas.csv"):  # fmt: skip
        assert frase in reglas
