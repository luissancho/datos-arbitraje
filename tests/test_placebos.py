"""Dominio, comparables y contraste por placebos."""

import numpy as np
import pandas as pd
import pytest

from arbitraje import placebos
from arbitraje.placebos import (
    SinComparables,
    comparables,
    conjuntos,
    contraste,
    dominio,
    estadistico,
    icc,
    intervalo,
    p_por_clubes,
    por_club_temporada,
    puesto,
    tipificado,
    valor_p,
)

PERIODO = tuple(range(2018, 2026))


def _universo(
    clubes, temporadas=PERIODO, semilla=0, entre_clubes=0.0, ruido=1.0, dominios=None, prefijo="c"
):
    """Club-temporadas sintéticas de 38 partidos, con la varianza de su suma, y sus dominios."""
    rng = np.random.default_rng(semilla)
    filas, de_dominio = [], []
    for i in range(clubes):
        propio = rng.normal(0, entre_clubes) if entre_clubes else 0.0
        suyo = rng.normal(0, 50) if dominios is None else dominios[i]
        for temporada in temporadas:
            club = f"{prefijo}{i}"
            filas.append(
                (
                    "ES1",
                    temporada,
                    club,
                    38,
                    38 * (propio + rng.normal(0, ruido)),
                    (38 * ruido) ** 2,
                )
            )
            de_dominio.append(("ES1", temporada, club, suyo))
    return (
        pd.DataFrame(
            filas, columns=["liga", "temporada", "equipo", "partidos", "suma", "varianza"]
        ),
        pd.DataFrame(de_dominio, columns=["liga", "temporada", "equipo", "dominio"]),
    )


def _iguales(n, suma=0.0):
    return pd.DataFrame(
        {
            "liga": "ES1",
            "temporada": 2018,
            "equipo": [f"c{i}" for i in range(n)],
            "partidos": 38,
            "suma": suma,
            "varianza": 38.0,
        }
    )


def test_dominio_es_la_diferencia_con_la_media_de_su_liga():
    equipos = pd.DataFrame({
        "liga": "ES1", "temporada": 2010, "equipo": ["x", "x", "y", "y"], "elo": [1650.0, 1550.0, 1380.0, 1420.0],
    })  # fmt: skip
    d = dominio(equipos).set_index("equipo")["dominio"]
    assert d["x"] == pytest.approx(100.0) and d["y"] == pytest.approx(-100.0)


def test_por_club_temporada_y_estadistico():
    saldos = pd.DataFrame({
        "liga": "ES1", "temporada": [2010, 2010, 2010, 2011], "equipo": ["x", "x", "y", "x"],
        "anomalia": [0.5, -0.1, 0.2, 1.0], "varianza": [0.3, 0.5, 0.2, 0.6],
    })  # fmt: skip
    t = por_club_temporada(saldos)
    assert [tuple(f) for f in t.itertuples(index=False)] == [
        ("ES1", 2010, "x", 2, pytest.approx(0.4), pytest.approx(0.8)),
        ("ES1", 2010, "y", 1, pytest.approx(0.2), pytest.approx(0.2)),
        ("ES1", 2011, "x", 1, pytest.approx(1.0), pytest.approx(0.6)),
    ]
    assert estadistico(t[t["equipo"] == "x"]) == pytest.approx(1.4 / 3)
    # Protocolo v1.5: la suma de las anomalías entre la raíz de la suma de sus varianzas.
    assert tipificado(t[t["equipo"] == "x"]) == pytest.approx(1.4 / np.sqrt(1.4))


def test_el_club_contrastado_no_es_comparable_de_si_mismo():
    club_temporadas, dominios = _universo(40, temporadas=range(2005, 2026))
    elegidas, _ = comparables(club_temporadas, dominios, "c0", PERIODO)
    assert "c0" not in set(elegidas["equipo"])
    # valen las temporadas de fuera del periodo
    assert elegidas["temporada"].min() < 2018


def test_la_banda_se_ensancha_de_0_1_en_0_1_hasta_100():
    repartidos = list(np.linspace(-150, 150, 150)) + [0.0]
    club_temporadas, dominios = _universo(151, temporadas=(2018,), dominios=repartidos)
    elegidas, banda = comparables(club_temporadas, dominios, "c150", (2018,))
    tipica = dominios["dominio"].std()
    assert len(elegidas) >= 100 and banda > 0.5
    assert banda * 10 == pytest.approx(round(banda * 10))
    assert (
        dominios.loc[dominios["equipo"] != "c150", "dominio"].abs() < (banda - 0.1) * tipica
    ).sum() < 100


