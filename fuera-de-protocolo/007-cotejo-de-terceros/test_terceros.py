"""Los recuentos del cotejo de terceros, con tablas hechas a mano (plan 4b)."""

from datetime import date, timedelta

import pandas as pd
import pytest
import terceros
from terceros import Recuento, Ventana

from arbitraje import contiene_vetado


def partidos(*filas):
    columnas = ["id_partido", "liga", "temporada", "fecha", "local", "visitante", "estado"]
    return pd.DataFrame(filas, columns=columnas)


def recuentos(*filas):
    return pd.DataFrame(filas, columns=["id_partido", "equipo", "medida", "valor", "fuente"])


P = partidos(
    ("p1", "ES1", 2015, date(2015, 8, 22), "A", "B", "jugado"),
    ("p2", "ES1", 2015, date(2015, 8, 29), "C", "A", "jugado"),
    ("p3", "ES1", 2016, date(2016, 8, 20), "A", "C", "jugado"),
    ("p4", "ES1", 2016, date(2016, 8, 27), "B", "A", "despachos"),
    ("p5", "EN1", 2015, date(2015, 8, 22), "A", "B", "jugado"),
)
R = recuentos(
    ("p1", "A", "penaltis_favor", 2, "f"), ("p1", "B", "penaltis_favor", 0, "f"),
    ("p2", "C", "penaltis_favor", 1, "f"), ("p2", "A", "penaltis_favor", 0, "f"),
    ("p3", "A", "penaltis_favor", 1, "f"), ("p3", "C", "penaltis_favor", 3, "f"),
    ("p5", "A", "penaltis_favor", 9, "f"), ("p5", "B", "penaltis_favor", 9, "f"),
    ("p1", "A", "expulsiones", 0, "g"), ("p1", "B", "expulsiones", 1, "g"),
)
V = Ventana(2015, 2016)


def test_a_favor_y_en_contra_salen_de_cada_partido():
    assert terceros.recuento(P, R, "ES1", V, "A", "penaltis_favor") == Recuento(3, 3, 3)
    assert terceros.recuento(P, R, "ES1", V, "A", "penaltis_contra") == Recuento(4, 3, 3)


def test_un_partido_sin_dato_deja_la_celda_sin_cifra():
    assert terceros.recuento(P, R, "ES1", V, "A", "expulsiones_rival") == Recuento(None, 3, 1)


def test_el_corte_es_inclusivo_y_solo_toca_a_la_ultima_temporada():
    hasta_el_dia = Ventana(2015, 2016, date(2016, 8, 20))
    assert terceros.recuento(P, R, "ES1", hasta_el_dia, "A", "penaltis_favor") == Recuento(3, 3, 3)
    la_vispera = Ventana(2015, 2016, date(2016, 8, 19))
    assert terceros.recuento(P, R, "ES1", la_vispera, "A", "penaltis_favor") == Recuento(2, 2, 2)
    con_hora = P.assign(fecha=pd.to_datetime(P["fecha"]))
    assert terceros.recuento(con_hora, R, "ES1", hasta_el_dia, "A", "penaltis_favor").partidos == 3
    de_noche = P.assign(fecha=pd.to_datetime(P["fecha"]) + pd.Timedelta(hours=21))
    assert terceros.recuento(de_noche, R, "ES1", hasta_el_dia, "A", "penaltis_favor") == Recuento(3, 3, 3)
    assert terceros.recuento(de_noche, R, "ES1", la_vispera, "A", "penaltis_favor") == Recuento(2, 2, 2)
    # Un partido de una temporada anterior cuenta aunque se jugara después del corte.
    antes_del_segundo = Ventana(2015, 2016, date(2015, 8, 25))
    assert terceros.recuento(P, R, "ES1", antes_del_segundo, "A", "penaltis_favor") == Recuento(2, 2, 2)


def _sin(tabla, partido, equipo):
    fuera = (tabla["id_partido"] == partido) & (tabla["equipo"] == equipo)
    return tabla[~(fuera & (tabla["medida"] == "penaltis_favor"))]


