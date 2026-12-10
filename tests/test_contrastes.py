"""Contrastes: la fila de cada contraste, sus repeticiones, la corrección y los veredictos."""

import itertools

import numpy as np
import pandas as pd
import pytest

from arbitraje import contrastes, europa, mecanismo, modelo, placebos
from arbitraje.contrastes import (
    ARCHIVO,
    COLUMNAS,
    LADOS,
    SIN_CONTRASTE,
    fila_de_mecanismo,
    fila_de_placebos,
    fila_europea,
    periodo,
    protegida,
    repeticiones,
    sin_el_club,
)
from arbitraje.esquema import COLUMNAS_PARTIDOS, COLUMNAS_RECUENTOS
from arbitraje.manifiesto import RAIZ
from arbitraje.modelo import COLUMNAS_SALDOS
from arbitraje.tabla import MEDIDAS, tabla_de_equipos

PERIODO_A = tuple(range(2006, 2018))
PERIODO_B = tuple(range(2018, 2026))
CLUB = "c0"


def _saldos(clubes=40, temporadas=range(2006, 2026), partidos=10, semilla=1, liga="ES1", prefijo="c", media=0.0):
    """Saldos sintéticos: `partidos` filas por club y temporada, con varianza esperada 0,25."""
    rng = np.random.default_rng(semilla)
    equipos = [f"{prefijo}{i}" for i in range(clubes)]
    filas = [(equipo, t) for equipo in equipos for t in temporadas for _ in range(partidos)]
    tabla = pd.DataFrame(filas, columns=["equipo", "temporada"])
    tabla["id_partido"] = [f"p{i}" for i in range(len(tabla))]
    tabla["liga"], tabla["fecha"], tabla["rival"], tabla["arbitro"] = liga, "2010-01-01", "x", None
    tabla["anomalia"] = rng.normal(media, 0.5, len(tabla))
    tabla["esperado_propio"], tabla["esperado_rival"], tabla["varianza"] = 0.125, 0.125, 0.25
    return tabla[list(COLUMNAS_SALDOS)]


def _dominios(saldos, semilla=2):
    rng = np.random.default_rng(semilla)
    claves = saldos[["liga", "temporada", "equipo"]].drop_duplicates().reset_index(drop=True)
    return claves.assign(dominio=rng.normal(0, 50, len(claves)))


def test_periodo_con_barra():
    assert periodo(tuple(range(2005, 2018))) == "2005/06–2017/18"
    assert periodo((2018, 1999, 2009)) == "1999/00–2018/19"
    assert periodo((2020,)) == "2020/21"


def test_las_columnas_son_las_del_plan():
    assert COLUMNAS == (
        "id", "fecha", "bloque", "tipo", "hipotesis", "medida", "repeticion", "periodo", "temporadas",
        "partidos", "partidos_europa", "veteranos", "nuevos", "sin_arbitro", "comparables", "clubes", "banda",
        "efecto", "ic_bajo", "ic_alto", "estadistico", "p", "p_clubes", "p_sin_tipificar", "dispersion", "icc",
        "optimista", "p_decide", "p_corregida", "puesto", "detectable_min", "detectable_max", "veredicto",
        "robustez", "motivo", "commit", "publicado",
    )  # fmt: skip


def test_archivos_y_lados_de_cada_repeticion():
    assert ARCHIVO == {
        "principal": "principal", "sin_recambio": "sin_recambio", "sin_publico": "sin_publico",
        "sin_completadas": "sin_completadas", "con_estadisticas": "con_estadisticas",
        "con_tiros": "principal_con_tiros", "sin_elo": "principal_sin_elo",
        "solo_grupos": "principal_solo_grupos", "misma_fuente": "principal_misma_fuente",
    }  # fmt: skip
    assert LADOS == {
        "principal": ("principal", "principal"), "sin_recambio": ("sin_recambio", "principal"),
        "sin_completadas": ("sin_completadas", "principal"), "con_estadisticas": ("con_estadisticas", "principal"),
        "sin_publico": ("sin_publico", "sin_publico"), "sin_elo": ("principal", "sin_elo"),
        "solo_grupos": ("principal", "solo_grupos"), "misma_fuente": ("misma_fuente", "principal"),
    }  # fmt: skip
    assert SIN_CONTRASTE == (placebos.SinComparables, mecanismo.SinGrupo, europa.SinPartidos)


