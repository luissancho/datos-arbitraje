"""El texto fijado del análisis 011, con cifras inventadas."""

from pathlib import Path

import datos_de_prueba_escalera as datos
import escalera
import familias
import pandas as pd
import pytest
import relato

from arbitraje import contiene_vetado

CARPETA = Path(__file__).resolve().parent
PLAN = (CARPETA.parents[1] / "docs" / "planes" / "plan-06c.md").read_text(encoding="utf-8")
DESCRIPCIONES = {
    "h_celda": "Alguien, penaltis de prueba",
    "h_ninguna": "Otro, expulsiones de prueba",
    "h_contraste": "Un tercero, amarillas de prueba",
}
SIN_COPIA = dict.fromkeys(escalera.COPIADAS)


def _fila(**campos) -> dict:
    """Un hecho de penaltis que es una celda del barrido; las cifras son inventadas y cuadran."""
    base = {
        "hecho": "h_celda", "tercero": "Alguien", "medida": "penaltis", "desde": 2015,
        "hasta": 2017, "corte": None, "partidos_de_la_ventana": 100, "partidos_del_cotejo": 100,
        "partidos": 100, "favor": 30, "contra": 10, "saldo": 20, "favor_media": 15.04,
        "contra_media": 14.96, "saldo_media": 0.08, "favor_esperado": 24.26,
        "contra_esperado": 18.591, "saldo_esperado": 5.669, "anomalia": 14.331, "efecto": 0.14331,
        "partidos_con_tiros": 98, "efecto_con_tiros": 0.0512, "referencia": "celda",
        "contraste": None, "comparables": 104, "clubes": 17, "banda": 0.5, "puesto": 1,
        "estadistico": 2.9, "p_decide": 0.0032, "por_clubes": False, "minimo": 1 / 10001,
        "podia_destacar": False, "m": 22816, "p_corregida": 0.3476, "veredicto": "no se destaca",
        "ya_visto": "1, 18",
    }  # fmt: skip
    return {**base, **campos}


NINGUNA = {
    **SIN_COPIA, "hecho": "h_ninguna", "tercero": "Otro", "medida": "expulsiones", "desde": 2013,
    "hasta": 2019, "corte": "2020-02-03", "favor": 40, "contra": 14, "saldo": 26,
    "favor_media": 21.5, "contra_media": 20.5, "saldo_media": 1.0, "favor_esperado": None,
    "contra_esperado": None, "saldo_esperado": 12.44, "anomalia": 13.56, "efecto": 0.1356,
    "partidos_con_tiros": 100, "efecto_con_tiros": -0.0049, "referencia": "ninguna",
}  # fmt: skip
CONTRASTE = {
    **SIN_COPIA, "hecho": "h_contraste", "tercero": "Un tercero", "medida": "amarillas_por_falta",
    "desde": 2005, "hasta": 2017, "favor": 1200, "contra": 1000, "saldo": 200,
    "favor_media": 1100.0, "contra_media": 1100.0, "saldo_media": 0.0, "favor_esperado": None,
    "contra_esperado": None, "saldo_esperado": 208.99, "anomalia": -8.99, "efecto": -0.0899,
    "partidos_con_tiros": None, "efecto_con_tiros": None, "referencia": "contraste",
    "contraste": "A-amarillas_por_falta-principal", "comparables": 106, "clubes": 17,
    "banda": 0.5, "puesto": 13, "estadistico": -0.9, "p_decide": 0.5, "por_clubes": True,
    "p_corregida": 0.75, "veredicto": "no se rechaza",
}  # fmt: skip


def _escalera(*filas: dict) -> pd.DataFrame:
    filas = filas or (_fila(), _fila(**NINGUNA), _fila(**CONTRASTE))
    tabla = pd.DataFrame(list(filas), columns=escalera.ESCALERA)
    return tabla.astype({columna: "Int64" for columna in escalera.ENTERAS})


