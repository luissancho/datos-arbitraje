"""Criterios de viabilidad, fijados antes de ver datos, y matriz de cobertura sin nombres."""

import csv
import subprocess
import sys
from datetime import date

import pandas as pd

from arbitraje.equipos import cargar_equivalencias
from arbitraje.esquema import COLUMNAS_PARTIDOS, COLUMNAS_RECUENTOS
from arbitraje.manifiesto import RAIZ, fuente_autorizada
from arbitraje.viabilidad import (
    CABECERA_MATRIZ,
    COBERTURA_MINIMA,
    CONVERSION_PENALTIS,
    MUESTRA_TEMPORADAS,
    cobertura,
    conversion_plausible,
    es_apta,
    faltas_verosimiles,
    matriz,
)

MATRIZ = RAIZ / "analisis" / "001-viabilidad-fuentes" / "matriz.csv"


def _tablas():
    partidos = pd.DataFrame(
        [
            ("p1", "ES1", 2005, date(2005, 9, 1), "a", "b", 1, 0, "jugado", "X", "f"),
            ("p2", "ES1", 2005, date(2005, 9, 8), "b", "a", 0, 0, "jugado", None, "f"),
            ("p3", "ES1", 2005, date(2005, 9, 9), "a", "c", 0, 3, "despachos", None, "f"),
        ],
        columns=list(COLUMNAS_PARTIDOS),
    )
    recuentos = pd.DataFrame(
        [
            ("p1", "a", "expulsiones", 0, "f"),
            ("p1", "b", "expulsiones", 1, "f"),
            ("p2", "b", "expulsiones", 0, "f"),
            ("p3", "a", "expulsiones", 0, "f"),
            ("p3", "c", "expulsiones", 0, "f"),
        ],
        columns=list(COLUMNAS_RECUENTOS),
    )
    return partidos, recuentos


def test_criterios_fijados_en_el_plan():
    assert COBERTURA_MINIMA == 0.98
    assert CONVERSION_PENALTIS == (0.65, 0.90)
    assert MUESTRA_TEMPORADAS == (2000, 2001, 2005, 2010, 2017, 2018, 2025)


def test_cobertura_exige_el_dato_de_los_dos_equipos():
    c = cobertura(*_tablas(), "expulsiones")
    assert int(c.loc[0, "partidos_jugados"]) == 2
    assert int(c.loc[0, "partidos_con_dato"]) == 1
    assert c.loc[0, "cobertura"] == 0.5
    assert bool(c.loc[0, "apta"]) is False


def test_cobertura_del_arbitro():
    c = cobertura(*_tablas(), "arbitro")
    assert int(c.loc[0, "partidos_con_dato"]) == 1


def test_cobertura_de_una_medida_sin_ningun_dato():
    c = cobertura(*_tablas(), "penaltis_favor")
    assert int(c.loc[0, "partidos_con_dato"]) == 0 and bool(c.loc[0, "apta"]) is False


def test_umbral():
    assert es_apta(373, 380) is True
    assert es_apta(372, 380) is False
    assert es_apta(0, 0) is False


def test_conversion():
    assert conversion_plausible(75, 100) is True
    assert conversion_plausible(100, 100) is False
    assert conversion_plausible(60, 100) is False
    assert conversion_plausible(0, 0) is False


def test_matriz_de_una_fuente():
    m = matriz(*_tablas(), "prueba", ("expulsiones", "arbitro"))
    assert ",".join(m.columns) == CABECERA_MATRIZ
    assert list(m["medida"]) == ["expulsiones", "arbitro"]
    assert set(m["fuente"]) == {"prueba"}


def _filas_matriz():
    with MATRIZ.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_matriz_sin_equipos_ni_arbitros():
    cabecera = MATRIZ.read_text(encoding="utf-8").splitlines()[0]
    assert cabecera == "fuente,medida,liga,temporada,partidos_jugados,partidos_con_dato,cobertura,apta"
    assert cabecera == CABECERA_MATRIZ


def test_toda_fuente_de_la_matriz_esta_autorizada():
    for f in {fila["fuente"] for fila in _filas_matriz()}:
        assert fuente_autorizada(f), f


def test_tablas_publicadas_sin_nombres():
    equivalencias = cargar_equivalencias()
    nombres = {n.lower() for n in equivalencias["nombre"]} | {
        c.lower() for c in equivalencias["clave"]
    }
    rutas = [*RAIZ.glob("analisis/00[1-9]*/*.csv"), *RAIZ.glob("datos/ciego/*.csv")]
    assert MATRIZ in rutas
    for ruta in rutas:
        texto = ruta.read_text(encoding="utf-8").lower()
        assert not any(n in texto for n in nombres), ruta.name


def test_resumir_da_el_tramo_apto_de_cada_fuente_medida_y_liga():
    from arbitraje.viabilidad import resumir

    filas = [
        ("f", "arbitro", "ES1", 2000, 380, 0, 0.0, False),
        ("f", "arbitro", "ES1", 2001, 380, 380, 1.0, True),
        ("f", "arbitro", "ES1", 2002, 380, 100, 0.2632, False),
        ("f", "arbitro", "ES1", 2003, 380, 379, 0.9974, True),
        ("f", "faltas", "ES1", 2000, 380, 0, 0.0, False),
        ("g", "arbitro", "EN1", 2010, 380, 380, 1.0, True),
    ]
    r = resumir(pd.DataFrame(filas, columns=CABECERA_MATRIZ.split(",")))
    assert list(r.columns) == [
        "fuente", "medida", "liga", "primera_apta", "ultima_apta", "aptas", "no_aptas", "huecos"]
    uno = r[(r["fuente"] == "f") & (r["medida"] == "arbitro")].iloc[0]
    assert (int(uno["primera_apta"]), int(uno["ultima_apta"])) == (2001, 2003)
    assert (int(uno["aptas"]), int(uno["no_aptas"])) == (2, 2)
    assert uno["huecos"] == "2002"
    nada = r[(r["fuente"] == "f") & (r["medida"] == "faltas")].iloc[0]
    assert pd.isna(nada["primera_apta"]) and int(nada["aptas"]) == 0 and nada["huecos"] == ""