def test_basta_que_falte_el_dato_de_un_lado():
    sin_el_rival, sin_el_propio = _sin(R, "p1", "B"), _sin(R, "p1", "A")
    assert terceros.recuento(P, sin_el_rival, "ES1", V, "A", "penaltis_favor") == Recuento(None, 3, 2)
    assert terceros.recuento(P, sin_el_propio, "ES1", V, "A", "penaltis_contra") == Recuento(None, 3, 2)
    assert terceros.total_de_liga(P, sin_el_rival, "ES1", V) == Recuento(None, 3, 2)
    assert terceros.total_de_liga(P, sin_el_propio, "ES1", V) == Recuento(None, 3, 2)


def test_un_valor_nulo_no_cuenta_como_cero():
    con_nulo = R.astype({"valor": "float"})
    nulo = (con_nulo["id_partido"] == "p1") & (con_nulo["equipo"] == "B")
    con_nulo.loc[nulo & (con_nulo["medida"] == "penaltis_favor"), "valor"] = float("nan")
    assert terceros.recuento(P, con_nulo, "ES1", V, "A", "penaltis_contra") == Recuento(None, 3, 2)
    assert terceros.recuento(P, con_nulo, "ES1", V, "A", "penaltis_favor") == Recuento(None, 3, 2)
    assert terceros.total_de_liga(P, con_nulo, "ES1", V) == Recuento(None, 3, 2)


def test_las_ventanas_son_las_fijadas():
    assert terceros.VENTANAS == {
        "2013_2019_hasta_2020_02_03": Ventana(2013, 2019, date(2020, 2, 3)),
        "2015_2017": Ventana(2015, 2017),
        "2018_2020": Ventana(2018, 2020),
        "2016_2025": Ventana(2016, 2025),
    }
    assert terceros.APROXIMADOS == {"video2"}


def test_una_fila_repetida_detiene():
    doble = pd.concat([R, recuentos(("p1", "A", "penaltis_favor", 2, "otra"))])
    with pytest.raises(terceros.DatoRepetido):
        terceros.recuento(P, doble, "ES1", V, "A", "penaltis_favor")


def test_un_valor_que_no_es_un_numero_detiene():
    de_texto = R.astype({"valor": str})
    with pytest.raises(terceros.DatoNoNumerico):
        terceros.recuento(P, de_texto, "ES1", V, "A", "penaltis_favor")
    with pytest.raises(terceros.DatoNoNumerico):
        terceros.total_de_liga(P, de_texto, "ES1", V)


def test_un_partido_repetido_detiene():
    doble = pd.concat([P, P.iloc[[0]]], ignore_index=True)
    with pytest.raises(terceros.PartidoRepetido):
        terceros.recuento(doble, R, "ES1", V, "A", "penaltis_favor")
    with pytest.raises(terceros.PartidoRepetido):
        terceros.total_de_liga(doble, R, "ES1", V)
    with pytest.raises(terceros.PartidoRepetido):
        terceros.racha(doble, R, "ES1", V, "A")
    de_otra_liga = pd.concat([P, P.iloc[[4]]], ignore_index=True)
    assert terceros.recuento(de_otra_liga, R, "ES1", V, "A", "penaltis_favor") == Recuento(3, 3, 3)


def test_un_club_que_no_jugo_en_la_ventana_no_tiene_partidos():
    assert terceros.recuento(P, R, "ES1", Ventana(2019, 2020), "A", "penaltis_favor") == Recuento(0, 0, 0)


def test_los_partidos_del_club_van_por_fecha_y_con_su_rival():
    suyos = terceros.del_club(P, "ES1", V, "A")
    assert list(suyos.columns) == ["id_partido", "temporada", "fecha", "equipo", "rival"]
    assert suyos["id_partido"].tolist() == ["p1", "p2", "p3"]
    assert suyos["rival"].tolist() == ["B", "C", "C"]


def test_total_de_liga():
    assert terceros.total_de_liga(P, R, "ES1", V) == Recuento(7, 3, 3)


