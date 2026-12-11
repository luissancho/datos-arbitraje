"""Lectura fijada de antemano y texto de RESULTADOS.md."""

import io
import re

import pandas as pd
import pytest

from arbitraje import agregados, contiene_vetado, contrastes, correccion, europa, lectura
from arbitraje.contrastes import COLUMNAS, base
from arbitraje.lectura import (
    CABECERA,
    DETECTABLE,
    FRASES,
    NOTAS,
    RECUENTO_FAVORABLE,
    detectable,
    resultados_md,
    resumen,
)
from arbitraje.manifiesto import RAIZ

PERIODO = tuple(range(2018, 2026))
PRIMARIAS, SECUNDARIAS = ("penaltis", "expulsiones"), ("amarillas_por_falta", "faltas", "penaltis_por_tiro")

POTENCIA = pd.read_csv(io.StringIO("""contraste,medida,periodo,clubes,potencia,detectable_min,detectable_max
A,penaltis,2006-2017,7,0.5,1.25,1.4
A,penaltis,2006-2017,7,0.8,1.4,1.55
B,penaltis,2018-2025,11,0.8,1.45,1.65
C,penaltis,2018-2025,11,0.8,2.05,2.5
A,expulsiones,2005-2017,7,0.8,1.4,1.5
B,expulsiones,2018-2025,11,0.8,1.65,1.75
C,expulsiones,2018-2025,11,0.8,2.6,2.8
europa A,penaltis,2006-2017,36,0.8,1.75,
europa A,amarillas_por_falta,2013-2017,9,0.8,,
B,faltas,2018-2025,11,0.8,1.15,1.15
"""))
FALSOS = pd.read_csv(io.StringIO("""contraste,medida,periodo,clubes,simulaciones,tasa
A,faltas,2005-2017,7,1400,0.0007
B,faltas,2018-2025,11,2200,0.0005
europa A,penaltis,2006-2017,36,72000,0.06
europa B,penaltis,2018-2025,34,68000,0.0721
europa A,expulsiones,2005-2017,36,72000,0.0289
europa B,expulsiones,2018-2025,36,72000,0.0144
europa A,amarillas_por_falta,2013-2017,9,18000,0.0
europa B,amarillas_por_falta,2018-2025,36,72000,0.0063
"""))
CAUSA = pd.read_csv(io.StringIO("""contraste,medida,dispersion
A,penaltis,0.997
A,faltas,3.495
B,faltas,3.495
"""))
POR_CLUB = pd.read_csv(io.StringIO("""contraste,medida,periodo,clubes,simulaciones,tasa_min,tasa_max
A,penaltis,2006-2017,7,2000,0.037,0.072
B,penaltis,2018-2025,11,2000,0.0355,0.061
A,expulsiones,2005-2017,7,2000,0.032,0.0705
B,expulsiones,2018-2025,11,2000,0.03,0.065
A,faltas,2005-2017,7,2000,0.0,0.001
B,penaltis_por_tiro,2018-2025,11,2000,0.029,0.09
"""))


def _fila(hipotesis, medida, veredicto="no se rechaza", repeticion="principal", europeo=False, **mas):
    fila = base(hipotesis, medida, repeticion, PERIODO, europeo=europeo)
    fila.update(
        fecha="2026-12-11", commit="abc1234", temporadas=8, partidos=304, efecto=0.0123, ic_bajo=-0.0101,
        ic_alto=0.0345, estadistico=1.2, p=0.2, p_decide=0.2, p_corregida=0.6, veredicto=veredicto,
    )  # fmt: skip
    if europeo:
        fila.update(partidos_europa=80, comparables=35, puesto=12, p_sin_tipificar=0.3, dispersion=0.9)
    elif hipotesis == "C":
        fila.update(veteranos=150, nuevos=140, sin_arbitro=14)
    else:
        fila.update(comparables=110, clubes=60, banda=0.5, p_clubes=0.25, icc=0.05, optimista=False, puesto=20)
    if repeticion != "principal":
        fila["robustez"] = "se mantiene"
    if veredicto.startswith("se rechaza"):
        fila.update(p=0.001, p_decide=0.001, p_corregida=0.006, efecto=0.05 if "favorable" in veredicto.split(", ")[1][:9] else -0.05)
    fila.update(mas)
    return fila


