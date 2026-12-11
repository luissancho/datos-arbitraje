"""Tabla del modelo: temporadas que entran y una fila por partido y equipo."""

import pandas as pd
import pytest

from arbitraje.esquema import COLUMNAS_PARTIDOS, COLUMNAS_PARTIDOS_EUROPA, COLUMNAS_RECUENTOS
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import (
    MEDIDAS,
    TASAS,
    MedidaSinTasas,
    PartidoSinElo,
    equipos_con_elo,
    que_entran,
    tabla_de_equipos,
    temporadas,
)

ENTRAN = {("ES1", 2010)}


def _partidos(*filas, europa=False):
    """(id, liga, temporada, local, visitante[, estado]); en Europa, además (fase, neutral)."""
    datos = []
    for ident, liga, temporada, local, visitante, *resto in filas:
        estado = resto[0] if resto else "jugado"
        fila = [ident, liga, temporada, f"{temporada}-09-01", local, visitante, 1, 0, estado, "arb", "f"]
        datos.append(fila + list(resto[1:]) if europa else fila)
    return pd.DataFrame(datos, columns=list(COLUMNAS_PARTIDOS_EUROPA if europa else COLUMNAS_PARTIDOS))


def _recuentos(*filas):
    return pd.DataFrame([(*f, "f") for f in filas], columns=list(COLUMNAS_RECUENTOS))


def _elo(partidos):
    return pd.DataFrame({"id_partido": partidos["id_partido"], "elo_local": 1600.0, "elo_visitante": 1400.0})


def _tasas(*filas):
    return pd.DataFrame(filas, columns=["medida", "liga", "temporada", "entra"])


def test_las_cinco_medidas_del_protocolo():
    assert {n: (m.recuento, m.exposicion, m.saldo, m.principal) for n, m in MEDIDAS.items()} == {
        "penaltis": ("penaltis_favor", None, "propio_menos_rival", True),
        "expulsiones": ("expulsiones", None, "rival_menos_propio", True),
        "amarillas_por_falta": ("amarillas", "faltas", "rival_menos_propio", False),
        "faltas": ("faltas", None, "rival_menos_propio", False),
        "penaltis_por_tiro": ("penaltis_favor", "tiros", "sin_saldo", False),
    }


def test_periodos_de_las_principales_con_las_tasas_del_repositorio():
    tasas = pd.read_csv(RAIZ / "analisis/003-tasas-base/tasas.csv")
    casos = [("expulsiones", "A", 13), ("penaltis", "A", 12), ("penaltis", "B", 8), ("expulsiones", "B", 8)]
    for nombre, hipotesis, n in casos:
        assert len(temporadas(hipotesis, que_entran(tasas, MEDIDAS[nombre]))) == n, (nombre, hipotesis)


def test_medida_con_exposicion_entra_donde_entran_las_dos():
    tasas = _tasas(
        ("amarillas", "ES1", 2010, True), ("faltas", "ES1", 2010, False),
        ("amarillas", "ES1", 2011, True), ("faltas", "ES1", 2011, True),
        ("amarillas", "UCL", 2011, False), ("faltas", "UCL", 2011, True),
    )
    assert que_entran(tasas, MEDIDAS["amarillas_por_falta"]) == {("ES1", 2011)}


def test_medida_sin_filas_en_tasas_detiene():
    with pytest.raises(MedidaSinTasas):
        que_entran(_tasas(("amarillas", "ES1", 2010, True)), MEDIDAS["amarillas_por_falta"])


def test_temporadas_de_la_ventana_que_entran_en_la_liga():
    entran = {("ES1", 2004), ("ES1", 2006), ("ES1", 2017), ("ES1", 2018), ("EN1", 2005)}
    assert temporadas("A", entran) == (2006, 2017)
    assert temporadas("B", entran) == (2018,)
    assert temporadas("A", entran, liga="EN1") == (2005,)


