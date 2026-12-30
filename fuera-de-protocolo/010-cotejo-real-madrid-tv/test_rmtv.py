"""Los recuentos, la lectura y el texto del cotejo con el vídeo, con tablas hechas a mano."""

from datetime import date

import pandas as pd
import pytest
import rmtv

terceros = rmtv.terceros

COLUMNAS_PARTIDOS = ["id_partido", "liga", "temporada", "fecha", "local", "visitante", "goles_local",
                     "goles_visitante", "estado", "arbitro", "fuente"]
COLUMNAS_RECUENTOS = ["id_partido", "equipo", "medida", "valor", "fuente"]
BAR, MAD, OTR = "ES-barcelona", "ES-real-madrid", "ES-otro"
A, B = rmtv.VENTANA, terceros.Ventana(2005, 2021)


def datos(de_equipo=lambda clave: clave):
    """Trece temporadas de cada club contra un tercero y los Clásicos, contados a mano.

    Barcelona, amarillas de 2005/06 a 2017/18: 16 propias y 47 de sus rivales en 15 partidos;
    saldo +31; por temporada, +10 la primera, -1 la segunda y +2 las demás.
    Real Madrid: 34 propias y 29 de sus rivales; saldo -5; -5 la primera temporada y 0 las demás.
    Expulsiones: Barcelona, 1 propia y 15 de sus rivales (+14); Real Madrid, 15 y 1 (-14).
    Clásicos de 2005/06 a 2017/18: dos jugados; 1 expulsión del Barcelona y 2 del Real Madrid.
    Hasta 2021/22 serían tres, con 1 y 3. La mitad de los partidos se juega ya en el año siguiente.
    """
    partidos, recuentos = [], []

    def partido(ident, temporada, local, visitante, amarillas, expulsiones, estado="jugado"):
        dia = date(temporada + 1, 2, 1) if ident.startswith("m") else date(temporada, 9, 1)
        partidos.append((ident, "ES1", temporada, dia, local, visitante, 1, 0, estado, None, "f"))
        if estado != "jugado":
            return
        for equipo, suyas, rojas in zip((local, visitante), amarillas, expulsiones, strict=True):
            recuentos.append((ident, equipo, "amarillas", suyas, "football_data"))
            recuentos.append((ident, equipo, "expulsiones", rojas, "football_data"))

    for temporada in range(2005, 2018):
        del_otro = {2005: 6, 2006: 0}.get(temporada, 3)
        partido(f"b{temporada}", temporada, BAR, OTR, (1, del_otro), (0, 1))
        partido(f"m{temporada}", temporada, OTR, MAD, (2, 2), (0, 1))
    partido("c0", 2004, BAR, MAD, (9, 9), (3, 3))
    partido("c1", 2005, BAR, MAD, (2, 5), (1, 2))
    partido("c2", 2005, MAD, BAR, (3, 1), (0, 0))
    partido("c3", 2006, BAR, MAD, (0, 0), (0, 0), estado="despachos")
    partido("c4", 2018, MAD, BAR, (9, 9), (1, 0))
    partido("c5", 2022, BAR, MAD, (9, 9), (3, 3))
    tabla = pd.DataFrame(partidos, columns=COLUMNAS_PARTIDOS)
    tabla[["local", "visitante"]] = tabla[["local", "visitante"]].map(de_equipo)
    cuentas = pd.DataFrame(recuentos, columns=COLUMNAS_RECUENTOS)
    cuentas["equipo"] = cuentas["equipo"].map(de_equipo)
    return terceros.Tablas(tabla, cuentas)


def test_el_saldo_es_lo_del_rival_menos_lo_propio_y_solo_cuenta_la_ventana_y_lo_jugado():
    tablas = datos()
    suyo = rmtv.saldo(tablas.partidos, tablas.recuentos, "ES1", A, BAR, "amarillas")
    assert (suyo.propias, suyo.del_rival, suyo.cifra) == (16, 47, 31)
    assert (suyo.partidos, suyo.partidos_con_dato) == (15, 15)
    assert suyo.por_temporada == (10, -1, *[2] * 11)
    otro = rmtv.saldo(tablas.partidos, tablas.recuentos, "ES1", A, MAD, "amarillas")
    assert (otro.propias, otro.del_rival, otro.cifra) == (34, 29, -5)
    assert otro.por_temporada == (-5, *[0] * 12)