def test_fila_de_placebos_lleva_denominador_comparables_y_las_dos_p():
    saldos = _saldos()
    dominios = _dominios(saldos)
    f = fila_de_placebos("A", "penaltis", "principal", saldos, dominios, CLUB, PERIODO_A, n=200)
    assert set(f) == set(COLUMNAS)
    assert (f["id"], f["hipotesis"], f["medida"], f["repeticion"]) == ("A-penaltis-principal", "A", "penaltis", "principal")
    assert f["periodo"] == "2006/07–2017/18"
    assert f["partidos"] == 10 * len(PERIODO_A) and f["temporadas"] == len(PERIODO_A)
    assert f["comparables"] >= len(PERIODO_A) and 0 < f["p"] <= 1 and 0 < f["p_clubes"] <= 1
    # El estadístico es el tipificado y el efecto, la anomalía media por partido.
    club_temporadas = placebos.por_club_temporada(saldos)
    suyas = club_temporadas[(club_temporadas["equipo"] == CLUB) & club_temporadas["temporada"].isin(PERIODO_A)]
    assert f["estadistico"] == pytest.approx(placebos.tipificado(suyas))
    assert f["efecto"] == pytest.approx(placebos.estadistico(suyas))
    assert f["ic_bajo"] <= f["efecto"] <= f["ic_alto"]
    # Los clubes son los comparables, sin contar al contrastado.
    elegidas, banda = placebos.comparables(club_temporadas, dominios, CLUB, PERIODO_A)
    assert f["clubes"] == elegidas["equipo"].nunique() and f["comparables"] == len(elegidas)
    assert f["banda"] == banda and 1 <= f["puesto"] <= f["clubes"] + 1
    assert f["optimista"] in (True, False) and f["icc"] >= 0
    # Lo que no es de este contraste, y lo que se decide después, queda vacío.
    for vacia in ("partidos_europa", "veteranos", "nuevos", "sin_arbitro", "p_sin_tipificar", "dispersion",
                  "p_decide", "p_corregida", "veredicto", "robustez", "motivo", "fecha", "commit", "publicado"):  # fmt: skip
        assert f[vacia] is None, vacia


def test_el_tamano_sigue_a_las_temporadas_que_le_quedan_al_club():
    saldos = _saldos()
    sin_publico = saldos[~saldos["temporada"].isin([2019, 2020])]
    f = fila_de_placebos("B", "penaltis", "sin_publico", sin_publico, _dominios(saldos), CLUB, PERIODO_B, n=200)
    assert f["id"] == "B-penaltis-sin_publico"
    assert f["temporadas"] == 6 and f["partidos"] == 60
    # El periodo es el del contraste principal (decisión o).
    assert f["periodo"] == "2018/19–2025/26"


def _de_mecanismo(veteranos=15, nuevos=15, sin_arbitro=2, semilla=3):
    """Partidos del club desde 2018/19: con un veterano, con un nuevo y sin árbitro, por temporada."""
    rng = np.random.default_rng(semilla)
    filas = []
    for temporada in PERIODO_B:
        filas += [(temporada, "v")] * veteranos + [(temporada, "n")] * nuevos + [(temporada, None)] * sin_arbitro
    tabla = pd.DataFrame(filas, columns=["temporada", "arbitro"])
    tabla["equipo"], tabla["liga"] = CLUB, "ES1"
    tabla["anomalia"] = rng.normal(0, 0.5, len(tabla))
    partidos = pd.DataFrame({
        "liga": "ES1", "estado": "jugado", "fecha": ["2017-09-01", "2019-09-01"], "arbitro": ["v", "n"],
    })  # fmt: skip
    return tabla, partidos


def test_fila_de_mecanismo_cuenta_veteranos_nuevos_y_sin_arbitro():
    saldos, partidos = _de_mecanismo()
    f = fila_de_mecanismo("penaltis", "principal", saldos, partidos, CLUB, PERIODO_B, n=200)
    assert set(f) == set(COLUMNAS)
    assert (f["id"], f["hipotesis"]) == ("C-penaltis-principal", "C")
    assert (f["veteranos"], f["nuevos"], f["sin_arbitro"]) == (120, 120, 16)
    assert f["partidos"] == 256 and f["temporadas"] == 8 and f["periodo"] == "2018/19–2025/26"
    esperada = mecanismo.contraste(saldos, partidos, CLUB, n=200)
    assert f["efecto"] == f["estadistico"] == pytest.approx(esperada["diferencia"])
    assert f["p"] == esperada["p"] and 0 < f["p"] <= 1
    assert (f["ic_bajo"], f["ic_alto"]) == (esperada["ic_bajo"], esperada["ic_alto"])
    assert f["p_clubes"] is None and f["comparables"] is None and f["optimista"] is None


def test_fila_de_mecanismo_sin_un_grupo_queda_sin_contraste():
    saldos, partidos = _de_mecanismo(nuevos=0)
    with pytest.raises(mecanismo.SinGrupo):
        fila_de_mecanismo("penaltis", "principal", saldos, partidos, CLUB, PERIODO_B, n=200)