def test_universo_con_menos_de_100_los_usa_todos():
    club_temporadas, dominios = _universo(31, temporadas=(2018,))
    elegidas, _ = comparables(club_temporadas, dominios, "c0", (2018,))
    assert len(elegidas) == 30


def test_dominios_todos_iguales_no_se_queda_colgado():
    club_temporadas, dominios = _universo(31, temporadas=(2018,), dominios=[0.0] * 31)
    assert len(comparables(club_temporadas, dominios, "c0", (2018,))[0]) == 30


def test_menos_comparables_que_temporadas_detiene():
    club_temporadas, dominios = _universo(1)
    otro = pd.DataFrame(
        [("ES1", t, "c1", 38, 0.0, 38.0) for t in (2018, 2019)], columns=club_temporadas.columns
    )
    sus_dominios = otro[["liga", "temporada", "equipo"]].assign(dominio=0.0)
    with pytest.raises(SinComparables):
        comparables(
            pd.concat([club_temporadas, otro]), pd.concat([dominios, sus_dominios]), "c0", PERIODO
        )
    with pytest.raises(SinComparables):
        conjuntos(_iguales(5), 8)


def test_valor_p_extremos():
    assert valor_p(1.0, _iguales(40), 8) == pytest.approx(1 / 10_001)
    assert valor_p(0.0, _iguales(40), 8) == 1.0


def test_valor_p_es_reproducible_y_bilateral():
    club_temporadas, _ = _universo(60)
    assert valor_p(0.3, club_temporadas, 8, n=500) == valor_p(0.3, club_temporadas, 8, n=500)
    assert valor_p(0.3, club_temporadas, 8, n=500) == valor_p(-0.3, club_temporadas, 8, n=500)


def test_valor_p_uniforme_sin_efecto():
    club_temporadas, dominios = _universo(400, semilla=7)
    valores = [
        contraste(club_temporadas, dominios, f"c{i}", PERIODO, n=300)["p"] for i in range(200)
    ]
    assert 0.02 <= np.mean(np.array(valores) < 0.05) <= 0.09


def test_el_tamano_es_el_de_las_temporadas_que_quedan(monkeypatch):
    club_temporadas, dominios = _universo(60)
    quitada = (club_temporadas["equipo"] == "c0") & (club_temporadas["temporada"] == 2024)
    vistos = []
    original = placebos.conjuntos
    monkeypatch.setattr(
        placebos,
        "conjuntos",
        lambda comp, tamano, **k: vistos.append(tamano) or original(comp, tamano, **k),
    )
    resultado = contraste(club_temporadas[~quitada], dominios, "c0", PERIODO, n=200)
    assert resultado["temporadas"] == 7 and vistos == [7] and resultado["partidos"] == 7 * 38


def test_puesto_del_mayor_es_el_primero():
    comp = pd.DataFrame({
        "equipo": ["a", "a", "b", "c"], "partidos": 38, "suma": [3.0, 5.0, 1.0, -3.0], "varianza": [8.0, 8.0, 4.0, 9.0],
    })  # fmt: skip
    assert puesto(2.5, comp) == (1, 4)
    assert puesto(1.0, comp) == (2, 4)  # el estadístico de a es 8 / 4 = 2
    assert puesto(-2.0, comp) == (4, 4)  # el de c es -1


def test_icc_alta_con_clubes_distintos_y_baja_con_ruido():
    distintos, _ = _universo(60, entre_clubes=1.0, ruido=0.1)
    ruido, _ = _universo(60)
    assert icc(distintos) > 0.8
    assert icc(ruido) < 0.1
    assert np.isnan(icc(_iguales(20)))  # ningún club repite temporada


def test_optimista_si_la_icc_supera_0_2():
    distintos, dominios = _universo(60, entre_clubes=1.0, ruido=0.1)
    ruido, _ = _universo(60)
    assert contraste(distintos, dominios, "c0", PERIODO, n=200)["optimista"] is True
    assert contraste(ruido, dominios, "c0", PERIODO, n=200)["optimista"] is False


def test_intervalo_contiene_el_efecto_y_es_reproducible():
    club_temporadas, dominios = _universo(60)
    suyas = club_temporadas[club_temporadas["equipo"] == "c0"]
    bajo, alto = intervalo(suyas)
    assert bajo < estadistico(suyas) < alto
    assert intervalo(suyas) == (bajo, alto)
    r = contraste(club_temporadas, dominios, "c0", PERIODO, n=200)
    assert set(r) == {
        "partidos",
        "temporadas",
        "efecto",
        "tipificado",
        "ic_bajo",
        "ic_alto",
        "p",
        "p_clubes",
        "puesto",
        "clubes",
        "comparables",
        "banda",
        "icc",
        "optimista",
    }