def _familias(hecho: str = "h_celda", **cambios) -> pd.DataFrame:
    """Las nueve familias de una celda inventada: cuatro por debajo con BH y tres con Holm."""
    columnas = {
        "familia": list(familias.FAMILIAS),
        "celdas": [1, 4, 9, 27, 54, 279, 500, 4429, 22816],
        "p": [0.0032] * 9,
        "p_bh": [0.0032, 0.0128, 0.0288, 0.0432, 0.07, 0.15, 0.2, 0.3, 0.3476],
        "p_holm": [0.0032, 0.0128, 0.0288, 0.0864, 0.1728, 0.8928, 1.0, 1.0, 1.0],
        "podia_sola": [True] * 7 + [False] * 2,
        "fijada_antes": [False] * 8 + [True],
        **cambios,
    }
    tabla = pd.DataFrame(columnas).assign(hecho=hecho)
    tabla["debajo_bh"] = tabla["p_bh"] < 0.05
    tabla["debajo_holm"] = tabla["p_holm"] < 0.05
    return tabla[["hecho", *familias.CORREGIDAS]]


def _clubes(hecho: str = "h_celda") -> pd.DataFrame:
    filas = [
        (hecho, "liga", "todos", 19, 3, 2, 1), (hecho, "cinco_ligas", "todos", 97, 21, 12, 10),
        (hecho, "liga", "completos", 5, 1, 1, 0), (hecho, "cinco_ligas", "completos", 40, 9, 5, 4),
    ]  # fmt: skip
    return pd.DataFrame(filas, columns=["hecho", *familias.CLUBES])


def _contrastes(*otros: dict, **del_secundario) -> pd.DataFrame:
    a, b = "2005/06–2017/18", "2018/19–2025/26"
    secundario = {
        "tipo": "secundario", "periodo": a, "clubes": 17, "comparables": 106, "puesto": 13,
        "p_corregida": 0.75, "optimista": True, **del_secundario,
    }  # fmt: skip
    return datos.contrastes([
        datos.contraste("A-penaltis-principal", 456, 0.0201, periodo="2006/07–2017/18", clubes=17),
        datos.contraste("A-expulsiones-principal", 494, 0.0427, periodo=a),
        datos.contraste("B-penaltis-principal", 304, -0.0219, periodo=b),
        datos.contraste("B-expulsiones-principal", 304, 0.0239, periodo=b),
        datos.contraste("A-amarillas_por_falta-principal", 494, -0.0899, **secundario),
        datos.contraste("A-expulsiones-sin_publico", 494, 0.04, tipo="robustez", periodo=a),
        *otros,
    ])  # fmt: skip


def _texto(tabla: pd.DataFrame | None = None, **cambios) -> str:
    partes = {
        "peldanos": _escalera() if tabla is None else tabla, "corregidas": _familias(),
        "clubes": _clubes(), "contrastes": _contrastes(), "descripciones": DESCRIPCIONES,
        **cambios,
    }  # fmt: skip
    return relato.texto(**partes)


def _parrafo(texto: str, hecho: str) -> str:
    marca = f"**{DESCRIPCIONES[hecho]}.**"
    return next(linea for linea in texto.splitlines() if linea.startswith(marca))


def test_empieza_por_lo_que_no_respalda_la_sospecha():
    texto = _texto()
    principio = relato.ENTRADA + "\n\n" + relato.CABECERA + "\n| A-penaltis-principal |"
    assert texto.startswith(principio)
    assert "ninguno rechaza (`RESULTADOS.md`)" in relato.ENTRADA
    citados = [linea for linea in texto.splitlines() if linea.startswith(("| A-", "| B-"))]
    filas = [linea.split(" | ")[0] for linea in citados]
    assert filas == [f"| {contraste}" for contraste in relato.CONTRASTES]
    assert texto.index("| A-amarillas_por_falta-principal |") < texto.index(relato.PUENTE)
    assert texto.index(relato.PUENTE) < texto.index("**Alguien, penaltis de prueba.**")
    assert texto.endswith(relato.CIERRE)


def test_las_filas_de_los_contrastes_son_las_de_la_tabla():
    lineas = _texto().splitlines()
    assert lineas[4] == (
        "| A-penaltis-principal | confirmatorio | 2006/07–2017/18 | +0,0201 | 456 "
        "| 110 club-temporadas de 17 clubes | 2 de 18 | 0,3492 | no se rechaza |"
    )
    assert lineas[8] == (
        "| A-amarillas_por_falta-principal | secundario | 2005/06–2017/18 | -0,0899 | 494 "
        "| 106 club-temporadas de 17 clubes | 13 de 18 | 0,7500 | no se rechaza |"
    )