def _principales(**cambios):
    """Los veintiún contrastes principales, todos nulos salvo lo que se diga por identificador."""
    filas = [_fila(h, m) for h in "ABC" for m in PRIMARIAS]
    filas += [_fila(h, m) for h in "ABC" for m in SECUNDARIAS]
    filas += [_fila(h, m, europeo=True) for h in "AB" for m in europa.MEDIDAS]
    for fila in filas:
        if fila["id"] in cambios:
            fila.update(_fila(fila["hipotesis"], fila["medida"], europeo=fila["bloque"] == "europeo", **cambios[fila["id"]]))
    return filas


def _tabla(filas):
    return pd.DataFrame(filas, columns=list(COLUMNAS))


def _texto(filas):
    return resultados_md(_tabla(filas), POTENCIA, FALSOS, CAUSA, POR_CLUB)


A_FAVOR = {"A-penaltis-principal": {"veredicto": "se rechaza, favorable"}}


def test_la_cabecera_es_la_de_la_estructura():
    assert CABECERA == (
        "| id | fecha | tipo | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p | p corregida "
        "| puesto entre placebos | detectable al 80 % | veredicto | commit | publicado |"
    )
    assert CABECERA in _texto(_principales())


def test_resultados_md_del_repositorio_es_el_que_escribe_el_codigo():
    texto = (RAIZ / "RESULTADOS.md").read_text(encoding="utf-8")
    assert CABECERA in texto
    if lectura.SIN_RESULTADOS in texto:  # hasta el desvelado
        assert texto == lectura.sin_resultados()
        assert texto.rstrip().endswith("Todavía no hay resultados: el desvelado no se ha hecho.")


def test_las_frases_cubren_todos_los_veredictos_en_los_tres_ambitos():
    assert {veredicto for _, veredicto in FRASES} == set(contrastes.VEREDICTOS)
    for ambito in ("AB", "C", "europa"):
        assert {v for a, v in FRASES if a == ambito} == set(contrastes.VEREDICTOS[:3])
    assert FRASES[("AB", "no se rechaza")] == (
        "No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable."
    )
    assert FRASES[("C", "no se rechaza")].endswith("Un resultado nulo en C dice muy poco.")
    assert FRASES[("todos", "descriptivo")] == (
        "Dato descriptivo, sin valor p: no hay comparables suficientes o el club no tiene partidos europeos suficientes."
    )


def test_ningun_texto_fijado_usa_vocabulario_vetado():
    for texto in [*FRASES.values(), *NOTAS.values(), DETECTABLE, *lectura.TEXTOS_FIJOS]:
        assert contiene_vetado(texto) == [], texto


def test_detectable_da_el_rango_de_la_potencia_del_80():
    assert detectable(POTENCIA, "A", "penaltis") == (1.4, 1.55)
    assert detectable(POTENCIA, "europa A", "penaltis") == (1.75, None)
    assert detectable(POTENCIA, "europa A", "amarillas_por_falta") == (None, None)
    assert detectable(POTENCIA, "C", "faltas") == (None, None)


def test_un_nulo_lleva_el_detectable_por_su_extremo_alto():
    texto = _texto(_principales())
    assert "que los penaltis a favor se multipliquen por 1,55 o más" in texto
    assert "que las expulsiones del rival se multipliquen por 2,80 o más" in texto
    assert RECUENTO_FAVORABLE["faltas"] == "las faltas del rival"


def test_detectable_sin_maximo():
    assert lectura.frase_detectable("penaltis", 1.75, None) == (
        "Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 1,75 o más, "
        "y en algún club ni multiplicándose por 3."
    )
    assert lectura.frase_detectable("penaltis", None, None) == "Sin cifra de efecto detectable."
    assert lectura.frase_detectable("faltas", 1.15, 1.2) == (
        "Efecto detectable 8 de cada 10 veces: que las faltas del rival se multipliquen por 1,20 o más."
    )


