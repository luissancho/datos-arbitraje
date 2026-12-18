"""La lectura fijada y el texto de `RESULTADOS-BARRIDO.md` (plan 6b, tarea 7), con resultados
inventados."""

import lectura
import pandas as pd
import pytest
from metodo import DESTACADA, NO_DESTACADA, SIN_CONTRASTE
from nombres import CELDAS, ROBUSTEZ

from arbitraje import VOCABULARIO_VETADO
from arbitraje.tabla import MEDIDAS

BARCA = "FC Barcelona"


def _celda(**cambios) -> dict:
    fila = dict.fromkeys(CELDAS)
    fila.update({
        "tipo": "exploratorio", "liga": "ES1", "club": "Club A", "medida": "penaltis", "ventana": 3,
        "temporadas": "2015/16–2017/18", "desde": 2015, "hasta": 2017, "partidos": 114, "comparables": 240,
        "clubes": 60, "banda": 0.5, "efecto": 0.05, "ic_bajo": -0.1, "ic_alto": 0.2,
        "estadistico": 0.4, "p": 0.6, "p_clubes": 0.55, "icc": 0.05, "por_clubes": False,
        "p_decide": 0.6, "m": 10, "p_corregida": 0.9, "puesto": 20, "minimo": 1 / 10001,
        "podia_destacar": True, "veredicto": NO_DESTACADA, "motivo": None, "ya_visto": None,
        "fecha": "2026-12-20", "commit": "abc1234", "publicado": "no",
    })  # fmt: skip
    fila.update(cambios)
    return fila


def _celdas(*filas: dict) -> pd.DataFrame:
    return pd.DataFrame(list(filas), columns=list(CELDAS))


def _destacada(club, efecto, **cambios):
    return _celda(club=club, efecto=efecto, p_decide=0.00001, p=0.00001, p_corregida=0.001,
                  veredicto=DESTACADA, puesto=1 if efecto > 0 else 61, **cambios)  # fmt: skip


def _calibracion(media=0.04, p5=0.0, p95=0.0, alguna=0.041):
    filas = [(m, v, 1000, 2, 0.01, 0.0, 0.0, 0.01) for m in MEDIDAS for v in (1, 3, 5)]
    filas.append(("total", "total", 1000, 30, media, p5, p95, alguna))
    return pd.DataFrame(filas, columns=["medida", "ventana", "n_sim", "celdas", "media", "p5", "p95", "alguna"])


def _nivel(minimo=0.031, maximo=0.064):
    filas = [(m, v, "conjuntos", 2, 0.05, True) for m in MEDIDAS for v in (1, 3, 5)]
    filas[0] = ("penaltis", 1, "conjuntos", 2, minimo, True)
    filas[1] = ("penaltis", 3, "conjuntos", 2, maximo, True)
    filas.append(("penaltis", 1, "clubes", 1, 0.0, None))
    filas.append(("total", "total", "alguna", 30, 0.041, True))
    return pd.DataFrame(filas, columns=["medida", "ventana", "decide", "celdas", "tasa", "dentro"])


def _potencia(favor=(1.5, 2.25), contra=(1.75, 2.5), sin_liga=False, llegan=2):
    filas = []
    for medida in MEDIDAS:
        for ventana in (1, 3, 5):
            for i, liga in enumerate(("ES1", "EN1")):
                sentidos = ("favor",) if medida == "penaltis_por_tiro" else ("favor", "contra")
                for sentido in sentidos:
                    bajo, alto = favor if sentido == "favor" else contra
                    if sin_liga and i == 1:
                        filas.append((medida, ventana, liga, sentido, 20, llegan, None, None))
                    else:
                        filas.append((medida, ventana, liga, sentido, 20, 20, bajo, alto - 0.25 * i))
    return pd.DataFrame(filas, columns=["medida", "ventana", "liga", "sentido", "celdas", "con_detectable",
                                        "detectable_min", "detectable_max"])  # fmt: skip


def _robustez(*filas: dict) -> pd.DataFrame:
    return pd.DataFrame(list(filas), columns=list(ROBUSTEZ))


