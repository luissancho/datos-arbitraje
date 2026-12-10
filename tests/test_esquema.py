"""El esquema común: identificadores, calendario esperado y validación de tablas."""

from datetime import date

import pandas as pd
import pytest

from arbitraje.esquema import (
    COLUMNAS_PARTIDOS,
    COLUMNAS_PARTIDOS_EUROPA,
    COLUMNAS_RECUENTOS,
    EsquemaInvalido,
    comprobar_calendario,
    equipos_esperados,
    id_partido,
    id_partido_europeo,
    validar_partidos,
    validar_recuentos,
)


def _partidos(parejas, liga="ES1", temporada=2005):
    filas = [
        {
            "id_partido": id_partido(liga, temporada, local, visitante),
            "liga": liga,
            "temporada": temporada,
            "fecha": date(temporada, 9, 1),
            "local": local,
            "visitante": visitante,
            "goles_local": 1,
            "goles_visitante": 0,
            "estado": "jugado",
            "arbitro": None,
            "fuente": "prueba",
        }
        for local, visitante in parejas
    ]
    return pd.DataFrame(filas, columns=list(COLUMNAS_PARTIDOS))


def _recuentos(filas):
    return pd.DataFrame(filas, columns=list(COLUMNAS_RECUENTOS))


EQUIPOS = ["ES-alfa", "ES-beta", "ES-gamma", "ES-delta"]
TODAS = [(a, b) for a in EQUIPOS for b in EQUIPOS if a != b]


def test_id_partido():
    assert id_partido("ES1", 2005, "ES-alfa", "ES-beta") == "ES1-2005-ES-alfa-ES-beta"


def test_equipos_esperados():
    assert equipos_esperados("IT1", 2003) == 18 and equipos_esperados("IT1", 2004) == 20
    assert equipos_esperados("FR1", 2001) == 18 and equipos_esperados("FR1", 2002) == 20
    assert equipos_esperados("FR1", 2022) == 20 and equipos_esperados("FR1", 2023) == 18
    assert equipos_esperados("DE1", 2010) == 18
    assert equipos_esperados("ES1", 2000) == 20 and equipos_esperados("EN1", 2025) == 20
    assert equipos_esperados("ES1", 1995) is None


def test_partidos_validos_pasan():
    validar_partidos(_partidos(TODAS))


def test_partido_repetido_falla():
    with pytest.raises(EsquemaInvalido):
        validar_partidos(_partidos([("ES-alfa", "ES-beta"), ("ES-alfa", "ES-beta")]))


def test_liga_o_estado_desconocidos_fallan():
    malo = _partidos([("ES-alfa", "ES-beta")])
    malo["estado"] = "aplazado"
    with pytest.raises(EsquemaInvalido):
        validar_partidos(malo)
    with pytest.raises(EsquemaInvalido):
        validar_partidos(_partidos([("ES-alfa", "ES-beta")], liga="PT1"))


def test_columnas_distintas_fallan():
    with pytest.raises(EsquemaInvalido):
        validar_partidos(_partidos(TODAS).drop(columns=["arbitro"]))


def test_recuentos_validos_pasan():
    validar_recuentos(_recuentos([("p1", "ES-alfa", "expulsiones", 0, "prueba")]))


def test_medida_desconocida_falla():
    with pytest.raises(EsquemaInvalido):
        validar_recuentos(_recuentos([("p1", "ES-alfa", "corners", 3, "prueba")]))


def test_valor_nulo_falla():
    with pytest.raises(EsquemaInvalido):
        validar_recuentos(_recuentos([("p1", "ES-alfa", "expulsiones", None, "prueba")]))


def test_valor_negativo_falla():
    with pytest.raises(EsquemaInvalido):
        validar_recuentos(_recuentos([("p1", "ES-alfa", "expulsiones", -1, "prueba")]))


def test_recuento_repetido_falla():
    fila = ("p1", "ES-alfa", "expulsiones", 1, "prueba")
    with pytest.raises(EsquemaInvalido):
        validar_recuentos(_recuentos([fila, fila]))


def test_calendario_completo_e_incompleto():
    juntos = pd.concat([_partidos(TODAS, temporada=1994), _partidos(TODAS[:-1], temporada=1995)])
    cal = comprobar_calendario(juntos)
    assert list(cal["temporada"]) == [1994, 1995]
    assert list(cal["equipos"]) == [4, 4]
    assert list(cal["partidos"]) == [12, 11]
    assert bool(cal.loc[0, "completo"]) is True
    assert bool(cal.loc[1, "completo"]) is False


def test_calendario_con_menos_equipos_de_los_documentados_no_es_completo():
    cal = comprobar_calendario(_partidos(TODAS, temporada=2005))
    assert int(cal.loc[0, "esperados"]) == 380
    assert bool(cal.loc[0, "completo"]) is False


def test_calendario_no_lleva_nombres():
    cal = comprobar_calendario(_partidos(TODAS, temporada=1994))
    assert list(cal.columns) == ["liga", "temporada", "equipos", "partidos", "esperados", "completo"]


def test_una_medida_de_cotejo_vale_en_los_recuentos():
    from arbitraje.esquema import MEDIDAS, MEDIDAS_DE_COTEJO

    assert "goles_penalti" in MEDIDAS_DE_COTEJO and "goles_penalti" not in MEDIDAS
    validar_recuentos(
        pd.DataFrame([("p", "a", "goles_penalti", 1, "f")], columns=list(COLUMNAS_RECUENTOS))
    )


def test_los_partidos_europeos_llevan_fase_y_campo_neutral():
    identificador = id_partido_europeo("UCL", 2020, "grupos", "ES-alfa", "sm-21")
    assert identificador == "UCL-2020-grupos-ES-alfa-sm-21"
    fila = {
        "id_partido": identificador, "liga": "UCL", "temporada": 2020, "fecha": date(2020, 10, 20),
        "local": "ES-alfa", "visitante": "sm-21", "goles_local": 1, "goles_visitante": 0,
        "estado": "jugado", "arbitro": None, "fuente": "sportmonks", "fase": "grupos", "neutral": False,
    }
    tabla = pd.DataFrame([fila], columns=list(COLUMNAS_PARTIDOS_EUROPA))
    validar_partidos(tabla, europa=True)
    with pytest.raises(EsquemaInvalido):
        validar_partidos(tabla)
    with pytest.raises(EsquemaInvalido):
        validar_partidos(tabla.assign(fase="previa"), europa=True)
    with pytest.raises(EsquemaInvalido):
        validar_partidos(tabla.assign(liga="ES1"), europa=True)
    with pytest.raises(EsquemaInvalido):
        validar_partidos(tabla.assign(neutral=None), europa=True)
