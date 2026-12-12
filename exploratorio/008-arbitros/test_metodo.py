"""El método de árbitros con tablas de saldos hechas a mano (plan 5, tareas 2 a 4)."""

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest
from metodo import (
    FusionInvalida,
    SinParejas,
    cargar_fusiones,
    centro,
    colectivo,
    contraer,
    corregir,
    de_la_liga,
    dispersion,
    individual,
    parejas,
    permutaciones,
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


# --- Tarea 3: test colectivo ------------------------------------------------------------------


def sinteticos(semilla: int, *, desvio: float = 0.0, temporadas=(2010, 2011, 2012, 2013)):
    """Seis equipos y seis árbitros; cada equipo recibe diez veces por temporada a un rival y un
    árbitro al azar. La anomalía no depende del árbitro, salvo `desvio` en los partidos que A1
    dirige a E1, a favor de E1."""
    rng = np.random.default_rng(semilla)
    equipos = [codigo("E", n) for n in range(1, 7)]
    jueces = [codigo("A", n) for n in range(1, 7)]
    partidos, i = [], 0
    for temporada in temporadas:
        for local in equipos:
            for _ in range(10):
                visitante = rng.choice([e for e in equipos if e != local])
                arbitro = rng.choice(jueces)
                anomalia = rng.normal()
                if arbitro == A1 and E1 in (local, visitante):
                    anomalia += desvio if local == E1 else -desvio
                partidos.append(partido(i, "ES1", temporada, local, visitante, arbitro, anomalia))
                i += 1
    return tabla(partidos).sample(frac=1.0, random_state=semilla).reset_index(drop=True)


def tamanos_por_equipo_temporada(filas, asignacion):
    arbitro = filas["arbitro"].to_numpy() if asignacion is None else asignacion
    if asignacion is not None:
        codigos = np.array(sorted(filas["arbitro"].unique()))
        arbitro = codigos[asignacion]
    vista = pd.DataFrame({"e": filas["equipo"], "t": filas["temporada"], "a": arbitro})
    return vista.value_counts().sort_index().to_dict()


def test_la_dispersion_a_mano():
    # E1 tiene media 0; sus parejas, medias 1 y -1 con 5 partidos cada una. Las de E2, al revés.
    filas = tabla(
        [partido(i, "ES1", 2010, E1, E2, A1, 1.0) for i in range(5)]
        + [partido(i, "ES1", 2010, E1, E2, A2, -1.0) for i in range(5, 10)]
    )
    assert dispersion(filas) == pytest.approx(1.0)


def test_la_dispersion_solo_cuenta_las_parejas_del_minimo():
    filas = tabla(
        [partido(i, "ES1", 2010, E1, E2, A1, 1.0) for i in range(5)]
        + [partido(i, "ES1", 2010, E1, E2, A2, -5.0) for i in range(5, 9)]
    )
    # Media de E1: (5 - 20) / 9; solo cuentan las parejas de A1, con medias 1 y -1.
    media = (5 - 20) / 9
    assert dispersion(filas) == pytest.approx(((1 - media) ** 2 + (-1 + media) ** 2) / 2)


def test_la_permutacion_solo_baraja_dentro_de_equipo_y_temporada():
    filas = sinteticos(3)
    original = tamanos_por_equipo_temporada(filas, None)
    vistas = 0
    for bloque in permutaciones(filas, 50, 2026, bloque=20):
        for asignacion in bloque:
            assert tamanos_por_equipo_temporada(filas, asignacion) == original
            vistas += 1
    assert vistas == 50


def test_la_permutacion_cambia_algo():
    filas = sinteticos(3)
    codigos = np.array(sorted(filas["arbitro"].unique()))
    primera = next(iter(permutaciones(filas, 1, 2026)))[0]
    assert (codigos[primera] != filas["arbitro"].to_numpy()).any()


def test_cada_equipo_se_baraja_por_separado():
    # Las dos filas de un mismo partido pueden recibir árbitros distintos al barajar.
    filas = sinteticos(3)
    distintos = 0
    for bloque in permutaciones(filas, 5, 2026):
        for asignacion in bloque:
            por_partido = pd.Series(asignacion).groupby(filas["id_partido"].to_numpy()).nunique()
            distintos += int((por_partido > 1).sum())
    assert distintos > 0


def test_una_temporada_con_un_solo_arbitro_no_cambia_y_p_es_uno():
    # Cada temporada la dirige un solo árbitro: barajar no cambia nada.
    filas = tabla(
        [partido(i, "ES1", 2010, E1, E2, A1, 1.0) for i in range(5)]
        + [partido(i, "ES1", 2011, E1, E2, A2, -1.0) for i in range(5, 10)]
    )
    resultado = colectivo(filas, n=200)
    assert resultado["p"] == 1.0
    assert resultado["efecto"] == pytest.approx(1.0)


def test_sin_efecto_el_p_no_es_pequeno_y_con_efecto_si():
    assert colectivo(sinteticos(7), n=500)["p"] > 0.05
    assert colectivo(sinteticos(7, desvio=3.0), n=500)["p"] < 0.01


def test_colectivo_da_sus_recuentos():
    filas = sinteticos(7)
    resultado = colectivo(filas, n=100)
    assert resultado["partidos"] == filas["id_partido"].nunique()
    assert resultado["equipos"] == 6 and resultado["arbitros"] == 6 and resultado["temporadas"] == 4
    assert resultado["parejas"] == len(parejas(filas, 5))
    assert resultado["dispersion"] == pytest.approx(dispersion(filas))
    assert 1 / 101 <= resultado["p"] <= 1.0


def test_misma_semilla_mismo_resultado():
    filas = sinteticos(11)
    assert colectivo(filas, n=300) == colectivo(filas, n=300)
    assert colectivo(filas, n=300, semilla=1) != colectivo(filas, n=300)


def test_el_bloque_no_cambia_el_resultado():
    filas = sinteticos(11)
    uno = [a for b in permutaciones(filas, 30, 2026, bloque=7) for a in b]
    otro = [a for b in permutaciones(filas, 30, 2026, bloque=30) for a in b]
    assert all((x == y).all() for x, y in zip(uno, otro, strict=True))


def test_el_orden_de_las_filas_no_cambia_el_resultado():
    filas = sinteticos(11)
    barajadas = filas.sample(frac=1.0, random_state=5).reset_index(drop=True)
    assert colectivo(barajadas, n=300) == colectivo(filas, n=300)


def test_sin_parejas_de_cinco_lanza_sin_parejas():
    filas = tabla([partido(i, "ES1", 2010, E1, E2, A1, 1.0) for i in range(4)])
    with pytest.raises(SinParejas):
        colectivo(filas, n=50)


# --- Tarea 4: análisis individual -------------------------------------------------------------


def test_el_centro_pondera_la_media_del_equipo_en_cada_temporada():
    # E1 tiene media 1 en 2010 y -1 en 2011; la pareja de A1, 3 partidos en 2010 y 1 en 2011.
    filas = tabla(
        [partido(i, "ES1", 2010, E1, E2, A1, 1.0) for i in range(3)]
        + [partido(3, "ES1", 2010, E1, E2, A2, 1.0)]
        + [partido(4, "ES1", 2011, E1, E2, A1, -1.0)]
        + [partido(i, "ES1", 2011, E1, E2, A2, -1.0) for i in range(5, 8)]
    )
    de_la_pareja = ((filas["arbitro"] == A1) & (filas["equipo"] == E1)).to_numpy()
    assert centro(filas, de_la_pareja) == pytest.approx(0.5)


def test_individual_solo_parejas_de_diez_y_sus_columnas():
    resultado = individual(sinteticos(7), n=100)
    assert (resultado["partidos"] >= 10).all() and len(resultado) > 0
    assert list(resultado.columns) == [
        "arbitro", "equipo", "partidos", "temporadas", "centro", "efecto_sin_contraer",
        "varianza_media", "p", "mitad_1", "mitad_2", "replica",
    ]
    fila = resultado.iloc[0]
    assert fila["varianza_media"] == pytest.approx(1.0 / fila["partidos"])


def test_el_efecto_sin_contraer_es_la_media_menos_el_centro():
    filas = sinteticos(7)
    resultado = individual(filas, n=50)
    fila = resultado.iloc[0]
    de_la_pareja = ((filas["arbitro"] == fila["arbitro"]) & (filas["equipo"] == fila["equipo"]))
    media = filas.loc[de_la_pareja, "anomalia"].mean()
    assert fila["efecto_sin_contraer"] == pytest.approx(media - centro(filas, de_la_pareja.to_numpy()))


def test_el_valor_p_es_bilateral():
    filas = sinteticos(7, desvio=1.5)
    al_reves = filas.assign(anomalia=-filas["anomalia"])
    uno, otro = individual(filas, n=300), individual(al_reves, n=300)
    assert uno["p"].tolist() == otro["p"].tolist()
    assert (uno["efecto_sin_contraer"] == -otro["efecto_sin_contraer"]).all()


def test_una_pareja_muy_desviada_tiene_p_pequeno():
    resultado = individual(sinteticos(7, desvio=3.0, temporadas=range(2010, 2016)), n=500)
    assert resultado.query("arbitro == @A1 and equipo == @E1")["p"].iloc[0] < 0.01


def test_un_equipo_con_un_solo_arbitro_por_temporada_da_p_uno():
    filas = tabla(
        [partido(i, "ES1", 2010, E1, E2, A1, 0.3 * (i % 3)) for i in range(10)]
        + [partido(i, "ES1", 2011, E1, E2, A2, -0.7 * (i % 2)) for i in range(10, 20)]
    )
    resultado = individual(filas, n=200)
    assert (resultado["p"] == 1.0).all() and len(resultado) == 4


def test_replica_con_mitades_por_fecha():
    # 11 partidos de A1 con E1: los 5 primeros por fecha, a favor; los 6 últimos, en contra.
    # Los identificadores van al revés que las fechas: la mitad la decide la fecha.
    filas = tabla(
        [partido(20 - k, "ES1", 2010, E1, E2, A1, 1.0, dia=k) for k in range(5)]
        + [partido(20 - k, "ES1", 2010, E1, E2, A1, -1.0, dia=k) for k in range(5, 11)]
        + [partido(30 + k, "ES1", 2010, E1, E2, A2, 0.0, dia=k) for k in range(11)]
    )
    fila = individual(filas, n=50).query("arbitro == @A1 and equipo == @E1").iloc[0]
    assert fila["mitad_1"] == pytest.approx(1.0 + 1 / 22)
    assert fila["mitad_2"] == pytest.approx(-1.0 + 1 / 22)
    assert not fila["replica"]


def test_replica_con_el_mismo_signo():
    filas = tabla(
        [partido(k, "ES1", 2010, E1, E2, A1, 1.0, dia=k) for k in range(10)]
        + [partido(20 + k, "ES1", 2010, E1, E2, A2, -1.0, dia=k) for k in range(10)]
    )
    fila = individual(filas, n=50).query("arbitro == @A1 and equipo == @E1").iloc[0]
    assert fila["replica"] and fila["mitad_1"] > 0 and fila["mitad_2"] > 0


def test_un_cero_en_una_mitad_no_es_replica():
    # Media de E1: 0. Los 5 primeros partidos de A1 valen 0: su mitad queda en cero.
    filas = tabla(
        [partido(k, "ES1", 2010, E1, E2, A1, 0.0, dia=k) for k in range(5)]
        + [partido(k, "ES1", 2010, E1, E2, A1, 1.0, dia=k) for k in range(5, 11)]
        + [partido(20 + k, "ES1", 2010, E1, E2, A2, -1.0, dia=k) for k in range(6)]
    )
    fila = individual(filas, n=50).query("arbitro == @A1 and equipo == @E1").iloc[0]
    assert fila["mitad_1"] == 0.0
    assert not fila["replica"]


def _tabla_individual(**columnas):
    n = len(next(iter(columnas.values())))
    base = {"liga": ["ES1"] * n, "medida": ["penaltis"] * n}
    return pd.DataFrame({**base, **columnas})


def test_contraer_con_tau_cero_da_cero():
    tabla_ = _tabla_individual(efecto_sin_contraer=[0.1, -0.1], varianza_media=[1.0, 1.0])
    resultado = contraer(tabla_)
    assert (resultado["tau2"] == 0).all() and (resultado["efecto"] == 0).all()


def test_contraer_a_mano():
    tabla_ = _tabla_individual(efecto_sin_contraer=[2.0, -2.0], varianza_media=[1.0, 3.0])
    resultado = contraer(tabla_)
    # tau2 = (4 + 4) / 2 - (1 + 3) / 2 = 2
    assert resultado["tau2"].tolist() == [2.0, 2.0]
    assert resultado["efecto"].tolist() == pytest.approx([2.0 * 2 / 3, -2.0 * 2 / 5])


def test_contraer_acerca_mas_las_parejas_pequenas():
    tabla_ = _tabla_individual(efecto_sin_contraer=[1.0, 1.0, 0.0], varianza_media=[0.1, 0.5, 0.1])
    resultado = contraer(tabla_)
    assert 0 < resultado["efecto"].iloc[1] < resultado["efecto"].iloc[0] < 1.0


def test_contraer_va_por_liga_y_medida():
    tabla_ = pd.DataFrame({
        "liga": ["ES1", "ES1", "IT1", "IT1"],
        "medida": ["penaltis"] * 4,
        "efecto_sin_contraer": [2.0, -2.0, 0.1, -0.1],
        "varianza_media": [1.0, 1.0, 1.0, 1.0],
    })
    assert contraer(tabla_)["tau2"].tolist() == [3.0, 3.0, 0.0, 0.0]


def test_destacada_pide_correccion_y_replica():
    tabla_ = _tabla_individual(p=[1e-5, 1e-5], replica=[False, True])
    assert corregir(tabla_)["destacada"].tolist() == [False, True]


def test_destacada_pide_p_corregida_estrictamente_menor():
    tabla_ = _tabla_individual(p=[0.05], replica=[True])
    resultado = corregir(tabla_)
    assert resultado["p_corregida"].tolist() == [0.05]
    assert resultado["destacada"].tolist() == [False]


def test_todas_las_medidas_y_ligas_en_una_sola_familia():
    tabla_ = pd.DataFrame({
        "liga": ["ES1", "IT1"], "medida": ["penaltis", "expulsiones"],
        "p": [0.01, 0.04], "replica": [True, True],
    })
    assert corregir(tabla_)["p_corregida"].tolist() == pytest.approx([0.02, 0.04])