def test_las_frases_son_las_del_plan():
    anexos = PLAN[PLAN.index("## Anexo B: las familias") : PLAN.index("## Parte I:")]
    frases = [valor for nombre, valor in vars(relato).items()
              if nombre.isupper() and isinstance(valor, str)]  # fmt: skip
    frases += [valor for valor in relato.EXPOSICION.values() if valor]
    frases += list(relato.NOMBRES_DE_FAMILIA.values())
    assert len(frases) > 25
    assert [frase for frase in frases if frase not in anexos] == []
    for a_favor, en_contra in relato.NOMBRES_DE_LADO.values():
        assert f"«{a_favor}» y «{en_contra}»" in anexos
    assert set(relato.NOMBRES_DE_FAMILIA) == set(familias.FAMILIAS)


def test_se_detiene_si_algun_contraste_rechaza():
    de_mas = datos.contraste("C-expulsiones-principal", 300, 0.2, veredicto="se rechaza, favorable")
    with pytest.raises(relato.FraseFalsa):
        _texto(contrastes=_contrastes(de_mas))
    for sin_uno in relato.CONTRASTES:
        tabla = _contrastes()
        with pytest.raises(relato.FraseFalsa):
            _texto(contrastes=tabla[tabla["id"] != sin_uno])
    repetido = pd.concat([_contrastes(), _contrastes().iloc[[0]]], ignore_index=True)
    with pytest.raises(relato.FraseFalsa):
        _texto(contrastes=repetido)


def test_los_contrastes_citados_tienen_que_cubrir_los_anos_de_cada_hecho():
    with pytest.raises(relato.FraseFalsa):
        _texto(_escalera(_fila(**{**NINGUNA, "desde": 2004})))
    with pytest.raises(relato.FraseFalsa):
        _texto(_escalera(_fila(desde=2005, hasta=2007)))


def test_cuadra_con_los_cinco():
    texto, tabla = _texto(), _contrastes()
    relato.cuadra_con_resultados(texto, datos.resultados_md(tabla))
    for contraste in relato.CONTRASTES:
        for columna, valor in (
            ("efecto", "0.5"), ("puesto", "5"), ("veredicto", "descriptivo"), ("partidos", "7"),
            ("tipo", "otro"), ("p_corregida", "0.9"), ("comparables", "99"),
            ("periodo", "2001/02–2017/18"),
        ):  # fmt: skip
            otra = tabla.copy()
            otra.loc[otra["id"] == contraste, columna] = valor
            with pytest.raises(relato.FraseFalsa):
                relato.cuadra_con_resultados(texto, datos.resultados_md(otra))
        with pytest.raises(relato.FraseFalsa):
            sin_el = datos.resultados_md(tabla[tabla["id"] != contraste])
            relato.cuadra_con_resultados(texto, sin_el)


def test_la_nota_solo_si_no_podia_rechazar():
    nota = (
        relato.CONVENCION + " `A-amarillas_por_falta-principal` no podía rechazar en ningún "
        "sentido: decide el valor p por clubes, que con 17 comparables no baja de 0,0556."
    )
    assert nota in _texto().splitlines()
    sin_nota = _texto(contrastes=_contrastes(optimista=False))
    assert relato.CONVENCION in sin_nota.splitlines()
    assert "no podía rechazar" not in sin_nota
    with pytest.raises(relato.FraseFalsa):
        _texto(contrastes=_contrastes(clubes=20))


def test_el_parrafo_de_una_celda_entero():
    assert _parrafo(_texto(), "h_celda") == (
        "**Alguien, penaltis de prueba.** En 100 partidos: 30 penaltis a favor y 10 penaltis en "
        "contra; saldo, +20. Un equipo medio de su liga y temporada, en esos mismos partidos y en "
        "el mismo campo, habría tenido 15,0 y 15,0. El modelo, que cuenta además con la fuerza de "
        "los dos equipos, espera 24,3 y 18,6; saldo, +5,7. La diferencia entre el saldo y lo que "
        "espera el modelo es +14,3: +0,1433 por partido. Con los tiros de los dos equipos en el "
        "modelo, +0,0512 por partido (98 partidos). Es una celda del barrido: entre sus "
        "comparables (104 club-temporadas de 17 clubes) es el 1 de 18, con un valor p sin "
        "corregir de 0,0032 y una p corregida entre las 22.816 celdas de 0,3476: no se destaca. "
        "En el barrido esa celda no podía destacarse sola: su valor p no baja de 1 entre 10.001, "
        "y sola habría necesitado uno menor que 0,05 dividido entre 22.816. Que no se destaque no "
        "dice que el trato sea normal. Su ventana estaba en «Lo ya visto» (n.º 1, 18): se conocía "
        "antes de calcular."
    )


