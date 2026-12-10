"""Las correcciones a mano llevan documento, no dejan partidos a medias y no llevan nombres."""

import csv

import pytest

from arbitraje.correcciones import (
    COLUMNAS,
    COLUMNAS_DESPACHOS,
    CORRECCIONES,
    DESPACHOS,
    CorreccionInvalida,
    cargar,
    cargar_despachos,
    partidos_completados,
    resueltos_en_despachos,
    validar,
    validar_despachos,
)
from arbitraje.equipos import cargar_equivalencias


def _fila(**cambios):
    fila = {
        "fuente": "sportmonks",
        "id_partido_fuente": "100",
        "lado": "local",
        "medida": "goles_penalti",
        "valor": "1",
        "motivo": "falta en la fuente",
        "documento": "https://example.org/acta/100",
        "fecha_consulta": "2026-12-09",
        "nota": "",
    }
    return {**fila, **cambios}


def _partido(identificador="100", **cambios):
    return [
        _fila(id_partido_fuente=identificador, lado=lado, medida=medida, valor="0", **cambios)
        for lado in ("local", "visitante")
        for medida in ("goles_penalti", "penaltis_fallados")
    ]


def test_un_partido_completo_vale():
    validar(_partido() + _partido("101"))


@pytest.mark.parametrize(
    ("cambios", "mensaje"),
    [
        ({"lado": "arriba"}, "lado"),
        ({"medida": "goles"}, "medida"),
        ({"valor": "-1"}, "valor"),
        ({"valor": "uno"}, "valor"),
        ({"motivo": "porque sí"}, "motivo"),
        ({"documento": "lo vi en la tele"}, "documento"),
        ({"documento": ""}, "documento"),
        ({"fecha_consulta": "9 de diciembre"}, "fecha"),
        ({"fuente": "fuente_que_no_existe"}, "fuente"),
        ({"id_partido_fuente": ""}, "identificador"),
    ],
)
def test_una_fila_mal_formada_no_vale(cambios, mensaje):
    filas = _partido()
    filas[0] = {**filas[0], **cambios}
    with pytest.raises(CorreccionInvalida, match=mensaje):
        validar(filas)


def test_una_fila_repetida_no_vale():
    with pytest.raises(CorreccionInvalida, match="repetida"):
        validar(_partido() + [_fila(valor="0")])


def test_un_partido_que_faltaba_lleva_los_cuatro_datos_de_penaltis():
    with pytest.raises(CorreccionInvalida, match="incompleto"):
        validar(_partido()[:3])


@pytest.mark.parametrize(
    "filas",
    [
        _partido() + [_fila(id_partido_fuente="200", motivo="discrepancia entre fuentes")],
        _partido() + [_fila(medida="rojas")],
        _partido() + [_fila(medida="segundas_amarillas")],
        _partido(fuente="football_data"),
    ],
)
def test_una_correccion_que_ningun_adaptador_aplica_no_vale(filas):
    with pytest.raises(CorreccionInvalida, match="ningún adaptador"):
        validar(filas)


def test_el_fichero_del_repositorio_es_valido_y_no_lleva_nombres():
    with CORRECCIONES.open(encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        assert tuple(lector.fieldnames) == COLUMNAS
        filas = list(lector)
    assert filas == cargar()
    equivalencias = cargar_equivalencias()
    nombres = {n.lower() for n in equivalencias["nombre"]} | {c.lower() for c in equivalencias["clave"]}
    for fila in filas:
        texto = " ".join(v for k, v in fila.items() if k != "documento").lower()
        assert not any(n in texto for n in nombres), fila["id_partido_fuente"]


def test_partidos_completados_de_una_fuente():
    filas = _partido("100") + [_fila(id_partido_fuente="200", motivo="discrepancia entre fuentes")]
    assert partidos_completados(filas, "sportmonks") == {"100"}
    assert partidos_completados(filas, "api_football") == set()


def _despacho(**cambios):
    fila = {
        "fuente": "sportmonks",
        "id_partido_fuente": "100",
        "documento": "https://example.org/resolucion/100",
        "fecha_consulta": "2026-12-10",
        "nota": "",
    }
    return {**fila, **cambios}


def test_un_partido_resuelto_en_los_despachos_vale():
    validar_despachos([_despacho(), _despacho(id_partido_fuente="200")])


@pytest.mark.parametrize(
    ("cambios", "mensaje"),
    [
        ({"fuente": "fuente_que_no_existe"}, "fuente"),
        ({"fuente": "football_data"}, "ningún adaptador"),
        ({"id_partido_fuente": ""}, "identificador"),
        ({"id_partido_fuente": "cien"}, "identificador"),
        ({"documento": "lo vi en la tele"}, "documento"),
        ({"documento": ""}, "documento"),
        ({"fecha_consulta": "10 de diciembre"}, "fecha"),
    ],
)
def test_un_despacho_mal_formado_no_vale(cambios, mensaje):
    with pytest.raises(CorreccionInvalida, match=mensaje):
        validar_despachos([_despacho(**cambios)])


def test_un_despacho_repetido_no_vale():
    with pytest.raises(CorreccionInvalida, match="repetid"):
        validar_despachos([_despacho(), _despacho(nota="otra vez")])


def test_el_fichero_de_despachos_es_valido_y_no_lleva_nombres():
    with DESPACHOS.open(encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        assert tuple(lector.fieldnames) == COLUMNAS_DESPACHOS
        filas = list(lector)
    assert filas == cargar_despachos()
    equivalencias = cargar_equivalencias()
    nombres = {n.lower() for n in equivalencias["nombre"]} | {c.lower() for c in equivalencias["clave"]}
    for fila in filas:
        texto = " ".join(v for k, v in fila.items() if k != "documento").lower()
        assert not any(n in texto for n in nombres), fila["id_partido_fuente"]


def test_resueltos_en_los_despachos_de_una_fuente():
    filas = [_despacho(), _despacho(id_partido_fuente="200")]
    assert resueltos_en_despachos(filas, "sportmonks") == {100, 200}
    assert resueltos_en_despachos(filas, "api_football") == set()