def _texto(celdas, robustez=None, **cambios):
    argumentos = {
        "calibracion": _calibracion(), "nivel": _nivel(), "potencia": _potencia(), "n": 10000,
    }
    argumentos.update(cambios)
    robustez = _robustez() if robustez is None else robustez
    return lectura.texto(celdas, robustez, **argumentos)


def _seccion(texto: str, titulo: str) -> str:
    """El trozo del texto bajo un título, hasta el siguiente título del mismo nivel o más alto."""
    nivel = titulo.split(" ")[0]
    inicio = texto.index(titulo + "\n")
    resto = texto[inicio + len(titulo) + 1:]
    fin = [resto.find("\n" + "#" * k + " ") for k in range(1, len(nivel) + 1)]
    fin = [f for f in fin if f >= 0]
    return resto[: min(fin)] if fin else resto


def _lista_bajo(texto: str, indice: int) -> str:
    return _seccion(texto, f"### {lectura.TITULOS[indice]}")


@pytest.fixture
def mezcla():
    """Celdas del FC Barcelona y de otros clubes, destacadas en los dos sentidos."""
    return _celdas(
        _celda(club=BARCA, ventana=1, desde=2015, hasta=2015, temporadas="2015/16", ic_bajo=None, ic_alto=None),
        _destacada(BARCA, -0.21, medida="expulsiones"),
        _destacada(BARCA, 0.18, medida="faltas"),
        _destacada("Club A", 0.3),
        _destacada("Club B", -0.25, liga="EN1"),
        _celda(club="Club C", veredicto=SIN_CONTRASTE, motivo="SinComparables", p_decide=None, p=None,
               p_corregida=None, comparables=None, clubes=None, efecto=None, puesto=None, minimo=None,
               podia_destacar=None),
    )


def test_empieza_por_exploratorio(mezcla):
    texto = _texto(mezcla)
    primera = next(linea for linea in texto.splitlines() if linea and not linea.startswith("#"))
    assert primera.startswith("Exploratorio.")
    assert texto.startswith(lectura.TITULO + "\n")
    assert "no es ciego a los nombres" in texto


def test_la_calibracion_va_junto_a_las_destacadas_y_antes_del_resumen(mezcla):
    texto = _texto(mezcla)
    hallazgos = lectura.HALLAZGOS.split("{")[0]
    assert texto.index(hallazgos) < texto.index("## Resumen")
    parrafo = next(p for p in texto.split("\n\n") if p.startswith(hallazgos))
    assert "superan la corrección 4, de 4 parejas distintas" in parrafo
    assert "en 1.000 conjuntos simulados superaron la corrección 0,04 celdas de media" in parrafo
    assert "en el 4,1 % de los conjuntos se destacó alguna" in parrafo
    assert "De 5 celdas con valor p" in parrafo


def test_el_resumen_va_en_el_orden_fijado(mezcla):
    texto = _texto(mezcla)
    posiciones = [texto.index(f"### {titulo}") for titulo in lectura.TITULOS]
    assert posiciones == sorted(posiciones)
    assert lectura.TITULOS == (
        "Lo que no respalda la sospecha que motiva el trabajo",
        "Lo que la respaldaría",
        "Lo demás, en cualquier sentido y con cualquier club",
        "Lo que no se puede concluir",
    )


def test_el_fc_barcelona_va_primero_en_los_dos_sentidos(mezcla):
    texto = _texto(mezcla)
    primera, segunda, tercera = (_lista_bajo(texto, i) for i in range(3))
    assert "FC Barcelona, expulsiones, 2015/16–2017/18" in primera
    assert "FC Barcelona, faltas" not in primera.split(lectura.MISMOS_PARTIDOS)[0].split("sin destacar.")[-1]
    assert "FC Barcelona, faltas, 2015/16–2017/18" in segunda
    assert "Club A" in tercera and "Club B" in tercera
    assert BARCA not in tercera and "Club A" not in segunda


def test_el_fc_barcelona_se_cuenta_por_medida(mezcla):
    primera = _lista_bajo(_texto(mezcla), 0)
    assert "FC Barcelona, penaltis: 1 celda con valor p, 1 sin destacar." in primera
    assert "FC Barcelona, expulsiones: 1 celda con valor p, 0 sin destacar." in primera
    assert "FC Barcelona, amarillas por falta: 0 celdas con valor p, 0 sin destacar." in primera
    for medida in MEDIDAS:
        assert f"FC Barcelona, {medida.replace('_', ' ')}:" in primera


