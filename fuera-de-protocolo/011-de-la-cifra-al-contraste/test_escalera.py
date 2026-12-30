"""Los peldaños del análisis 011, con tablas hechas a mano."""

from datetime import date
from pathlib import Path

import datos_de_prueba_escalera as datos
import escalera
import pandas as pd
import pytest

CARPETA = Path(__file__).resolve().parent
Ventana = escalera.terceros.Ventana


def _hecho(medida: str = "penaltis", ventana: Ventana | None = None, **otros) -> escalera.Hecho:
    campos = {
        "hecho": "de_prueba", "tercero": "Alguien", "descripcion": "Alguien, una cifra",
        "medida": medida, "ventana": ventana or Ventana(2015, 2015), "referencia": "ninguna",
        "contraste": None, "cotejo": "007", "clave_del_cotejo": "hilo1",
    }  # fmt: skip
    return escalera.Hecho(**{**campos, **otros})


def _peldanos(medida: str = "penaltis", ventana: Ventana | None = None, **tablas) -> dict:
    usadas = {"partidos": datos.partidos(), "recuentos": datos.recuentos()}
    usadas = {**usadas, "saldos": datos.saldos(medida), **tablas}
    return escalera.peldanos(_hecho(medida, ventana), equipo="X", **usadas)


def test_el_sentido_de_cada_medida_es_el_del_protocolo():
    assert escalera.lados("penaltis") == ("propio", "rival")
    assert escalera.lados("expulsiones") == ("rival", "propio")
    assert escalera.lados("amarillas_por_falta") == ("rival", "propio")
    with pytest.raises(ValueError):
        escalera.lados("penaltis_por_tiro")


def test_penaltis_de_x():
    peldanos = _peldanos()
    assert (peldanos["partidos"], peldanos["partidos_de_la_ventana"]) == (2, 2)
    assert (peldanos["favor"], peldanos["contra"], peldanos["saldo"]) == (3, 1, 2)
    assert peldanos["favor_esperado"] == pytest.approx(1.0)
    assert peldanos["contra_esperado"] == pytest.approx(0.5)
    assert peldanos["saldo_esperado"] == pytest.approx(0.5)
    assert peldanos["anomalia"] == pytest.approx(1.5)
    assert peldanos["efecto"] == pytest.approx(0.75)


def test_expulsiones_cambian_de_lado():
    peldanos = _peldanos("expulsiones")
    assert (peldanos["favor"], peldanos["contra"], peldanos["saldo"]) == (1, 3, -2)
    assert peldanos["saldo_esperado"] == pytest.approx(-0.5)
    assert peldanos["anomalia"] == pytest.approx(-1.5)
    assert peldanos["efecto"] == pytest.approx(-0.75)


def test_fuera_de_penaltis_no_se_da_lo_esperado_por_lado():
    for medida in ("expulsiones", "amarillas_por_falta"):
        peldanos = _peldanos(medida)
        assert peldanos["favor_esperado"] is None and peldanos["contra_esperado"] is None
        assert peldanos["saldo_esperado"] == pytest.approx(-0.5)


def test_la_media_del_rival_es_la_del_campo_contrario():
    saldos = datos.saldos("penaltis")
    medias = escalera.medias(datos.partidos(), datos.recuentos(), saldos, "penaltis")
    assert medias[("ES1", 2015, "local")] == pytest.approx(4 / 3)
    assert medias[("ES1", 2015, "visitante")] == pytest.approx(1 / 3)
    peldanos = _peldanos()
    assert peldanos["favor_media"] == pytest.approx(5 / 3)
    assert peldanos["contra_media"] == pytest.approx(5 / 3)
    assert peldanos["saldo_media"] == pytest.approx(0)


