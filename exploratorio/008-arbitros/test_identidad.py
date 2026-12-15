"""Cobertura e identidades, a ciegas (plan 5, tarea 5, precisiones 1 y 16)."""

import identidad
import pandas as pd
import pytest
from identidad import candidatos, cobertura, por_tamano, recuento_de_candidatos

from arbitraje.agregados import exigir_agregado


def _de_un_arbitro(arbitro, desde, cuantos, *, liga="ES1", estado="jugado", cada="7D"):
    """`cuantos` partidos de un árbitro, uno cada `cada`, desde la fecha `desde`."""
    fechas = pd.date_range(desde, periods=cuantos, freq=cada)
    temporada = fechas.year - (fechas.month < 7)
    return pd.DataFrame({"liga": liga, "temporada": temporada, "fecha": fechas.strftime("%Y-%m-%d"),
                         "estado": estado, "arbitro": arbitro})


def _partidos(*partes):
    return pd.concat(partes, ignore_index=True)


A1, A2, A3 = "A-0000000001", "A-0000000002", "A-0000000003"


def test_dos_claves_que_se_relevan_y_nunca_coinciden_son_candidatas():
    # A1 dirige 30 semanas de 2015; A2 empieza dos semanas después y sigue 30 semanas.
    partidos = _partidos(_de_un_arbitro(A1, "2015-01-05", 30), _de_un_arbitro(A2, "2015-08-17", 30))
    tabla = candidatos(partidos, "ES1")
    assert tabla.values.tolist() == [[A1, A2, "semanas_disjuntas"]]


def test_dos_arbitros_que_coinciden_una_semana_no_lo_son():
    partidos = _partidos(_de_un_arbitro(A1, "2015-01-05", 30), _de_un_arbitro(A2, "2015-07-27", 30))
    assert candidatos(partidos, "ES1").empty


def test_dos_carreras_separadas_mas_de_un_ano_no_son_candidatas():
    partidos = _partidos(_de_un_arbitro(A1, "2010-01-04", 30), _de_un_arbitro(A2, "2012-01-02", 30))
    assert candidatos(partidos, "ES1").empty


def test_dos_carreras_que_se_solapan_sin_coincidir_son_candidatas():
    # Uno dirige en semanas pares y el otro en impares, durante el mismo año.
    partidos = _partidos(
        _de_un_arbitro(A1, "2015-01-05", 25, cada="14D"),
        _de_un_arbitro(A2, "2015-01-12", 25, cada="14D"),
    )
    assert candidatos(partidos, "ES1").values.tolist() == [[A1, A2, "semanas_disjuntas"]]


def test_un_arbitro_con_pocos_partidos_es_candidato():
    partidos = _partidos(
        _de_un_arbitro(A1, "2015-01-05", 40, cada="3D"),
        _de_un_arbitro(A2, "2015-01-05", 40, cada="3D"),
        _de_un_arbitro(A3, "2015-01-05", 19, cada="3D"),
    )
    tabla = candidatos(partidos, "ES1")
    assert tabla.values.tolist() == [[A3, "", "pocos_partidos"]]


def test_no_cuentan_otra_liga_los_no_jugados_ni_sin_arbitro():
    partidos = _partidos(
        _de_un_arbitro(A1, "2015-01-05", 40, cada="3D"),
        _de_un_arbitro(A2, "2015-01-05", 40, cada="3D", liga="IT1"),
        _de_un_arbitro(A1, "2015-06-01", 5, cada="3D", estado="despachos"),
        _de_un_arbitro(None, "2015-01-05", 30),
    )
    assert candidatos(partidos, "ES1").empty


def test_la_premier_empieza_en_2009():
    # Antes de 2009/10 el árbitro de la Premier no entra: A3 no es candidato por pocos partidos.
    partidos = _partidos(
        _de_un_arbitro(A1, "2009-08-15", 40, cada="3D", liga="EN1"),
        _de_un_arbitro(A3, "2008-08-15", 5, liga="EN1"),
    )
    assert candidatos(partidos, "EN1").empty


def test_recuento_de_candidatos():
    partidos = _partidos(
        _de_un_arbitro(A1, "2015-01-05", 30), _de_un_arbitro(A2, "2015-08-17", 30),
        _de_un_arbitro(A3, "2015-01-05", 3, liga="IT1"),
    )
    tabla = recuento_de_candidatos(partidos)
    assert tabla.values.tolist() == [["ES1", 0, 1], ["IT1", 1, 0]]
    exigir_agregado(tabla)