def test_cada_hecho_dice_su_referencia():
    texto = _texto()
    de_celda, de_ninguna, de_contraste = (
        _parrafo(texto, hecho) for hecho in ("h_celda", "h_ninguna", "h_contraste")
    )
    es_celda, es_contraste, es_ninguna = (
        "Es una celda del barrido", "Es la ventana del contraste", "no es la de ningún contraste",
    )  # fmt: skip
    assert es_celda in de_celda and es_contraste not in de_celda and es_ninguna not in de_celda
    assert es_ninguna in de_ninguna and es_celda not in de_ninguna
    assert es_contraste not in de_ninguna
    assert de_ninguna.endswith(
        "no hay ninguna familia fijada sobre la que corregir un valor p, y no se da ninguno. Sin "
        "comparables, esa diferencia no dice si es mucha o poca para un equipo de su nivel: eso lo "
        "miden los contrastes de sus periodos, en la tabla de arriba."
    )
    assert de_contraste.endswith(
        "Es la ventana del contraste `A-amarillas_por_falta-principal`, que está en la tabla de "
        "arriba."
    )
    assert es_celda not in de_contraste and es_ninguna not in de_contraste


def test_el_contraste_de_un_hecho_tiene_que_estar_en_la_tabla_de_arriba():
    de_otro = {**CONTRASTE, "contraste": "A-expulsiones-sin_publico"}
    with pytest.raises(relato.FraseFalsa):
        _texto(_escalera(_fila(**de_otro)))


def test_lo_esperado_por_lado_solo_en_penaltis():
    texto = _texto()
    de_expulsiones = _parrafo(texto, "h_ninguna")
    assert de_expulsiones.startswith(
        "**Otro, expulsiones de prueba.** En 100 partidos: 40 expulsiones del rival y 14 "
        "expulsiones propias; saldo, +26. Un equipo medio de su liga y temporada, en esos mismos "
        "partidos y en el mismo campo, habría tenido 21,5 y 20,5. El modelo, que cuenta además "
        "con la fuerza de los dos equipos, espera un saldo de +12,4. De cada lado por separado no "
        "se da lo que espera: en esta medida falla por lado en los partidos muy desiguales y solo "
        "se compensa en el saldo (`analisis/004-elo-y-modelo/README.md`). La diferencia entre el "
        "saldo y lo que espera el modelo es +13,6: +0,1356 por partido. Con los tiros de los dos "
        "equipos en el modelo, -0,0049 por partido (100 partidos). Su ventana no es"
    )
    de_amarillas = _parrafo(texto, "h_contraste")
    assert "1.200 amarillas del rival y 1.000 amarillas propias; saldo, +200." in de_amarillas
    assert (
        "con la fuerza de los dos equipos y con las faltas que comete cada uno, espera un saldo "
        "de +209,0." in de_amarillas
    )
    assert "es -9,0: -0,0899 por partido. Es la ventana" in de_amarillas
    assert "Con los tiros" not in de_amarillas
    assert ", espera 24,3 y 18,6; saldo, +5,7." in _parrafo(texto, "h_celda")


def test_la_frase_de_la_celda_dice_lo_que_dice_la_tabla():
    destacada = _fila(veredicto="se destaca", podia_destacar=True, ya_visto=None)
    parrafo = _parrafo(_texto(_escalera(destacada)), "h_celda")
    assert parrafo.endswith("y una p corregida entre las 22.816 celdas de 0,3476: se destaca.")
    assert "no podía destacarse sola" not in parrafo and "Lo ya visto" not in parrafo
    with pytest.raises(relato.FraseFalsa):
        _texto(_escalera(_fila(veredicto="se destaca")))
    with pytest.raises(relato.FraseFalsa):
        _texto(_escalera(_fila(minimo=1e-7)))


def test_con_menos_partidos_que_la_ventana_lo_dice():
    con_menos = _parrafo(_texto(_escalera(_fila(partidos_de_la_ventana=103))), "h_celda")
    assert " En la ventana hay 103 partidos; el modelo solo tiene dato de 100." in con_menos
    assert "En la ventana hay" not in _parrafo(_texto(), "h_celda")