def test_el_estadistico_de_un_conjunto_es_el_tipificado():
    comp = pd.DataFrame(
        {"partidos": [38, 34, 38], "suma": [3.0, -1.0, 4.0], "varianza": [9.0, 4.0, 12.0]}
    )
    # Con tantas club-temporadas como el tamaño solo hay un conjunto: todas.
    assert conjuntos(comp, 3, n=5) == pytest.approx([6.0 / 5.0] * 5)
    # El de la versión 1.4, la anomalía media por partido, sigue disponible.
    assert conjuntos(comp, 3, n=5, por_partido=True) == pytest.approx([6.0 / 110] * 5)


def test_sin_efecto_el_contraste_no_depende_de_la_escala_de_los_comparables():
    # Dos ligas con el mismo dominio y distinto ruido: un club de la ruidosa no rechaza de más.
    tranquilos, sus_dominios = _universo(200, semilla=3)
    ruidosos, los_suyos = _universo(200, semilla=4, ruido=3.0, prefijo="d")
    club_temporadas, dominios = (
        pd.concat([tranquilos, ruidosos]),
        pd.concat([sus_dominios, los_suyos]),
    )
    valores = [
        contraste(club_temporadas, dominios, f"d{i}", PERIODO, n=300)["p"] for i in range(150)
    ]
    assert 0.02 <= np.mean(np.array(valores) < 0.05) <= 0.09


def test_el_contraste_da_el_efecto_por_partido_y_el_estadistico_tipificado():
    club_temporadas, dominios = _universo(60)
    resultado = contraste(club_temporadas, dominios, "c0", PERIODO, n=200)
    suyas = club_temporadas[club_temporadas["equipo"] == "c0"]
    assert resultado["efecto"] == pytest.approx(estadistico(suyas))
    assert resultado["tipificado"] == pytest.approx(tipificado(suyas))


def test_un_estadistico_sin_valor_detiene():
    """Un estadístico sin valor no es el más extremo: antes daba el valor p mínimo y el puesto 1."""
    with pytest.raises(ValueError, match="finito"):
        valor_p(float("nan"), _iguales(40), 8)
    with pytest.raises(ValueError, match="finito"):
        puesto(float("nan"), _iguales(40))


def _tres_clubes():
    """Comparables de tres clubes con estadístico tipificado 2, −3 y 0,5."""
    filas = [("a", 2018, 2.0, 1.0), ("b", 2018, -3.0, 2.0), ("b", 2019, -3.0, 2.0), ("c", 2018, 1.0, 4.0)]
    tabla = pd.DataFrame(filas, columns=["equipo", "temporada", "suma", "varianza"])
    return tabla.assign(liga="ES1", partidos=38)


def test_p_por_clubes_es_bilateral_y_suma_uno_arriba_y_abajo():
    """Plan 4, precisión 8: clubes con un estadístico tan extremo o más, en valor absoluto."""
    assert p_por_clubes(-2.5, _tres_clubes()) == pytest.approx(2 / 4)
    assert p_por_clubes(2.5, _tres_clubes()) == pytest.approx(2 / 4)
    assert p_por_clubes(4.0, _tres_clubes()) == pytest.approx(1 / 4)
    assert p_por_clubes(0.1, _tres_clubes()) == pytest.approx(4 / 4)


def test_p_por_clubes_cuenta_el_empate_como_tan_extremo():
    assert p_por_clubes(2.0, _tres_clubes()) == pytest.approx(3 / 4)


def test_p_por_clubes_con_un_observado_no_finito_detiene():
    with pytest.raises(ValueError, match="finito"):
        p_por_clubes(float("nan"), _tres_clubes())


def test_el_contraste_lleva_las_dos_p():
    club_temporadas, dominios = _universo(60)
    resultado = contraste(club_temporadas, dominios, "c0", PERIODO, n=200)
    elegidas, _ = comparables(club_temporadas, dominios, "c0", PERIODO)
    assert resultado["p_clubes"] == pytest.approx(p_por_clubes(resultado["tipificado"], elegidas))
    assert 0 < resultado["p_clubes"] <= 1 and 0 < resultado["p"] <= 1