def test_partido_sin_el_dato_de_un_equipo_queda_fuera_y_se_cuenta():
    partidos = _partidos(("p1", "ES1", 2010, "a", "b"), ("p2", "ES1", 2010, "b", "a"))
    recuentos = _recuentos(
        ("p1", "a", "expulsiones", 1), ("p1", "b", "expulsiones", 0), ("p2", "b", "expulsiones", 2),
    )
    tabla, fuera = tabla_de_equipos(partidos, recuentos, _elo(partidos), MEDIDAS["expulsiones"], ENTRAN)
    assert set(tabla["id_partido"]) == {"p1"}
    assert fuera == {"no_jugados": 0, "sin_dato": 1, "sin_exposicion": 0}
    assert tabla["valor"].notna().all()


def test_un_cero_es_un_dato():
    partidos = _partidos(("p1", "ES1", 2010, "a", "b"))
    recuentos = _recuentos(("p1", "a", "expulsiones", 0), ("p1", "b", "expulsiones", 0))
    tabla, fuera = tabla_de_equipos(partidos, recuentos, _elo(partidos), MEDIDAS["expulsiones"], ENTRAN)
    assert list(tabla["valor"]) == [0, 0] and fuera["sin_dato"] == 0


def test_equipo_sin_faltas_queda_fuera_de_amarillas_por_falta():
    partidos = _partidos(("p1", "ES1", 2010, "a", "b"), ("p2", "ES1", 2010, "b", "a"))
    recuentos = _recuentos(
        ("p1", "a", "amarillas", 2), ("p1", "b", "amarillas", 1), ("p1", "a", "faltas", 12), ("p1", "b", "faltas", 0),
        ("p2", "a", "amarillas", 3), ("p2", "b", "amarillas", 1), ("p2", "a", "faltas", 10), ("p2", "b", "faltas", 15),
    )
    tabla, fuera = tabla_de_equipos(partidos, recuentos, _elo(partidos), MEDIDAS["amarillas_por_falta"], ENTRAN)
    assert set(tabla["id_partido"]) == {"p2"}
    assert fuera == {"no_jugados": 0, "sin_dato": 0, "sin_exposicion": 1}
    assert sorted(tabla["exposicion"]) == [10, 15]


def test_sin_saldo_cada_equipo_entra_por_su_cuenta():
    partidos = _partidos(("p1", "ES1", 2010, "a", "b"))
    recuentos = _recuentos(
        ("p1", "a", "penaltis_favor", 1), ("p1", "b", "penaltis_favor", 0), ("p1", "a", "tiros", 9), ("p1", "b", "tiros", 0),
    )
    tabla, fuera = tabla_de_equipos(partidos, recuentos, _elo(partidos), MEDIDAS["penaltis_por_tiro"], ENTRAN)
    assert list(tabla["equipo"]) == ["a"] and fuera["sin_exposicion"] == 1


def test_dos_filas_por_partido_con_rival_y_elo_cruzados():
    partidos = _partidos(("p1", "ES1", 2010, "a", "b"))
    recuentos = _recuentos(("p1", "a", "penaltis_favor", 1), ("p1", "b", "penaltis_favor", 0))
    tabla, _ = tabla_de_equipos(partidos, recuentos, _elo(partidos), MEDIDAS["penaltis"], ENTRAN)
    assert list(tabla.columns) == [
        "id_partido", "liga", "temporada", "grupo", "fecha", "equipo", "rival", "campo", "arbitro",
        "elo", "elo_rival", "valor", "exposicion",
    ]
    filas = tabla.set_index("equipo")
    assert tuple(filas.loc["a", ["rival", "campo", "elo", "elo_rival", "valor", "grupo"]]) == (
        "b", "local", 1600.0, 1400.0, 1, "ES1-2010")
    assert tuple(filas.loc["b", ["rival", "campo", "elo", "elo_rival", "valor"]]) == ("a", "visitante", 1400.0, 1600.0, 0)
    assert tabla["exposicion"].isna().all()