def _europeos(clubes, partidos_europa=8, semilla=5):
    """Saldos de liga y de Europa de `clubes` clubes en el periodo B: 10 y `partidos_europa` por temporada."""
    liga = _saldos(clubes=clubes, temporadas=PERIODO_B, semilla=semilla)
    de_europa = _saldos(clubes=clubes, temporadas=PERIODO_B, partidos=partidos_europa, semilla=semilla + 1, liga="UCL")
    return liga, de_europa


def test_fila_europea_con_menos_de_20_comparables_es_descriptiva():
    liga, de_europa = _europeos(clubes=15)
    f = fila_europea("B", "amarillas_por_falta", "principal", liga, de_europa, CLUB, PERIODO_B, n=200)
    assert f["p"] is None and f["p_sin_tipificar"] is None and f["veredicto"] == "descriptivo"
    assert f["comparables"] == 14 and f["efecto"] is not None


def test_fila_europea_lleva_los_dos_denominadores_el_efecto_y_las_dos_p():
    liga, de_europa = _europeos(clubes=26)
    f = fila_europea("B", "penaltis", "principal", liga, de_europa, CLUB, PERIODO_B, n=200)
    assert set(f) == set(COLUMNAS)
    assert (f["id"], f["hipotesis"]) == ("europa-B-penaltis-principal", "B")
    assert f["periodo"] == "2018/19–2025/26" and f["temporadas"] == 8
    assert (f["partidos"], f["partidos_europa"], f["comparables"]) == (80, 64, 25)
    dif = europa.diferencias(liga, de_europa, PERIODO_B)
    esperada = europa.contraste(dif, CLUB)
    assert f["efecto"] == pytest.approx(esperada["diferencia"])
    assert f["estadistico"] == pytest.approx(esperada["tipificada"])
    assert f["p"] == esperada["p"] and f["p_sin_tipificar"] == esperada["p_sin_tipificar"]
    assert f["dispersion"] == pytest.approx(esperada["dispersion"]) and f["puesto"] == esperada["puesto"]
    assert f["ic_bajo"] <= f["efecto"] <= f["ic_alto"]
    assert f["veredicto"] is None and f["p_clubes"] is None and f["clubes"] is None


def test_solo_grupos_usa_los_clubes_que_se_le_pasan():
    # En la fase de grupos nadie llega a 30 partidos: sin los clubes del principal queda descriptivo.
    liga, de_europa = _europeos(clubes=26, partidos_europa=3)
    sola = fila_europea("B", "penaltis", "solo_grupos", liga, de_europa, CLUB, PERIODO_B, n=200)
    assert sola["veredicto"] == "descriptivo" and sola["comparables"] == 0
    del_principal = {f"c{i}" for i in range(23)}
    f = fila_europea("B", "penaltis", "solo_grupos", liga, de_europa, CLUB, PERIODO_B, clubes=del_principal, n=200)
    assert f["id"] == "europa-B-penaltis-solo_grupos"
    assert f["comparables"] == 22 and 0 < f["p"] <= 1 and f["veredicto"] is None
    assert f["partidos_europa"] == 24


def test_fila_europea_sin_partidos_europeos_del_club_lanza_sin_partidos():
    liga, de_europa = _europeos(clubes=26)
    with pytest.raises(europa.SinPartidos):
        fila_europea("B", "penaltis", "principal", liga, de_europa[de_europa["equipo"] != CLUB], CLUB, PERIODO_B, n=200)


def test_un_motivo_previsto_deja_la_fila_sin_contraste():
    def falla():
        raise placebos.SinComparables("x")

    f = protegida(falla, {"id": "A-penaltis-sin_publico", "medida": "penaltis"})
    assert f["veredicto"] == "sin contraste" and f["motivo"] == "SinComparables"
    assert f["id"] == "A-penaltis-sin_publico" and f["medida"] == "penaltis"
    assert set(f) == set(COLUMNAS) and f["p"] is None


def test_si_se_calcula_protegida_devuelve_la_fila_tal_cual():
    assert protegida(lambda: {"id": "x", "p": 0.5}, {"id": "x"}) == {"id": "x", "p": 0.5}


def test_cualquier_otro_error_sale():
    with pytest.raises(KeyError):
        protegida(lambda: {}["x"], {})


