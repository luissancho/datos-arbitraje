"""Script del análisis 005: árbitros que debutan y clubes por liga y temporada, sin identidades."""

import importlib.util

import pandas as pd
import pytest

from arbitraje import agregados
from arbitraje.manifiesto import RAIZ


@pytest.fixture(scope="module")
def script():
    ruta = RAIZ / "analisis" / "005-potencia-real" / "identidades.py"
    espec = importlib.util.spec_from_file_location("identidades_005", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def _de_un_arbitro(arbitro, temporada, cuantos, liga="ES1", estado="jugado"):
    fechas = pd.date_range(f"{temporada}-09-01", periods=cuantos, freq="7D").strftime("%Y-%m-%d")
    return pd.DataFrame({"liga": liga, "temporada": temporada, "fecha": fechas, "estado": estado, "arbitro": arbitro})


def _con_tres_arbitros():
    """x pita desde 2016; y debuta en 2019 con 20 partidos; z, en 2020 con 3."""
    return pd.concat(
        [_de_un_arbitro("A-000000000a", t, 10) for t in range(2016, 2021)]
        + [
            _de_un_arbitro("A-000000000b", 2019, 12),
            _de_un_arbitro("A-000000000b", 2020, 8),
            _de_un_arbitro("A-000000000c", 2020, 3),
            # No cuentan: otra liga, un partido que no se jugó y los que no traen árbitro.
            _de_un_arbitro("A-000000000d", 2019, 2, liga="EN1"),
            _de_un_arbitro("A-000000000e", 2018, 1, estado="suspendido"),
            _de_un_arbitro(None, 2019, 4),
        ],
        ignore_index=True,
    )


def test_debuts_cuenta_los_nuevos_por_su_primera_temporada(script):
    t = script.debuts(_con_tres_arbitros())
    assert list(t.columns) == ["temporada", "debutan", "con_menos_de_5"]
    # Una fila por temporada de la liga desde 2018/19, también si no debuta nadie.
    assert t.values.tolist() == [[2018, 0, 0], [2019, 1, 0], [2020, 1, 1]]


def test_debuts_con_otro_limite_de_escasos_lo_dice_en_la_cabecera(script):
    t = script.debuts(_con_tres_arbitros(), escasos=25)
    assert t.values.tolist() == [[2018, 0, 0], [2019, 1, 1], [2020, 1, 1]]
    assert list(t.columns) == ["temporada", "debutan", "con_menos_de_25"]


def _calendario(liga, temporada, clubes):
    """Un partido por cada par de clubes consecutivos: todos aparecen al menos una vez."""
    nombres = [f"E-{i:010x}" for i in range(clubes)]
    return pd.DataFrame({
        "liga": liga, "temporada": temporada,
        "local": nombres, "visitante": nombres[1:] + nombres[:1],
    })  # fmt: skip


def test_una_liga_con_un_club_de_mas_no_cuadra(script):
    partidos = pd.concat(
        [
            _calendario("ES1", 2010, 21),
            _calendario("ES1", 2011, 20),
            _calendario("DE1", 2010, 18),
            # Antes de 2000/01 no hay cifra documentada con la que comparar.
            _calendario("ES1", 1995, 22),
        ],
        ignore_index=True,
    )
    t = script.clubes_que_no_cuadran(partidos)
    assert list(t.columns) == ["liga", "temporada", "clubes", "esperados"]
    assert t.values.tolist() == [["ES1", 2010, 21, 20]]


def test_si_todo_cuadra_la_tabla_sale_vacia_con_sus_columnas(script):
    t = script.clubes_que_no_cuadran(_calendario("IT1", 2003, 18))
    assert t.empty and list(t.columns) == ["liga", "temporada", "clubes", "esperados"]


def test_las_tablas_no_llevan_arbitros_ni_clubes(script):
    agregados.exigir_agregado(script.debuts(_con_tres_arbitros()))
    agregados.exigir_agregado(script.clubes_que_no_cuadran(_calendario("ES1", 2010, 21)))
