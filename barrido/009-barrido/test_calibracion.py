"""Calibración y nivel: conjuntos vectorizados, simulación, corrientes y caminos (plan 6b, tarea 4)."""

import numpy as np
import pandas as pd
import pytest
from calibracion import (
    COLUMNAS_CALIBRACION,
    COLUMNAS_DECIDE,
    COLUMNAS_NIVEL,
    Simulador,
    calibrar,
    decidir,
    destacadas,
    familia_de,
    generador,
    indices,
    preparar,
    recuentos_decide,
    resumir,
    sustituir,
    valores_p_clubes,
    valores_p_conjuntos,
    valores_p_puesto,
)
from datos_de_prueba import tasas
from metodo import Opciones, celda, corregir, p_por_puesto
from rejilla import celdas

from arbitraje import agregados, placebos

N_PRUEBA = 300


def _comparables(semilla=3, filas=40, clubes=10):
    rng = np.random.default_rng(semilla)
    return pd.DataFrame({
        "liga": "ES1",
        "temporada": np.arange(filas) % 7 + 2010,
        "equipo": [f"E-{i % clubes:010d}" for i in range(filas)],
        "partidos": 30,
        "suma": rng.normal(0, 5, filas),
        "varianza": rng.uniform(20, 40, filas),
    })  # fmt: skip


# --- Precisión 14: los conjuntos vectorizados -----------------------------------------------------


def test_los_indices_son_los_que_saca_placebos():
    comparables = _comparables()
    rng = np.random.default_rng(placebos.SEMILLA)
    esperados = [rng.choice(len(comparables), size=3, replace=False) for _ in range(N_PRUEBA)]
    assert (indices(len(comparables), 3, N_PRUEBA) == np.array(esperados)).all()


@pytest.mark.parametrize("tamano", [1, 3, 5])
@pytest.mark.parametrize("observado", [0.0, 0.7, -1.3, 2.5, 1e6])
def test_el_valor_p_vectorizado_es_el_de_placebos(tamano, observado):
    comparables = _comparables()
    de_placebos = placebos.valor_p(observado, comparables, tamano, n=N_PRUEBA)
    vectorizado = valores_p_conjuntos(
        np.array([observado]), comparables["suma"].to_numpy()[None, :], comparables["varianza"].to_numpy(),
        tamano, n=N_PRUEBA,
    )  # fmt: skip
    assert vectorizado[0] == de_placebos


def test_los_casos_que_no_dependen_del_azar():
    comparables = _comparables(filas=5)
    sumas, varianzas = comparables["suma"].to_numpy()[None, :], comparables["varianza"].to_numpy()
    # Por encima de todos los conjuntos: el suelo; en cero: uno. El conjunto de todas: siempre el mismo.
    assert valores_p_conjuntos(np.array([1e6]), sumas, varianzas, 3, n=N_PRUEBA)[0] == 1 / (N_PRUEBA + 1)
    assert valores_p_conjuntos(np.array([0.0]), sumas, varianzas, 3, n=N_PRUEBA)[0] == 1.0
    todas = placebos.tipificado(comparables)
    for observado in (abs(todas) * 0.99, abs(todas) * 1.01):
        assert valores_p_conjuntos(np.array([observado]), sumas, varianzas, 5, n=N_PRUEBA)[0] == (
            placebos.valor_p(observado, comparables, 5, n=N_PRUEBA)
        )


def test_muchos_conjuntos_simulados_a_la_vez_dan_lo_mismo_que_de_uno_en_uno():
    comparables = _comparables()
    rng = np.random.default_rng(9)
    sumas = rng.normal(0, 5, (6, len(comparables)))
    observados = rng.normal(0, 1.5, 6)
    juntos = valores_p_conjuntos(observados, sumas, comparables["varianza"].to_numpy(), 3, n=N_PRUEBA)
    for s in range(6):
        una = comparables.assign(suma=sumas[s])
        assert juntos[s] == placebos.valor_p(observados[s], una, 3, n=N_PRUEBA)