def test_el_saldo_de_expulsiones():
    tablas = datos()
    suyo = rmtv.saldo(tablas.partidos, tablas.recuentos, "ES1", A, BAR, "expulsiones")
    assert (suyo.propias, suyo.del_rival, suyo.cifra, suyo.partidos) == (1, 15, 14, 15)
    otro = rmtv.saldo(tablas.partidos, tablas.recuentos, "ES1", A, MAD, "expulsiones")
    assert (otro.propias, otro.del_rival, otro.cifra, otro.partidos) == (15, 1, -14, 15)


@pytest.mark.parametrize("equipo", [BAR, OTR])
def test_sin_el_dato_de_uno_de_los_dos_equipos_no_hay_cifra(equipo):
    tablas = datos()
    falta = (tablas.recuentos["id_partido"] == "b2010") & (tablas.recuentos["equipo"] == equipo)
    suyo = rmtv.saldo(tablas.partidos, tablas.recuentos[~falta], "ES1", A, BAR, "amarillas")
    assert (suyo.cifra, suyo.propias, suyo.del_rival) == (None, None, None)
    assert (suyo.partidos, suyo.partidos_con_dato) == (15, 14)
    assert suyo.por_temporada == ()


def test_las_expulsiones_en_los_clasicos_son_las_propias_en_los_partidos_entre_los_dos():
    tablas = datos()
    suyo = rmtv.en_clasicos(tablas.partidos, tablas.recuentos, "ES1", B, BAR, MAD)
    otro = rmtv.en_clasicos(tablas.partidos, tablas.recuentos, "ES1", B, MAD, BAR)
    assert (suyo.cifra, suyo.partidos, suyo.partidos_con_dato) == (1, 3, 3)
    assert (otro.cifra, otro.partidos, otro.partidos_con_dato) == (3, 3, 3)
    en_la_ventana = rmtv.en_clasicos(tablas.partidos, tablas.recuentos, "ES1", A, MAD, BAR)
    assert (en_la_ventana.cifra, en_la_ventana.partidos) == (2, 2)


def test_un_clasico_sin_dato_deja_la_celda_sin_cifra():
    tablas = datos()
    falta = (tablas.recuentos["id_partido"] == "c4") & (tablas.recuentos["medida"] == "expulsiones")
    suyo = rmtv.en_clasicos(tablas.partidos, tablas.recuentos[~falta], "ES1", B, BAR, MAD)
    assert (suyo.cifra, suyo.partidos, suyo.partidos_con_dato) == (None, 3, 2)


@pytest.mark.parametrize(
    ("resto", "lectura"),
    [(2.25, "dentro_del_rango"), (-1.0, "dentro_del_rango"), (10.0, "dentro_del_rango"),
     (10.01, "fuera_del_rango"), (-1.01, "fuera_del_rango"), (26.25, "fuera_del_rango")],
)  # fmt: skip
def test_la_lectura_del_saldo_mira_si_el_resto_cabe_entre_la_temporada_mas_baja_y_la_mas_alta(
    resto, lectura
):
    assert rmtv.lectura_del_saldo(resto, -1, 10) == lectura


@pytest.mark.parametrize(("nuestra", "suya", "lectura"), [(1, 4, "cabe"), (4, 4, "cabe"), (3, 2, "no_cabe")])
def test_la_lectura_de_los_clasicos(nuestra, suya, lectura):
    assert rmtv.lectura_de_los_clasicos(nuestra, suya) == lectura


def _tasas(sin=()):
    filas = [
        (medida, "ES1", temporada, 380, 380, 100, 0.26, (medida, temporada) not in sin, "")
        for medida in ("amarillas", "expulsiones")
        for temporada in range(2005, 2022)
    ]
    columnas = ["medida", "liga", "temporada", "partidos_jugados", "partidos_con_dato", "total",
                "por_partido", "entra", "motivo"]
    return pd.DataFrame(filas, columns=columnas)