def test_la_tabla_de_las_familias():
    lineas = _texto().splitlines()
    desde = lineas.index(relato.S_SEGUN)
    assert lineas[desde + 2 : desde + 4] == relato.CABECERA_DE_FAMILIAS.splitlines()
    assert lineas[desde + 4 : desde + 13] == [
        "| Sola, como si fuera la única prevista | 1 | 0,0032 | 0,0032 | sí |",
        (
            "| Las ventanas del club de esa medida y longitud dentro del periodo de su hipótesis "
            "| 4 | 0,0128 | 0,0128 | sí |"
        ),
        "| Las ventanas del club de esa medida y longitud | 9 | 0,0288 | 0,0288 | sí |",
        "| Las ventanas del club de esa medida | 27 | 0,0432 | 0,0864 | sí |",
        "| Las ventanas del club de penaltis y de expulsiones | 54 | 0,0700 | 0,1728 | sí |",
        "| Todas las celdas del club | 279 | 0,1500 | 0,8928 | sí |",
        (
            "| Las ventanas de esa medida y longitud de todos los clubes de su liga | 500 "
            "| 0,2000 | 1,0000 | sí |"
        ),
        "| Todas las celdas de su liga | 4.429 | 0,3000 | 1,0000 | no |",
        "| Toda la rejilla del barrido | 22.816 | 0,3476 | 1,0000 | no |",
    ]
    assert lineas[desde + 14].startswith(
        "Con Benjamini-Hochberg queda por debajo de 0,05 en 4 de las 9 familias; con Holm, en 3. "
        "Solo la última, la rejilla entera, se fijó antes de ver ninguna celda."
    )
    assert lineas.count(relato.S_SEGUN) == 1


def test_los_recuentos_de_las_familias():
    sin_la_del_periodo = _familias().iloc[[0, 2, 3, 4, 5, 6, 7, 8]]
    texto = _texto(corregidas=sin_la_del_periodo)
    assert "queda por debajo de 0,05 en 3 de las 8 familias; con Holm, en 2." in texto
    for columna in ("p_bh", "p_holm"):
        valores = _familias()[columna].tolist()
        with pytest.raises(relato.FraseFalsa):
            _texto(corregidas=_familias(**{columna: [*valores[:8], 0.04]}))
    with pytest.raises(relato.FraseFalsa):
        _texto(corregidas=_familias().iloc[:8])
    with pytest.raises(relato.FraseFalsa):
        _texto(corregidas=_familias(fijada_antes=[True] * 9))
    with pytest.raises(relato.FraseFalsa):
        _texto(corregidas=_familias(hecho="otro"))
    with pytest.raises(relato.FraseFalsa):
        _texto(corregidas=_familias().iloc[[1, 0, 2, 3, 4, 5, 6, 7, 8]])
    for columna in ("debajo_bh", "debajo_holm"):
        with pytest.raises(relato.FraseFalsa):
            _texto(corregidas=_familias().assign(**{columna: False}))


def test_los_clubes_con_alguna_ventana_igual():
    assert (
        "Clubes con alguna ventana de 3 temporadas de penaltis con un valor p igual o menor, sin "
        "contar al FC Barcelona: en La Liga, 3 de 19 (2 con el efecto a favor y 1 en contra); en "
        "las cinco ligas, 21 de 97 (12 y 10). Entre los clubes que tienen tantas ventanas de esas "
        "como el que más de su liga: 1 de 5 en La Liga y 9 de 40 en las cinco. Es un recuento, no "
        "una probabilidad: la medida y la longitud vienen de la cifra del tercero, no de un "
        "criterio fijado antes, y las ventanas de un mismo club comparten temporadas."
    ) in _texto().splitlines()
    with pytest.raises(relato.FraseFalsa):
        _texto(clubes=_clubes().iloc[:3])
    with pytest.raises(relato.FraseFalsa):
        _texto(_escalera(_fila(desde=2016, hasta=2016)))