def test_el_valor_p_por_clubes_vectorizado_es_el_de_placebos():
    comparables = _comparables()
    grupos = pd.factorize(comparables["equipo"], sort=True)[0]
    for observado in (0.1, 1.2, -2.0):
        vectorizado = valores_p_clubes(
            np.array([observado]), comparables["suma"].to_numpy()[None, :], comparables["varianza"].to_numpy(), grupos
        )
        assert vectorizado[0] == pytest.approx(placebos.p_por_clubes(observado, comparables))


def test_el_valor_p_por_puesto_vectorizado_es_el_de_metodo():
    comparables = _comparables()
    vectorizado = valores_p_puesto(np.array([1.1]), comparables["suma"].to_numpy()[None, :], comparables["varianza"].to_numpy())
    assert vectorizado[0] == pytest.approx(p_por_puesto(1.1, comparables))


# --- La simulación -----------------------------------------------------------------------------


def _saldos(capa, medida):
    return pd.read_parquet(capa / "datos" / "modelo" / f"saldos_liga_{medida}_principal.parquet")


def _simulador(capa, medida):
    modelo = pd.read_csv(capa / "analisis" / "004-elo-y-modelo" / "modelo.csv")
    return Simulador(_saldos(capa, medida), medida, *familia_de(modelo, medida))


def test_cada_partido_se_simula_una_vez_y_el_rival_lleva_el_signo_contrario(capa):
    saldos = _saldos(capa, "expulsiones")
    simuladas = saldos.assign(anomalia=_simulador(capa, "expulsiones").anomalias(0))
    por_partido = simuladas.groupby("id_partido")["anomalia"].agg(["sum", "size"])
    assert (por_partido["size"] == 2).all()
    assert np.allclose(por_partido["sum"], 0.0)
    # El saldo de expulsiones es rival menos propio: sumándole lo esperado queda una resta de enteros.
    entero = simuladas["anomalia"] - (simuladas["esperado_propio"] - simuladas["esperado_rival"])
    assert np.allclose(entero, np.round(entero), atol=1e-9)


def test_las_anomalias_simuladas_son_recuento_menos_lo_esperado(capa):
    saldos = _saldos(capa, "penaltis_por_tiro")
    simuladas = _simulador(capa, "penaltis_por_tiro").anomalias(0)
    recuento = simuladas + saldos["esperado_propio"].to_numpy()
    assert np.allclose(recuento, np.round(recuento)) and (np.round(recuento) >= 0).all()
    # Sin saldo, cada fila se simula por su cuenta: las dos de un partido no suman cero.
    por_partido = saldos.assign(anomalia=simuladas).groupby("id_partido")["anomalia"].sum()
    assert not np.allclose(por_partido, 0.0)


def test_sin_efecto_la_anomalia_media_es_cero(capa):
    simulador = _simulador(capa, "faltas")
    medias = [simulador.anomalias(i).mean() for i in range(20)]
    assert abs(np.mean(medias)) < 0.05


def test_la_simulacion_no_depende_del_orden_de_las_filas(capa):
    saldos = _saldos(capa, "penaltis")
    modelo = pd.read_csv(capa / "analisis" / "004-elo-y-modelo" / "modelo.csv")
    barajadas = saldos.sample(frac=1.0, random_state=5).reset_index(drop=True)
    uno = Simulador(saldos, "penaltis", *familia_de(modelo, "penaltis")).sumas([0, 1])
    otro = Simulador(barajadas, "penaltis", *familia_de(modelo, "penaltis")).sumas([0, 1])
    assert np.allclose(uno, otro)


def test_un_conjunto_simulado_no_depende_de_cuantos_se_simulan(capa):
    simulador = _simulador(capa, "penaltis")
    assert np.array_equal(simulador.sumas([3]), simulador.sumas([0, 1, 2, 3])[3:])


def test_la_corriente_de_la_simulacion_no_es_la_de_los_conjuntos():
    de_los_conjuntos = np.random.default_rng(placebos.SEMILLA).random(5)
    assert not np.allclose(generador("penaltis", 0).random(5), de_los_conjuntos)
    assert not np.allclose(generador("penaltis", 0).random(5), generador("penaltis", 1).random(5))
    assert not np.allclose(generador("penaltis", 0).random(5), generador("faltas", 0).random(5))
    esperada = np.random.SeedSequence(placebos.SEMILLA).spawn(2)[1].spawn(2)[0].spawn(4)[3]
    assert np.allclose(generador("penaltis", 3).random(5), np.random.default_rng(esperada).random(5))