def test_bajo_el_primer_titulo_va_siempre_la_frase_de_a_y_b(mezcla):
    assert lectura.MISMOS_PARTIDOS in _lista_bajo(_texto(mezcla), 0)
    assert lectura.MISMOS_PARTIDOS in _lista_bajo(_texto(_celdas(_celda())), 0)
    assert lectura.MISMOS_PARTIDOS == (
        "Las celdas del FC Barcelona usan los mismos partidos que los contrastes A y B de "
        "`RESULTADOS.md`: no son una comprobación independiente y no los sustituyen."
    )


def test_una_lista_vacia_dice_ninguna():
    texto = _texto(_celdas(_celda(club=BARCA)))
    assert _lista_bajo(texto, 1).strip() == lectura.NINGUNA
    assert _lista_bajo(texto, 2).strip() == lectura.NINGUNA


def test_cada_destacada_lleva_su_frase_completa(mezcla):
    texto = _texto(mezcla)
    favorable = lectura.DESTACADAS["favorable"].format(
        club="Club A", medida="penaltis", temporadas="2015/16–2017/18", efecto="+0,300", partidos="114",
        p_corregida="0,0010", m="5", puesto="1", clubes="61",
    )  # fmt: skip
    desfavorable = lectura.DESTACADAS["desfavorable"].format(
        club="FC Barcelona", medida="expulsiones", temporadas="2015/16–2017/18", efecto="-0,210",
        partidos="114", p_corregida="0,0010", m="5", puesto="61", clubes="61",
    )  # fmt: skip
    assert favorable in texto and desfavorable in texto
    assert "Trato más favorable que el esperable" in favorable
    assert "Trato menos favorable que el esperable" in desfavorable
    assert lectura.LAS_DEMAS in texto


def test_las_celdas_van_en_el_orden_de_la_rejilla_y_no_por_resultado():
    # El orden de entrada es el de la rejilla; la más extrema va la última.
    celdas = _celdas(
        _destacada("Club Z", 0.1, liga="ES1"),
        _destacada("Club A", -0.4, liga="ES1", medida="expulsiones"),
        _destacada("Club M", 0.9, liga="EN1"),
    )
    texto = _texto(celdas)
    seccion = _seccion(texto, "## Celdas destacadas")
    assert seccion.index("Club Z") < seccion.index("Club A") < seccion.index("Club M")
    tercera = _lista_bajo(texto, 2)
    assert tercera.index("Club Z") < tercera.index("Club A") < tercera.index("Club M")


def _rejilla(*destacadas):
    """Una celda sin destacar por medida y ventana, más las destacadas que se pidan."""
    filas = [_celda(medida=m, ventana=v, desde=2015, hasta=2014 + v) for m in MEDIDAS for v in (1, 3, 5)]
    return _celdas(*filas, *destacadas)


def test_sin_destacadas_lleva_el_efecto_detectable_por_medida_y_ventana():
    cuarta = _lista_bajo(_texto(_rejilla()), 3)
    assert (
        "Penaltis. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: "
        "con 3 temporadas solo se vería que los penaltis a favor se multiplican por 2,25 o más, y en "
        "contra, solo que los penaltis en contra se multiplican por 2,5 o más."
    ) in cuarta
    assert "con 1 temporada solo se vería" in cuarta
    # Los penaltis por tiro no tienen recuento en contra.
    linea = next(x for x in cuarta.splitlines() if x.startswith("- Penaltis por tiro") and "con 5" in x)
    assert "en contra" not in linea
    assert linea.endswith("se multiplican por 2,25 o más.")


def test_una_medida_y_ventana_con_alguna_destacada_no_lleva_la_frase_del_nulo():
    cuarta = _lista_bajo(_texto(_rejilla(_destacada("Club A", 0.3))), 3)
    assert not any(x.startswith("- Penaltis. Ninguna") and "con 3 temporadas" in x for x in cuarta.splitlines())
    assert any(x.startswith("- Penaltis. Ninguna") and "con 1 temporada " in x for x in cuarta.splitlines())