def test_una_temporada_que_no_entra_en_la_medida_detiene():
    rmtv.exigir_que_entran(_tasas(), "amarillas", "ES1", A)
    with pytest.raises(rmtv.FueraDeMedida, match="2011"):
        rmtv.exigir_que_entran(_tasas(sin={("amarillas", 2011)}), "amarillas", "ES1", A)
    with pytest.raises(rmtv.FueraDeMedida, match="2004"):
        rmtv.exigir_que_entran(_tasas(), "expulsiones", "ES1", terceros.Ventana(2004, 2017))


OBJETIVOS = """grafico,titulo,periodo,ambito,club,clave,cifra,unidad,rotulo,cotejo,medida,motivo
1,Minutos,2001/02–2017/18,no lo dice,FC Barcelona,ES-barcelona,1114,minutos,X,no,,sin minuto
2,Saldo de expulsiones,2001/02–2017/18,competiciones nacionales,Real Madrid,ES-real-madrid,-10,expulsiones,X,en_parte,saldo_expulsiones,solo Liga
2,Saldo de expulsiones,2001/02–2017/18,competiciones nacionales,FC Barcelona,ES-barcelona,20,expulsiones,X,en_parte,saldo_expulsiones,solo Liga
3,Saldo de amarillas,2001/02–2017/18,Liga,FC Barcelona,ES-barcelona,40,amarillas,,en_parte,saldo_amarillas,13 de 17
3,Saldo de amarillas,2001/02–2017/18,Liga,Real Madrid,ES-real-madrid,100,amarillas,,en_parte,saldo_amarillas,13 de 17
5,Clásicos,desde el año 2000,no lo dice,FC Barcelona,ES-barcelona,4,expulsiones,X,en_parte,expulsiones_en_clasicos,solo Liga
5,Clásicos,desde el año 2000,no lo dice,Real Madrid,ES-real-madrid,1,expulsiones,X,en_parte,expulsiones_en_clasicos,solo Liga
"""


def _objetivos(tmp_path, texto=OBJETIVOS):
    ruta = tmp_path / "objetivos.csv"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def test_los_objetivos_se_cargan_con_la_cifra_como_entero(tmp_path):
    objetivos = rmtv.cargar_objetivos(_objetivos(tmp_path))
    assert list(objetivos.columns) == rmtv.OBJETIVOS
    assert objetivos["cifra"].tolist() == [1114, -10, 20, 40, 100, 4, 1]


@pytest.mark.parametrize(
    ("antes", "despues", "falla"),
    [
        ("grafico,titulo", "numero,titulo", "columnas"),
        (",40,amarillas", ",cuarenta,amarillas", "entero"),
        ("ES-barcelona,40,amarillas,,en_parte", "ES-barcelona,40,amarillas,,quizá", "cotejo"),
        ("en_parte,saldo_amarillas,13 de 17\n3,", "en_parte,saldo_de_algo,13 de 17\n3,", "medida"),
        ("minutos,X,no,,sin minuto", "minutos,X,no,saldo_amarillas,sin minuto", "no se coteja"),
        ("FC Barcelona,ES-barcelona,4,", "FC Barcelona,ES-otro,4,", "club"),
        (("5,Clásicos,desde el año 2000,no lo dice,Real Madrid,ES-real-madrid,1,expulsiones,X,"
          "en_parte,expulsiones_en_clasicos,solo Liga\n"), "", "una cifra"),
    ],
)  # fmt: skip
def test_unos_objetivos_mal_escritos_detienen(tmp_path, antes, despues, falla):
    assert antes in OBJETIVOS
    with pytest.raises(rmtv.ObjetivoInvalido, match=falla):
        rmtv.cargar_objetivos(_objetivos(tmp_path, OBJETIVOS.replace(antes, despues)))


def _calcular(tmp_path, principal=None, fuentes=None, tasas=None):
    return rmtv.calcular(
        rmtv.cargar_objetivos(_objetivos(tmp_path)),
        datos() if principal is None else principal,
        lambda clave: clave,
        {"football_data": datos()} if fuentes is None else fuentes,
        _tasas() if tasas is None else tasas,
    )