def test_la_media_no_mezcla_ligas_ni_temporadas():
    de = {"ligas": ("ES1", "EN1"), "temporadas": (2014, 2015)}
    otras = {
        "partidos": datos.partidos(**de),
        "recuentos": datos.recuentos(**de, factores={"EN1": 10}),
        "saldos": datos.saldos("penaltis", **de, factores={"EN1": 10}),
    }
    peldanos = _peldanos(**otras)
    assert peldanos["partidos"] == 2
    assert peldanos["favor_media"] == pytest.approx(5 / 3)
    assert peldanos["contra_media"] == pytest.approx(5 / 3)


def test_con_mas_partidos_en_un_campo_la_media_no_se_compensa():
    solo_en_casa = Ventana(2015, 2015, date(2016, 2, 2))
    penaltis = _peldanos(ventana=solo_en_casa)
    assert penaltis["partidos"] == 1
    assert penaltis["favor_media"] == pytest.approx(4 / 3)
    assert penaltis["contra_media"] == pytest.approx(1 / 3)
    assert penaltis["saldo_media"] == pytest.approx(1)
    expulsiones = _peldanos("expulsiones", solo_en_casa)
    assert expulsiones["favor_media"] == pytest.approx(1 / 3)
    assert expulsiones["contra_media"] == pytest.approx(4 / 3)
    assert expulsiones["saldo_media"] == pytest.approx(-1)


def test_la_media_es_la_de_cada_temporada():
    de_2014 = {"temporadas": (2014,), "factores": {"ES1": 10}}
    tablas = {
        "partidos": [datos.partidos(temporadas=(2014,)), datos.partidos()],
        "recuentos": [datos.recuentos(**de_2014), datos.recuentos()],
        "saldos": [datos.saldos("penaltis", **de_2014), datos.saldos("penaltis")],
    }
    tablas = {nombre: pd.concat(dos, ignore_index=True) for nombre, dos in tablas.items()}
    for ventana, media in ((Ventana(2014, 2015), 55 / 3), (Ventana(2015, 2015), 5 / 3),
                           (Ventana(2014, 2014), 50 / 3)):  # fmt: skip
        peldanos = _peldanos(ventana=ventana, **tablas)
        assert peldanos["favor_media"] == pytest.approx(media)
        assert peldanos["contra_media"] == pytest.approx(media)


def test_las_amarillas_no_son_las_faltas():
    recuentos = datos.recuentos()
    de_x = (recuentos["id_partido"] == "p1") & (recuentos["equipo"] == "X")
    assert recuentos.loc[de_x & (recuentos["medida"] == "amarillas"), "valor"].tolist() == [2]
    assert recuentos.loc[de_x & (recuentos["medida"] == "faltas"), "valor"].tolist() == [14]
    peldanos = _peldanos("amarillas_por_falta")
    assert (peldanos["favor"], peldanos["contra"]) == (1, 3)
    assert peldanos["favor_media"] == pytest.approx(5 / 3)
    assert peldanos["contra_media"] == pytest.approx(5 / 3)


def test_el_corte_es_inclusivo():
    assert _peldanos(ventana=Ventana(2015, 2015, date(2016, 2, 3)))["partidos"] == 2
    con_corte = _peldanos(ventana=Ventana(2015, 2015, date(2016, 2, 2)))
    assert (con_corte["partidos"], con_corte["partidos_de_la_ventana"]) == (1, 1)
    assert (con_corte["favor"], con_corte["contra"]) == (2, 0)


def test_el_corte_vale_igual_con_fecha_y_hora():
    partidos = datos.partidos()
    partidos["fecha"] = pd.to_datetime(partidos["fecha"]) + pd.Timedelta(hours=21)
    for dia, cuantos in ((3, 2), (2, 1)):
        ventana = Ventana(2015, 2015, date(2016, 2, dia))
        assert _peldanos(ventana=ventana, partidos=partidos)["partidos"] == cuantos


def test_el_corte_solo_toca_a_la_ultima_temporada():
    de = {"temporadas": (2014, 2015)}
    tablas = {
        "partidos": datos.partidos(**de), "recuentos": datos.recuentos(**de),
        "saldos": datos.saldos("penaltis", **de),
    }  # fmt: skip
    con_corte = _peldanos(ventana=Ventana(2014, 2015, date(2015, 10, 1)), **tablas)
    assert con_corte["partidos"] == 3