def historial(en_contra):
    """Un partido de A por semana, cuatro por temporada desde 2014; `None` es un partido sin dato."""
    filas, datos = [], []
    for i, valor in enumerate(en_contra):
        dia = date(2014, 1, 1) + timedelta(days=7 * i)
        filas.append((f"p{i}", "ES1", 2014 + i // 4, dia, "A", "B", "jugado"))
        if valor is not None:
            datos += [(f"p{i}", "A", "penaltis_favor", 0, "f"), (f"p{i}", "B", "penaltis_favor", valor, "f")]
    return partidos(*filas), recuentos(*datos)


def test_la_racha_mas_larga_que_toca_la_ventana():
    p, r = historial([1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0])
    assert terceros.racha(p, r, "ES1", Ventana(2014, 2014), "A") == Recuento(5, 4, 4)
    assert terceros.racha(p, r, "ES1", Ventana(2015, 2015), "A") == Recuento(6, 4, 4)
    assert terceros.racha(p, r, "ES1", Ventana(2017, 2017), "A") == Recuento(6, 4, 4)


def test_la_racha_sin_un_dato_del_historial_no_tiene_cifra():
    p, r = historial([1, 0, None, 0, 0, 1, 0, 0])
    assert terceros.racha(p, r, "ES1", Ventana(2015, 2015), "A") == Recuento(None, 4, 4)


def test_la_racha_sin_el_dato_de_un_solo_lado_no_tiene_cifra():
    p, r = historial([1, 0, 0, 0, 0, 1, 0, 0])
    for equipo in ("A", "B"):
        assert terceros.racha(p, _sin(r, "p2", equipo), "ES1", Ventana(2015, 2015), "A") == Recuento(None, 4, 4)


def test_sin_ninguna_racha_en_la_ventana_la_cifra_es_cero():
    p, r = historial([0, 0, 0, 0, 1, 1, 1, 1])
    assert terceros.racha(p, r, "ES1", Ventana(2015, 2015), "A") == Recuento(0, 4, 4)


@pytest.mark.parametrize(("tercero", "nuestra", "esperada"), [
    (33, 33, "igual"), (0, 0, "igual"), (20, 19, "cercana"), (62, 64, "cercana"),
    (10, 9, "distinta"), (9, 10, "distinta"), (3, 4, "distinta"), (0, 1, "distinta"),
])
def test_la_regla_del_diez_por_ciento(tercero, nuestra, esperada):
    assert terceros.categoria(tercero, Recuento(nuestra, 114, 114), 114) == (esperada, "")


def test_sin_veredicto_por_su_orden():
    sin_dato = Recuento(None, 113, 112)
    assert terceros.categoria(5, sin_dato, 114, entra=False) == ("sin_veredicto", "fuera_de_medida")
    assert terceros.categoria(5, sin_dato, 114) == ("sin_veredicto", "incompleta")
    otros_partidos = Recuento(5, 113, 113)
    assert terceros.categoria(5, otros_partidos, 114, aproximado=True) == ("sin_veredicto", "ventana_distinta")
    diez_temporadas = Recuento(5, 380, 380)
    assert terceros.categoria(5, diez_temporadas, 380, aproximado=True) == ("sin_veredicto", "ventana_aproximada")
    assert terceros.categoria(5, Recuento(5, 1139, 1139)) == ("igual", "")
    assert terceros.categoria(5, Recuento(5, 1139, 1139), pd.NA) == ("igual", "")


COLUMNAS = ["objetivo", "tercero", "url", "ventana", "liga", "clave", "etiqueta", "magnitud",
            "cifra", "partidos_esperados", "ya_visto"]
ENTEROS = {"cifra": "Int64", "partidos_esperados": "Int64", "ya_visto": "Int64"}
ENTRAN = {"penaltis_favor": {("ES1", 2015), ("ES1", 2016), ("ES1", 2017)}}


def test_el_calculo_entero_con_dos_fuentes():
    objetivos = pd.DataFrame(
        [
            ("o1", "Tercero", "https://x", "2015_2017", "ES1", "A", "AAA", "penaltis_favor", 3, 3, pd.NA),
            ("o1", "Tercero", "https://x", "2015_2017", "ES1", "A", "AAA", "penaltis_contra", 5, 3, 1),
            ("o1", "Tercero", "https://x", "2015_2017", "ES1", "", "Liga", "penaltis_liga", 7, pd.NA, pd.NA),
        ],
        columns=COLUMNAS,
    ).astype(ENTEROS)
    codigos = {"A": "E-a", "B": "E-b", "C": "E-c"}
    cifrado = terceros.Tablas(P.replace(codigos), R.replace(codigos))
    otra = terceros.Tablas(P, R.assign(valor=R["valor"] + 1, fuente="otra"))
    celdas, por_fuente, resumen = terceros.calcular(
        objetivos, cifrado, lambda clave: f"E-{clave.lower()}", {"otra": otra}, ENTRAN
    )
    assert list(celdas.columns) == terceros.CELDAS
    assert celdas["cifra_nuestra"].tolist() == [3, 4, 7]
    assert celdas["diferencia"].tolist() == [0, -1, 0]
    assert celdas["partidos"].tolist() == [3, 3, 3]
    assert celdas["categoria"].tolist() == ["igual", "distinta", "igual"]
    assert celdas["fuente_nuestra"].tolist() == ["f", "f", "f"]
    assert list(por_fuente.columns) == terceros.POR_FUENTE
    assert por_fuente.loc[por_fuente["fuente"] == "otra", "cifra"].tolist() == [6, 7, 13]
    assert list(resumen.columns) == terceros.RESUMEN
    assert resumen.iloc[0].tolist() == ["o1", "Tercero", 3, 2, 0, 1, 0, 1]


def test_una_fuente_que_no_trae_todos_los_partidos_de_la_cifra_no_da_cifra():
    objetivos = pd.DataFrame(
        [("o1", "Tercero", "https://x", "2015_2017", "ES1", "A", "AAA", "penaltis_favor", 3, 3, pd.NA),
         ("o1", "Tercero", "https://x", "2015_2017", "ES1", "", "Liga", "penaltis_liga", 7, pd.NA, pd.NA)],
        columns=COLUMNAS,
    ).astype(ENTEROS)
    media = terceros.Tablas(P[P["id_partido"] != "p3"], R)
    entera = terceros.Tablas(P, R)
    _, por_fuente, _ = terceros.calcular(objetivos, entera, str, {"media": media, "entera": entera}, ENTRAN)
    de_media = por_fuente[por_fuente["fuente"] == "media"]
    assert de_media[["partidos", "partidos_con_dato"]].values.tolist() == [[2, 2], [2, 2]]
    assert de_media["cifra"].isna().all()
    assert por_fuente.loc[por_fuente["fuente"] == "entera", "cifra"].tolist() == [3, 7]


def test_una_fuente_sin_la_medida_no_tiene_fila_y_la_fuente_nuestra_es_la_de_la_celda():
    objetivos = pd.DataFrame(
        [("o1", "Tercero", "https://x", "2015_2017", "ES1", "A", "AAA", "penaltis_favor", 3, 3, pd.NA)],
        columns=COLUMNAS,
    ).astype(ENTEROS)
    mezcla = R.copy()
    mezcla.loc[mezcla["id_partido"] == "p5", "fuente"] = "de_otra_liga"
    mezcla.loc[(mezcla["id_partido"] == "p3") & (mezcla["medida"] == "penaltis_favor"), "fuente"] = "recambio"
    sin_la_medida = terceros.Tablas(P, R[R["medida"] == "expulsiones"])
    celdas, por_fuente, _ = terceros.calcular(
        objetivos, terceros.Tablas(P, mezcla), str, {"sin_la_medida": sin_la_medida}, ENTRAN
    )
    assert celdas["fuente_nuestra"].tolist() == ["f+recambio"]
    assert por_fuente.empty


def test_el_video_de_expulsiones_queda_siempre_sin_veredicto():
    objetivos = pd.DataFrame(
        [("video2", "Tercero", "https://x", "2016_2025", "ES1", "A", "AAA", "penaltis_favor", 1, pd.NA, pd.NA)],
        columns=COLUMNAS,
    ).astype(ENTEROS)
    diez = {"penaltis_favor": {("ES1", temporada) for temporada in range(2016, 2026)}}
    celdas, _, _ = terceros.calcular(objetivos, terceros.Tablas(P, R), str, {}, diez)
    assert celdas[["cifra_nuestra", "partidos", "categoria", "motivo"]].values.tolist() == [
        [1, 1, "sin_veredicto", "ventana_aproximada"]
    ]


def test_una_temporada_que_no_entra_en_la_medida_deja_la_celda_sin_veredicto():
    objetivos = pd.DataFrame(
        [("o1", "Tercero", "https://x", "2015_2017", "ES1", "A", "AAA", "penaltis_favor", 3, 3, pd.NA)],
        columns=COLUMNAS,
    ).astype(ENTEROS)
    solo_dos = {"penaltis_favor": {("ES1", 2015), ("ES1", 2016)}}
    celdas, _, resumen = terceros.calcular(objetivos, terceros.Tablas(P, R), str, {}, solo_dos)
    assert celdas[["cifra_nuestra", "categoria", "motivo"]].values.tolist() == [[3, "sin_veredicto", "fuera_de_medida"]]
    assert resumen.iloc[0].tolist()[2:7] == [1, 0, 0, 0, 1]
    assert pd.isna(resumen.loc[0, "mayor_diferencia"])


def test_la_racha_se_recorre_solo_en_las_temporadas_que_entran():
    p, r = historial([None, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0])
    objetivos = pd.DataFrame(
        [("o2", "Tercero", "https://x", "2015_2017", "ES1", "A", "AAA", terceros.RACHA, 5, pd.NA, pd.NA)],
        columns=COLUMNAS,
    ).astype(ENTEROS)
    tablas = terceros.Tablas(p, r)
    celdas, por_fuente, _ = terceros.calcular(objetivos, tablas, str, {"otra": tablas}, ENTRAN)
    assert celdas[["cifra_nuestra", "partidos", "categoria"]].values.tolist() == [[5, 8, "igual"]]
    assert por_fuente.empty


VENTANA_DE = {"hilo1": "2013_2019_hasta_2020_02_03", "video1_totales": "2015_2017",
              "video1_racha": "2015_2017", "video2": "2016_2025"}


def celdas_a_mano(*filas):
    """Celdas ya calculadas: objetivo, tercero, etiqueta, magnitud, tercero, nuestra, partidos,
    partidos con dato, categoría, motivo y «ya visto»."""
    completas = [
        (objetivo, tercero, VENTANA_DE[objetivo], "ES1", "ES-x", etiqueta, magnitud, suya, nuestra,
         None if nuestra is None else nuestra - suya, jugados, con_dato, pd.NA, "f", clase, motivo, visto)
        for objetivo, tercero, etiqueta, magnitud, suya, nuestra, jugados, con_dato, clase, motivo, visto in filas
    ]
    enteros = ["cifra_tercero", "cifra_nuestra", "diferencia", "partidos_esperados", "ya_visto"]
    return pd.DataFrame(completas, columns=terceros.CELDAS).astype(dict.fromkeys(enteros, "Int64"))


HILO = ("hilo1", "Maketo Lari")
VIDEO2 = ("video2", "Mister Chip")
TOTALES = ("video1_totales", "Mister Chip")
CELDAS_A_MANO = celdas_a_mano(
    (*HILO, "FCB", "penaltis_favor", 64, 64, 250, 250, "igual", "", 1),
    (*HILO, "FCB", "penaltis_contra", 17, 18, 250, 250, "cercana", "", pd.NA),
    (*HILO, "RM", "expulsiones_propias", 27, 20, 250, 250, "distinta", "", pd.NA),
    (*HILO, "VLC", "expulsiones_rival", 23, None, 250, 249, "sin_veredicto", "incompleta", pd.NA),
    (*TOTALES, "La Liga", "penaltis_liga", 331, 331, 1140, 1140, "igual", "", pd.NA),
    (*TOTALES, "Serie A", "penaltis_liga", 384, 384, 1140, 1140, "igual", "", pd.NA),
    (*VIDEO2, "Barcelona", "expulsiones_propias", 30, 28, 380, 380, "sin_veredicto", "ventana_aproximada", pd.NA),
    (*VIDEO2, "Barcelona", "expulsiones_rival", 55, None, 380, 379, "sin_veredicto", "incompleta", pd.NA),
)
A, B = "2006/07–2017/18", "2018/19–2025/26"
CONTRASTES = pd.DataFrame(
    [
        ("A-penaltis-principal", "penaltis", A, "0.020065418041775324", "456", "109", "17", "1.0", "no se rechaza"),
        ("A-penaltis-sin_recambio", "penaltis", A, "0.5", "400", "100", "17", "", "no se rechaza"),
        ("A-expulsiones-principal", "expulsiones", "2005/06–2017/18", "0.04274657885525745", "494", "110", "18",
         "0.3491650834916508", "no se rechaza"),
        ("B-penaltis-principal", "penaltis", B, "-0.021920236635899096", "304", "104", "18", "1.0", "no se rechaza"),
        ("B-expulsiones-principal", "expulsiones", B, "0.023943623968383895", "304", "112", "18", "1.0", "no se rechaza"),
        ("C-penaltis-descriptivo", "penaltis", B, "", "", "", "", "", "descriptivo"),
    ],
    columns=["id", "medida", "periodo", "efecto", "partidos", "comparables", "clubes", "p_corregida", "veredicto"],
)


def test_el_texto_empieza_por_los_contrastes_que_no_rechazan():
    texto = terceros.texto(CELDAS_A_MANO, CONTRASTES)
    assert texto.startswith("Esto no es un contraste.")
    assert texto.endswith("No tenemos esos datos.")
    filas = [linea for linea in texto.splitlines() if linea.startswith("| ") and "-principal" in linea]
    assert filas == [
        "| A-penaltis-principal | 2006/07–2017/18 | +0,0201 | 456 | 109 club-temporadas de 17 clubes | 1,0000 | no se rechaza |",
        "| A-expulsiones-principal | 2005/06–2017/18 | +0,0427 | 494 | 110 club-temporadas de 18 clubes | 0,3492 | no se rechaza |",
        "| B-penaltis-principal | 2018/19–2025/26 | -0,0219 | 304 | 104 club-temporadas de 18 clubes | 1,0000 | no se rechaza |",
        "| B-expulsiones-principal | 2018/19–2025/26 | +0,0239 | 304 | 112 club-temporadas de 18 clubes | 1,0000 | no se rechaza |",
    ]
    assert "| Contraste | Periodo | Efecto en el saldo, por partido | Partidos | Comparables | p corregida | Veredicto |" in texto
    assert "eso lo miden, para el Barcelona y en Liga, los contrastes prerregistrados, y ninguno rechaza" in texto
    assert texto.index("ninguno rechaza") < texto.index("**Maketo Lari")


def test_el_parrafo_de_un_objetivo_con_todo():
    texto = terceros.texto(CELDAS_A_MANO, CONTRASTES)
    assert (
        "**Maketo Lari, La Liga de 2013/14 al 3 de febrero de 2020: expulsiones y penaltis de diez clubes.** "
        "Cifras: 4. Iguales a nuestros recuentos: 1. Con menos de un 10 % de diferencia: 1. "
        "Con un 10 % o más: 1. Detalle de las de un 10 % o más: RM, expulsiones propias: 27 según "
        "Maketo Lari y 20 en nuestros datos (250 partidos). Sin veredicto: 1 (1 por partidos sin dato). "
        "Las cifras de Maketo Lari para FCB son las del n.º 1 de «Lo ya visto»: cotejarlas es comprobar "
        "un dato ya publicado, no un hallazgo.\n"
    ) in texto


def test_el_parrafo_de_un_objetivo_sin_diferencias_es_una_sola_frase():
    texto = terceros.texto(CELDAS_A_MANO, CONTRASTES)
    assert (
        "**Mister Chip, penaltis totales por liga.** Cifras: 2. Iguales a nuestros recuentos: 2. "
        "Con menos de un 10 % de diferencia: 0. Con un 10 % o más: 0.\n"
    ) in texto


def test_el_parrafo_del_video_de_expulsiones_no_da_veredicto():
    texto = terceros.texto(CELDAS_A_MANO, CONTRASTES)
    assert (
        "**Mister Chip, expulsiones propias y de rivales en «la última década»: Barcelona, Real Madrid "
        "y Atlético.** La ventana no es la misma: el vídeo cuenta hasta octubre de 2026 y nuestros datos "
        "acaban en 2025/26. En las diez temporadas de 2016/17 a 2025/26: Barcelona, expulsiones propias: "
        "28 en 380 partidos, frente a 30 del vídeo; Barcelona, expulsiones del rival: sin dato en 380 "
        "partidos, frente a 55 del vídeo.\n"
    ) in texto


def test_lo_ya_visto_se_dice_de_cada_etiqueta_y_vale_aunque_la_cifra_no_coincida():
    celdas = celdas_a_mano(
        (*HILO, "FCB", "penaltis_contra", 17, 25, 250, 250, "distinta", "", 1),
        (*HILO, "RM", "penaltis_contra", 33, None, 250, 249, "sin_veredicto", "incompleta", 2),
    )
    texto = terceros.texto(celdas, CONTRASTES)
    for etiqueta, numero in (("FCB", 1), ("RM", 2)):
        assert (
            f" Las cifras de Maketo Lari para {etiqueta} son las del n.º {numero} de «Lo ya visto»: "
            "cotejarlas es comprobar un dato ya publicado, no un hallazgo."
        ) in texto
    assert "reproducen" not in texto


def test_el_detalle_de_la_racha_no_da_la_ventana_como_denominador():
    celdas = celdas_a_mano(
        ("video1_racha", "Mister Chip", "Barcelona", terceros.RACHA, 78, 120, 114, 114, "distinta", "", pd.NA),
    )
    texto = terceros.texto(celdas, CONTRASTES)
    assert (
        "Detalle de las de un 10 % o más: Barcelona, partidos seguidos sin penalti en contra: 78 según "
        "Mister Chip y 120 en nuestros datos (la racha más larga que toca alguno de los 114 partidos de "
        "la ventana; puede empezar antes y acabar después).\n"
    ) in texto
    assert "(114 partidos)" not in texto


def test_si_los_contrastes_no_cubren_los_anos_de_una_cifra_no_hay_texto():
    cortos = CONTRASTES.assign(periodo=CONTRASTES["periodo"].replace(B, "2018/19–2019/20"))
    with pytest.raises(terceros.FraseFalsa):
        terceros.texto(CELDAS_A_MANO, cortos)
    solo_penaltis = CONTRASTES.assign(
        periodo=CONTRASTES["periodo"].where(CONTRASTES["medida"] == "penaltis", "2005/06–2012/13")
    )
    with pytest.raises(terceros.FraseFalsa):
        terceros.texto(CELDAS_A_MANO, solo_penaltis)
    with pytest.raises(terceros.FraseFalsa):
        terceros.texto(CELDAS_A_MANO, CONTRASTES.assign(periodo="de 2006 a 2018"))


def test_los_parrafos_van_en_el_orden_de_los_objetivos_y_sin_vocabulario_vetado():
    texto = terceros.texto(CELDAS_A_MANO, CONTRASTES)
    orden = [texto.index("**Maketo Lari"), texto.index("penaltis totales por liga"), texto.index("última década")]
    assert orden == sorted(orden)
    assert contiene_vetado(texto) == []


def test_sin_uno_de_los_cuatro_contrastes_no_hay_texto():
    sin_uno = CONTRASTES[CONTRASTES["id"] != "B-expulsiones-principal"]
    with pytest.raises(terceros.FaltaContraste):
        terceros.texto(CELDAS_A_MANO, sin_uno)


def test_si_algun_contraste_rechazara_la_primera_frase_seria_falsa_y_no_hay_texto():
    con_rechazo = CONTRASTES.assign(veredicto=["no se rechaza"] * 5 + ["se rechaza"])
    assert len(CONTRASTES) == 6
    with pytest.raises(terceros.FraseFalsa):
        terceros.texto(CELDAS_A_MANO, con_rechazo)


def test_ninguna_salida_lleva_codigos_de_la_capa_ciega():
    terceros.sin_codigos("ES-barcelona, 33 penaltis en 114 partidos")
    terceros.sin_codigos(CELDAS_A_MANO)
    with pytest.raises(terceros.LlevaCodigos):
        terceros.sin_codigos("club E-0123456789")
    con_codigo = CELDAS_A_MANO.assign(clave="E-0123456789")
    with pytest.raises(terceros.LlevaCodigos):
        terceros.sin_codigos(con_codigo)
