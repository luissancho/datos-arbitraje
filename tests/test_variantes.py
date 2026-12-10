"""Variantes: sin recambio, sin público, sin completadas a mano y con estadísticas."""

import pandas as pd
import pytest

from arbitraje.esquema import COLUMNAS_PARTIDOS, COLUMNAS_RECUENTOS
from arbitraje.tabla import MEDIDAS
from arbitraje.variantes import (
    RecambioInesperado,
    VarianteNoAplica,
    aplican,
    aplicar,
    comprobar_recambios,
    con_misma_fuente,
    con_recambio,
)

FD, SM, TM, EST = "football_data", "sportmonks", "transfermarkt_datasets", "sportmonks_estadisticas"
CASOS = (("EN1", 2019), ("EN1", 2020), ("EN1", 2025), ("ES1", 2020), ("ES1", 2023), ("IT1", 2010))


def _datos():
    """Un partido por liga y temporada, con expulsiones y penaltis de los dos equipos."""
    partidos, recuentos = [], []
    for liga, temporada in CASOS:
        ident = f"{liga}-{temporada}"
        partidos.append((ident, liga, temporada, f"{temporada}-09-01", "a", "b", 1, 0, "jugado", None, "f"))
        rojas = TM if (liga, temporada) == ("EN1", 2025) else FD
        for equipo in ("a", "b"):
            recuentos.append((ident, equipo, "expulsiones", 0, rojas))
            recuentos.append((ident, equipo, "penaltis_favor", 1, SM))
            recuentos.append((ident, equipo, "tiros", 10, FD))
    alternativos = [("ES1-2023", "a", "penaltis_favor", 3, EST), ("ES1-2023", "b", "penaltis_favor", 0, EST)]
    return (
        pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS)),
        pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS)),
        pd.DataFrame(alternativos, columns=list(COLUMNAS_RECUENTOS)),
    )


def _ids(partidos):
    return set(partidos["id_partido"])


def test_con_recambio_sale_de_la_columna_fuente():
    partidos, recuentos, _ = _datos()
    assert con_recambio(partidos, recuentos, "expulsiones") == {("EN1", 2025)}
    assert con_recambio(partidos, recuentos, "penaltis_favor") == set()


def test_lista_que_no_es_la_cerrada_detiene(monkeypatch):
    partidos, recuentos, _ = _datos()
    monkeypatch.setattr("arbitraje.variantes.RECAMBIOS", {("expulsiones", "EN1", 2025): TM})
    comprobar_recambios(partidos, recuentos)
    otra = (recuentos["id_partido"] == "IT1-2010") & (recuentos["medida"] == "expulsiones")
    recuentos.loc[otra, "fuente"] = TM
    with pytest.raises(RecambioInesperado, match="expulsiones"):
        comprobar_recambios(partidos, recuentos)


def test_falta_un_recambio_de_la_lista_tambien_detiene(monkeypatch):
    partidos, recuentos, _ = _datos()
    monkeypatch.setattr(
        "arbitraje.variantes.RECAMBIOS", {("expulsiones", "EN1", 2025): TM, ("penaltis_favor", "ES1", 2020): EST}
    )
    with pytest.raises(RecambioInesperado, match="penaltis_favor"):
        comprobar_recambios(partidos, recuentos)


def test_sin_recambio_quita_la_liga_y_temporada_entera():
    partidos, recuentos, alternativos = _datos()
    p, r = aplicar("sin_recambio", MEDIDAS["expulsiones"], partidos, recuentos, alternativos)
    assert _ids(p) == _ids(partidos) - {"EN1-2025"}
    assert "EN1-2025" not in set(r["id_partido"]) and len(r) == len(recuentos) - 6


def test_sin_publico_quita_2019_y_2020_en_todas_las_ligas():
    partidos, recuentos, alternativos = _datos()
    p, r = aplicar("sin_publico", MEDIDAS["expulsiones"], partidos, recuentos, alternativos)
    assert _ids(p) == {"EN1-2025", "ES1-2023", "IT1-2010"} and set(r["id_partido"]) == _ids(p)