def test_un_partido_sin_fila_del_modelo_no_cuenta():
    saldos = datos.saldos("penaltis")
    peldanos = _peldanos(saldos=saldos[saldos["id_partido"] != "p2"])
    assert (peldanos["partidos"], peldanos["partidos_de_la_ventana"]) == (1, 2)
    assert (peldanos["favor"], peldanos["contra"]) == (2, 0)
    assert peldanos["anomalia"] == pytest.approx(2 - 0.6 + 0.2)
    assert peldanos["efecto"] == pytest.approx(1.6)


def test_se_detiene_si_el_saldo_no_cuadra():
    saldos = datos.saldos("penaltis")
    saldos.loc[(saldos["id_partido"] == "p1") & (saldos["equipo"] == "X"), "anomalia"] += 0.01
    with pytest.raises(escalera.NoCuadra):
        _peldanos(saldos=saldos)


@pytest.mark.parametrize("columna", ["anomalia", "esperado_propio", "esperado_rival"])
@pytest.mark.parametrize("valor", [float("nan"), float("inf")])
def test_se_detiene_con_un_valor_no_finito_en_el_modelo(columna, valor):
    saldos = datos.saldos("penaltis")
    saldos.loc[(saldos["id_partido"] == "p1") & (saldos["equipo"] == "X"), columna] = valor
    with pytest.raises(escalera.NoCuadra):
        _peldanos(saldos=saldos)
    with pytest.raises(escalera.NoCuadra):
        escalera.con_tiros(_hecho(), datos.partidos(), saldos, "X")
    de_otro = datos.saldos("penaltis")
    de_otro.loc[(de_otro["id_partido"] == "p3") & (de_otro["equipo"] == "Y"), columna] = valor
    assert escalera.con_tiros(_hecho(), datos.partidos(), de_otro, "X")["partidos_con_tiros"] == 2


def test_se_detiene_si_el_rival_del_modelo_no_es_el_del_partido():
    saldos = datos.saldos("penaltis")
    saldos.loc[(saldos["id_partido"] == "p1") & (saldos["equipo"] == "X"), "rival"] = "Z"
    with pytest.raises(escalera.NoCuadra):
        _peldanos(saldos=saldos)


def test_se_detiene_sin_recuento_de_un_lado():
    recuentos = datos.recuentos()
    falta = (recuentos["id_partido"] == "p1") & (recuentos["equipo"] == "Y")
    with pytest.raises(escalera.NoCuadra):
        _peldanos(recuentos=recuentos[~falta])


def test_se_detiene_si_el_modelo_trae_dos_filas_de_un_partido():
    saldos = datos.saldos("penaltis")
    with pytest.raises(escalera.NoCuadra):
        _peldanos(saldos=pd.concat([saldos, saldos.iloc[[0]]], ignore_index=True))


def test_se_detiene_sin_ningun_partido():
    with pytest.raises(escalera.NoCuadra):
        _peldanos(ventana=Ventana(2001, 2002))


# --- Lo copiado de las tablas publicadas y el cálculo entero ---

CLAVE, CLUB = "ES-x", "FC X"
H_CELDA = _hecho(hecho="con_celda", referencia="celda", clave_del_cotejo="v1")
H_CONTRASTE = _hecho(
    "expulsiones", hecho="con_contraste", referencia="contraste",
    contraste="A-expulsiones-principal", cotejo="010", clave_del_cotejo="saldo_expulsiones",
)  # fmt: skip
H_NINGUNA = _hecho("expulsiones", hecho="sin_referencia")
H_AMARILLAS = _hecho(
    "amarillas_por_falta", hecho="de_amarillas", referencia="contraste",
    contraste="A-amarillas_por_falta-principal", cotejo="010", clave_del_cotejo="saldo_amarillas",
)  # fmt: skip
HECHOS = [H_CELDA, H_NINGUNA, H_CONTRASTE, H_AMARILLAS]