def _saldos(liga, temporada, arbitros, partidos_por_arbitro):
    filas = []
    for arbitro in arbitros:
        for k in range(partidos_por_arbitro):
            i = f"{liga}{temporada}{arbitro}{k}"
            comun = {"id_partido": i, "liga": liga, "temporada": temporada, "fecha": "2015-09-01",
                     "arbitro": arbitro, "esperado_propio": 0.5, "esperado_rival": 0.5,
                     "varianza": 1.0}
            filas.append({**comun, "equipo": "E-0000000001", "rival": "E-0000000002", "anomalia": 0.1})
            filas.append({**comun, "equipo": "E-0000000002", "rival": "E-0000000001", "anomalia": -0.1})
    return pd.DataFrame(filas)


def test_cobertura():
    saldos = pd.concat([
        _saldos("ES1", 2015, [A1, A2], 6),
        _saldos("ES1", 2015, [None], 3),
        _saldos("EN1", 2008, [A1], 4),
        _saldos("EN1", 2009, [A1], 4),
    ], ignore_index=True)
    tabla = cobertura({"penaltis": saldos}, {("ES1", A2): A1})
    assert list(tabla.columns) == [
        "liga", "temporada", "medida", "partidos", "con_arbitro", "sin_arbitro", "arbitros",
    ]
    assert tabla.values.tolist() == [
        ["EN1", 2009, "penaltis", 4, 4, 0, 1],
        ["ES1", 2015, "penaltis", 15, 12, 3, 1],
    ]
    exigir_agregado(tabla)


def test_por_tamano():
    filas = pd.concat([_saldos("ES1", 2015, [A1], 12), _saldos("ES1", 2015, [A2], 5)])
    tabla = por_tamano({"penaltis": filas})
    assert list(tabla.columns) == [
        "liga", "medida", "parejas_5", "parejas_10", "parejas_15", "parejas_25",
        "partidos_en_parejas_10",
    ]
    assert tabla.values.tolist() == [["ES1", "penaltis", 4, 2, 0, 0, 24]]
    exigir_agregado(tabla)


def test_las_tablas_no_llevan_codigos():
    partidos = _partidos(_de_un_arbitro(A1, "2015-01-05", 30), _de_un_arbitro(A2, "2015-08-17", 30))
    with pytest.raises(Exception, match="códigos"):
        exigir_agregado(candidatos(partidos, "ES1"))
    exigir_agregado(recuento_de_candidatos(partidos))


def test_la_orden_lista_no_imprime_ninguna_clave(tmp_path, capsys, monkeypatch):
    (tmp_path / "consolidado").mkdir()
    partidos = _partidos(
        _de_un_arbitro("ES-ana-uno", "2015-01-05", 30),
        _de_un_arbitro("ES-ana-dos", "2015-08-17", 30),
        _de_un_arbitro("ES-otro", "2015-01-05", 120, cada="3D"),
    )
    partidos.to_parquet(tmp_path / "consolidado" / "partidos.parquet", index=False)
    equivalencias = tmp_path / "arbitros.csv"
    equivalencias.write_text(
        "clave,liga,fuente,nombre\nES-ana-uno,ES1,f,Ana Uno\nES-ana-dos,ES1,f,Ana Dos\n"
        "ES-otro,ES1,f,Otro Señor\n", encoding="utf-8",
    )
    destino = tmp_path / "fuera" / "arbitros_candidatos.csv"
    monkeypatch.setattr(identidad, "INTERMEDIO", tmp_path)
    monkeypatch.setattr(identidad, "EQUIVALENCIAS", equivalencias)
    monkeypatch.setattr(identidad, "CANDIDATOS", destino)
    assert identidad.main(["lista"]) == 0
    salida = capsys.readouterr()
    assert "ES-" not in salida.out + salida.err and "Ana" not in salida.out + salida.err
    assert salida.out.split()[0] == "1"
    lista = pd.read_csv(destino, keep_default_na=False)
    assert list(lista.columns) == [
        "liga", "clave_1", "nombre_1", "clave_2", "nombre_2", "parecido", "motivo", "primer_partido",
        "ultimo_partido", "partidos", "parecidos",
    ]
    fila = lista.iloc[0]
    assert (fila["clave_1"], fila["clave_2"], fila["motivo"]) == ("ES-ana-dos", "ES-ana-uno", "semanas_disjuntas")
    assert fila["parecidos"].split(";")[0].strip() == "Ana Uno"


def test_huecos_son_las_temporadas_con_mas_del_dos_por_ciento_sin_arbitro():
    from identidad import huecos

    tabla = pd.DataFrame([
        ("ES1", 2005, "penaltis", 100, 98, 2, 10),        # 2 %: no entra
        ("ES1", 2006, "penaltis", 100, 97, 3, 10),        # 3 %: entra
        ("DE1", 2001, "expulsiones", 100, 0, 100, 0),     # todo: entra
        ("DE1", 2001, "penaltis", 100, 100, 0, 10),       # la misma temporada, otra medida
        ("DE1", 2000, "expulsiones", 100, 50, 50, 5),
    ], columns=["liga", "temporada", "medida", "partidos", "con_arbitro", "sin_arbitro", "arbitros"])
    assert huecos(tabla) == (("ES1", 2006), ("DE1", 2000), ("DE1", 2001))
    assert huecos(tabla.iloc[:1]) == ()


