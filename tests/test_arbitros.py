"""Identidad de los árbitros: se casan por los partidos que dirigieron, no por el nombre."""

import pandas as pd

from arbitraje.arbitros import casar_por_partidos, situaciones


def _tabla(filas):
    return pd.DataFrame(filas, columns=["id_partido", "arbitro"])


def test_cada_partido_con_arbitro_en_las_dos_tablas_da_un_voto():
    fuente = _tabla([("p1", "A. Uno"), ("p2", "A. Uno"), ("p3", "B. Dos"), ("p4", "A. Uno"), ("p5", None)])
    referencia = _tabla([("p1", "ES-uno"), ("p2", "ES-uno"), ("p3", "ES-dos"), ("p5", "ES-dos"), ("p9", "ES-uno")])
    votos = casar_por_partidos(fuente, referencia)
    assert list(votos.columns) == ["nombre", "clave", "votos", "partidos"]
    # p4 no está en la referencia y p5 no trae árbitro en la fuente: no votan.
    assert votos.values.tolist() == [["A. Uno", "ES-uno", 2, 3], ["B. Dos", "ES-dos", 1, 1]]


def test_un_nombre_que_la_referencia_reparte_entre_dos_claves_da_dos_filas():
    fuente = _tabla([("p1", "X"), ("p2", "X"), ("p3", "X")])
    referencia = _tabla([("p1", "ES-uno"), ("p2", "ES-uno"), ("p3", "ES-dos")])
    assert casar_por_partidos(fuente, referencia).values.tolist() == [
        ["X", "ES-uno", 2, 3], ["X", "ES-dos", 1, 3]]


def test_situaciones_separa_seguros_escasos_y_repartidos():
    votos = pd.DataFrame(
        [
            ("Seguro", "k1", 19, 20), ("Seguro", "k2", 1, 20),
            ("Escaso", "k3", 4, 4),
            ("Repartido", "k4", 12, 20), ("Repartido", "k5", 8, 20),
        ],
        columns=["nombre", "clave", "votos", "partidos"],
    )
    s = situaciones(votos)
    assert dict(zip(s["nombre"], s["situacion"], strict=True)) == {
        "Seguro": "seguro", "Escaso": "escaso", "Repartido": "repartido"}
    assert dict(zip(s["nombre"], s["clave"], strict=True)) == {
        "Seguro": "k1", "Escaso": "k3", "Repartido": "k4"}


# --- Propuesta de equivalencias ---

from arbitraje.arbitros import clave_nueva, proponer

VACIA = pd.DataFrame(columns=["clave", "liga", "fuente", "nombre"])


def _partidos(arbitro, desde, cuantos):
    return [(f"p{i}", arbitro) for i in range(desde, desde + cuantos)]


def _fila(tabla, nombre):
    filas = tabla[tabla["nombre"] == nombre]
    assert len(filas) == 1, nombre
    return filas.iloc[0]


def test_clave_nueva_sale_del_nombre_sin_acentos_ni_signos():
    assert clave_nueva("José Mª  Sánchez-Martínez", "ES1") == "ES-jose-ma-sanchez-martinez"
    assert clave_nueva("M. Dean", "EN1") == "EN-m-dean"


def test_la_primera_fuente_da_una_clave_a_cada_uno_de_sus_nombres():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 3) + [("p9", None)])}
    nuevas, dudas = proponer(tablas, "ES1", VACIA)
    assert nuevas[["clave", "liga", "fuente", "nombre", "motivo"]].values.tolist() == [
        ["ES-juan-garcia", "ES1", "a", "Juan García", "nombre nuevo"]]
    assert dudas.empty


def test_un_nombre_de_otra_fuente_con_diez_partidos_en_comun_toma_la_clave():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 12)), "b": _tabla(_partidos("J. Garcia", 0, 10))}
    nuevas, dudas = proponer(tablas, "ES1", VACIA)
    fila = _fila(nuevas, "J. Garcia")
    assert (fila["clave"], fila["fuente"], fila["motivo"]) == ("ES-juan-garcia", "b", "seguro")
    assert dudas.empty


def test_con_menos_de_diez_partidos_vale_si_el_voto_es_unanime_en_los_dos_sentidos():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 4)), "b": _tabla(_partidos("J. Garcia", 0, 4))}
    nuevas, dudas = proponer(tablas, "ES1", VACIA)
    fila = _fila(nuevas, "J. Garcia")
    assert (fila["clave"], fila["motivo"]) == ("ES-juan-garcia", "escaso y unánime")
    assert dudas.empty