def _celdas(**de_la_suya) -> pd.DataFrame:
    suya = {"puesto": 3, "ya_visto": "1, 18", "por_clubes": True, **de_la_suya}
    return datos.celdas([
        {**datos.celda(CLUB, "ES1", "penaltis", 2015, 2015, 0.004, 0.75), **suya},
        datos.celda(CLUB, "ES1", "penaltis", 2014, 2016, 0.2, 0.1),
        datos.celda(CLUB, "ES1", "expulsiones", 2015, 2015, 0.3, -0.75),
        datos.celda(CLUB, "EN1", "penaltis", 2015, 2015, 0.6, 0.2),
        datos.celda("Otro", "ES1", "penaltis", 2015, 2015, 0.9, 0.3),
    ])  # fmt: skip


def _resultados(**del_suyo) -> pd.DataFrame:
    suyo = {"identificador": "A-expulsiones-principal", "partidos": 2, "efecto": -0.75}
    return datos.contrastes([
        datos.contraste(**{**suyo, **del_suyo}),
        datos.contraste("A-amarillas_por_falta-principal", 2, -0.75, tipo="secundario",
                        clubes=17, optimista=True),
        datos.contraste("A-expulsiones-sin_publico", 2, -0.5, tipo="robustez"),
    ])  # fmt: skip


def _del_007(**cambios) -> pd.DataFrame:
    filas = [
        ("v1", CLAVE, "penaltis_favor", 3, 2), ("v1", CLAVE, "penaltis_contra", 1, 2),
        ("hilo1", CLAVE, "expulsiones_rival", 1, 2), ("hilo1", CLAVE, "expulsiones_propias", 3, 2),
        ("v1", "ES-otro", "penaltis_favor", 9, 9), ("v1", "ES-otro", "penaltis_contra", 9, 9),
    ]  # fmt: skip
    columnas = ["objetivo", "clave", "magnitud", "cifra_nuestra", "partidos"]
    tabla = pd.DataFrame(filas, columns=columnas)
    for (objetivo, magnitud, columna), valor in cambios.get("celdas", {}).items():
        suya = (tabla["objetivo"] == objetivo) & (tabla["magnitud"] == magnitud)
        tabla.loc[suya & (tabla["clave"] == CLAVE), columna] = valor
    return tabla


def _del_010() -> pd.DataFrame:
    filas = [
        ("saldo_expulsiones", CLAVE, 1, 3, 2), ("saldo_amarillas", CLAVE, 1, 3, 2),
        ("saldo_expulsiones", "ES-otro", 9, 9, 9),
    ]  # fmt: skip
    return pd.DataFrame(filas, columns=["medida", "clave", "del_rival", "propias", "partidos"])


def _tablas(**cambios) -> escalera.Tablas:
    medidas = ("penaltis", "expulsiones", "amarillas_por_falta")
    campos = {
        "partidos": datos.partidos(), "recuentos": datos.recuentos(),
        "saldos": {medida: datos.saldos(medida) for medida in medidas},
        "con_tiros": {medida: datos.saldos(medida) for medida in medidas[:2]},
        "celdas": _celdas(), "resultados": _resultados(), "del_007": _del_007(),
        "del_010": _del_010(),
    }  # fmt: skip
    return escalera.Tablas(**{**campos, **cambios})


def _calcular(hechos=None, **cambios) -> pd.DataFrame:
    return escalera.calcular(hechos or HECHOS, _tablas(**cambios), "X", CLAVE, CLUB)


def test_una_fila_por_hecho_en_su_orden():
    tabla = _calcular()
    assert list(tabla.columns) == escalera.ESCALERA
    assert tabla["hecho"].tolist() == [hecho.hecho for hecho in HECHOS]
    assert tabla["partidos"].tolist() == [2, 2, 2, 2]
    assert tabla["partidos_del_cotejo"].tolist() == [2, 2, 2, 2]
    assert tabla["saldo"].tolist() == [2, -2, -2, -2]
    assert tabla["referencia"].tolist() == ["celda", "ninguna", "contraste", "contraste"]
    sin_referencia = tabla[tabla["hecho"] == "sin_referencia"].iloc[0]
    assert all(pd.isna(sin_referencia[columna]) for columna in escalera.COPIADAS)
    assert pd.isna(sin_referencia["contraste"])