def test_si_a_una_liga_le_falta_el_detectable_lo_dice_detras_de_o_mas():
    cuarta = _lista_bajo(_texto(_celdas(_celda()), potencia=_potencia(sin_liga=True, llegan=0)), 3)
    assert "se multiplican por 2,25 o más, y en alguna liga ni eso, y en contra" in cuarta


def test_una_liga_sin_rango_porque_llegan_menos_de_tres_celdas_no_es_ni_eso():
    cuarta = _lista_bajo(_texto(_celdas(_celda()), potencia=_potencia(sin_liga=True, llegan=2)), 3)
    assert "se multiplican por 2,25 o más, y en alguna liga ni eso salvo en una o dos celdas, y en contra" in cuarta
    assert "2,25 o más, y en alguna liga ni eso, y en contra" not in cuarta


def test_una_liga_sin_celdas_con_contraste_no_cuenta():
    potencia = _potencia(sin_liga=True, llegan=0)
    potencia.loc[potencia["liga"] == "EN1", "celdas"] = 0
    cuarta = _lista_bajo(_texto(_celdas(_celda()), potencia=potencia), 3)
    assert "se multiplican por 2,25 o más, y en contra" in cuarta


def test_sin_ningun_detectable_ni_multiplicandose_por_5():
    potencia = _potencia()
    potencia[["detectable_min", "detectable_max"]] = None
    potencia["con_detectable"] = 0
    cuarta = _lista_bajo(_texto(_celdas(_celda()), potencia=potencia), 3)
    assert ("con 3 temporadas no se vería ni que los penaltis a favor se multiplicaran por 5, y en contra, "
            "ni que los penaltis en contra se multiplicaran por 5.") in cuarta  # fmt: skip


def test_sin_rango_en_ninguna_liga_pero_con_alguna_celda_que_llega_lo_dice():
    potencia = _potencia()
    potencia[["detectable_min", "detectable_max"]] = None
    potencia["con_detectable"] = 1
    cuarta = _lista_bajo(_texto(_celdas(_celda()), potencia=potencia), 3)
    assert ("con 3 temporadas no se vería ni que los penaltis a favor se multiplicaran por 5, salvo en una o "
            "dos celdas de alguna liga, y en contra, ni que los penaltis en contra se multiplicaran por 5, "
            "salvo en una o dos celdas de alguna liga.") in cuarta  # fmt: skip


def test_si_a_potencia_le_falta_una_medida_y_ventana_se_detiene():
    potencia = _potencia()
    potencia = potencia[~((potencia["medida"] == "penaltis") & (potencia["ventana"] == 3))]
    with pytest.raises(ValueError, match="potencia.csv"):
        _texto(_celdas(_celda()), potencia=potencia)


def test_una_fila_de_potencia_con_tres_celdas_que_llegan_y_sin_rango_se_detiene():
    potencia = _potencia()
    potencia[["detectable_min", "detectable_max"]] = None
    with pytest.raises(ValueError, match="potencia.csv"):
        _texto(_celdas(_celda()), potencia=potencia)


def test_lo_que_no_se_puede_concluir_cuenta_sin_contraste_y_las_que_no_podian(mezcla):
    celdas = pd.concat([mezcla, _celdas(_celda(podia_destacar=False))], ignore_index=True)
    cuarta = _lista_bajo(_texto(celdas), 3)
    assert lectura.SIN_CONTRASTE_N.format(n="1", celdas="celda") in cuarta
    assert "1 celda con valor p no podía destacarse solas, por su suelo" in cuarta
    assert "destacarse solas" in lectura.NO_PODIAN
    dos = pd.concat([celdas, _celdas(_celda(podia_destacar=False))], ignore_index=True)
    assert "2 celdas con valor p no podían destacarse solas" in _lista_bajo(_texto(dos), 3)


def _notas(texto: str) -> str:
    return _seccion(texto, "## Notas")


def test_las_notas_van_antes_de_las_cifras(mezcla):
    texto = _texto(mezcla)
    assert texto.index("## Resumen") < texto.index("## Notas") < texto.index("## Celdas destacadas")
    notas = _notas(texto)
    for clave in ("calibracion", "solape", "comparables", "intervalo"):
        assert lectura.NOTAS[clave] in notas