def test_con_pocos_partidos_y_otro_nombre_en_los_de_esa_clave_queda_por_decidir():
    # La referencia da 4 partidos a García; la fuente b reparte esos 4 entre dos nombres.
    tablas = {
        "a": _tabla(_partidos("Juan García", 0, 4)),
        "b": _tabla(_partidos("J. Garcia", 0, 2) + _partidos("Garcia J", 2, 2)),
    }
    nuevas, dudas = proponer(tablas, "ES1", VACIA)
    assert set(nuevas["nombre"]) == {"Juan García"}
    assert set(dudas["nombre"]) == {"J. Garcia", "Garcia J"}
    assert set(dudas["motivo"]) == {"escaso"} and set(dudas["candidata"]) == {"ES-juan-garcia"}


def test_dos_formas_seguras_de_un_mismo_arbitro_toman_la_misma_clave():
    tablas = {
        "a": _tabla(_partidos("Juan García", 0, 24)),
        "b": _tabla(_partidos("J. Garcia", 0, 12) + _partidos("Garcia J", 12, 12)),
    }
    nuevas, _ = proponer(tablas, "ES1", VACIA)
    assert _fila(nuevas, "J. Garcia")["clave"] == _fila(nuevas, "Garcia J")["clave"] == "ES-juan-garcia"


def test_un_nombre_repartido_entre_dos_claves_queda_por_decidir():
    tablas = {
        "a": _tabla(_partidos("Uno", 0, 12) + _partidos("Dos", 12, 8)),
        "b": _tabla(_partidos("X", 0, 20)),
    }
    nuevas, dudas = proponer(tablas, "ES1", VACIA)
    assert "X" not in set(nuevas["nombre"])
    duda = _fila(dudas, "X")
    assert (duda["motivo"], duda["candidata"], int(duda["votos"])) == ("repartido", "ES-uno", 12)


def test_un_nombre_sin_ningun_partido_en_comun_recibe_clave_propia():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 5)), "b": _tabla(_partidos("Pedro Ruiz", 50, 5))}
    nuevas, dudas = proponer(tablas, "ES1", VACIA)
    fila = _fila(nuevas, "Pedro Ruiz")
    assert (fila["clave"], fila["motivo"]) == ("ES-pedro-ruiz", "nombre nuevo")
    assert dudas.empty


def test_un_nombre_sin_partidos_en_comun_cuya_clave_ya_existe_queda_por_decidir():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 5)), "b": _tabla(_partidos("JUAN GARCIA", 50, 5))}
    nuevas, dudas = proponer(tablas, "ES1", VACIA)
    assert "JUAN GARCIA" not in set(nuevas["nombre"])
    duda = _fila(dudas, "JUAN GARCIA")
    assert (duda["motivo"], duda["candidata"]) == ("clave ya usada", "ES-juan-garcia")


def test_lo_que_ya_esta_en_la_tabla_no_se_vuelve_a_proponer_y_sirve_de_referencia():
    actual = pd.DataFrame(
        [("ES-arbitro-antiguo", "ES1", "a", "Juan García")], columns=["clave", "liga", "fuente", "nombre"])
    tablas = {"a": _tabla(_partidos("Juan García", 0, 12)), "b": _tabla(_partidos("J. Garcia", 0, 12))}
    nuevas, _ = proponer(tablas, "ES1", actual)
    assert nuevas[["clave", "fuente", "nombre"]].values.tolist() == [["ES-arbitro-antiguo", "b", "J. Garcia"]]


def test_una_fuente_sin_ningun_arbitro_en_la_liga_no_propone_nada():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 3)), "b": _tabla([("p0", None), ("p1", None)])}
    nuevas, dudas = proponer(tablas, "ES1", VACIA)
    assert set(nuevas["fuente"]) == {"a"} and dudas.empty


def test_las_filas_nuevas_se_escriben_como_csv_aunque_el_nombre_lleve_coma():
    import csv
    import io

    from arbitraje.arbitros import escribir_filas

    nuevas = pd.DataFrame(
        [("ES-garcia-juan", "ES1", "a", "García, Juan", "nombre nuevo")],
        columns=["clave", "liga", "fuente", "nombre", "motivo"],
    )
    salida = io.StringIO()
    escribir_filas(nuevas, salida)
    assert list(csv.reader(io.StringIO(salida.getvalue()))) == [["ES-garcia-juan", "ES1", "a", "García, Juan"]]


def test_una_fuente_que_no_es_la_principal_y_no_comparte_partidos_no_entra():
    from arbitraje.arbitros import fuentes_utiles

    tablas = {
        "a": _tabla(_partidos("Uno", 0, 5)),
        "b": _tabla(_partidos("Dos", 0, 5)),
        "c": _tabla(_partidos("Tres", 90, 5)),
        "d": _tabla([("p0", None)]),
    }
    assert list(fuentes_utiles(tablas, principal="a")) == ["a", "b"]
    # La principal entra aunque no comparta ningún partido con las demás.
    assert list(fuentes_utiles(tablas, principal="c")) == ["a", "b", "c"]