def test_sin_completadas_quita_la_premier_2020_solo_en_los_penaltis():
    partidos, recuentos, alternativos = _datos()
    p, _ = aplicar("sin_completadas", MEDIDAS["penaltis"], partidos, recuentos, alternativos)
    assert _ids(p) == _ids(partidos) - {"EN1-2020"}
    with pytest.raises(VarianteNoAplica):
        aplicar("sin_completadas", MEDIDAS["expulsiones"], partidos, recuentos, alternativos)


def test_con_estadisticas_sustituye_y_no_anade():
    partidos, recuentos, alternativos = _datos()
    p, r = aplicar("con_estadisticas", MEDIDAS["penaltis"], partidos, recuentos, alternativos)
    assert len(r) == len(recuentos) and _ids(p) == _ids(partidos)
    suyos = r[(r["id_partido"] == "ES1-2023") & (r["medida"] == "penaltis_favor")].sort_values("equipo")
    assert list(suyos["valor"]) == [3, 0] and set(suyos["fuente"]) == {EST}
    resto = r[(r["id_partido"] != "ES1-2023") & (r["medida"] == "penaltis_favor")]
    assert set(resto["fuente"]) == {SM}


def test_principal_no_cambia_nada():
    partidos, recuentos, alternativos = _datos()
    p, r = aplicar("principal", MEDIDAS["penaltis"], partidos, recuentos, alternativos)
    assert p is partidos and r is recuentos


def test_expulsiones_no_tiene_con_estadisticas_ni_sin_completadas():
    partidos, recuentos, alternativos = _datos()
    assert aplican(MEDIDAS["expulsiones"], partidos, recuentos, alternativos) == (
        "principal", "sin_recambio", "sin_publico")


def test_penaltis_por_tiro_hereda_las_de_penaltis():
    partidos, recuentos, alternativos = _datos()
    de_penaltis = aplican(MEDIDAS["penaltis"], partidos, recuentos, alternativos)
    assert de_penaltis == ("principal", "sin_publico", "sin_completadas", "con_estadisticas")
    assert aplican(MEDIDAS["penaltis_por_tiro"], partidos, recuentos, alternativos) == de_penaltis


def test_en_europa_solo_hay_principal_y_sin_publico():
    partidos, recuentos, alternativos = _datos()
    europeos = recuentos.assign(fuente=SM)
    assert aplican(MEDIDAS["expulsiones"], partidos, europeos, alternativos, europa=True) == (
        "principal", "sin_publico")


def test_con_misma_fuente_sustituye_enteras_sus_medidas_y_deja_las_demas():
    """Protocolo, sección 14: en la liga, las amarillas y las faltas de la fuente europea."""
    recuentos = pd.DataFrame(
        [
            ("p1", "a", "amarillas", 3, FD), ("p1", "a", "faltas", 12, FD), ("p1", "a", "penaltis_favor", 1, SM),
            # p2 no trae amarillas ni faltas en la otra fuente: se queda sin ellas, no con las de antes.
            ("p2", "a", "amarillas", 4, FD), ("p2", "a", "faltas", 15, FD),
        ],
        columns=list(COLUMNAS_RECUENTOS),
    )  # fmt: skip
    de_misma_fuente = pd.DataFrame(
        [("p1", "a", "amarillas", 2, SM), ("p1", "a", "faltas", 11, EST)], columns=list(COLUMNAS_RECUENTOS)
    )
    r = con_misma_fuente(recuentos, de_misma_fuente)
    assert list(r.columns) == list(COLUMNAS_RECUENTOS)
    assert sorted(tuple(f) for f in r.itertuples(index=False)) == [
        ("p1", "a", "amarillas", 2, SM),
        ("p1", "a", "faltas", 11, EST),
        ("p1", "a", "penaltis_favor", 1, SM),
    ]
    assert len(recuentos) == 5  # no modifica la tabla de entrada