def test_las_celdas_llevan_lo_nuestro_lo_del_video_el_resto_y_la_lectura(tmp_path):
    celdas, _ = _calcular(tmp_path)
    assert list(celdas.columns) == rmtv.CELDAS
    assert celdas[["medida", "clave"]].values.tolist() == [
        ["saldo_amarillas", BAR], ["saldo_amarillas", MAD],
        ["saldo_expulsiones", BAR], ["saldo_expulsiones", MAD],
        ["expulsiones_en_clasicos", BAR], ["expulsiones_en_clasicos", MAD],
    ]  # fmt: skip
    assert celdas["club"].tolist() == ["FC Barcelona", "Real Madrid"] * 3
    assert celdas["cifra_nuestra"].tolist() == [31, -5, 14, -14, 1, 2]
    assert celdas["propias"].tolist() == [16, 34, 1, 15, 1, 2]
    assert celdas["del_rival"].tolist()[:4] == [47, 29, 15, 1]
    assert celdas["del_rival"].isna().tolist() == [False] * 4 + [True] * 2
    assert celdas["partidos"].tolist() == [15, 15, 15, 15, 2, 2]
    assert celdas["partidos_con_dato"].tolist() == [15, 15, 15, 15, 2, 2]
    assert celdas["temporadas"].tolist() == [13] * 6
    assert celdas["desde"].tolist() == ["2005/06"] * 6
    assert celdas["hasta"].tolist() == ["2017/18"] * 6
    assert celdas["cifra_del_video"].tolist() == [40, 100, 20, -10, 4, 1]
    assert celdas["grafico"].tolist() == [3, 3, 2, 2, 5, 5]
    assert celdas["resto"].tolist() == [9, 105, 6, 4, 3, -1]
    assert celdas["fuente_nuestra"].tolist() == ["football_data"] * 6


def test_solo_el_saldo_de_amarillas_lleva_medias_rango_y_lectura_de_rango(tmp_path):
    celdas, _ = _calcular(tmp_path)
    amarillas = celdas[celdas["medida"] == "saldo_amarillas"]
    assert amarillas["por_temporada_nuestra"].tolist() == [2.38, -0.38]
    assert amarillas["temporadas_del_video"].tolist() == [17, 17]
    assert amarillas["por_temporada_del_video"].tolist() == [2.35, 5.88]
    assert amarillas["temporadas_que_faltan"].tolist() == [4, 4]
    assert amarillas["resto_por_temporada"].tolist() == [2.25, 26.25]
    assert amarillas["minimo_de_temporada"].tolist() == [-1, -5]
    assert amarillas["maximo_de_temporada"].tolist() == [10, 0]
    assert amarillas["lectura"].tolist() == ["dentro_del_rango", "fuera_del_rango"]
    demas = celdas[celdas["medida"] != "saldo_amarillas"]
    assert demas["lectura"].tolist() == ["sin_lectura", "sin_lectura", "cabe", "no_cabe"]
    solo_de_amarillas = ["por_temporada_nuestra", "por_temporada_del_video", "resto_por_temporada"]
    assert demas[solo_de_amarillas].isna().all().all()
    expulsiones = celdas[celdas["medida"] == "saldo_expulsiones"]
    assert expulsiones["temporadas_del_video"].tolist() == [17, 17]
    assert expulsiones["temporadas_que_faltan"].tolist() == [4, 4]


def test_una_celda_sin_dato_no_lleva_cifra_ni_resto(tmp_path):
    tablas = datos()
    falta = (tablas.recuentos["id_partido"] == "b2010") & (tablas.recuentos["medida"] == "amarillas")
    celdas, _ = _calcular(tmp_path, principal=terceros.Tablas(tablas.partidos, tablas.recuentos[~falta]))
    primera = celdas.iloc[0]
    assert primera["lectura"] == "sin_dato"
    assert pd.isna(primera["cifra_nuestra"]) and pd.isna(primera["resto"])
    assert (primera["partidos"], primera["partidos_con_dato"]) == (15, 14)
    assert celdas["lectura"].tolist()[1:] == ["fuera_del_rango", "sin_lectura", "sin_lectura", "cabe", "no_cabe"]


def test_un_club_que_no_juega_todas_las_temporadas_de_la_ventana_detiene(tmp_path):
    tablas = datos()
    sin_una = tablas.partidos[tablas.partidos["id_partido"] != "b2012"]
    with pytest.raises(rmtv.VentanaIncompleta, match="12 de 13"):
        _calcular(tmp_path, principal=terceros.Tablas(sin_una, tablas.recuentos))