def _ajustes():
    """Las filas de hoy de `analisis/004-elo-y-modelo/modelo.csv`, más la de la misma fuente."""
    de_liga = {
        "penaltis": ("sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas"),
        "expulsiones": ("sin_recambio", "sin_publico"),
        "amarillas_por_falta": ("sin_publico",),
        "faltas": ("sin_publico",),
        "penaltis_por_tiro": ("sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas"),
    }
    filas = []
    for medida, variantes in de_liga.items():
        filas.append(("liga", medida, "principal", "base"))
        if MEDIDAS[medida].principal:
            filas.append(("liga", medida, "principal", "con_tiros"))
        filas += [("liga", medida, variante, "base") for variante in variantes]
    filas.append(("liga", "amarillas_por_falta", "principal", "misma_fuente"))
    for medida in europa.MEDIDAS:
        filas += [("europa", medida, "principal", e) for e in ("base", "sin_elo", "solo_grupos")]
        filas.append(("europa", medida, "sin_publico", "base"))
    return pd.DataFrame(filas, columns=["ambito", "medida", "variante", "especificacion"])


def test_repeticiones_salen_de_la_tabla_de_ajustes():
    ajustes = _ajustes()
    assert repeticiones(ajustes, "liga", "expulsiones") == ("sin_recambio", "sin_publico", "con_tiros", "sin_club")
    assert repeticiones(ajustes, "liga", "penaltis") == (
        "sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas", "con_tiros", "sin_club",
    )  # fmt: skip
    assert repeticiones(ajustes, "liga", "faltas") == ("sin_publico",)
    assert "sin_club" not in repeticiones(ajustes, "liga", "penaltis_por_tiro")
    assert repeticiones(ajustes, "europa", "amarillas_por_falta") == (
        "sin_publico", "sin_elo", "solo_grupos", "misma_fuente",
    )  # fmt: skip
    assert repeticiones(ajustes, "europa", "penaltis") == (
        "sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas", "sin_elo", "solo_grupos",
    )  # fmt: skip


def test_la_misma_fuente_es_una_repeticion_del_control_europeo_y_no_de_la_liga():
    assert repeticiones(_ajustes(), "liga", "amarillas_por_falta") == ("sin_publico",)


def test_una_repeticion_que_no_se_conoce_detiene():
    ajustes = pd.concat([_ajustes(), pd.DataFrame([("liga", "faltas", "inventada", "base")], columns=_ajustes().columns)])
    with pytest.raises(ValueError, match="inventada"):
        repeticiones(ajustes, "liga", "faltas")


def _liga(semilla=7):
    """Seis clubes a doble vuelta en dos temporadas, con sus amarillas, sus faltas y su Elo."""
    rng = np.random.default_rng(semilla)
    partidos, recuentos, elos = [], [], []
    for temporada in (2016, 2017):
        for i, j in itertools.permutations(range(6), 2):
            ident = f"p{temporada}-{i}-{j}"
            partidos.append((ident, "ES1", temporada, f"{temporada}-09-01", f"c{i}", f"c{j}", 1, 0, "jugado", "arb", "f"))
            elos.append((ident, 1500 + 60 * i + rng.normal(0, 10), 1500 + 60 * j + rng.normal(0, 10)))
            for club in (f"c{i}", f"c{j}"):
                recuentos.append((ident, club, "amarillas", int(rng.poisson(2.5)), "f"))
                recuentos.append((ident, club, "faltas", int(rng.poisson(14)) + 1, "f"))
    return (
        pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS)),
        pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS)),
        pd.DataFrame(elos, columns=["id_partido", "elo_local", "elo_visitante"]),
    )


def test_sin_el_club_ajusta_sin_sus_partidos_y_da_saldos_de_todos():
    partidos, recuentos, elos = _liga()
    medida, entran = MEDIDAS["amarillas_por_falta"], {("ES1", 2016), ("ES1", 2017)}
    saldos = sin_el_club(partidos, recuentos, elos, entran, medida, CLUB)
    assert list(saldos.columns) == list(COLUMNAS_SALDOS)
    tabla, _ = tabla_de_equipos(partidos, recuentos, elos, medida, entran)
    # Lleva los saldos de todos los partidos, también los del club.
    assert len(saldos) == len(tabla) == 120 and (saldos["equipo"] == CLUB).sum() == 20
    sin_sus_partidos = modelo.ajustar(tabla, sin_club=CLUB)
    esperados = modelo.saldos(tabla, modelo.esperado(sin_sus_partidos, tabla), medida, alfa=sin_sus_partidos.alfa)
    pd.testing.assert_frame_equal(saldos, esperados)
    con_todos = modelo.ajustar(tabla)
    de_todos = modelo.saldos(tabla, modelo.esperado(con_todos, tabla), medida, alfa=con_todos.alfa)
    assert not np.allclose(saldos["anomalia"], de_todos["anomalia"])


def test_el_modulo_no_imprime_ni_escribe():
    texto = (RAIZ / "src" / "arbitraje" / "contrastes.py").read_text(encoding="utf-8")
    assert "print(" not in texto and ".to_csv(" not in texto
    assert contrastes.LIGA == "ES1"
