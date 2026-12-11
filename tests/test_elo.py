"""Elo propio: parámetros del protocolo (sección 6) y precisión 4 del plan 3."""

from itertools import combinations

import pandas as pd
import pytest

from arbitraje.elo import (
    ArranqueTardio,
    TemporadaSinAnterior,
    clasificacion,
    elo_de_liga,
    elo_europeo,
    elo_final,
    esperado,
    exigir_arranque,
)
from arbitraje.esquema import COLUMNAS_PARTIDOS, COLUMNAS_PARTIDOS_EUROPA


def _liga(filas):
    """Partidos a partir de (liga, temporada, fecha, local, visitante, goles_local, goles_visitante[, estado])."""
    datos = []
    for liga, temporada, fecha, local, visitante, gl, gv, *resto in filas:
        estado = resto[0] if resto else "jugado"
        ident = f"{liga}-{temporada}-{local}-{visitante}"
        datos.append((ident, liga, temporada, fecha, local, visitante, gl, gv, estado, None, "f"))
    return pd.DataFrame(datos, columns=list(COLUMNAS_PARTIDOS))


def _vuelta(liga, temporada, equipos):
    """Todos contra todos a una vuelta: gana en casa, 1-0, el que va antes en la lista."""
    pares = combinations(equipos, 2)
    return [(liga, temporada, f"{temporada}-09-{dia:02d}", a, b, 1, 0) for dia, (a, b) in enumerate(pares, 1)]


def _elo_en_su_primer_partido(elos, partidos, temporada, equipo):
    de_temporada = partidos[partidos["temporada"] == temporada].merge(elos, on="id_partido")
    de_temporada = de_temporada.sort_values(["fecha", "id_partido"])
    for fila in de_temporada.itertuples():
        if fila.local == equipo:
            return fila.elo_local
        if fila.visitante == equipo:
            return fila.elo_visitante
    raise AssertionError(equipo)


def test_esperado_con_ventaja_local():
    assert esperado(1500, 1500) == pytest.approx(0.58550, abs=1e-5)
    assert esperado(1500, 1500, ventaja=0) == 0.5


def test_primer_partido_y_actualizacion():
    partidos = _liga([("ES1", 1993, "1993-09-01", "a", "b", 1, 0), ("ES1", 1993, "1993-09-08", "b", "a", 0, 0)])
    e = elo_de_liga(partidos).set_index("id_partido")
    assert list(e.loc["ES1-1993-a-b"]) == [1500.0, 1500.0]
    assert e.loc["ES1-1993-b-a", "elo_visitante"] == pytest.approx(1508.29, abs=0.01)
    assert e.loc["ES1-1993-b-a", "elo_local"] == pytest.approx(1491.71, abs=0.01)


def test_clasificacion_desempata_por_diferencia_y_goles():
    partidos = _liga([
        ("ES1", 1993, "1993-09-01", "a", "b", 3, 0), ("ES1", 1993, "1993-09-01", "c", "d", 1, 0),
        ("ES1", 1993, "1993-09-02", "b", "d", 2, 2), ("ES1", 1993, "1993-09-02", "f", "e", 1, 1),
        ("ES1", 1993, "1993-09-02", "h", "g", 0, 0),
    ])
    tabla = clasificacion(partidos)
    assert list(tabla.columns) == ["equipo", "puntos", "diferencia", "goles_favor"]
    # a y c ganan (3 puntos); el resto empata (1) y se ordena por diferencia, goles a favor y código.
    assert list(tabla["equipo"]) == ["a", "c", "e", "f", "g", "h", "d", "b"]


def test_ascendido_entra_con_la_media_de_los_tres_ultimos():
    partidos = _liga(_vuelta("ES1", 1993, "abcd") + _vuelta("ES1", 1994, "abcn"))
    primera = partidos[partidos["temporada"] == 1993]
    finales = elo_final(partidos)
    finales = finales[finales["temporada"] == 1993].set_index("equipo")["elo"]
    ultimos = list(clasificacion(primera)["equipo"].tail(3))
    assert ultimos == ["b", "c", "d"]
    elos = elo_de_liga(partidos)
    assert _elo_en_su_primer_partido(elos, partidos, 1994, "n") == pytest.approx(finales[ultimos].mean())
    # el que sigue en la liga conserva su Elo, sin regresión entre temporadas
    assert _elo_en_su_primer_partido(elos, partidos, 1994, "a") == pytest.approx(finales["a"])


def test_club_que_vuelve_entra_como_ascendido():
    partidos = _liga(_vuelta("ES1", 1993, "xabc") + _vuelta("ES1", 1994, "abcy") + _vuelta("ES1", 1995, "xabc"))
    finales = elo_final(partidos).set_index(["temporada", "equipo"])["elo"]
    segunda = partidos[partidos["temporada"] == 1994]
    ultimos = list(clasificacion(segunda)["equipo"].tail(3))
    entrada = _elo_en_su_primer_partido(elo_de_liga(partidos), partidos, 1995, "x")
    assert entrada == pytest.approx(finales[1994][ultimos].mean())
    assert entrada < finales[(1993, "x")] - 10   # en 1993 lo ganó todo


def test_partido_de_despachos_ni_cuenta_ni_tiene_fila():
    partidos = _liga([
        ("ES1", 1993, "1993-09-01", "a", "b", 3, 0, "despachos"), ("ES1", 1993, "1993-09-08", "b", "a", 0, 0),
    ])
    e = elo_de_liga(partidos)
    assert list(e["id_partido"]) == ["ES1-1993-b-a"]
    assert list(e.iloc[0][["elo_local", "elo_visitante"]]) == [1500.0, 1500.0]