def test_la_lista_pone_primero_los_nombres_mas_parecidos():
    partidos = _partidos(
        _de_un_arbitro("ES-a", "2015-01-05", 30),
        _de_un_arbitro("ES-b", "2015-08-17", 30),
        _de_un_arbitro("ES-c", "2015-01-05", 30),
        _de_un_arbitro("ES-d", "2015-08-17", 30),
        _de_un_arbitro("ES-otro", "2015-01-08", 120, cada="3D"),
    )
    equivalencias = pd.DataFrame({
        "clave": ["ES-a", "ES-b", "ES-c", "ES-d", "ES-otro"], "liga": "ES1", "fuente": "f",
        "nombre": ["Pedro Martínez", "Luisa Gómez", "Ana Ruiz", "Ana Ruíz", "Otro Señor"],
    })
    tabla = identidad.lista(partidos, equivalencias)
    primera = tabla.iloc[0]
    assert {primera["nombre_1"], primera["nombre_2"]} == {"Ana Ruiz", "Ana Ruíz"}
    assert tabla["parecido"].is_monotonic_decreasing
    assert 0 < tabla["parecido"].min() and tabla["parecido"].max() <= 1


def test_un_error_de_la_lista_solo_dice_su_nombre(capsys, monkeypatch):
    def falla(*_a, **_k):
        raise KeyError("ES-ana-uno")

    monkeypatch.setattr(identidad, "_lista", falla)
    assert identidad.main(["lista"]) == 1
    salida = capsys.readouterr()
    assert "ES-ana-uno" not in salida.out + salida.err and "KeyError" in salida.err


# --- Las marcas de Luis a `fusiones.csv` (puerta 2, decisión D3) ---------------------------------

SAL_PRUEBA = "sal-de-prueba"


def _equivalencias():
    return pd.DataFrame({
        "clave": ["ES-ana-gil", "ES-ana-gil", "ES-bea-ruiz", "ES-carla-paz", "EN-dan-roe"],
        "liga": ["ES1", "ES1", "ES1", "ES1", "EN1"],
        "fuente": ["f1", "f2", "f1", "f1", "f1"],
        "nombre": ["Ana Gil", "A. Gil", "Bea Ruiz", "Carla Paz", "Dan Roe"],
    })


def _marcada(*filas):
    columnas = [*identidad.COLUMNAS_LISTA, identidad.MARCA]
    base = dict.fromkeys(columnas, "")
    return pd.DataFrame([{**base, **fila} for fila in filas], columns=columnas)


def _codigo(clave):
    from arbitraje import ciego
    return ciego.codigo(clave, "arbitro", SAL_PRUEBA)


def test_sin_marcas_no_hay_fusiones():
    marcada = _marcada({"liga": "ES1", "clave_1": "ES-ana-gil", "clave_2": "ES-bea-ruiz",
                        "motivo": "semanas_disjuntas", "partidos": "12 / 300"})
    tabla = identidad.fusiones_de_la_lista(marcada, _equivalencias(), SAL_PRUEBA)
    assert tabla.empty
    assert tuple(tabla.columns) == ("liga", "codigo", "codigo_al_que_se_une", "motivo")


def test_una_pareja_marcada_une_la_de_menos_partidos_a_la_de_mas():
    marcada = _marcada({"liga": "ES1", "clave_1": "ES-ana-gil", "clave_2": "ES-bea-ruiz",
                        "motivo": "semanas_disjuntas", "partidos": "300 / 12", identidad.MARCA: "sí"})
    tabla = identidad.fusiones_de_la_lista(marcada, _equivalencias(), SAL_PRUEBA)
    assert tabla[["liga", "codigo", "codigo_al_que_se_une"]].values.tolist() == [
        ["ES1", _codigo("ES-bea-ruiz"), _codigo("ES-ana-gil")]]
    assert "semanas_disjuntas" in tabla["motivo"].iloc[0]
    # Ni claves ni nombres en lo que va a git.
    texto = tabla.to_csv(index=False)
    for prohibido in ("ES-ana-gil", "ES-bea-ruiz", "Ana Gil", "A. Gil", "Bea Ruiz"):
        assert prohibido not in texto


def test_con_los_mismos_partidos_se_une_la_primera_a_la_segunda():
    marcada = _marcada({"liga": "ES1", "clave_1": "ES-ana-gil", "clave_2": "ES-bea-ruiz",
                        "motivo": "semanas_disjuntas", "partidos": "40 / 40", identidad.MARCA: "Sí"})
    tabla = identidad.fusiones_de_la_lista(marcada, _equivalencias(), SAL_PRUEBA)
    assert tabla[["codigo", "codigo_al_que_se_une"]].values.tolist() == [
        [_codigo("ES-ana-gil"), _codigo("ES-bea-ruiz")]]


