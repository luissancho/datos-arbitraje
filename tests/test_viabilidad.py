"""Criterios de viabilidad, fijados antes de ver datos, y matriz de cobertura sin nombres."""

import csv
import subprocess
import sys
from datetime import date

import pandas as pd
import pytest

from arbitraje import desvelado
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
    fuente_de,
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


def test_la_matriz_mide_cada_fuente_contra_el_calendario_de_la_liga():
    # La fuente trae tres partidos de La Liga 2005/06, que tiene 380. Uno se resolvió en los
    # despachos: se jugaron 379, y solo uno trae las expulsiones de los dos equipos.
    fila = matriz(*_tablas(), "prueba", ("expulsiones",)).iloc[0]
    assert (fila["partidos_jugados"], fila["partidos_con_dato"]) == (379, 1)
    assert fila["cobertura"] == round(1 / 379, 4) and not fila["apta"]


def test_una_fuente_a_la_que_faltan_partidos_del_calendario_no_es_apta():
    # 358 partidos de los 380 de la Serie A 2011/12, todos con dato: 94,21 %, por debajo del 98 %.
    partidos = pd.DataFrame(
        [(f"p{i}", "IT1", 2011, date(2011, 9, 1), "a", "b", 0, 0, "jugado", None, "f") for i in range(358)],
        columns=list(COLUMNAS_PARTIDOS),
    )
    recuentos = pd.DataFrame(
        [(f"p{i}", equipo, "expulsiones", 0, "f") for i in range(358) for equipo in ("a", "b")],
        columns=list(COLUMNAS_RECUENTOS),
    )
    fila = matriz(partidos, recuentos, "prueba", ("expulsiones",)).iloc[0]
    assert (fila["partidos_jugados"], fila["partidos_con_dato"]) == (380, 358)
    assert fila["cobertura"] == 0.9421 and not fila["apta"]


@pytest.mark.parametrize(
    ("liga", "temporada"),
    [
        ("FR1", 2019),  # la temporada no se completó
        ("UCL", 2010),  # una competición europea no tiene calendario documentado
    ],
)
def test_sin_calendario_la_matriz_mide_contra_los_partidos_jugados_de_la_fuente(liga, temporada):
    partidos, recuentos = _tablas()
    partidos = partidos.assign(liga=liga, temporada=temporada)
    fila = matriz(partidos, recuentos, "prueba", ("expulsiones",)).iloc[0]
    assert (fila["partidos_jugados"], fila["partidos_con_dato"], fila["cobertura"]) == (2, 1, 0.5)


def test_una_fuente_con_mas_partidos_que_el_calendario_se_mide_contra_los_suyos():
    # 307 partidos jugados en una Bundesliga de 306: la cobertura no pasa del 100 %.
    partidos = pd.DataFrame(
        [(f"p{i}", "DE1", 2010, date(2010, 9, 1), "a", "b", 0, 0, "jugado", None, "f") for i in range(307)],
        columns=list(COLUMNAS_PARTIDOS),
    )
    recuentos = pd.DataFrame(
        [(f"p{i}", equipo, "expulsiones", 0, "f") for i in range(307) for equipo in ("a", "b")],
        columns=list(COLUMNAS_RECUENTOS),
    )
    fila = matriz(partidos, recuentos, "prueba", ("expulsiones",)).iloc[0]
    assert (fila["partidos_jugados"], fila["partidos_con_dato"], fila["cobertura"]) == (307, 307, 1.0)


def test_una_tabla_de_sportmonks_es_de_la_fuente_sportmonks():
    assert fuente_de("sportmonks_estadisticas") == fuente_de("sportmonks_europa") == "sportmonks"
    assert fuente_de("football_data") == "football_data"


def _filas_matriz():
    with MATRIZ.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_matriz_sin_equipos_ni_arbitros():
    cabecera = MATRIZ.read_text(encoding="utf-8").splitlines()[0]
    assert cabecera == "fuente,medida,liga,temporada,partidos_jugados,partidos_con_dato,cobertura,apta"
    assert cabecera == CABECERA_MATRIZ


def test_toda_fuente_de_la_matriz_esta_autorizada():
    for f in {fila["fuente"] for fila in _filas_matriz()}:
        assert fuente_autorizada(fuente_de(f)), f


def _tablas_sin_nombre(raiz):
    """Las tablas versionadas que no pueden llevar nombres: todas menos las que el desvelado escribe con el club."""
    con_club = {f"{tabla}.csv" for tabla, columnas in desvelado.TABLAS_CON_NOMBRE.items() if "club" in columnas}
    de_los_analisis = [
        ruta
        for ruta in raiz.glob("analisis/00[1-9]*/*.csv")
        if not (ruta.parent.name == "006-contrastes" and ruta.name in con_club)
    ]
    return [*de_los_analisis, *raiz.glob("datos/ciego/*.csv")]


def test_las_tablas_con_el_club_del_desvelado_no_se_vigilan_y_las_demas_si(tmp_path):
    # Tras la ejecución única, `descriptivo_c.csv` y `descriptivo_europa.csv` llevan nombres de club a propósito.
    rutas = (
        "analisis/005-potencia-real/potencia.csv",
        "analisis/006-contrastes/resultados.csv",
        "analisis/006-contrastes/cotejo_del_club.csv",
        "analisis/006-contrastes/descriptivo_c.csv",
        "analisis/006-contrastes/descriptivo_europa.csv",
        "analisis/007-otro/descriptivo_c.csv",
        "datos/ciego/HUELLAS.csv",
    )
    for ruta in rutas:
        (tmp_path / ruta).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / ruta).write_text("x\n", encoding="utf-8")
    vigiladas = sorted(ruta.relative_to(tmp_path).as_posix() for ruta in _tablas_sin_nombre(tmp_path))
    assert vigiladas == sorted(ruta for ruta in rutas if not ruta.startswith("analisis/006-contrastes/descriptivo_"))


def test_tablas_publicadas_sin_nombres():
    equivalencias = cargar_equivalencias()
    nombres = {n.lower() for n in equivalencias["nombre"]} | {
        c.lower() for c in equivalencias["clave"]
    }
    rutas = _tablas_sin_nombre(RAIZ)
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


def test_la_fuente_principal_toma_el_origen_de_la_fuente_de_cada_tabla():
    from arbitraje.viabilidad import principal

    filas = [("sportmonks_estadisticas", "expulsiones", "ES1", 2000, 380, 380, 1.0, True)]
    r = principal(pd.DataFrame(filas, columns=CABECERA_MATRIZ.split(",")), {"sportmonks": "licenciado"})
    assert r.values.tolist() == [["expulsiones", "sportmonks_estadisticas", "licenciado", 1, 1, True]]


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