def test_las_columnas_son_las_del_plan():
    plan = (CARPETA.parents[1] / "docs" / "planes" / "plan-06c.md").read_text(encoding="utf-8")
    lista = ", ".join(f"`{columna}`" for columna in escalera.ESCALERA)
    assert f"{lista}, `fecha` y `commit`." in plan


def test_con_tiros_usa_su_tabla_y_sus_partidos():
    variante = datos.saldos("penaltis")
    solo_p1 = variante[variante["id_partido"] == "p1"]
    tiros = escalera.con_tiros(H_CELDA, datos.partidos(), solo_p1, "X")
    assert tiros["partidos_con_tiros"] == 1
    assert tiros["efecto_con_tiros"] == pytest.approx(1.6)
    tabla = _calcular(con_tiros={"penaltis": solo_p1})
    assert tabla["partidos_con_tiros"].tolist()[0] == 1
    assert tabla["efecto_con_tiros"].tolist()[0] == pytest.approx(1.6)
    assert tabla["partidos_con_tiros"].isna().tolist() == [False, True, True, True]


def test_copia_la_celda_del_barrido():
    fila = _calcular().iloc[0]
    esperado = {
        "comparables": 104, "clubes": 17, "banda": 0.5, "puesto": 3, "estadistico": 2.5,
        "p_decide": 0.004, "por_clubes": True, "minimo": 0.0001, "podia_destacar": True, "m": 5,
        "veredicto": "no se destaca", "ya_visto": "1, 18",
    }  # fmt: skip
    assert {columna: fila[columna] for columna in esperado} == esperado
    assert fila["p_corregida"] == pytest.approx(0.02)
    assert set(escalera.COPIADAS) == {*esperado, "p_corregida"}


@pytest.mark.parametrize(
    "celdas",
    [
        _celdas().iloc[1:],
        pd.concat([_celdas(), _celdas().iloc[[0]]], ignore_index=True),
        _celdas(partidos=3),
        datos.celdas([datos.celda(CLUB, "ES1", "penaltis", 2015, 2015, 0.004, 0.7501)]),
    ],
    ids=["sin fila", "dos filas", "otros partidos", "otro efecto"],
)
def test_se_detiene_si_la_celda_no_es_la_suya(celdas):
    with pytest.raises(escalera.NoCuadra):
        _calcular([H_CELDA], celdas=celdas)


def test_copia_el_contraste():
    tabla = _calcular()
    fila = tabla[tabla["hecho"] == "con_contraste"].iloc[0]
    esperado = {
        "contraste": "A-expulsiones-principal", "comparables": 110, "clubes": 18, "banda": 0.5,
        "puesto": 2, "estadistico": 1.75, "p_decide": 0.0698, "por_clubes": False,
        "p_corregida": 0.3492, "veredicto": "no se rechaza",
    }  # fmt: skip
    assert {columna: fila[columna] for columna in esperado} == esperado
    assert all(pd.isna(fila[una]) for una in ("minimo", "podia_destacar", "m", "ya_visto"))
    de_amarillas = tabla[tabla["hecho"] == "de_amarillas"].iloc[0]
    assert de_amarillas["por_clubes"] is True and de_amarillas["clubes"] == 17


@pytest.mark.parametrize(
    "resultados",
    [_resultados().iloc[1:], _resultados(partidos=3), _resultados(efecto=-0.7501)],
    ids=["sin fila", "otros partidos", "otro efecto"],
)
def test_se_detiene_si_el_contraste_no_es_el_suyo(resultados):
    with pytest.raises(escalera.NoCuadra):
        _calcular([H_CONTRASTE], resultados=resultados)


