"""Los gráficos, con tablas sintéticas (plan 6, tarea 5, decisión D5)."""

import re

import graficos
import pytest

CSV_006 = "analisis/006-contrastes/resultados.csv"
EUROPA = "analisis/006-contrastes/descriptivo_europa.csv"
COLECTIVO = "exploratorio/008-arbitros/colectivo.csv"
MD = "RESULTADOS.md"

COLUMNAS_MD = (
    "| id | fecha | tipo | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p "
    "| p corregida | puesto entre placebos | detectable al 80 % | veredicto | commit | publicado |"
)


def fila_csv(hip, medida, bloque, efecto, bajo, alto, repeticion="principal"):
    return f"{hip}-{medida}-{repeticion},{bloque},{hip},{medida},{repeticion},{efecto},{bajo},{alto}\n"


def fila_md(hip, medida, tipo, efecto, bajo, alto):
    return (f"| {hip}-{medida}-principal | 2026-12-11 | {tipo} | {hip} | {medida.replace('_', ' ')} "
            f"| 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; "
            f"banda 0,7 | {efecto} | de {bajo} a {alto} | 0,4440 | 1,0000 | 6 de 18; p por clubes "
            f"0,4444 | de 1,40 a 1,55 | no se rechaza | afd7120 | no |\n")


CONFIRMATORIOS = [
    (h, m, 0.0201 * (i + 1), -0.049, 0.102)
    for i, (h, m) in enumerate((h, m) for m in ("penaltis", "expulsiones") for h in "ABC")
]
SECUNDARIOS = [
    (h, m, -0.0899, -0.222, 0.0344)
    for m in ("amarillas_por_falta", "faltas", "penaltis_por_tiro") for h in "ABC"
]


def _txt(x, signo=True):
    texto = f"{x:+.4f}" if signo else f"{x:.4f}"
    return texto.replace(".", ",")


@pytest.fixture
def raiz(tmp_path):
    csv = "id,bloque,hipotesis,medida,repeticion,efecto,ic_bajo,ic_alto\n"
    md = "# Resultados\n\n" + COLUMNAS_MD + "\n" + "|---" * 17 + "|\n"
    for h, m, e, b, a in CONFIRMATORIOS:
        csv += fila_csv(h, m, "confirmatorio", e, b, a)
        csv += fila_csv(h, m, "confirmatorio", e, b, a, repeticion="sin_publico")
        md += fila_md(h, m, "confirmatorio", _txt(e), _txt(b), _txt(a))
    for h, m, e, b, a in SECUNDARIOS:
        csv += fila_csv(h, m, "secundario", e, b, a)
        md += fila_md(h, m, "secundario", _txt(e), _txt(b), _txt(a))
    europa = "hipotesis,medida,club,partidos_liga,partidos_europa,diferencia,tipificada\n"
    for h in "AB":
        for m in ("penaltis", "expulsiones", "amarillas_por_falta"):
            for i, club in enumerate((graficos.CLUB, "Otro 1", "Otro 2", "Otro 3")):
                europa += f"{h},{m},{club},400,60,{0.01 * i},{0.5 * i - 0.7}\n"
    colectivo = "id,tipo,liga,medida,repeticion,efecto,veredicto\n"
    for liga in ("ES1", "EN1", "DE1", "IT1", "FR1"):
        for medida in ("penaltis", "expulsiones", "amarillas_por_falta"):
            colectivo += f"{liga}-{medida}-principal,exploratorio,{liga},{medida},principal,1.2,no se rechaza\n"
            colectivo += f"{liga}-{medida}-sin_publico,exploratorio,{liga},{medida},sin_publico,9.0,no se rechaza\n"
    for ruta, texto in ((CSV_006, csv), (MD, md), (EUROPA, europa), (COLECTIVO, colectivo)):
        (tmp_path / ruta).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / ruta).write_text(texto, encoding="utf-8")
    return tmp_path


def test_cada_grafico_lee_solo_sus_ficheros(raiz, tmp_path_factory):
    for nombre, (fuentes, _) in graficos.GRAFICOS.items():
        solo = tmp_path_factory.mktemp(nombre)
        for ruta in fuentes:
            (solo / ruta).parent.mkdir(parents=True, exist_ok=True)
            (solo / ruta).write_bytes((raiz / ruta).read_bytes())
        svg, _ = graficos.dibujar(nombre, solo)
        assert svg.startswith("<svg"), nombre