def test_dos_sumas_iguales_se_escriben_igual():
    # En coma flotante, 20,95 sumado en otro orden sale 20,950000000000003: es la misma cifra.
    assert relato._decimal(20.95) == relato._decimal(20.950000000000003) == "21,0"
    assert relato._decimal(16.55) == relato._decimal(16.549999999999997) == "16,6"
    assert relato._decimal(-20.95, signo=True) == "-21,0"
    assert relato._decimal(20.9499, 1) == "20,9" and relato._decimal(20.85) == "20,9"
    assert relato._decimal(0.00005, 4) == "0,0001" and relato._decimal(0.000049, 4) == "0,0000"
    assert relato._decimal(1272.3957651017017) == "1.272,4"
    iguales = _fila(favor_media=20.95, contra_media=20.950000000000003)
    assert "habría tenido 21,0 y 21,0." in _parrafo(_texto(_escalera(iguales)), "h_celda")


def test_los_numeros_van_con_coma_y_sus_decimales():
    assert relato._decimal(24.26) == "24,3"
    assert relato._decimal(5.669, signo=True) == "+5,7"
    assert relato._decimal(-0.04, signo=True) == "0,0"
    assert relato._decimal(0.14331, 4, signo=True) == "+0,1433"
    assert relato._decimal(-0.0899, 4, signo=True) == "-0,0899"
    assert relato._decimal(0.0032, 4) == "0,0032"
    assert relato._decimal(1100.0) == "1.100,0"
    assert relato._decimal(-1234.56, signo=True) == "-1.234,6"
    assert relato._entero(22816) == "22.816" and relato._entero(494) == "494"
    assert relato._con_signo(20) == "+20" and relato._con_signo(-2) == "-2"
    assert relato._con_signo(0) == "0"
    assert relato._fraccion(1 / 10001) == "1 entre 10.001"
    assert relato._fraccion(1 / 18) == "1 entre 18"
    with pytest.raises(relato.FraseFalsa):
        relato._fraccion(0.0003)
    with pytest.raises(relato.FraseFalsa):
        relato._entero(2.5)
    for sin_numero in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(relato.FraseFalsa):
            relato._decimal(sin_numero)
        with pytest.raises(relato.FraseFalsa):
            relato._entero(sin_numero)
    with pytest.raises(relato.FraseFalsa):
        _texto(_escalera(_fila(favor_media=float("nan"))))


def test_una_probabilidad_no_cambia_de_lado_al_redondearla():
    assert relato._probabilidad(0.0432) == "0,0432"
    assert relato._probabilidad(0.05) == "0,0500"
    assert relato._probabilidad(1.0) == "1,0000"
    assert relato._probabilidad(0.050004) == "0,0500"
    assert relato._probabilidad(0.04996) == "0,04996"
    assert relato._probabilidad(0.0499996) == "0,0499996"
    for sin_numero in (float("nan"), float("inf"), None):
        with pytest.raises(relato.FraseFalsa):
            relato._probabilidad(sin_numero)
    con_holm = [0.0032, 0.0128, 0.0288, 0.04996, 0.2, 0.9, 1, 1, 1]
    pegada = _texto(corregidas=_familias(p_holm=con_holm))
    assert "| Las ventanas del club de esa medida | 27 | 0,0432 | 0,04996 | sí |" in pegada
    assert "queda por debajo de 0,05 en 4 de las 9 familias; con Holm, en 4." in pegada
    pegadas = _escalera(_fila(p_decide=0.04996, p_corregida=0.050004))
    de_la_celda = _parrafo(_texto(pegadas), "h_celda")
    assert "un valor p sin corregir de 0,04996 y una p corregida" in de_la_celda
    assert "entre las 22.816 celdas de 0,0500: no se destaca." in de_la_celda


def test_sin_palabras_vetadas_ni_codigos():
    frases = [valor for nombre, valor in vars(relato).items()
              if nombre.isupper() and isinstance(valor, str)]  # fmt: skip
    assert [frase for frase in frases if contiene_vetado(frase)] == []
    texto = _texto()
    assert contiene_vetado(texto) == []
    escalera.terceros.sin_codigos(texto)
    con_codigo = {**DESCRIPCIONES, "h_celda": "Alguien, penaltis de E-0123456789"}
    with pytest.raises(escalera.terceros.LlevaCodigos):
        escalera.terceros.sin_codigos(_texto(descripciones=con_codigo))


def test_un_hecho_sin_descripcion_o_con_una_referencia_rara_detiene_el_texto():
    with pytest.raises(relato.FraseFalsa):
        _texto(descripciones={"h_celda": "Solo uno"})
    with pytest.raises(relato.FraseFalsa):
        _texto(_escalera(_fila(referencia="vecina")))
