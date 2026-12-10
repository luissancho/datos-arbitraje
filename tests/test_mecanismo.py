"""Hipótesis C: veteranos frente a nuevos, con permutación dentro de cada temporada."""

import numpy as np
import pandas as pd
import pytest

from arbitraje.mecanismo import (
    SinGrupo,
    clasificar,
    contraste,
    descriptivo,
    diferencia,
    valor_p,
    veteranos,
)


def _partidos(*filas):
    """(liga, fecha, árbitro[, estado])."""
    datos = [
        {"id_partido": f"p{i}", "liga": liga, "fecha": fecha, "arbitro": arbitro, "estado": resto[0] if resto else "jugado"}
        for i, (liga, fecha, arbitro, *resto) in enumerate(filas)
    ]
    return pd.DataFrame(datos)


def _saldos(filas, equipo="c", liga="ES1"):
    """(temporada, árbitro, anomalía)."""
    tabla = pd.DataFrame(filas, columns=["temporada", "arbitro", "anomalia"])
    return tabla.assign(equipo=equipo, liga=liga)


def _temporadas(rng, desplazamiento=0.0, equipo="c", veteranos_por_temporada=19, nuevos_por_temporada=19):
    filas = []
    for temporada in range(2018, 2026):
        filas += [(temporada, "v", rng.normal(desplazamiento, 1)) for _ in range(veteranos_por_temporada)]
        filas += [(temporada, "n", rng.normal(0, 1)) for _ in range(nuevos_por_temporada)]
    return _saldos(filas, equipo=equipo)


ARBITROS = _partidos(("ES1", "2017-09-01", "v"), ("ES1", "2019-09-01", "n"))


def test_veterano_por_su_primer_partido_en_los_datos():
    partidos = _partidos(
        ("ES1", "2018-06-30", "x"), ("ES1", "2018-07-01", "y"), ("ES1", "2015-01-01", "z"), ("ES1", "2019-01-01", "z"),
        ("EN1", "2010-01-01", "w"), ("ES1", "2019-01-01", "w"), ("ES1", "2017-01-01", "u", "despachos"),
        ("ES1", "2019-01-01", "u"), ("ES1", "2019-01-01", None),
    )
    assert veteranos(partidos) == {"x", "z"}
    assert veteranos(partidos, liga="EN1") == {"w"}


def test_partidos_sin_arbitro_fuera_y_contados():
    saldos = _saldos([(2018, "v", 1.0), (2018, None, 5.0), (2018, "n", 0.0), (2019, None, 5.0)])
    clasificados, sin_arbitro = clasificar(saldos, {"v"})
    assert sin_arbitro == 2
    assert list(clasificados["grupo"]) == ["veterano", "nuevo"]
    assert diferencia(clasificados) == pytest.approx(1.0)


def test_temporada_con_un_solo_grupo_no_mueve_la_permutacion():
    # En 2018 solo hay veteranos, con anomalías altas; en 2019 las dos anomalías son iguales. Si las
    # etiquetas de 2018 se moviesen, la diferencia cambiaría y el valor p bajaría de 1.
    saldos = _saldos([(2018, "v", 10.0)] * 5 + [(2019, "v", 0.0), (2019, "n", 0.0)])
    clasificados, _ = clasificar(saldos, {"v"})
    assert valor_p(clasificados, n=500) == 1.0


def test_p_pequeno_con_grupos_muy_separados_y_alto_sin_diferencia():
    rng = np.random.default_rng(5)
    separados, _ = clasificar(_temporadas(rng, desplazamiento=1.0), {"v"})
    iguales, _ = clasificar(_temporadas(rng), {"v"})
    assert valor_p(separados, n=2000) < 0.01
    assert valor_p(iguales, n=2000) > 0.05
    assert valor_p(iguales, n=500) == valor_p(iguales, n=500)


def test_falta_un_grupo_detiene():
    clasificados, _ = clasificar(_saldos([(2018, "v", 1.0), (2019, "v", 0.0)]), {"v"})
    with pytest.raises(SinGrupo):
        diferencia(clasificados)
    with pytest.raises(SinGrupo):
        valor_p(clasificados)


def test_contraste_del_club_desde_2018():
    rng = np.random.default_rng(6)
    saldos = pd.concat([
        _temporadas(rng, desplazamiento=1.0),
        _saldos([(2017, "v", 99.0), (2020, None, 99.0)]),           # antes de 2018/19 y sin árbitro
        _temporadas(rng, equipo="otro"),
        _saldos([(2019, "v", 99.0)], liga="EN1"),                    # otra liga
    ], ignore_index=True)  # fmt: skip
    r = contraste(saldos, ARBITROS, "c", n=1000)
    assert (r["veteranos"], r["nuevos"], r["sin_arbitro"]) == (152, 152, 1)
    assert r["ic_bajo"] < r["diferencia"] < r["ic_alto"] and r["diferencia"] == pytest.approx(1.0, abs=0.3)
    assert r["p"] < 0.01
    assert set(r) == {"veteranos", "nuevos", "sin_arbitro", "diferencia", "ic_bajo", "ic_alto", "p"}


def test_descriptivo_exige_30_por_grupo():
    rng = np.random.default_rng(7)
    saldos = pd.concat([
        _temporadas(rng, equipo="a"),                                 # 152 y 152
        _temporadas(rng, equipo="b", nuevos_por_temporada=3),         # 152 y 24
    ], ignore_index=True)  # fmt: skip
    d = descriptivo(saldos, ARBITROS)
    assert list(d.columns) == ["equipo", "veteranos", "nuevos", "diferencia"]
    assert list(d["equipo"]) == ["a"] and tuple(d.iloc[0][["veteranos", "nuevos"]]) == (152, 152)