def test_se_detiene_si_lo_publicado_no_trae_un_efecto_que_comparar():
    with pytest.raises(escalera.NoCuadra):
        _calcular([H_CELDA], celdas=_celdas(efecto=float("nan")))
    with pytest.raises(escalera.NoCuadra):
        _calcular([H_CONTRASTE], resultados=_resultados(efecto="nan"))


def test_del_cotejo_solo_lee_las_filas_del_club():
    tablas = _tablas()
    de_otro = {
        "del_007": tablas.del_007.assign(clave="ES-tercero", cifra_nuestra=77, partidos=7),
        "del_010": tablas.del_010.assign(clave="ES-tercero", del_rival=77, propias=77, partidos=7),
    }
    con_otro = _tablas(**{
        nombre: pd.concat([otra, getattr(tablas, nombre)], ignore_index=True)
        for nombre, otra in de_otro.items()
    })  # fmt: skip
    al_reves = {"favor": 1, "contra": 3, "partidos": 2}
    assert escalera.del_cotejo(H_CELDA, con_otro, CLAVE) == {"favor": 3, "contra": 1, "partidos": 2}
    assert escalera.del_cotejo(H_NINGUNA, con_otro, CLAVE) == al_reves
    assert escalera.del_cotejo(H_CONTRASTE, con_otro, CLAVE) == al_reves
    assert escalera.del_cotejo(H_AMARILLAS, con_otro, CLAVE) == al_reves


def test_del_cotejo_dice_los_dos_lados_y_los_partidos():
    tablas = _tablas()
    al_reves = {"favor": 1, "contra": 3, "partidos": 2}
    assert escalera.del_cotejo(H_CELDA, tablas, CLAVE) == {"favor": 3, "contra": 1, "partidos": 2}
    assert escalera.del_cotejo(H_NINGUNA, tablas, CLAVE) == al_reves
    assert escalera.del_cotejo(H_AMARILLAS, tablas, CLAVE) == al_reves


def test_la_ventana_tiene_que_ser_la_del_cotejo():
    celdas = {("v1", "penaltis_favor", "partidos"): 3, ("v1", "penaltis_contra", "partidos"): 3}
    with pytest.raises(escalera.NoCuadra):
        _calcular([H_CELDA], del_007=_del_007(celdas=celdas))


def test_el_bruto_es_el_del_cotejo():
    de_mas = {("v1", "penaltis_favor", "cifra_nuestra"): 4}
    with pytest.raises(escalera.NoCuadra):
        _calcular([H_CELDA], del_007=_del_007(celdas=de_mas))
    de_menos = {("hilo1", "expulsiones_propias", "cifra_nuestra"): 2}
    with pytest.raises(escalera.NoCuadra):
        _calcular([H_NINGUNA], del_007=_del_007(celdas=de_menos))


def test_con_menos_partidos_en_el_modelo_no_se_compara_con_el_cotejo():
    saldos = datos.saldos("expulsiones")
    sin_p2 = {"expulsiones": saldos[saldos["id_partido"] != "p2"]}
    fila = _calcular([H_NINGUNA], saldos=sin_p2, con_tiros=sin_p2).iloc[0]
    assert (fila["partidos_de_la_ventana"], fila["partidos_del_cotejo"]) == (2, 2)
    assert fila["partidos"] == 1
    assert (fila["favor"], fila["contra"]) == (0, 2)


@pytest.mark.parametrize(
    "del_007",
    [
        _del_007().iloc[1:],
        _del_007(celdas={("v1", "penaltis_favor", "cifra_nuestra"): None}),
        _del_007(celdas={("v1", "penaltis_contra", "partidos"): 3}),
    ],
    ids=["sin fila", "sin cifra", "partidos distintos en cada lado"],
)
def test_se_detiene_si_el_cotejo_no_trae_la_cifra(del_007):
    with pytest.raises(escalera.NoCuadra):
        _calcular([H_CELDA], del_007=del_007)


def test_un_hecho_de_amarillas_no_sale_del_007():
    with pytest.raises(escalera.NoCuadra):
        escalera.del_cotejo(_hecho("amarillas_por_falta"), _tablas(), CLAVE)