def test_el_resumen_empieza_por_lo_que_no_rechaza():
    texto = resumen(_tabla(_principales(**A_FAVOR)))
    assert texto.index("`B-penaltis-principal`") < texto.index("`A-penaltis-principal`")
    titulos = [
        "Contrastes que no rechazan o que rechazan con efecto desfavorable",
        "Contrastes que rechazan con efecto favorable",
        "Lo que no se puede concluir",
    ]
    posiciones = [texto.index(titulo) for titulo in titulos]
    assert posiciones == sorted(posiciones)
    # Un rechazo con efecto desfavorable va con los que no rechazan, antes que los favorables.
    contrario = resumen(_tabla(_principales(**{"B-expulsiones-principal": {"veredicto": "se rechaza, desfavorable"}}, **A_FAVOR)))
    assert contrario.index("`B-expulsiones-principal`") < contrario.index(titulos[1]) < contrario.index("`A-penaltis-principal`")


def test_una_lista_vacia_dice_ninguno():
    texto = resumen(_tabla(_principales()))
    favorable = texto.split("Contrastes que rechazan con efecto favorable")[1].split("Lo que no se puede concluir")[0]
    assert favorable.strip().strip("*").strip() == "Ninguno."


def test_lo_que_no_se_puede_concluir_lleva_descriptivos_sin_contraste_y_nulos_de_c_y_de_europa():
    cambios = {
        "europa-A-amarillas_por_falta-principal": {"veredicto": "descriptivo", "p": None, "p_decide": None, "p_corregida": None},
        "B-faltas-principal": {"veredicto": "sin contraste", "motivo": "SinComparables"},
    }
    ultima = resumen(_tabla(_principales(**cambios))).split("Lo que no se puede concluir")[1]
    for identificador in ("europa-A-amarillas_por_falta-principal", "B-faltas-principal", "C-penaltis-principal",
                          "europa-B-penaltis-principal"):  # fmt: skip
        assert f"`{identificador}`" in ultima
    assert "`A-penaltis-principal`" not in ultima and "`B-penaltis-principal`" not in ultima


def test_el_resumen_acaba_con_las_repeticiones_que_cambian():
    filas = _principales()
    filas.append(_fila("A", "penaltis", repeticion="sin_publico", robustez="cambia", veredicto="se rechaza, favorable"))
    filas.append(_fila("A", "penaltis", repeticion="con_tiros"))
    texto = resumen(_tabla(filas))
    final = texto.split("Lo que no se puede concluir")[1]
    assert "`A-penaltis-sin_publico` (confirmatorio): se rechaza, favorable" in final and "A-penaltis-con_tiros" not in texto


def test_el_resumen_dice_de_que_bloque_es_cada_contraste():
    # El protocolo no deja mezclar confirmatorio y secundario, ni presentar el control europeo en su lugar.
    favorable = {"veredicto": "se rechaza, favorable"}
    filas = _principales(**{"A-amarillas_por_falta-principal": favorable, "europa-B-penaltis-principal": favorable})
    filas.append(_fila("B", "faltas", repeticion="sin_publico", robustez="cambia"))
    texto = resumen(_tabla(filas))
    assert "- `A-penaltis-principal` (confirmatorio): no se rechaza" in texto
    assert "- `A-amarillas_por_falta-principal` (secundario): se rechaza, favorable" in texto
    assert "- `europa-B-penaltis-principal` (secundario, control europeo): se rechaza, favorable" in texto
    assert "- `B-faltas-sin_publico` (secundario): no se rechaza" in texto
    elementos = [linea for linea in texto.splitlines() if linea.startswith("- `")]
    de_bloque = r"^- `[^`]+` \((confirmatorio|secundario|secundario, control europeo)\): "
    assert len(elementos) > 21 and all(re.search(de_bloque, elemento) for elemento in elementos)