def test_la_nota_del_suelo_solo_si_no_cabe_una_celda_aislada():
    pocas = _celdas(*[_celda() for _ in range(5)])
    assert "una celda aislada no podía destacarse" not in _notas(_texto(pocas))
    muchas = _celdas(*[_celda() for _ in range(600)])
    notas = _notas(_texto(muchas))
    assert ("Con 10.000 conjuntos el valor p de una celda no baja de 1/10.001, y con 600 celdas una sola "
            "se destaca si al menos 2 quedan a la vez en ese valor: una celda aislada no podía "
            "destacarse.") in notas  # fmt: skip


def test_la_nota_por_clubes_dice_cuantas_y_su_suelo():
    celdas = _celdas(
        _celda(por_clubes=True, clubes=17, p_decide=0.5, minimo=1 / 18, podia_destacar=False),
        _celda(por_clubes=True, clubes=40, p_decide=0.5, minimo=1 / 41, podia_destacar=False),
        _celda(),
    )
    notas = _notas(_texto(celdas))
    # Con 40 clubes el mínimo, 1/41, queda por debajo de 0,05: en grupo sí podrían destacarse.
    assert ("En 2 celdas decide el valor p por clubes, porque las temporadas de un mismo club se parecen "
            "entre sí; con entre 17 y 40 clubes comparables no baja de 0,0244: esas celdas no podían "
            "destacarse solas.") in notas  # fmt: skip
    assert "en ningún sentido" not in notas
    assert "En 0 celdas" not in _notas(_texto(_celdas(_celda())))


def test_la_nota_por_clubes_dice_en_ningun_sentido_solo_si_ni_en_grupo_podian():
    celdas = _celdas(
        _celda(por_clubes=True, clubes=17, p_decide=0.5, minimo=1 / 18, podia_destacar=False),
        _celda(por_clubes=True, clubes=12, p_decide=0.5, minimo=1 / 13, podia_destacar=False),
        _celda(),
    )
    notas = _notas(_texto(celdas))
    assert ("con entre 12 y 17 clubes comparables no baja de 0,0556: esas celdas no podían destacarse en "
            "ningún sentido.") in notas  # fmt: skip
    algunas = _celdas(
        _celda(por_clubes=True, clubes=17, p_decide=0.5, minimo=1 / 18, podia_destacar=False),
        _celda(por_clubes=True, clubes=40, p_decide=0.5, minimo=1 / 41, podia_destacar=True),
    )
    notas = _notas(_texto(algunas))
    assert "no baja de 0,0244: 1 de esas celdas no podía destacarse en ningún sentido." in notas
    una = _notas(_texto(_celdas(_celda(por_clubes=True, clubes=17, p_decide=0.5, minimo=1 / 18, podia_destacar=False))))
    assert "En 1 celda decide el valor p por clubes" in una
    assert "no baja de 0,0556: esa celda no podía destacarse en ningún sentido." in una


def test_la_nota_de_una_temporada_y_por_clubes_solo_si_hay_alguna():
    sin = _notas(_texto(_celdas(_celda(por_clubes=True, minimo=1 / 61, podia_destacar=False))))
    assert "celdas de una temporada decide" not in sin and "celda de una temporada decide" not in sin
    con = _notas(_texto(_celdas(_celda(ventana=1, desde=2015, hasta=2015, temporadas="2015/16", por_clubes=True,
                                       minimo=1 / 61, podia_destacar=False))))  # fmt: skip
    assert "En 1 celda de una temporada decide el valor p por clubes" in con


def test_lo_ya_visto_cuenta_cifras_sin_decir_celdas():
    celdas = _celdas(_destacada("Club A", 0.3, ya_visto="1, 18"), _celda(ya_visto="3"), _celda())
    notas = _notas(_texto(celdas))
    assert "De las cifras de clubes que el autor conocía" in notas
    assert "2 coinciden con una celda destacada y 1 con una que no lo está" in notas
    sin = _notas(_texto(_celdas(_celda())))
    assert lectura.NOTAS["ya_visto ninguna"] in sin
    una = _notas(_texto(_celdas(_destacada("Club A", 0.3, ya_visto="1"), _celda())))
    assert "1 coincide con una celda destacada y 0 con una que no lo está" in una