def test_lo_que_queda_por_decidir_dice_como_se_reparten_los_votos():
    tablas = {
        "a": _tabla(_partidos("Uno", 0, 12) + _partidos("Dos", 12, 8)),
        "b": _tabla(_partidos("X", 0, 20)),
    }
    _, dudas = proponer(tablas, "ES1", VACIA)
    assert _fila(dudas, "X")["detalle"] == "ES-uno: 12; ES-dos: 8"


def test_un_escaso_por_decidir_dice_que_otros_nombres_usa_la_fuente_en_esos_partidos():
    tablas = {
        "a": _tabla(_partidos("Juan García", 0, 4)),
        "b": _tabla(_partidos("J. Garcia", 0, 2) + _partidos("Garcia J", 2, 2)),
    }
    _, dudas = proponer(tablas, "ES1", VACIA)
    assert _fila(dudas, "J. Garcia")["detalle"] == "ES-juan-garcia: 2; en esos partidos también: Garcia J"


# --- Decisiones a mano ---

import pytest

from arbitraje.arbitros import DecisionInvalida


def test_una_decision_une_dos_nombres_de_la_primera_fuente_en_una_clave():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 6) + _partidos("García", 6, 3))}
    nuevas, dudas = proponer(tablas, "ES1", VACIA, [("ES1", "a", "García", "ES-juan-garcia")])
    assert _fila(nuevas, "García")["clave"] == _fila(nuevas, "Juan García")["clave"] == "ES-juan-garcia"
    assert _fila(nuevas, "García")["motivo"] == "a mano"
    assert dudas.empty


def test_una_decision_resuelve_un_nombre_repartido_y_no_queda_por_decidir():
    tablas = {
        "a": _tabla(_partidos("Uno", 0, 12) + _partidos("Dos", 12, 8)),
        "b": _tabla(_partidos("X", 0, 20)),
    }
    nuevas, dudas = proponer(tablas, "ES1", VACIA, [("ES1", "b", "X", "ES-uno")])
    fila = _fila(nuevas, "X")
    assert (fila["clave"], fila["motivo"]) == ("ES-uno", "a mano")
    assert dudas.empty


def test_una_decision_puede_dar_clave_propia_a_un_nombre_que_votaba_por_otra():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 3)), "b": _tabla(_partidos("Otro Señor", 0, 1))}
    nuevas, dudas = proponer(tablas, "ES1", VACIA, [("ES1", "b", "Otro Señor", "ES-otro-senor")])
    assert _fila(nuevas, "Otro Señor")["clave"] == "ES-otro-senor"
    assert dudas.empty


def test_una_decision_de_otra_liga_no_cuenta():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 3))}
    nuevas, _ = proponer(tablas, "ES1", VACIA, [("IT1", "a", "Juan García", "IT-otro")])
    assert _fila(nuevas, "Juan García")["clave"] == "ES-juan-garcia"


def test_una_decision_con_una_clave_que_no_existe_ni_sale_del_nombre_se_rechaza():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 3)), "b": _tabla(_partidos("X", 0, 3))}
    with pytest.raises(DecisionInvalida, match="ES-inventada"):
        proponer(tablas, "ES1", VACIA, [("ES1", "b", "X", "ES-inventada")])


def test_una_decision_sobre_un_nombre_que_la_fuente_no_trae_se_rechaza():
    tablas = {"a": _tabla(_partidos("Juan García", 0, 3))}
    with pytest.raises(DecisionInvalida, match="Nadie"):
        proponer(tablas, "ES1", VACIA, [("ES1", "a", "Nadie", "ES-juan-garcia")])


def test_cargar_decisiones_lee_liga_fuente_nombre_y_clave(tmp_path):
    from arbitraje.arbitros import cargar_decisiones

    ruta = tmp_path / "a_mano.csv"
    ruta.write_text(
        'liga,fuente,nombre,clave,motivo\nES1,a,"García, Juan",ES-juan-garcia,porque sí\n', encoding="utf-8")
    assert cargar_decisiones(ruta) == [("ES1", "a", "García, Juan", "ES-juan-garcia")]


def test_cargar_decisiones_rechaza_un_nombre_decidido_dos_veces(tmp_path):
    from arbitraje.arbitros import cargar_decisiones

    ruta = tmp_path / "a_mano.csv"
    ruta.write_text(
        "liga,fuente,nombre,clave,motivo\nES1,a,X,ES-uno,m\nES1,a,X,ES-dos,m\n", encoding="utf-8")
    with pytest.raises(DecisionInvalida, match="dos veces"):
        cargar_decisiones(ruta)


