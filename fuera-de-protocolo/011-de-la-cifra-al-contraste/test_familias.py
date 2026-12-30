"""Las familias de corrección y los clubes con alguna ventana igual de extrema, a mano."""

import datos_de_prueba_escalera as datos
import familias
import pandas as pd
import pytest

from arbitraje import correccion

BARCELONA, LIGA = "FC Barcelona", "ES1"


def _filas(**de_la_suya) -> list[dict]:
    """Las doce celdas del plan; las once con valor p forman la rejilla."""
    suyas = [
        ("penaltis", 2013, 2015, 0.20, 0.1), ("penaltis", 2014, 2016, 0.01, 0.1),
        ("penaltis", 2015, 2017, 0.004, 0.1), ("penaltis", 2018, 2020, 0.50, -0.1),
        ("penaltis", 2016, 2018, 0.30, 0.1), ("penaltis", 2015, 2015, 0.03, 0.1),
        ("expulsiones", 2015, 2017, 0.30, 0.1), ("faltas", 2015, 2017, None, 0.1),
    ]  # fmt: skip
    filas = [datos.celda(BARCELONA, LIGA, *una) for una in suyas]
    filas[2] = {**filas[2], **de_la_suya}
    return [
        *filas,
        datos.celda("Otro", LIGA, "penaltis", 2015, 2017, 0.002, -0.1),
        datos.celda("Otro", LIGA, "penaltis", 2014, 2016, 0.60, 0.1),
        datos.celda("Tercero", "EN1", "penaltis", 2015, 2017, 0.90, 0.1),
        datos.celda("Tercero", "EN1", "faltas", 2015, 2015, 0.40, 0.1),
    ]


def _la_suya(celdas: pd.DataFrame, desde: int = 2015, hasta: int = 2017) -> pd.Series:
    suya = celdas[
        (celdas["club"] == BARCELONA) & (celdas["medida"] == "penaltis")
        & (celdas["desde"] == desde) & (celdas["hasta"] == hasta)
    ]  # fmt: skip
    assert len(suya) == 1
    return suya.iloc[0]


def _corregidas(**de_la_suya) -> pd.DataFrame:
    celdas = datos.celdas(_filas(**de_la_suya))
    return familias.corregidas(celdas, _la_suya(celdas))


def test_las_nueve_familias_en_su_orden():
    tabla = _corregidas()
    assert list(tabla.columns) == familias.CORREGIDAS
    assert tuple(tabla["familia"]) == familias.FAMILIAS
    assert len(familias.FAMILIAS) == 9 and familias.FAMILIAS[-1] == "rejilla"
    assert tabla["fijada_antes"].tolist() == [False] * 8 + [True]
    assert tabla["p"].tolist() == [0.004] * 9


def test_cuantas_celdas_tiene_cada_una():
    assert _corregidas()["celdas"].tolist() == [1, 3, 5, 6, 7, 7, 7, 9, 11]


def test_la_del_periodo_deja_fuera_la_ventana_a_caballo():
    celdas = datos.celdas(_filas())
    suyas = familias.miembros(celdas, _la_suya(celdas), "club_medida_ventana_periodo")
    assert sorted(zip(suyas["desde"], suyas["hasta"], strict=True)) == [
        (2013, 2015), (2014, 2016), (2015, 2017),
    ]  # fmt: skip
    del_b = familias.miembros(celdas, _la_suya(celdas, 2018, 2020), "club_medida_ventana_periodo")
    assert list(zip(del_b["desde"], del_b["hasta"], strict=True)) == [(2018, 2020)]
    a_caballo = _la_suya(celdas, 2016, 2018)
    assert familias.miembros(celdas, a_caballo, "club_medida_ventana_periodo") is None
    tabla = familias.corregidas(celdas, a_caballo)
    assert len(tabla) == 8 and "club_medida_ventana_periodo" not in set(tabla["familia"])


def test_el_periodo_es_el_de_las_hipotesis():
    assert familias.periodo_de(2015, 2017) == "A"
    assert familias.periodo_de(2018, 2020) == "B"
    assert familias.periodo_de(2017, 2018) is None
    assert familias.periodo_de(2013, 2019) is None


def test_la_correccion_es_la_del_paquete():
    celdas = datos.celdas(_filas())
    suya = _la_suya(celdas)
    tabla = familias.corregidas(celdas, suya).set_index("familia")
    for familia in familias.FAMILIAS:
        miembros = familias.miembros(celdas, suya, familia)
        valores = miembros["p_decide"].tolist()
        lugar = list(miembros.index).index(suya.name)
        assert tabla.loc[familia, "p_bh"] == correccion.benjamini_hochberg(valores)[lugar]
        assert tabla.loc[familia, "p_holm"] == correccion.holm(valores)[lugar]
    assert tabla.loc["sola", ["p_bh", "p_holm"]].tolist() == [0.004, 0.004]
    del_periodo = tabla.loc["club_medida_ventana_periodo"]
    assert del_periodo["p_bh"] == pytest.approx(0.012)
    assert del_periodo["p_holm"] == pytest.approx(0.012)
    assert tabla.loc["rejilla", "p_bh"] == pytest.approx(0.022)
    assert tabla.loc["rejilla", "p_holm"] == pytest.approx(0.04)