@pytest.mark.parametrize("destino", ["A. Gil", "ana gil", "ES-ana-gil"])
def test_pocos_partidos_se_une_al_nombre_o_a_la_clave_que_escribe_luis(destino):
    marcada = _marcada({"liga": "ES1", "clave_1": "ES-carla-paz", "motivo": "pocos_partidos",
                        "partidos": "3", identidad.MARCA: destino})
    tabla = identidad.fusiones_de_la_lista(marcada, _equivalencias(), SAL_PRUEBA)
    assert tabla[["codigo", "codigo_al_que_se_une"]].values.tolist() == [
        [_codigo("ES-carla-paz"), _codigo("ES-ana-gil")]]


@pytest.mark.parametrize("fila", [
    # Una pareja con algo que no es «sí».
    {"liga": "ES1", "clave_1": "ES-ana-gil", "clave_2": "ES-bea-ruiz", "motivo": "semanas_disjuntas",
     "partidos": "1 / 2", identidad.MARCA: "quizá"},
    # Un nombre que no está en su liga (está en otra).
    {"liga": "ES1", "clave_1": "ES-carla-paz", "motivo": "pocos_partidos", "partidos": "3",
     identidad.MARCA: "Dan Roe"},
    # Unirse a sí mismo.
    {"liga": "ES1", "clave_1": "ES-carla-paz", "motivo": "pocos_partidos", "partidos": "3",
     identidad.MARCA: "Carla Paz"},
])
def test_una_marca_que_no_se_entiende_detiene_y_dice_solo_la_linea(fila):
    marcada = _marcada(fila)
    with pytest.raises(identidad.MarcaInvalida) as error:
        identidad.fusiones_de_la_lista(marcada, _equivalencias(), SAL_PRUEBA)
    mensaje = str(error.value)
    assert "línea 2" in mensaje
    for prohibido in ("ana", "bea", "carla", "dan", "gil", "paz", "quizá"):
        assert prohibido not in mensaje.lower()


def test_un_nombre_que_comparten_dos_claves_detiene():
    equivalencias = pd.concat([_equivalencias(), pd.DataFrame({
        "clave": ["ES-ana-gil-2"], "liga": ["ES1"], "fuente": ["f1"], "nombre": ["Ana Gil"]})])
    marcada = _marcada({"liga": "ES1", "clave_1": "ES-carla-paz", "motivo": "pocos_partidos",
                        "partidos": "3", identidad.MARCA: "Ana Gil"})
    with pytest.raises(identidad.MarcaInvalida, match="línea 2"):
        identidad.fusiones_de_la_lista(marcada, equivalencias, SAL_PRUEBA)


def test_dos_uniones_de_la_misma_clave_o_encadenadas_detienen():
    pareja = {"liga": "ES1", "clave_1": "ES-ana-gil", "clave_2": "ES-bea-ruiz",
              "motivo": "semanas_disjuntas", "partidos": "300 / 12", identidad.MARCA: "sí"}
    # bea se une a ana y, además, ana a carla: cadena.
    cadena = {"liga": "ES1", "clave_1": "ES-ana-gil", "motivo": "pocos_partidos", "partidos": "300",
              identidad.MARCA: "Carla Paz"}
    with pytest.raises(identidad.MarcaInvalida, match="encadena"):
        identidad.fusiones_de_la_lista(_marcada(pareja, cadena), _equivalencias(), SAL_PRUEBA)
    otra = {"liga": "ES1", "clave_1": "ES-bea-ruiz", "motivo": "pocos_partidos", "partidos": "12",
            identidad.MARCA: "Carla Paz"}
    with pytest.raises(identidad.MarcaInvalida, match="línea 3"):
        identidad.fusiones_de_la_lista(_marcada(pareja, otra), _equivalencias(), SAL_PRUEBA)


def test_lo_que_escribe_lo_lee_cargar_fusiones(tmp_path):
    import metodo

    marcada = _marcada({"liga": "ES1", "clave_1": "ES-ana-gil", "clave_2": "ES-bea-ruiz",
                        "motivo": "semanas_disjuntas", "partidos": "300 / 12", identidad.MARCA: "sí"})
    ruta = tmp_path / "fusiones.csv"
    identidad.fusiones_de_la_lista(marcada, _equivalencias(), SAL_PRUEBA).to_csv(
        ruta, index=False, lineterminator="\n")
    assert metodo.cargar_fusiones(ruta) == {("ES1", _codigo("ES-bea-ruiz")): _codigo("ES-ana-gil")}