@pytest.mark.parametrize("falta", [("expulsiones", 2016), ("amarillas", 2005)])
def test_una_temporada_que_no_entra_detiene_el_calculo(tmp_path, falta):
    with pytest.raises(rmtv.FueraDeMedida):
        _calcular(tmp_path, tasas=_tasas(sin={falta}))


def test_una_temporada_de_fuera_de_la_ventana_no_detiene_nada(tmp_path):
    celdas, _ = _calcular(tmp_path, tasas=_tasas(sin={("expulsiones", 2019)}))
    assert len(celdas) == 6


def test_cada_fuente_da_cifra_solo_si_trae_todos_los_partidos_de_la_celda(tmp_path):
    completa, a_medias, corta = datos(), datos(), datos()
    falta = (a_medias.recuentos["id_partido"] == "c1") & (a_medias.recuentos["medida"] == "amarillas")
    a_medias = terceros.Tablas(a_medias.partidos, a_medias.recuentos[~falta])
    corta = terceros.Tablas(corta.partidos[corta.partidos["temporada"] >= 2010], corta.recuentos)
    _, por_fuente = _calcular(
        tmp_path, fuentes={"football_data": completa, "sportmonks": a_medias, "kaggle_esd": corta}
    )
    assert list(por_fuente.columns) == rmtv.POR_FUENTE
    de = {fuente: suyas for fuente, suyas in por_fuente.groupby("fuente", sort=False)}
    assert list(de) == ["football_data", "sportmonks", "kaggle_esd"]
    assert de["football_data"]["cifra"].tolist() == [31, -5, 14, -14, 1, 2]
    a_medias = de["sportmonks"].set_index(["medida", "clave"]).sort_index()
    assert pd.isna(a_medias.loc[("saldo_amarillas", BAR), "cifra"])
    assert a_medias.loc[("saldo_amarillas", BAR), "partidos_con_dato"] == 14
    assert a_medias.loc[("saldo_expulsiones", BAR), "cifra"] == 14
    assert de["kaggle_esd"]["cifra"].isna().all()
    corta = de["kaggle_esd"].set_index(["medida", "clave"]).sort_index()
    assert corta.loc[("saldo_amarillas", BAR), "partidos"] == 8


def test_una_fuente_con_filas_repetidas_queda_sin_cifra_y_no_detiene(tmp_path):
    repetida = datos()
    doble = pd.concat([repetida.recuentos, repetida.recuentos.iloc[[0]]], ignore_index=True)
    assert doble.iloc[0]["medida"] == "amarillas" and doble.iloc[0]["equipo"] == BAR
    _, por_fuente = _calcular(
        tmp_path, fuentes={"sportmonks": terceros.Tablas(repetida.partidos, doble)}
    )
    suyas = por_fuente.set_index(["medida", "clave"]).sort_index()
    assert suyas.loc[("saldo_amarillas", BAR)].isna().tolist() == [False, True, True, True]
    assert suyas.loc[("saldo_expulsiones", BAR), "cifra"] == 14
    with pytest.raises(terceros.DatoRepetido):
        _calcular(tmp_path, principal=terceros.Tablas(repetida.partidos, doble))


def test_una_fuente_sin_ningun_partido_con_dato_no_sale(tmp_path):
    vacia = datos()
    vacia = terceros.Tablas(vacia.partidos, vacia.recuentos.iloc[:0])
    _, por_fuente = _calcular(tmp_path, fuentes={"football_data": datos(), "kaggle_esd": vacia})
    assert por_fuente["fuente"].unique().tolist() == ["football_data"]