def test_las_fuentes_son_tablas_publicadas():
    publicadas = {CSV_006, EUROPA, COLECTIVO, MD}
    for nombre, (fuentes, _) in graficos.GRAFICOS.items():
        assert set(fuentes) <= publicadas, nombre


def test_las_filas_confirmatorias_completas(raiz):
    svg, info = graficos.dibujar("001-filas", raiz)
    assert info["filas"] == 6
    for h, m, e, *_ in CONFIRMATORIOS:
        assert f"{h}-{m}-principal" in svg and _txt(e) in svg


def test_el_efecto_lleva_la_linea_del_cero(raiz):
    for nombre in ("001-efecto", "002-efecto"):
        _, info = graficos.dibujar(nombre, raiz)
        for minimo, maximo in info["dominios"]:
            assert minimo <= 0 <= maximo, nombre
        assert info["ceros"] == len(info["dominios"]), nombre


def test_el_efecto_solo_usa_las_filas_principales(raiz):
    _, info = graficos.dibujar("001-efecto", raiz)
    assert info["marcas"] == 6
    _, info = graficos.dibujar("002-efecto", raiz)
    assert info["marcas"] == 9


def test_el_club_se_ve_junto_a_todos_sus_comparables(raiz):
    svg, info = graficos.dibujar("002-europa", raiz)
    assert info["paneles"] == 6
    assert info["marcas"] == 6 * 4
    assert len(re.findall(r'data-club="si"', svg)) == 6


def test_el_colectivo_empieza_en_cero(raiz):
    _, info = graficos.dibujar("004-colectivo", raiz)
    assert info["marcas"] == 15
    assert all(minimo == 0 for minimo, _ in info["dominios"])
    assert info["referencia"] == 1


def test_un_valor_del_markdown_que_no_casa_con_el_csv_detiene(raiz):
    md = raiz / MD
    md.write_text(md.read_text(encoding="utf-8").replace("+0,0201", "+0,0999"), encoding="utf-8")
    with pytest.raises(graficos.ErrorGrafico):
        graficos.dibujar("001-efecto", raiz)


def test_una_fila_que_falta_detiene(raiz):
    tabla = raiz / CSV_006
    lineas = tabla.read_text(encoding="utf-8").splitlines(keepends=True)
    tabla.write_text("".join(l for l in lineas if not l.startswith("C-expulsiones-principal")),
                     encoding="utf-8")
    with pytest.raises(graficos.ErrorGrafico, match="C-expulsiones"):
        graficos.dibujar("001-efecto", raiz)


def test_un_panel_sin_el_club_detiene(raiz):
    tabla = raiz / EUROPA
    lineas = tabla.read_text(encoding="utf-8").splitlines(keepends=True)
    tabla.write_text("".join(l for l in lineas if not l.startswith("B,faltas") and
                             not l.startswith(f"B,expulsiones,{graficos.CLUB}")), encoding="utf-8")
    with pytest.raises(graficos.ErrorGrafico, match="Barcelona"):
        graficos.dibujar("002-europa", raiz)


def test_un_valor_no_numerico_detiene(raiz):
    tabla = raiz / COLECTIVO
    tabla.write_text(tabla.read_text(encoding="utf-8").replace(",1.2,", ",nan,", 1),
                     encoding="utf-8")
    with pytest.raises(graficos.ErrorGrafico):
        graficos.dibujar("004-colectivo", raiz)


def test_los_puntos_de_un_panel_no_se_tapan(raiz):
    tabla = raiz / EUROPA
    lineas = tabla.read_text(encoding="utf-8").splitlines(keepends=True)
    iguales = [lineas[0]] + [",".join(l.split(",")[:-1]) + ",0.3\n" for l in lineas[1:]]
    tabla.write_text("".join(iguales), encoding="utf-8")
    _, info = graficos.dibujar("002-europa", raiz)
    for panel in info["posiciones"]:
        for i, (x1, y1, r1) in enumerate(panel):
            for x2, y2, r2 in panel[i + 1:]:
                assert (x1 - x2) ** 2 + (y1 - y2) ** 2 >= (r1 + r2) ** 2


def test_el_panel_dice_cuantos_comparables_tiene(raiz):
    svg, _ = graficos.dibujar("002-europa", raiz)
    assert svg.count("el club y 3 comparables") == 6


def test_las_filas_no_llevan_la_columna_publicado(raiz):
    svg, _ = graficos.dibujar("001-filas", raiz)
    assert ">publicado<" not in svg and ">commit<" in svg