def test_conversion_por_bloque_de_cinco_temporadas():
    from arbitraje.viabilidad import conversion_por_bloque

    filas = [("ES1", 2005, 70, 0), ("ES1", 2006, 80, 30), ("ES1", 2010, 90, 0), ("EN1", 2003, 0, 0)]
    r = conversion_por_bloque(
        pd.DataFrame(filas, columns=["liga", "temporada", "goles_penalti", "penaltis_fallados"]), "f")
    assert list(r.columns) == [
        "fuente", "liga", "bloque", "temporadas", "goles_penalti", "penaltis_fallados",
        "conversion", "plausible"]
    assert r.values.tolist() == [
        ["f", "ES1", 2005, 2, 150, 30, 0.8333, True],
        ["f", "ES1", 2010, 1, 90, 0, 1.0, False],
    ]


def test_fuente_principal_por_medida():
    from arbitraje.viabilidad import principal

    filas = [
        ("f", "arbitro", "ES1", 2000, 380, 380, 1.0, True),
        ("f", "arbitro", "EN1", 2000, 380, 380, 1.0, True),
        ("g", "arbitro", "ES1", 2000, 380, 380, 1.0, True),
        ("g", "arbitro", "ES1", 2001, 380, 380, 1.0, True),
        ("f", "faltas", "ES1", 2000, 380, 380, 1.0, True),
        ("g", "faltas", "ES1", 2000, 380, 0, 0.0, False),
        ("g", "xg", "ES1", 2000, 380, 0, 0.0, False),
    ]
    r = principal(
        pd.DataFrame(filas, columns=CABECERA_MATRIZ.split(",")),
        {"f": "volcado de terceros", "g": "licenciado"})
    assert list(r.columns) == ["medida", "fuente", "origen", "aptas", "ligas", "principal"]
    assert r.values.tolist() == [
        ["arbitro", "g", "licenciado", 2, 1, True],
        ["arbitro", "f", "volcado de terceros", 2, 2, False],
        ["faltas", "f", "volcado de terceros", 1, 1, True],
        ["faltas", "g", "licenciado", 0, 0, False],
        ["xg", "g", "licenciado", 0, 0, False],
    ]


def test_el_resumen_del_readme_es_el_del_script():
    carpeta = RAIZ / "analisis" / "001-viabilidad-fuentes"
    generado = subprocess.run(
        [sys.executable, str(carpeta / "resumen.py")], capture_output=True, text=True, check=True, cwd=RAIZ
    ).stdout
    assert generado.strip() in (carpeta / "README.md").read_text(encoding="utf-8")


def test_el_informe_no_usa_vocabulario_vetado():
    from arbitraje import contiene_vetado

    informe = RAIZ / "analisis" / "001-viabilidad-fuentes" / "README.md"
    assert contiene_vetado(informe.read_text(encoding="utf-8")) == []


def test_los_partidos_completados_a_mano_cuentan_para_penaltis_y_no_para_expulsiones():
    from arbitraje.viabilidad import filas_de_eventos

    resumen = pd.DataFrame(
        [("EN1", 2020, 380, 380, 372, 5, 8)],
        columns=["liga", "temporada", "partidos", "esperados", "con_eventos", "penaltis_fallados",
                 "completados"])
    m = filas_de_eventos(resumen, "f").set_index("medida")
    assert int(m.loc["expulsiones", "partidos_con_dato"]) == 372
    assert bool(m.loc["expulsiones", "apta"]) is False
    assert int(m.loc["penaltis_favor", "partidos_con_dato"]) == 380
    assert int(m.loc["penaltis_fallados", "partidos_con_dato"]) == 380
    assert bool(m.loc["penaltis_fallados", "apta"]) is True


def test_faltas_verosimiles_con_una_media_normal():
    assert faltas_verosimiles(faltas=3313, con_faltas=124)


def test_faltas_inverosimiles_si_casi_no_hay():
    # Cobertura completa, pero el total no puede ser el de 125 partidos enteros.
    assert not faltas_verosimiles(faltas=159, con_faltas=125)


def test_faltas_inverosimiles_sin_partidos_con_dato():
    assert not faltas_verosimiles(faltas=0, con_faltas=0)


def test_el_listado_de_faltas_aptas_separa_las_inverosimiles():
    carpeta = RAIZ / "analisis" / "001-viabilidad-fuentes"
    salida = subprocess.run(
        [sys.executable, str(carpeta / "faltas_aptas.py")], capture_output=True, text=True, check=True, cwd=RAIZ
    ).stdout
    campeones = next(linea for linea in salida.splitlines() if linea.startswith("| UCL |"))
    aptas, descartadas = [celda.strip() for celda in campeones.split("|")[2:4]]
    assert "2015" in descartadas
    assert "2015" not in aptas
    assert "2013" in aptas and "2016" in aptas