CONTRASTES = pd.DataFrame(
    [
        ("A-expulsiones-principal", "confirmatorio", "expulsiones", "2005/06–2017/18",
         "0.04274657885525745", "494", "110", "18", "2", "False", "0.3491650834916508",
         "no se rechaza"),
        ("A-amarillas_por_falta-principal", "secundario", "amarillas_por_falta", "2005/06–2017/18",
         "-0.08991457784447307", "494", "106", "17", "13", "True", "0.75", "no se rechaza"),
        ("europa-A-amarillas_por_falta-principal", "secundario", "amarillas_por_falta",
         "2013/14–2017/18", "", "", "", "", "", "", "", "descriptivo"),
    ],
    columns=["id", "tipo", "medida", "periodo", "efecto", "partidos", "comparables", "clubes",
             "puesto", "optimista", "p_corregida", "veredicto"],
)  # fmt: skip
RESULTADOS_MD = """# Resultados

| id | fecha | tipo | periodo | n | comparables | efecto | p | p corregida | puesto entre placebos | veredicto |
|---|---|---|---|---|---|---|---|---|---|---|
| A-expulsiones-principal | 2026-12-11 | confirmatorio | 2005/06–2017/18 | 494 partidos en 13 temporadas | 110 club-temporadas de 18 clubes; banda 0,6 | +0,0427 | 0,0698 | 0,3492 | 2 de 19; p por clubes 0,1053 | no se rechaza |

| id | fecha | tipo | periodo | n | comparables | efecto | p | p corregida | puesto entre placebos | veredicto |
|---|---|---|---|---|---|---|---|---|---|---|
| A-amarillas_por_falta-principal | 2026-12-11 | secundario | 2005/06–2017/18 | 494 partidos en 13 temporadas | 106 club-temporadas de 17 clubes; banda 0,6 | -0,0899 | 0,4240 (optimista) | 0,7500 | 13 de 18; p por clubes 0,6667 | no se rechaza |
"""


def _texto(tmp_path, contrastes=CONTRASTES, **otros):
    celdas, por_fuente = _calcular(tmp_path, **otros)
    return rmtv.texto(celdas, por_fuente, contrastes)


def test_el_texto_empieza_por_que_no_es_un_contraste_y_por_los_que_no_rechazan(tmp_path):
    texto = _texto(tmp_path)
    assert texto.startswith("Esto no es un contraste.")
    assert "ninguno rechaza (`RESULTADOS.md`)" in texto.split("\n\n")[0]
    filas = [linea for linea in texto.splitlines() if linea.startswith("| ")]
    assert filas == [
        ("| Contraste | Tipo | Periodo | Efecto, por partido | Partidos | Comparables | Puesto "
         "| p corregida | Veredicto |"),
        ("| A-expulsiones-principal | confirmatorio | 2005/06–2017/18 | +0,0427 | 494 "
         "| 110 club-temporadas de 18 clubes | 2 de 19 | 0,3492 | no se rechaza |"),
        ("| A-amarillas_por_falta-principal | secundario | 2005/06–2017/18 | -0,0899 | 494 "
         "| 106 club-temporadas de 17 clubes | 13 de 18 | 0,7500 | no se rechaza |"),
    ]
    assert texto.index("| A-amarillas") < texto.index("Lo que sigue pone") < texto.index("**")
    assert texto.endswith("los posteriores a 2017/18 y los de copas y competiciones europeas.")


def test_el_texto_dice_que_el_secundario_no_podia_rechazar_y_por_que(tmp_path):
    texto = _texto(tmp_path)
    nota = (
        "El efecto es por partido y su signo positivo es el favorable al club; el puesto se cuenta "
        "desde el más favorable. El de amarillas por falta es secundario y no podía rechazar en "
        "ningún sentido: en él decide el valor p por clubes, que con 17 comparables no baja de "
        "0,0556. Se lee por el puesto."
    )
    assert nota in texto
    assert texto.index("| A-amarillas") < texto.index(nota) < texto.index("Lo que sigue pone")


@pytest.mark.parametrize(
    ("fila", "columna", "valor", "dice"),
    [
        (1, "optimista", "False", "sí podía rechazar"),
        (1, "clubes", "19", "sí podía rechazar"),
        (1, "tipo", "confirmatorio", "tipo"),
        (0, "tipo", "secundario", "tipo"),
    ],
)
def test_si_la_nota_del_secundario_no_fuera_cierta_se_detiene(tmp_path, fila, columna, valor, dice):
    otros = CONTRASTES.copy()
    otros.loc[fila, columna] = valor
    with pytest.raises(terceros.FraseFalsa, match=dice):
        _texto(tmp_path, contrastes=otros)