def test_la_nota_del_nivel_da_el_rango_de_las_celdas_sin_efecto():
    notas = _notas(_texto(_celdas(_celda())))
    assert ("Sin ningún efecto, una celda quedó por debajo de 0,05 sin corregir entre 0,0310 y 0,0640 de "
            "las veces, según la medida y la ventana.") in notas  # fmt: skip


def test_la_robustez_cuenta_las_repeticiones_que_cambian_la_conclusion():
    celdas = _celdas(_destacada("Club A", 0.3))
    base = {"tipo": "exploratorio", "liga": "ES1", "club": "Club A", "medida": "penaltis", "ventana": 3,
            "temporadas": "2015/16–2017/18", "quedan": 3, "partidos": 100, "comparables": 240, "fecha": "2026-12-20",
            "commit": "abc1234", "publicado": "no", "motivo": None, "robustez": None}  # fmt: skip
    robustez = _robustez(
        {**base, "repeticion": "sin_publico", "efecto": 0.2, "p_decide": 0.0001, "p_corregida": 0.002,
         "veredicto": DESTACADA},
        {**base, "repeticion": "con_tiros", "efecto": -0.01, "p_decide": 0.5, "p_corregida": 0.8,
         "veredicto": NO_DESTACADA},
    )  # fmt: skip
    seccion = _seccion(_texto(celdas, robustez), "## Robustez")
    assert ("De 2 repeticiones de robustez, 1 cambia entre destacarse y no destacarse, 1 cambia el signo del "
            "efecto de una celda destacada y 0 quedan sin contraste") in seccion  # fmt: skip
    assert "con_tiros" in seccion and "sin_publico" not in seccion
    vacia = _seccion(_texto(celdas), "## Robustez")
    assert ("De 0 repeticiones de robustez, 0 cambian entre destacarse y no destacarse, 0 cambian el signo "
            "del efecto de una celda destacada y 0 quedan sin contraste") in vacia  # fmt: skip
    assert lectura.NINGUNA in vacia


def test_la_robustez_cuenta_aparte_las_sin_contraste_y_solo_lista_las_que_tocan_una_destacada():
    celdas = _celdas(_destacada("Club A", 0.3), _celda(club="Club B"))
    base = {"tipo": "exploratorio", "liga": "ES1", "medida": "penaltis", "ventana": 3,
            "temporadas": "2015/16–2017/18", "quedan": 3, "partidos": 100, "comparables": 240, "fecha": "2026-12-20",
            "commit": "abc1234", "publicado": "no", "motivo": None, "robustez": None}  # fmt: skip
    vacia = {"efecto": None, "p_decide": None, "p_corregida": None, "veredicto": SIN_CONTRASTE,
             "motivo": "SinTemporadas", "quedan": 0, "partidos": 0}  # fmt: skip
    robustez = _robustez(
        {**base, "club": "Club A", "repeticion": "sin_publico", **vacia},
        {**base, "club": "Club A", "repeticion": "con_tiros", "efecto": 0.25, "p_decide": 0.0001,
         "p_corregida": 0.002, "veredicto": DESTACADA},
        {**base, "club": "Club B", "repeticion": "sin_publico", **vacia},
        {**base, "club": "Club B", "repeticion": "sin_recambio", "efecto": -0.02, "p_decide": 0.7,
         "p_corregida": 0.9, "veredicto": NO_DESTACADA},
        {**base, "club": "Club B", "repeticion": "con_estadisticas", "efecto": 0.3, "p_decide": 0.00001,
         "p_corregida": 0.001, "veredicto": DESTACADA},
    )  # fmt: skip
    seccion = _seccion(_texto(celdas, robustez), "## Robustez")
    assert ("De 5 repeticiones de robustez, 1 cambia entre destacarse y no destacarse, 0 cambian el signo "
            "del efecto de una celda destacada y 2 quedan sin contraste") in seccion  # fmt: skip
    una = _robustez({**base, "club": "Club B", "repeticion": "sin_publico", **vacia})
    assert "y 1 queda sin contraste" in _seccion(_texto(celdas, una), "## Robustez")
    filas = [x for x in seccion.splitlines() if x.startswith("| ") and "Club" in x]
    assert len(filas) == 2
    assert "Club A" in filas[0] and "sin_publico" in filas[0]
    assert "Club B" in filas[1] and "con_estadisticas" in filas[1]


