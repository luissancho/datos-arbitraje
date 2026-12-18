"""La rejilla: clubes, temporadas que entran y ventanas de cada club y medida (plan 6b, tarea 2)."""

import pandas as pd
import pytest
from datos_de_prueba import codigo, tasas
from rejilla import VENTANAS, celdas, recuentos, temporadas_del_club, ventanas

from arbitraje import agregados

E1, E2 = codigo("ES-club1"), codigo("ES-club2")


def _saldos(filas):
    """Una fila por club y temporada basta: la rejilla solo mira qué temporadas tiene cada club."""
    return pd.DataFrame(
        [{"liga": liga, "temporada": t, "equipo": e, "anomalia": 0.0, "varianza": 1.0} for liga, e, t in filas]
    )


def _tasas(recuento, liga, entran, fuera=()):
    return pd.DataFrame(
        [(recuento, liga, t, t not in fuera) for t in entran], columns=["medida", "liga", "temporada", "entra"]
    )


def _todas(liga, desde, hasta, fuera=None):
    fuera = fuera or {}
    partes = [
        _tasas(r, liga, range(desde, hasta + 1), fuera.get(r, ()))
        for r in ("penaltis_favor", "expulsiones", "amarillas", "faltas", "tiros")
    ]
    return pd.concat(partes, ignore_index=True)


def test_cuatro_temporadas_seguidas_dan_cuatro_de_una_dos_de_tres_y_ninguna_de_cinco():
    assert ventanas([2010, 2011, 2012, 2013], 1) == [(t, t) for t in range(2010, 2014)]
    assert ventanas([2010, 2011, 2012, 2013], 3) == [(2010, 2012), (2011, 2013)]
    assert ventanas([2010, 2011, 2012, 2013], 5) == []


def test_una_ventana_de_tres_no_salta_un_descenso():
    # Desciende en 2012: 2010, 2011 y 2013, 2014, 2015 no forman ninguna de tres con 2011 y 2013.
    assert ventanas([2010, 2011, 2013, 2014, 2015], 3) == [(2013, 2015)]


def test_una_temporada_fuera_de_la_medida_corta_la_ventana():
    saldos = _saldos([("ES1", E1, t) for t in range(2010, 2017)])
    tasas_ = _todas("ES1", 2010, 2016, fuera={"faltas": (2013,)})
    suyas = temporadas_del_club(saldos, tasas_, "faltas")
    assert suyas[("ES1", E1)] == [2010, 2011, 2012, 2014, 2015, 2016]
    rejilla = celdas({"faltas": saldos}, tasas_)
    de_tres = rejilla[rejilla["ventana"] == 3]
    assert list(zip(de_tres["desde"], de_tres["hasta"], strict=True)) == [(2010, 2012), (2014, 2016)]
    assert rejilla[rejilla["ventana"] == 5].empty


def test_cada_medida_usa_sus_temporadas_de_tasas():
    # Los penaltis no entran en 2010; las faltas, sí. Las amarillas por falta piden amarillas y faltas.
    saldos = _saldos([("ES1", E1, t) for t in range(2010, 2013)])
    tasas_ = _todas("ES1", 2010, 2012, fuera={"penaltis_favor": (2010,), "amarillas": (2012,)})
    rejilla = celdas({m: saldos for m in ("penaltis", "faltas", "amarillas_por_falta")}, tasas_)
    de_una = rejilla[rejilla["ventana"] == 1]
    por_medida = de_una.groupby("medida")["desde"].apply(list).to_dict()
    assert por_medida == {"penaltis": [2011, 2012], "faltas": [2010, 2011, 2012], "amarillas_por_falta": [2010, 2011]}


def test_las_temporadas_salen_de_los_saldos_del_club_en_su_liga():
    saldos = _saldos([("ES1", E1, 2010), ("ES1", E1, 2011), ("ES1", E2, 2011), ("EN1", E2, 2010)])
    tasas_ = pd.concat([_todas("ES1", 2010, 2011), _todas("EN1", 2010, 2011)], ignore_index=True)
    suyas = temporadas_del_club(saldos, tasas_, "expulsiones")
    assert suyas == {("ES1", E1): [2010, 2011], ("ES1", E2): [2011], ("EN1", E2): [2010]}


def test_las_celdas_van_en_el_orden_de_la_rejilla():
    saldos = _saldos([("EN1", E1, t) for t in range(2010, 2013)] + [("ES1", E2, t) for t in range(2010, 2013)])
    tasas_ = pd.concat([_todas("ES1", 2010, 2012), _todas("EN1", 2010, 2012)], ignore_index=True)
    rejilla = celdas({"penaltis": saldos, "expulsiones": saldos}, tasas_)
    assert list(rejilla.columns) == ["liga", "equipo", "medida", "ventana", "desde", "hasta"]
    claves = list(zip(rejilla["liga"], rejilla["medida"], rejilla["ventana"], rejilla["desde"], strict=True))
    # ES1 antes que EN1, el orden de `esquema.LIGAS`; dentro, medida, ventana y primera temporada.
    assert claves[0] == ("ES1", "penaltis", 1, 2010)
    assert claves[-1] == ("EN1", "expulsiones", 3, 2010)
    assert VENTANAS == (1, 3, 5)


def test_una_medida_desconocida_se_detiene():
    with pytest.raises(KeyError):
        celdas({"corners": _saldos([("ES1", E1, 2010)])}, _todas("ES1", 2010, 2010))


def test_los_recuentos_son_agregados_por_liga_medida_y_ventana(capa):
    saldos = {
        m: pd.read_parquet(capa / "datos" / "modelo" / f"saldos_liga_{m}_principal.parquet")
        for m in ("penaltis", "faltas")
    }
    rejilla = celdas(saldos, tasas())
    tabla = recuentos(rejilla)
    agregados.exigir_agregado(tabla)
    assert list(tabla.columns) == ["liga", "medida", "ventana", "celdas", "clubes"]
    assert int(tabla["celdas"].sum()) == len(rejilla)
    # Las faltas de ES1 no entran en 2016: ES1 tiene menos ventanas de 5 en faltas que EN1.
    de_cinco = tabla[(tabla["medida"] == "faltas") & (tabla["ventana"] == 5)].set_index("liga")["celdas"]
    assert de_cinco["ES1"] < de_cinco["EN1"]