def test_por_debajo_es_estricto():
    tabla = _corregidas().set_index("familia")
    assert tabla["debajo_bh"].tolist() == [True] * 9
    assert bool(tabla.loc["rejilla", "debajo_holm"]) is True
    celdas = datos.celdas([datos.celda(BARCELONA, LIGA, "penaltis", 2015, 2017, 0.05, 0.1)])
    en_el_borde = familias.corregidas(celdas, celdas.iloc[0])
    assert en_el_borde["p_bh"].tolist() == [0.05] * 9
    assert en_el_borde["debajo_bh"].tolist() == [False] * 9
    assert en_el_borde["debajo_holm"].tolist() == [False] * 9


def test_si_podia_quedar_por_debajo_sola():
    assert _corregidas()["podia_sola"].tolist() == [True] * 9
    con_suelo_alto = _corregidas(minimo=0.01, podia_destacar=False)
    assert con_suelo_alto["podia_sola"].tolist() == [True, True] + [False] * 7


def test_la_rejilla_tiene_que_dar_lo_publicado():
    celdas = datos.celdas(_filas())
    with pytest.raises(familias.RejillaNoCuadra):
        familias.corregidas(celdas, _la_suya(celdas.assign(p_corregida=0.5)))
    with pytest.raises(familias.RejillaNoCuadra):
        familias.corregidas(celdas, _la_suya(celdas.assign(podia_destacar=False)))
    with pytest.raises(familias.RejillaNoCuadra):
        familias.corregidas(celdas, _la_suya(celdas.assign(m=12)))


def test_una_celda_sin_valor_p_no_tiene_familias():
    celdas = datos.celdas(_filas())
    sin_p = celdas[celdas["medida"] == "faltas"].iloc[0]
    with pytest.raises(ValueError):
        familias.corregidas(celdas, sin_p)


def _clubes(filas: list[dict]) -> dict:
    celdas = datos.celdas(filas)
    tabla = familias.clubes_iguales(celdas, _la_suya(celdas))
    assert list(tabla.columns) == familias.CLUBES
    por_fila = tabla.set_index(["ambito", "quienes"])
    return {clave: tuple(int(valor) for valor in fila) for clave, fila in por_fila.iterrows()}


def test_clubes_con_alguna_igual():
    assert _clubes(_filas()) == {
        ("liga", "todos"): (1, 1, 0, 1),
        ("cinco_ligas", "todos"): (2, 1, 0, 1),
        ("liga", "completos"): (0, 0, 0, 0),
        ("cinco_ligas", "completos"): (1, 0, 0, 0),
    }


def test_un_club_es_liga_y_club():
    filas = [*_filas(), datos.celda("Otro", "EN1", "penaltis", 2014, 2016, 0.001, 0.1)]
    clubes = _clubes(filas)
    assert clubes[("liga", "todos")] == (1, 1, 0, 1)
    assert clubes[("cinco_ligas", "todos")] == (3, 2, 1, 1)
    assert clubes[("cinco_ligas", "completos")] == (2, 1, 1, 0)


def test_un_club_puede_estar_a_favor_y_en_contra():
    filas = [*_filas(), datos.celda("Otro", LIGA, "penaltis", 2013, 2015, 0.004, 0.1)]
    assert _clubes(filas)[("liga", "todos")] == (1, 1, 1, 1)


def test_otra_medida_u_otra_longitud_no_cuentan():
    filas = [
        *_filas(),
        datos.celda("Cuarto", LIGA, "expulsiones", 2015, 2017, 0.001, 0.1),
        datos.celda("Cuarto", LIGA, "penaltis", 2015, 2015, 0.001, 0.1),
    ]
    assert _clubes(filas)[("liga", "todos")] == (1, 1, 0, 1)


def test_de_las_celdas_reune_las_de_cada_hecho():
    celdas = datos.celdas(_filas())
    suyas = {"uno": _la_suya(celdas), "otro": _la_suya(celdas, 2018, 2020)}
    corregidas, clubes = familias.de_las_celdas(celdas, suyas)
    assert list(corregidas.columns) == ["hecho", *familias.CORREGIDAS]
    assert list(clubes.columns) == ["hecho", *familias.CLUBES]
    assert corregidas["hecho"].tolist() == ["uno"] * 9 + ["otro"] * 9
    assert clubes["hecho"].tolist() == ["uno"] * 4 + ["otro"] * 4
    del_b = corregidas[(corregidas["hecho"] == "otro") & (corregidas["familia"] == "sola")]
    assert del_b["p"].tolist() == [0.50]


def test_una_medida_secundaria_no_tiene_la_familia_de_las_principales():
    celdas = datos.celdas(_filas())
    de_faltas = celdas[(celdas["club"] == "Tercero") & (celdas["medida"] == "faltas")].iloc[0]
    assert familias.miembros(celdas, de_faltas, "club_principales") is None
    tabla = familias.corregidas(celdas, de_faltas)
    assert len(tabla) == 8 and "club_principales" not in set(tabla["familia"])


def test_la_celda_tiene_que_estar_en_sus_familias():
    celdas = datos.celdas(_filas())
    de_otra_tabla = _la_suya(celdas).copy()
    de_otra_tabla["liga"] = "EN1"
    with pytest.raises(ValueError):
        familias.corregidas(celdas, de_otra_tabla)


def test_sin_celdas_no_hay_familias_ni_clubes():
    corregidas, clubes = familias.de_las_celdas(datos.celdas(_filas()), {})
    assert corregidas.empty and list(corregidas.columns) == ["hecho", *familias.CORREGIDAS]
    assert clubes.empty and list(clubes.columns) == ["hecho", *familias.CLUBES]