def test_con_dieciocho_comparables_la_nota_sigue_siendo_cierta(tmp_path):
    otros = CONTRASTES.copy()
    otros.loc[1, "clubes"] = "18"
    assert "que con 18 comparables no baja de 0,0526." in _texto(tmp_path, contrastes=otros)


def test_el_texto_dice_cada_cifra_con_sus_partidos(tmp_path):
    texto = _texto(tmp_path)
    assert "**Saldo de amarillas en Liga (gráfico 3 del vídeo).**" in texto
    assert (
        "- FC Barcelona: amarillas de sus rivales, 47; propias, 16; en 15 partidos de Liga, de "
        "2005/06 a 2017/18. Saldo: +31 en 13 temporadas, +2,38 por temporada (la más baja, -1; la "
        "más alta, +10). El vídeo da +40 en 17 temporadas, +2,35 por temporada. Para llegar a la "
        "cifra del vídeo, las 4 temporadas que no tenemos tendrían que sumar +9, +2,25 por "
        "temporada: dentro de lo que va de nuestra temporada más baja a la más alta. Nuestra cifra "
        "sale de football_data. Con cada fuente que trae todos esos partidos: football_data, +31."
    ) in texto
    assert (
        "Saldo: -5 en 13 temporadas, -0,38 por temporada (la más baja, -5; la más alta, 0). El vídeo "
        "da +100 en 17 temporadas, +5,88 por temporada. Para llegar a la cifra del vídeo, las 4 "
        "temporadas que no tenemos tendrían que sumar +105, +26,25 por temporada: fuera de lo que va "
        "de nuestra temporada más baja a la más alta."
    ) in texto
    assert "**Saldo de expulsiones (gráfico 2 del vídeo).**" in texto
    assert (
        "- Real Madrid: expulsiones de sus rivales, 1; propias, 15; en 15 partidos de Liga, de "
        "2005/06 a 2017/18. Saldo: -14. El vídeo da -10 en «competiciones nacionales» de 2001/02 a "
        "2017/18, que por su rótulo es más que la Liga. La diferencia, +4, tendría que salir de las 4 "
        "temporadas de Liga que no tenemos y de las copas de las 17: no se puede decir si cuadra. "
        "Nuestra cifra sale de football_data. Con cada fuente que trae todos esos partidos: football_data, -14."
    ) in texto
    assert "**Expulsiones en los Clásicos (gráfico 5 del vídeo).**" in texto
    assert (
        "- FC Barcelona: expulsiones propias, 1, en los 2 Clásicos de Liga de 2005/06 a 2017/18. El "
        "vídeo da 4 «desde el año 2000», sin decir hasta cuándo ni en qué competiciones. Si su "
        "recuento llega al menos hasta 2017/18, esos partidos son parte de los suyos y nuestra cifra "
        "no puede ser mayor: cabe; la diferencia, 3, sería de los Clásicos que no tenemos. Nuestra "
        "cifra sale de football_data. Con cada fuente que trae todos esos partidos: football_data, 1."
    ) in texto
    assert (
        "- Real Madrid: expulsiones propias, 2, en los 2 Clásicos de Liga de 2005/06 a 2017/18. El "
        "vídeo da 1 «desde el año 2000», sin decir hasta cuándo ni en qué competiciones. Si su "
        "recuento llega al menos hasta 2017/18, esos partidos son parte de los suyos y nuestra cifra "
        "no puede ser mayor: no cabe, es mayor por 1. Nuestra cifra sale de football_data."
    ) in texto


def test_el_texto_dice_la_celda_sin_dato_y_cuando_ninguna_fuente_los_trae_todos(tmp_path):
    tablas = datos()
    falta = (tablas.recuentos["id_partido"] == "b2010") & (tablas.recuentos["medida"] == "amarillas")
    sin = terceros.Tablas(tablas.partidos, tablas.recuentos[~falta])
    texto = _texto(tmp_path, principal=sin, fuentes={"sportmonks": sin})
    assert (
        "- FC Barcelona: falta el dato de 1 de 15 partidos de Liga de 2005/06 a 2017/18; sin cifra.\n"
    ) in texto
    assert _texto(tmp_path, fuentes={"sportmonks": sin}).count(
        "la más alta. Nuestra cifra sale de football_data. Ninguna fuente trae todos esos partidos.\n"
    ) == 1