def test_sin_fichero_de_decisiones_no_hay_ninguna(tmp_path):
    from arbitraje.arbitros import cargar_decisiones

    assert cargar_decisiones(tmp_path / "no-existe.csv") == []


def test_las_tablas_del_repositorio_cuadran_entre_si():
    from arbitraje.arbitros import ARBITROS, DECISIONES, cargar, cargar_decisiones

    if not ARBITROS.exists():
        pytest.skip("la tabla de árbitros aún no está escrita")
    tabla = cargar()
    claves = {(f.liga, f.fuente, f.nombre): f.clave for f in tabla.itertuples(index=False)}
    for liga, fuente, nombre, clave in cargar_decisiones(DECISIONES):
        assert claves.get((liga, fuente, nombre)) == clave, nombre
    assert all(f.clave.startswith(f.liga[:2] + "-") for f in tabla.itertuples(index=False))


def test_lo_publicado_no_lleva_claves_ni_nombres_de_arbitro():
    from arbitraje.arbitros import ARBITROS, RAIZ, cargar

    if not ARBITROS.exists():
        pytest.skip("la tabla de árbitros aún no está escrita")
    tabla = cargar()
    prohibido = {c.lower() for c in tabla["clave"]} | {n.lower() for n in tabla["nombre"] if " " in n}
    for ruta in [*RAIZ.glob("analisis/00[1-9]*/*.csv"), *RAIZ.glob("datos/ciego/*.csv")]:
        texto = ruta.read_text(encoding="utf-8").lower()
        assert not any(p in texto for p in prohibido), ruta.name


# --- Árbitros nuevos con muy pocos partidos ---

from arbitraje import arbitros as modulo
from arbitraje.arbitros import escasos


def _de_un_arbitro(arbitro, primera, cuantos, liga="ES1", estado="jugado"):
    """`cuantos` partidos, uno por semana desde el 1 de septiembre de la temporada `primera`."""
    fechas = pd.date_range(f"{primera}-09-01", periods=cuantos, freq="7D").strftime("%Y-%m-%d")
    return pd.DataFrame({"liga": liga, "fecha": fechas, "estado": estado, "arbitro": arbitro})


def _con_tres_arbitros():
    """x pita desde 2016; y debuta en 2019 con 20 partidos; z, en 2020 con 3."""
    return pd.concat(
        [
            _de_un_arbitro("ES-equis", 2016, 60),
            _de_un_arbitro("ES-ye", 2019, 20),
            _de_un_arbitro("ES-zeta", 2020, 3),
            # No cuentan: los de otra liga, los que no se jugaron y los que no traen árbitro.
            _de_un_arbitro("EN-uve", 2020, 2, liga="EN1"),
            _de_un_arbitro("ES-ye", 2021, 4, estado="suspendido"),
            _de_un_arbitro(None, 2020, 5),
        ],
        ignore_index=True,
    )


def test_escasos_da_los_nuevos_con_menos_de_cinco_partidos():
    tabla = escasos(_con_tres_arbitros())
    assert list(tabla.columns) == ["clave", "primer_partido", "partidos"]
    assert tabla.values.tolist() == [["ES-zeta", "2020-09-01", 3]]


def test_escasos_no_cuenta_los_partidos_que_no_se_jugaron():
    # Con dos partidos jugados y cuatro suspendidos, tiene dos: es escaso.
    partidos = pd.concat([_de_un_arbitro("ES-uve", 2019, 2), _de_un_arbitro("ES-uve", 2020, 4, estado="suspendido")])
    assert escasos(partidos).values.tolist() == [["ES-uve", "2019-09-01", 2]]


def test_un_veterano_con_pocos_partidos_no_es_escaso():
    assert escasos(_de_un_arbitro("ES-equis", 2017, 3)).empty


def test_la_orden_escasos_no_imprime_ninguna_clave(tmp_path, capsys, monkeypatch):
    (tmp_path / "consolidado").mkdir()
    _con_tres_arbitros().to_parquet(tmp_path / "consolidado" / "partidos.parquet", index=False)
    destino = tmp_path / "fuera" / "arbitros_escasos.csv"
    monkeypatch.setattr(modulo, "INTERMEDIO", tmp_path)
    monkeypatch.setattr(modulo, "ESCASOS", destino)
    assert modulo.main(["escasos"]) == 0
    salida = capsys.readouterr()
    assert "ES-" not in salida.out + salida.err
    assert salida.out.split()[0] == "1"
    assert pd.read_csv(destino).values.tolist() == [["ES-zeta", "2020-09-01", 3]]
