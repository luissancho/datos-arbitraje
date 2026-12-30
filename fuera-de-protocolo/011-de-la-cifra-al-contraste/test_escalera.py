"""Los peldaños del análisis 011, con tablas hechas a mano."""

from datetime import date

import datos_de_prueba_escalera as datos
import escalera
import pandas as pd
import pytest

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


def test_se_detiene_si_el_saldo_no_cuadra():
    saldos = datos.saldos("penaltis")
    saldos.loc[(saldos["id_partido"] == "p1") & (saldos["equipo"] == "X"), "anomalia"] += 0.01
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