def test_el_ensayo_sustituye_la_anomalia_y_nada_mas(capa):
    saldos = _saldos(capa, "faltas")
    simulada = sustituir(saldos, _simulador(capa, "faltas"), 0)
    assert simulada.drop(columns="anomalia").equals(saldos.drop(columns="anomalia"))
    assert not np.allclose(simulada["anomalia"], saldos["anomalia"])


# --- Decisión, caminos y salidas ------------------------------------------------------------------


@pytest.fixture(scope="module")
def montaje(capa):
    medidas = ("penaltis", "faltas")
    saldos = {m: _saldos(capa, m) for m in medidas}
    rejilla = celdas(saldos, tasas())
    dominios = pd.read_parquet(capa / "datos" / "modelo" / "dominio.parquet")
    tablas = {m: placebos.por_club_temporada(s) for m, s in saldos.items()}
    decide = decidir(rejilla, tablas, dominios)
    simuladores = {m: _simulador(capa, m) for m in medidas}
    return saldos, rejilla, dominios, decide, simuladores


def test_decide_es_la_correlacion_de_los_comparables(montaje):
    saldos, _, dominios, decide, _ = montaje
    tabla = placebos.por_club_temporada(saldos["penaltis"])
    for fila in decide[decide["medida"] == "penaltis"].head(15).itertuples(index=False):
        suya = celda(tabla, dominios, fila.equipo, fila.desde, fila.desde + fila.ventana - 1, opciones=Opciones(n=50))
        assert fila.sin_contraste == (suya["veredicto"] == "sin contraste")
        if not fila.sin_contraste:
            assert fila.por_clubes == suya["por_clubes"]


def test_decide_csv_es_un_agregado(montaje):
    *_, decide, _ = montaje
    tabla = recuentos_decide(decide)
    agregados.exigir_agregado(tabla)
    assert list(tabla.columns) == list(COLUMNAS_DECIDE)
    assert int(tabla["celdas"].sum()) == len(decide)
    assert (tabla["por_clubes"] + tabla["por_conjuntos"] + tabla["sin_contraste"] == tabla["celdas"]).all()


def test_la_calibracion_sigue_el_camino_de_la_ejecucion(montaje):
    """Con el conjunto simulado 0 en lugar de la anomalía real, cada celda da el mismo valor p
    que `metodo.celda` con la decisión de `decide`, y la misma corrección."""
    saldos, rejilla, dominios, decide, simuladores = montaje
    opciones = Opciones(n=N_PRUEBA)
    preparadas = preparar(rejilla, simuladores, dominios, decide, opciones)
    p = calibrar(preparadas, simuladores, 1, opciones=opciones)[:, 0]
    tablas = {m: placebos.por_club_temporada(sustituir(s, simuladores[m], 0)) for m, s in saldos.items()}
    por_celda = decide.set_index(["liga", "equipo", "medida", "ventana", "desde"])
    de_la_ejecucion = []
    for fila in rejilla.itertuples(index=False):
        suya = celda(tablas[fila.medida], dominios, fila.equipo, fila.desde, fila.hasta, opciones=opciones)
        if suya["veredicto"] == "sin contraste":
            continue
        decidida = bool(por_celda.loc[(fila.liga, fila.equipo, fila.medida, fila.ventana, fila.desde), "por_clubes"])
        de_la_ejecucion.append(suya["p_clubes"] if decidida else suya["p"])
    assert len(de_la_ejecucion) == len(p)
    assert np.allclose(p, de_la_ejecucion, rtol=0, atol=1e-12)
    con_efecto = pd.DataFrame({"p_decide": de_la_ejecucion, "efecto": 1.0})
    assert destacadas(p[:, None])[:, 0].tolist() == corregir(con_efecto)["destacada"].tolist()


def test_el_orden_de_las_celdas_no_cambia_nada(montaje):
    _, rejilla, dominios, decide, simuladores = montaje
    opciones = Opciones(n=N_PRUEBA)
    preparadas = preparar(rejilla, simuladores, dominios, decide, opciones)
    p = calibrar(preparadas, simuladores, 2, opciones=opciones)
    orden = np.random.default_rng(1).permutation(len(preparadas))
    barajado = calibrar([preparadas[i] for i in orden], simuladores, 2, opciones=opciones)
    assert np.array_equal(barajado, p[orden])