def test_los_bloques_no_se_mezclan():
    filas = _principales()
    filas.append(_fila("A", "penaltis", repeticion="sin_publico"))
    texto = _texto(filas)
    assert texto.index("## Resumen") < texto.index("## Confirmatorio") < texto.index("## Secundario") < texto.index("## Robustez")
    confirmatorio = texto.split("## Confirmatorio")[1].split("## Secundario")[0]
    secundario = texto.split("## Secundario")[1].split("## Robustez")[0]
    assert "| A-penaltis-principal |" in confirmatorio and "faltas" not in confirmatorio.replace("amarillas por falta", "")
    assert "| A-faltas-principal |" in secundario and "| europa-A-penaltis-principal |" in secundario
    assert "| A-penaltis-principal |" not in secundario
    assert "| A-penaltis-sin_publico |" in texto.split("## Robustez")[1]
    assert "| A-penaltis-sin_publico |" not in confirmatorio


def test_las_filas_van_en_el_orden_del_protocolo_y_no_por_resultado():
    filas = _principales(**{"C-expulsiones-principal": {"veredicto": "se rechaza, favorable"}})
    texto = _texto(list(reversed(filas)))
    confirmatorio = texto.split("## Confirmatorio")[1].split("## Secundario")[0]
    ids = re.findall(r"^\| ([^ ]+) \|", confirmatorio, flags=re.MULTILINE)
    assert ids == ["id"] + [f"{h}-{m}-principal" for h in "ABC" for m in PRIMARIAS]


def test_las_celdas_de_cada_ambito_llevan_denominador_y_comparables():
    texto = _texto(_principales())
    de = {linea.split(" | ")[0].strip("| "): linea for linea in texto.splitlines() if linea.startswith("| ")}
    liga = de["A-penaltis-principal"]
    assert "| 304 partidos en 8 temporadas | 110 club-temporadas de 60 clubes; banda 0,5 |" in liga
    assert "| 20 de 61; p por clubes 0,2500 |" in liga and "| +0,0123 | de -0,0101 a +0,0345 | 0,2000 | 0,6000 |" in liga
    assert "| confirmatorio | A | penaltis | 2018/19–2025/26 |" in liga and "| abc1234 |" in liga
    mecanismo = de["C-expulsiones-principal"]
    assert "| 150 con veteranos, 140 con nuevos, 14 sin árbitro | permutaciones dentro de cada temporada |" in mecanismo
    europea = de["europa-B-amarillas_por_falta-principal"]
    assert "| secundario | B (control europeo) | amarillas por falta |" in europea
    assert "| 304 de liga en 8 temporadas y 80 europeos | 35 clubes |" in europea and "| 12 de 36 |" in europea


def test_el_optimista_se_dice_en_la_celda_del_valor_p():
    cambios = {"A-penaltis-principal": {"optimista": True, "icc": 0.3, "p_decide": 0.25}}
    assert "| 0,2000 (optimista; decide el de clubes) |" in _texto(_principales(**cambios))


def test_un_sin_contraste_lleva_su_motivo_y_un_descriptivo_no_lleva_valor_p():
    vacia = dict.fromkeys(("efecto", "ic_bajo", "ic_alto", "p", "p_decide", "p_corregida", "partidos", "temporadas",
                           "comparables", "clubes", "banda", "p_clubes", "puesto"))  # fmt: skip
    cambios = {
        "B-faltas-principal": {"veredicto": "sin contraste", "motivo": "SinComparables", **vacia},
        "europa-A-amarillas_por_falta-principal": {
            "veredicto": "descriptivo", "p": None, "p_decide": None, "p_corregida": None, "p_sin_tipificar": None,
        },
    }
    texto = _texto(_principales(**cambios))
    assert "sin contraste (SinComparables)" in texto
    assert "Sin contraste: no pudo calcularse, por el motivo que se indica." in texto
    assert (
        "Dato descriptivo, sin valor p: no hay comparables suficientes o el club no tiene partidos europeos suficientes."
        in texto
    )
    assert "nan" not in texto.lower() and "None" not in texto