def test_misma_fecha_se_ordena_por_id_partido():
    filas = [("ES1", 1993, "1993-09-01", a, b, 1, 0) for a, b in combinations("abcd", 2)]
    partidos = _liga(filas)
    barajados = partidos.sample(frac=1, random_state=3)
    uno = elo_de_liga(partidos).sort_values("id_partido").reset_index(drop=True)
    otro = elo_de_liga(barajados).sort_values("id_partido").reset_index(drop=True)
    pd.testing.assert_frame_equal(uno, otro)


def test_cada_liga_por_separado():
    partidos = _liga(_vuelta("ES1", 1993, "abcd") + _vuelta("EN1", 1993, "pqrs"))
    e = elo_de_liga(partidos).set_index("id_partido")
    assert list(e.loc["EN1-1993-p-q"]) == [1500.0, 1500.0]
    assert len(e) == 12


def test_salto_de_temporadas_detiene():
    partidos = _liga(_vuelta("ES1", 1993, "abcd") + _vuelta("ES1", 1995, "abcd"))
    with pytest.raises(TemporadaSinAnterior):
        elo_de_liga(partidos)


def _europa(filas):
    """Partidos europeos a partir de (competición, temporada, fecha, local, visitante, goles, goles, neutral)."""
    datos = []
    for competicion, temporada, fecha, local, visitante, gl, gv, neutral in filas:
        ident = f"{competicion}-{temporada}-{fecha}-{local}-{visitante}"
        fase = "eliminatorias" if neutral else "grupos"
        datos.append((ident, competicion, temporada, fecha, local, visitante, gl, gv, "jugado", None, "f", fase, neutral))
    return pd.DataFrame(datos, columns=list(COLUMNAS_PARTIDOS_EUROPA))


def test_campo_neutral_sin_ventaja():
    partidos = _europa([("UCL", 2005, "2006-05-17", "a", "b", 2, 1, True), ("UCL", 2006, "2006-09-12", "a", "b", 0, 0, False)])
    e = elo_europeo(partidos)
    assert list(e.iloc[0][["elo_local", "elo_visitante"]]) == [1500.0, 1500.0]
    assert list(e.iloc[1][["elo_local", "elo_visitante"]]) == [1510.0, 1490.0]


def test_en_casa_si_hay_ventaja_local():
    partidos = _europa([("UCL", 2005, "2005-09-13", "a", "b", 1, 0, False), ("UCL", 2005, "2005-09-27", "b", "a", 0, 0, False)])
    e = elo_europeo(partidos)
    assert e.iloc[1]["elo_visitante"] == pytest.approx(1508.29, abs=0.01)


def test_el_elo_pasa_de_una_competicion_y_temporada_a_otra():
    partidos = _europa([("UCL", 2005, "2006-05-17", "a", "b", 2, 1, True), ("UEL", 2009, "2009-09-17", "c", "a", 0, 0, False)])
    e = elo_europeo(partidos)
    assert list(e.iloc[1][["elo_local", "elo_visitante"]]) == [1500.0, 1510.0]


def test_club_nuevo_entra_con_1500_aunque_sea_2015():
    partidos = _europa([("UCL", 2005, "2006-05-17", "a", "b", 2, 1, True), ("UECL", 2015, "2015-09-17", "z", "y", 1, 0, False)])
    assert list(elo_europeo(partidos).iloc[1][["elo_local", "elo_visitante"]]) == [1500.0, 1500.0]


def test_empate_resuelto_por_penaltis_es_empate():
    partidos = _europa([("UCL", 2005, "2006-05-17", "a", "b", 1, 1, True), ("UCL", 2006, "2006-09-12", "b", "a", 0, 0, False)])
    assert list(elo_europeo(partidos).iloc[1][["elo_local", "elo_visitante"]]) == [1500.0, 1500.0]


def test_partido_jugado_sin_goles_detiene():
    """Sin goles no hay resultado: antes contaba como victoria visitante."""
    partidos = _liga([("ES1", 1993, "1993-09-01", "a", "b", float("nan"), float("nan"))])
    with pytest.raises(ValueError, match="sin goles"):
        elo_de_liga(partidos)
    with pytest.raises(ValueError, match="sin goles"):
        elo_final(partidos)


def test_el_elo_tiene_que_arrancar_en_1993():
    """Protocolo, sección 6: el Elo arranca en 1993/94. Si falta esa temporada, cambia todo."""
    with pytest.raises(ArranqueTardio, match="ES1"):
        exigir_arranque(_liga([("ES1", 1994, "1994-09-01", "a", "b", 1, 0)]))


def test_una_liga_que_arranca_tarde_detiene_aunque_las_demas_arranquen_bien():
    partidos = _liga([
        ("ES1", 1993, "1993-09-01", "a", "b", 1, 0),
        ("EN1", 1995, "1995-09-01", "c", "d", 1, 0),
    ])  # fmt: skip
    with pytest.raises(ArranqueTardio, match="EN1"):
        exigir_arranque(partidos)


def test_con_todas_las_ligas_desde_1993_no_se_detiene():
    partidos = _liga([
        ("ES1", 1993, "1993-09-01", "a", "b", 1, 0),
        ("ES1", 1994, "1994-09-01", "a", "b", 1, 0),
        ("EN1", 1993, "1993-09-01", "c", "d", 1, 0),
    ])  # fmt: skip
    assert exigir_arranque(partidos) is None