def test_una_decision_que_falta_se_detiene(montaje):
    _, rejilla, dominios, decide, simuladores = montaje
    with pytest.raises(ValueError, match="decisión"):
        preparar(rejilla, simuladores, dominios, decide.iloc[1:])


def test_las_salidas_de_la_calibracion_y_del_nivel(montaje):
    _, rejilla, dominios, decide, simuladores = montaje
    opciones = Opciones(n=N_PRUEBA)
    preparadas = preparar(rejilla, simuladores, dominios, decide, opciones)
    calibracion, nivel = resumir(preparadas, calibrar(preparadas, simuladores, 4, opciones=opciones))
    for tabla, columnas in ((calibracion, COLUMNAS_CALIBRACION), (nivel, COLUMNAS_NIVEL)):
        agregados.exigir_agregado(tabla)
        assert list(tabla.columns) == list(columnas)
    total = calibracion[calibracion["medida"] == "total"].iloc[0]
    assert total["celdas"] == len(preparadas) and total["n_sim"] == 4
    assert total["p5"] <= total["media"] <= total["p95"]
    assert 0 <= total["alguna"] <= 1
    assert nivel.iloc[-1]["decide"] == "alguna"
    assert set(nivel["decide"]) <= {"conjuntos", "puesto", "clubes", "alguna"}
    assert nivel.loc[nivel["decide"] == "clubes", "dentro"].isna().all()


def test_la_opcion_iii_cambia_solo_las_ventanas_de_una_temporada(montaje):
    _, rejilla, dominios, decide, simuladores = montaje
    base = preparar(rejilla, simuladores, dominios, decide, Opciones(n=N_PRUEBA))
    con_iii = preparar(rejilla, simuladores, dominios, decide, Opciones(n=N_PRUEBA, puesto_en_una=True))
    for a, b in zip(base, con_iii, strict=True):
        if a.tamano == 1 and a.decide == "conjuntos":
            assert b.decide == "puesto"
        else:
            assert a.decide == b.decide


def test_las_sumas_por_club_y_temporada_son_las_de_placebos(capa):
    saldos = _saldos(capa, "penaltis")
    simulador = _simulador(capa, "penaltis")
    esperadas = placebos.por_club_temporada(sustituir(saldos, simulador, 0))["suma"].to_numpy()
    assert np.array_equal(simulador.sumas([0])[0], esperadas)


def test_calibrar_saca_los_indices_de_cada_combinacion_una_vez_y_los_suelta(montaje, monkeypatch):
    """Con un millón de conjuntos (opción ii), los índices de una combinación de comparables y
    tamaño ocupan decenas de MB: la calibración los saca una vez por medida y combinación, los
    usa en todas sus celdas y simulaciones, y no guarda más de una combinación a la vez."""
    import functools

    import calibracion

    _, rejilla, dominios, decide, simuladores = montaje
    opciones = Opciones(n=N_PRUEBA)
    preparadas = preparar(rejilla, simuladores, dominios, decide, opciones)
    original = calibracion.indices.__wrapped__
    sacadas, mayor = [], [0]

    @functools.cache
    def espia(comparables, tamano, n=calibracion.N, semilla=calibracion.SEMILLA):
        sacadas.append((comparables, tamano))
        return original(comparables, tamano, n, semilla)

    def con_tamano(*argumentos, **nombrados):
        salida = espia(*argumentos, **nombrados)
        mayor[0] = max(mayor[0], espia.cache_info().currsize)
        return salida

    con_tamano.cache_clear = espia.cache_clear
    monkeypatch.setattr(calibracion, "indices", con_tamano)
    p = calibrar(preparadas, simuladores, 3, opciones=opciones, trozo=2)
    combinaciones = {(c.medida, len(c.comparables), c.tamano) for c in preparadas if c.decide == "conjuntos"}
    assert len(sacadas) == len(combinaciones)
    assert mayor[0] == 1
    assert espia.cache_info().currsize == 0
    monkeypatch.undo()
    calibracion.indices.cache_clear()
    assert np.array_equal(p, calibrar(preparadas, simuladores, 3, opciones=opciones, trozo=25))
