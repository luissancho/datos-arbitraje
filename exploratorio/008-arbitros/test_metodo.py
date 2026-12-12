"""El método de árbitros con tablas de saldos hechas a mano (plan 5, tareas 2 a 4)."""

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest
from metodo import (
    FusionInvalida,
    cargar_fusiones,
    de_la_liga,
    parejas,
)

COLUMNAS = (
    "id_partido", "liga", "temporada", "fecha", "equipo", "rival", "arbitro",
    "anomalia", "esperado_propio", "esperado_rival", "varianza",
)


def codigo(prefijo: str, n: int) -> str:
    return f"{prefijo}-{n:010d}"


def partido(i, liga, temporada, local, visitante, arbitro, anomalia, *, dia=None, varianza=1.0):
    """Las dos filas de un partido, con la anomalía del visitante de signo contrario."""
    fecha = date(temporada, 9, 1) + timedelta(days=dia if dia is not None else i)
    comunes = {
        "id_partido": f"p{i}", "liga": liga, "temporada": temporada, "fecha": fecha,
        "arbitro": arbitro, "esperado_propio": 0.5, "esperado_rival": 0.5, "varianza": varianza,
    }
    return [
        {**comunes, "equipo": local, "rival": visitante, "anomalia": anomalia},
        {**comunes, "equipo": visitante, "rival": local, "anomalia": -anomalia},
    ]


def tabla(partidos) -> pd.DataFrame:
    filas = [fila for p in partidos for fila in p]
    return pd.DataFrame(filas, columns=list(COLUMNAS))


E1, E2, E3 = codigo("E", 1), codigo("E", 2), codigo("E", 3)
A1, A2, A3 = codigo("A", 1), codigo("A", 2), codigo("A", 3)


# --- Tarea 2: partidos que entran y parejas ---------------------------------------------------


def test_la_premier_empieza_en_2009():
    saldos = tabla([
        partido(1, "EN1", 2008, E1, E2, A1, 0.5),
        partido(2, "EN1", 2009, E1, E2, A1, 0.5),
        partido(3, "EN1", 2009, E2, E1, A2, 0.5),
    ])
    filas, cuenta = de_la_liga(saldos, "EN1", {})
    assert set(filas["temporada"]) == {2009}
    assert cuenta["antes_del_inicio"] == 1
    assert cuenta["filas"] == 4


def test_las_demas_ligas_no_tienen_inicio():
    saldos = tabla([partido(1, "ES1", 2005, E1, E2, A1, 0.5)])
    filas, cuenta = de_la_liga(saldos, "ES1", {})
    assert len(filas) == 2 and cuenta["antes_del_inicio"] == 0


def test_un_partido_sin_arbitro_queda_fuera_y_se_cuenta():
    saldos = tabla([
        partido(1, "ES1", 2010, E1, E2, A1, 0.5),
        partido(2, "ES1", 2010, E2, E1, None, 0.5),
        partido(3, "DE1", 2010, E1, E2, None, 0.5),
    ])
    filas, cuenta = de_la_liga(saldos, "ES1", {})
    assert filas["id_partido"].unique().tolist() == ["p1"]
    assert cuenta["sin_arbitro"] == 1


def test_la_fusion_une_las_dos_claves_antes_de_formar_parejas():
    saldos = tabla(
        [partido(i, "ES1", 2010, E1, E2, A1, 0.1) for i in range(3)]
        + [partido(i, "ES1", 2011, E1, E3, A2, 0.1) for i in range(3, 6)]
    )
    filas, _ = de_la_liga(saldos, "ES1", {("ES1", A2): A1})
    assert parejas(filas, 1).query("equipo == @E1")["partidos"].tolist() == [6]


def test_la_fusion_de_otra_liga_no_se_aplica():
    saldos = tabla([partido(1, "ES1", 2010, E1, E2, A2, 0.1)])
    filas, _ = de_la_liga(saldos, "ES1", {("IT1", A2): A1})
    assert set(filas["arbitro"]) == {A2}


def _fusiones(tmp_path, cuerpo: str):
    ruta = tmp_path / "fusiones.csv"
    ruta.write_text("liga,codigo,codigo_al_que_se_une,motivo\n" + cuerpo, encoding="utf-8")
    return ruta


def test_cargar_fusiones(tmp_path):
    ruta = _fusiones(tmp_path, f"ES1,{A2},{A1},mismo árbitro con el nombre escrito distinto\n")
    assert cargar_fusiones(ruta) == {("ES1", A2): A1}


def test_cargar_fusiones_vacio(tmp_path):
    assert cargar_fusiones(_fusiones(tmp_path, "")) == {}


def test_una_fusion_encadenada_detiene(tmp_path):
    ruta = _fusiones(tmp_path, f"ES1,{A3},{A2},uno\nES1,{A2},{A1},dos\n")
    with pytest.raises(FusionInvalida):
        cargar_fusiones(ruta)


def test_una_fusion_consigo_misma_detiene(tmp_path):
    with pytest.raises(FusionInvalida):
        cargar_fusiones(_fusiones(tmp_path, f"ES1,{A1},{A1},uno\n"))


def test_una_fusion_sin_motivo_detiene(tmp_path):
    with pytest.raises(FusionInvalida):
        cargar_fusiones(_fusiones(tmp_path, f"ES1,{A2},{A1},\n"))


def test_una_clave_fusionada_dos_veces_detiene(tmp_path):
    with pytest.raises(FusionInvalida):
        cargar_fusiones(_fusiones(tmp_path, f"ES1,{A3},{A1},uno\nES1,{A3},{A2},dos\n"))


def test_parejas_respeta_el_minimo():
    saldos = tabla(
        [partido(i, "ES1", 2010, E1, E2, A1, 0.2) for i in range(5)]
        + [partido(i, "ES1", 2010, E1, E2, A2, 0.2) for i in range(5, 9)]
    )
    filas, _ = de_la_liga(saldos, "ES1", {})
    resultado = parejas(filas, 5)
    assert set(resultado["arbitro"]) == {A1}
    fila = resultado.query("equipo == @E1").iloc[0]
    assert fila["partidos"] == 5 and fila["temporadas"] == 1
    assert fila["suma"] == pytest.approx(1.0) and fila["media"] == pytest.approx(0.2)
    assert fila["varianza"] == pytest.approx(5.0)
    assert resultado.query("equipo == @E2")["media"].iloc[0] == pytest.approx(-0.2)
    assert np.isfinite(resultado["media"]).all()