def test_los_decimales_y_los_enteros_se_escriben_con_su_signo_y_el_cero_sin_el():
    assert [rmtv._signo(valor) for valor in (31, -5, 0)] == ["+31", "-5", "0"]
    assert [rmtv._coma(valor) for valor in (2.38, -0.38, 0, -0.001)] == ["+2,38", "-0,38", "0,00", "0,00"]
    assert rmtv._coma("0.3491650834916508", 4, signo=False) == "0,3492"
    assert rmtv._coma("-0.08991457784447307", 4) == "-0,0899"


@pytest.mark.parametrize("veredicto", ["se rechaza", "rechaza"])
def test_si_algun_contraste_rechaza_la_entrada_seria_falsa(tmp_path, veredicto):
    otros = CONTRASTES.copy()
    otros.loc[2, "veredicto"] = veredicto
    with pytest.raises(terceros.FraseFalsa, match="veredictos"):
        _texto(tmp_path, contrastes=otros)


def test_si_falta_un_contraste_citado_se_detiene(tmp_path):
    with pytest.raises(terceros.FaltaContraste, match="A-expulsiones-principal"):
        _texto(tmp_path, contrastes=CONTRASTES[CONTRASTES["id"] != "A-expulsiones-principal"])


@pytest.mark.parametrize("fila", [0, 1])
def test_si_un_contraste_citado_no_cubre_los_anos_se_detiene(tmp_path, fila):
    otros = CONTRASTES.copy()
    otros.loc[fila, "periodo"] = "2006/07–2017/18"
    with pytest.raises(terceros.FraseFalsa, match="no cubre"):
        _texto(tmp_path, contrastes=otros)


def test_las_filas_citadas_cuadran_con_la_tabla_publicada(tmp_path):
    rmtv.cuadra_con_resultados(_texto(tmp_path), RESULTADOS_MD)


@pytest.mark.parametrize(
    ("antes", "despues", "columna"),
    [
        ("| -0,0899 |", "| -0,0898 |", "efecto"),
        ("0,7500 | 13 de", "0,7400 | 13 de", "p corregida"),
        ("| A-amarillas_por_falta-principal | 2026-12-11 | secundario |",
         "| A-amarillas_por_falta-principal | 2026-12-11 | confirmatorio |", "tipo"),
        ("494 partidos en 13 temporadas | 110", "495 partidos en 13 temporadas | 110", "'n'"),
        ("110 club-temporadas", "111 club-temporadas", "comparables"),
        ("| 2005/06–2017/18 | 494 partidos en 13 temporadas | 106",
         "| 2005/06–2016/17 | 494 partidos en 13 temporadas | 106", "periodo"),
        ("| 13 de 18;", "| 12 de 18;", "puesto"),
        ("| 2 de 19;", "| 2 de 190;", "puesto"),
        ("| no se rechaza |\n\n", "| descriptivo |\n\n", "veredicto"),
    ],
)
def test_una_fila_que_no_dice_lo_publicado_detiene(tmp_path, antes, despues, columna):
    assert RESULTADOS_MD.count(antes) == 1
    with pytest.raises(terceros.FraseFalsa, match=columna):
        rmtv.cuadra_con_resultados(_texto(tmp_path), RESULTADOS_MD.replace(antes, despues))


def test_una_fila_que_falta_o_se_repite_en_la_tabla_publicada_detiene(tmp_path):
    texto = _texto(tmp_path)
    fila = next(linea for linea in RESULTADOS_MD.splitlines() if linea.startswith("| A-expulsiones"))
    with pytest.raises(terceros.FraseFalsa, match="una fila"):
        rmtv.cuadra_con_resultados(texto, RESULTADOS_MD.replace(fila + "\n", ""))
    with pytest.raises(terceros.FraseFalsa, match="una fila"):
        rmtv.cuadra_con_resultados(texto, RESULTADOS_MD + fila + "\n")


def test_una_tabla_publicada_sin_las_columnas_citadas_detiene(tmp_path):
    sin_puesto = RESULTADOS_MD.replace("puesto entre placebos", "puesto")
    with pytest.raises(terceros.FraseFalsa, match="columnas"):
        rmtv.cuadra_con_resultados(_texto(tmp_path), sin_puesto)