def test_los_decimales_van_con_coma_y_no_hay_codigos():
    texto = _texto(_principales(**A_FAVOR))
    for linea in texto.splitlines():
        if linea.startswith(("| ", "- ")):
            assert not re.search(r"\d\.\d", linea), linea
    assert not agregados._CODIGO.search(texto)
    assert contiene_vetado(texto) == []


def test_la_nota_de_persistencia_solo_sale_si_b_y_c_no_rechazan():
    assert "Ni B ni C rechazan." in _texto(_principales(**A_FAVOR))
    for identificador in ("B-penaltis-principal", "C-expulsiones-principal"):
        con_rechazo = _principales(**{identificador: {"veredicto": "se rechaza, desfavorable"}})
        assert "Ni B ni C rechazan." not in _texto(con_rechazo)
    sin_calcular = _principales(**{"C-penaltis-principal": {"veredicto": "sin contraste", "motivo": "SinGrupo"}})
    assert "Ni B ni C rechazan." not in _texto(sin_calcular)


def test_las_notas_fijas_del_bloque_confirmatorio():
    confirmatorio = _texto(_principales()).split("## Confirmatorio")[1].split("## Secundario")[0]
    assert NOTAS["periodo_a"] in confirmatorio and NOTAS["direccion"] in confirmatorio and NOTAS["rival"] in confirmatorio
    # El efecto detectable de los dos contrastes primarios de C, por su extremo alto (precisión 15).
    assert (
        "Hipótesis C. Solo detectaría que los penaltis a favor se multiplican por 2,50 o más y las expulsiones "
        "del rival por 2,80 o más. Un resultado nulo dice muy poco."
    ) in confirmatorio
    # El nivel del contraste, club a club, en los cuatro primarios de A y de B.
    assert "rechazaron entre 0,0300 y 0,0720 de las veces en la simulación, según el club" in confirmatorio
    assert NOTAS["direccion"].endswith("en C, solo en los partidos con árbitro veterano, y en el control europeo, solo en los de liga.")
    # Hacia dónde cuenta el puesto.
    assert lectura.PUESTO in confirmatorio and "el puesto 1 es el del estadístico más alto" in lectura.PUESTO
    # Las notas van antes de las cifras.
    assert confirmatorio.index(NOTAS["periodo_a"]) < confirmatorio.index(CABECERA)


def test_la_nota_de_faltas_lleva_sus_tasas_y_su_dispersion():
    secundario = _texto(_principales()).split("## Secundario")[1].split("## Robustez")[0]
    assert "rechazó 0,0007 de las veces en A y 0,0005 en B en la simulación, muy por debajo de 0,05" in secundario
    assert "es 3,495 veces la que espera el modelo" in secundario


def test_la_nota_europea_saca_sus_cifras_de_las_filas_y_de_los_csv():
    cambios = {
        "europa-A-amarillas_por_falta-principal": {
            "veredicto": "descriptivo", "p": None, "p_decide": None, "p_corregida": None, "comparables": 8,
        },
        "europa-B-penaltis-principal": {"comparables": 33},
    }
    texto = _texto(_principales(**cambios))
    extremos = correccion.extremos_necesarios([35, 35, 35, 33, 35])
    assert extremos is not None
    assert (
        "Control europeo. Con entre 33 y 35 clubes comparables, el valor p no baja de 0,0278; con la corrección "
        f"entre los 5 contrastes que tienen valor p, solo se rechaza alguno si el club es el más extremo de todos en {extremos} o más. "
        "La tasa de rechazos simulada sin efecto, de 0,0063 a 0,0721, no mide el nivel del contraste"
    ) in texto
    # El valor p sin tipificar y la dispersión van debajo de la tabla.
    assert "`europa-B-penaltis-principal`: valor p sin tipificar 0,3000; dispersión de los comparables 0,900" in texto