def test_una_destacada_que_reproduce_una_cifra_ya_vista_se_presenta_como_comprobacion():
    celdas = _celdas(
        _destacada(BARCA, 0.3, ya_visto="7"), _destacada("Club A", 0.3, ya_visto="1, 18"),
        _destacada("Club B", 0.2),
    )  # fmt: skip
    texto = _texto(celdas)
    segunda = _lista_bajo(texto, 1)
    assert ("Coincide con la cifra ya vista n.º 7 de `ya_visto.csv`: es una comprobación de datos ya "
            "publicados, no un hallazgo.") in segunda  # fmt: skip
    destacadas = _seccion(texto, "## Celdas destacadas").split("\n\n")
    de_a = next(x for x in destacadas if "Club A" in x)
    assert "Coincide con las cifras ya vistas n.º 1 y 18 de `ya_visto.csv`" in de_a
    de_b = next(x for x in destacadas if "Club B" in x)
    assert "ya vista" not in de_b
    tercera = _lista_bajo(texto, 2)
    assert "cifras ya vistas n.º 1 y 18" in tercera


def test_la_media_de_la_calibracion_no_se_redondea_a_cero(mezcla):
    texto = _texto(mezcla, calibracion=_calibracion(media=0.004, alguna=0.004))
    assert "superaron la corrección menos de 0,01 celdas de media" in texto
    assert "superaron la corrección 0 celdas" not in texto
    assert "superaron la corrección 0 celdas" in _texto(mezcla, calibracion=_calibracion(media=0.0, alguna=0.0))


def test_el_texto_no_lleva_codigos_ni_vocabulario_vetado(mezcla):
    texto = _texto(mezcla).lower()
    for palabra in VOCABULARIO_VETADO:
        assert palabra not in texto
    fijado = " ".join([
        lectura.ENTRADA, lectura.HALLAZGOS, lectura.MISMOS_PARTIDOS, lectura.LAS_DEMAS,
        *lectura.DESTACADAS.values(), *lectura.NOTAS.values(), *lectura.NULO.values(),
        *lectura.YA_VISTO_CELDA.values(), *lectura.POR_CLUBES.values(), lectura.ROBUSTEZ,
    ]).lower()  # fmt: skip
    for palabra in VOCABULARIO_VETADO:
        assert palabra not in fijado


def test_la_guardia_detiene_un_codigo_de_la_capa_ciega():
    from arbitraje import agregados

    with pytest.raises(agregados.NoEsAgregado):
        _texto(_celdas(_destacada("E-0123456789", 0.3)))


def test_la_cabecera_dice_quien_lo_escribe(mezcla):
    texto = _texto(mezcla)
    assert "Escrito por `barrido/009-barrido/ejecucion.py` el 2026-12-20, con el commit abc1234." in texto
    assert "`RESULTADOS.md`" in lectura.ENTRADA


def test_periodo():
    assert lectura.periodo(2015, 2015) == "2015/16"
    assert lectura.periodo(2015, 2017) == "2015/16–2017/18"
    assert lectura.periodo(1999, 2000) == "1999/00–2000/01"


def test_con_19_clubes_el_minimo_es_0_05_y_no_puede_destacarse_en_ningun_sentido():
    """1/20 es 0,05 y la regla es estricta: ni sola ni en grupo (precisión 15)."""
    notas = _notas(_texto(_celdas(
        _celda(por_clubes=True, clubes=19, p_decide=0.5, minimo=1 / 20, podia_destacar=False), _celda(),
    )))  # fmt: skip
    assert "no baja de 0,0500: esa celda no podía destacarse en ningún sentido." in notas


def test_la_nota_por_clubes_con_un_solo_numero_de_clubes_no_dice_entre():
    """Menor aplazado de la revisión, arreglado en la puerta 2: «entre 19 y 19 clubes»."""
    notas = _notas(_texto(_celdas(
        _celda(por_clubes=True, clubes=19, p_decide=0.5, minimo=1 / 20, podia_destacar=False), _celda(),
    )))  # fmt: skip
    assert "con 19 clubes comparables no baja de 0,0500" in notas
    assert "entre 19 y 19" not in notas