def test_campo_neutral_en_europa():
    partidos = _partidos(
        ("p1", "UCL", 2010, "a", "b", "jugado", "eliminatorias", True),
        ("p2", "UCL", 2010, "b", "a", "jugado", "grupos", False),
        europa=True,
    )
    recuentos = _recuentos(*[(p, e, "expulsiones", 0) for p in ("p1", "p2") for e in ("a", "b")])
    tabla, _ = tabla_de_equipos(partidos, recuentos, _elo(partidos), MEDIDAS["expulsiones"], {("UCL", 2010)})
    assert list(tabla.loc[tabla["id_partido"] == "p1", "campo"]) == ["neutral", "neutral"]
    assert sorted(tabla.loc[tabla["id_partido"] == "p2", "campo"]) == ["local", "visitante"]
    assert set(tabla["fase"]) == {"eliminatorias", "grupos"}


def test_temporada_que_no_entra_y_partido_no_jugado_no_aparecen():
    partidos = _partidos(
        ("p1", "ES1", 2010, "a", "b"), ("p2", "ES1", 2011, "a", "b"), ("p3", "ES1", 2010, "b", "a", "despachos"),
    )
    recuentos = _recuentos(*[(p, e, "expulsiones", 0) for p in ("p1", "p2", "p3") for e in ("a", "b")])
    tabla, fuera = tabla_de_equipos(partidos, recuentos, _elo(partidos), MEDIDAS["expulsiones"], ENTRAN)
    assert set(tabla["id_partido"]) == {"p1"} and fuera["no_jugados"] == 1


def test_con_tiros_trae_los_de_los_dos_y_exige_los_dos():
    partidos = _partidos(("p1", "ES1", 2010, "a", "b"), ("p2", "ES1", 2010, "b", "a"))
    recuentos = _recuentos(
        *[(p, e, "expulsiones", 0) for p in ("p1", "p2") for e in ("a", "b")],
        ("p1", "a", "tiros", 14), ("p1", "b", "tiros", 6), ("p2", "a", "tiros", 11),
    )
    tabla, fuera = tabla_de_equipos(
        partidos, recuentos, _elo(partidos), MEDIDAS["expulsiones"], ENTRAN, con_tiros=True)
    filas = tabla.set_index("equipo")
    assert set(tabla["id_partido"]) == {"p1"} and fuera["sin_dato"] == 1
    assert tuple(filas.loc["a", ["tiros", "tiros_rival"]]) == (14, 6)
    assert tuple(filas.loc["b", ["tiros", "tiros_rival"]]) == (6, 14)


def test_equipos_con_elo_solo_los_jugados_y_exige_el_elo():
    partidos = _partidos(("p1", "ES1", 2010, "a", "b"), ("p2", "ES1", 2010, "b", "a", "despachos"))
    lados = equipos_con_elo(partidos, _elo(partidos))
    assert sorted(zip(lados["equipo"], lados["elo"], lados["elo_rival"], strict=True)) == [
        ("a", 1600.0, 1400.0), ("b", 1400.0, 1600.0)]
    with pytest.raises(PartidoSinElo):
        equipos_con_elo(partidos, _elo(partidos).iloc[1:])


def test_exclusiones_europeas_de_la_v1_4_con_las_tasas_del_repositorio():
    """Protocolo v1.4: en el control europeo no entran las expulsiones de 2017/18 ni los penaltis
    de 2024/25. Lo fija `tasas.csv`, y `recuentos_europa` sigue llevando esas filas."""
    tasas = pd.read_csv(TASAS)
    expulsiones = que_entran(tasas, MEDIDAS["expulsiones"])
    penaltis = que_entran(tasas, MEDIDAS["penaltis"])
    for competicion in ("UCL", "UEL"):
        assert (competicion, 2017) not in expulsiones and (competicion, 2016) in expulsiones
        assert (competicion, 2024) not in penaltis and (competicion, 2023) in penaltis
    assert ("UECL", 2024) not in penaltis and ("UECL", 2023) in penaltis