def test_si_ningun_contraste_europeo_puede_rechazar_la_nota_lo_dice():
    pocos = {f"europa-{h}-{m}-principal": {"comparables": 19} for h in "AB" for m in europa.MEDIDAS}
    assert correccion.extremos_necesarios([19] * 6) is None
    assert "contrastes que tienen valor p, no puede rechazarse ninguno. La tasa" in _texto(_principales(**pocos))


def test_sin_ningun_valor_p_europeo_la_nota_lo_dice():
    sin_p = {"veredicto": "descriptivo", "p": None, "p_decide": None, "p_corregida": None, "p_sin_tipificar": None}
    texto = _texto(_principales(**{f"europa-{h}-{m}-principal": sin_p for h in "AB" for m in europa.MEDIDAS}))
    assert lectura.SIN_VALOR_P_EUROPEO in texto and "el valor p no baja de" not in texto


def test_un_nulo_de_faltas_avisa_de_que_su_cifra_es_optimista():
    lineas = [linea for linea in _texto(_principales()).splitlines() if linea.startswith("- `") and "No se rechaza" in linea]
    de = {linea.split("`")[1]: linea for linea in lineas}
    assert de["B-faltas-principal"].endswith("por 1,15 o más. Esa cifra es optimista: véase la nota de faltas.")
    assert de["A-faltas-principal"].endswith("Sin cifra de efecto detectable.")
    assert "optimista" not in de["B-penaltis-principal"] and "optimista" not in de["C-penaltis-principal"]


def test_la_robustez_lleva_la_repeticion_y_su_veredicto():
    filas = _principales()
    filas.append(_fila("A", "penaltis", repeticion="sin_publico", robustez="cambia", veredicto="se rechaza, favorable"))
    filas.append(_fila("B", "expulsiones", repeticion="con_tiros"))
    robustez = _texto(filas).split("## Robustez")[1]
    assert "| A-penaltis-sin_publico | sin_publico |" in robustez and "| se rechaza, favorable | cambia |" in robustez
    assert "| B-expulsiones-con_tiros | con_tiros |" in robustez and "| no se rechaza | se mantiene |" in robustez


def test_la_tabla_de_robustez_dice_el_bloque_de_cada_repeticion():
    filas = _principales()
    filas.append(_fila("A", "penaltis", repeticion="sin_publico"))
    filas.append(_fila("A", "faltas", repeticion="sin_publico"))
    filas.append(_fila("B", "penaltis", repeticion="solo_grupos", europeo=True))
    robustez = _texto(filas).split("## Robustez")[1]
    assert "| id | repetición | bloque | fecha |" in robustez
    assert "| A-penaltis-sin_publico | sin_publico | confirmatorio |" in robustez
    assert "| A-faltas-sin_publico | sin_publico | secundario |" in robustez
    assert "| europa-B-penaltis-solo_grupos | solo_grupos | secundario, control europeo |" in robustez


def test_sin_la_tasa_por_club_de_un_primario_no_hay_nota_de_nivel():
    sin_una = POR_CLUB[~((POR_CLUB["contraste"] == "B") & (POR_CLUB["medida"] == "expulsiones"))]
    with pytest.raises(ValueError, match="tasa por club"):
        resultados_md(_tabla(_principales()), POTENCIA, FALSOS, CAUSA, sin_una)


def test_sin_repeticiones_el_bloque_de_robustez_lo_dice():
    assert _texto(_principales()).split("## Robustez")[1].strip().endswith("Ninguna.")


def test_el_readme_del_analisis_lleva_la_lectura_fijada_tal_cual():
    readme = (RAIZ / "analisis/006-contrastes/README.md").read_text(encoding="utf-8")
    for clave, frase in lectura.FRASES.items():
        assert frase in readme, clave
    for clave, nota in lectura.NOTAS.items():
        assert nota in readme, clave
    de_un_nulo = (lectura.DETECTABLE, lectura.DETECTABLE_SIN_MAXIMO, lectura.SIN_DETECTABLE, lectura.CIFRA_OPTIMISTA)
    for frase in (*de_un_nulo, lectura.SIN_VALOR_P_EUROPEO, *lectura.TITULOS, lectura.PUESTO):
        assert frase in readme, frase
