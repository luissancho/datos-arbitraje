"""La ejecución única, el ensayo mudo y las comprobaciones de la parte II, de punta a punta con la
capa sintética y la sal de prueba (plan 6b, tarea 9).

Para que quepa en el tiempo de las pruebas, la rejilla es solo la de los penaltis, que tienen las
cinco repeticiones, y los conjuntos son 2.000. Un club de `ES1` lleva un efecto puesto a propósito
en todas sus temporadas, para que sus celdas se destaquen y recorran el camino de las destacadas y
de sus repeticiones.
"""

import shutil
import subprocess
import sys
from dataclasses import replace

import comprobaciones
import ejecucion
import ensayo
import lectura
import pandas as pd
import pytest
from calibracion import CLAVES_CELDA
from datos_de_prueba import SAL, archivo, codigo
from metodo import DESTACADA, SIN_CONTRASTE, Opciones
from nombres import CELDAS, ROBUSTEZ

from arbitraje import agregados

OPCIONES = Opciones(n=2000)
MEDIDAS = ("penaltis",)
FECHA = "2026-12-20"
COMMIT = "abc1234"
DESVIADO = "ES-club1"
EFECTO = 0.6


def _desviar(raiz, clave=DESVIADO, efecto=EFECTO):
    """Suma `efecto` a la anomalía del club en todos sus partidos de penaltis, y lo resta al rival."""
    suyo = codigo(clave)
    for ruta in (raiz / "datos" / "modelo").glob("saldos_liga_penaltis_*.parquet"):
        if "por_tiro" in ruta.name:
            continue
        tabla = pd.read_parquet(ruta)
        partidos = set(tabla.loc[tabla["equipo"] == suyo, "id_partido"])
        del_partido = tabla["id_partido"].isin(partidos)
        tabla.loc[del_partido & (tabla["equipo"] == suyo), "anomalia"] += efecto
        tabla.loc[del_partido & (tabla["equipo"] != suyo), "anomalia"] -= efecto
        tabla.to_parquet(ruta, index=False)


N_SIM = 4  # conjuntos simulados de la calibración de prueba


def _parte_ii(raiz):
    argumentos = ["--n", str(OPCIONES.n), "--medidas", *MEDIDAS]
    for solo in ("rejilla", "suelo", "decide"):
        assert comprobaciones.main(["--solo", solo, *argumentos], raiz=raiz) == 0
    for solo in ("calibracion", "potencia"):
        assert comprobaciones.main(["--solo", solo, "--n-sim", str(N_SIM), "--max-celdas", "3", *argumentos], raiz=raiz) == 0


@pytest.fixture(scope="module")
def montada(capa, tmp_path_factory):
    """Una copia de la capa con el club desviado, una cifra ya vista y la parte II escrita."""
    raiz = tmp_path_factory.mktemp("ejecucion")
    shutil.copytree(capa, raiz, dirs_exist_ok=True)
    _desviar(raiz)
    pd.DataFrame(
        [("7", "ES1", DESVIADO, "penaltis", "2015-2017"), ("8", "ES1", "ES-club2", "penaltis", "2021")],
        columns=["numero", "liga", "clave_equipo", "medida", "temporadas"],
    ).to_csv(raiz / ejecucion.CARPETA / "ya_visto.csv", index=False)
    _parte_ii(raiz)
    return raiz


@pytest.fixture(scope="module")
def ejecutada(montada):
    ejecucion.ejecutar(montada, sal=SAL, commit=COMMIT, fecha=FECHA, opciones=OPCIONES, medidas=MEDIDAS, n_sim=N_SIM)
    return montada


def _celdas(raiz):
    return pd.read_csv(raiz / ejecucion.CARPETA / "celdas.csv", dtype={"ya_visto": str})


def _robustez(raiz):
    return pd.read_csv(raiz / ejecucion.CARPETA / "robustez.csv")


# --- Comprobaciones de la parte II -----------------------------------------------------------------


@pytest.mark.parametrize("nombre", ["rejilla", "suelo", "decide", "calibracion", "nivel", "potencia"])
def test_las_comprobaciones_escriben_agregados(montada, nombre):
    tabla = pd.read_csv(montada / ejecucion.CARPETA / f"{nombre}.csv")
    agregados.exigir_agregado(tabla)
    assert len(tabla)


def test_la_decision_por_celda_va_fuera_de_git_con_codigos(montada):
    decide = pd.read_parquet(montada / "datos" / "barrido" / "decide.parquet")
    assert list(decide.columns) == [*CLAVES_CELDA, "por_clubes", "sin_contraste"]
    assert decide["equipo"].str.startswith("E-").all()


def test_el_suelo_dice_m_y_si_cabe_una_celda_aislada(montada):
    suelo = pd.read_csv(montada / ejecucion.CARPETA / "suelo.csv")
    total = suelo[suelo["medida"] == "total"].iloc[0]
    decide = pd.read_parquet(montada / "datos" / "barrido" / "decide.parquet")
    assert int(total["m"]) == int((~decide["sin_contraste"]).sum())
    assert int(total["n"]) == OPCIONES.n
    assert bool(total["aislada_posible"]) == (1 / (OPCIONES.n + 1) < 0.05 / int(total["m"]))


# --- La ejecución ---------------------------------------------------------------------------------


def test_escribe_las_tres_salidas_con_sus_columnas(ejecutada):
    celdas, robustez = _celdas(ejecutada), _robustez(ejecutada)
    assert list(celdas.columns) == list(CELDAS) and list(robustez.columns) == list(ROBUSTEZ)
    texto = (ejecutada / ejecucion.RESULTADOS).read_text(encoding="utf-8")
    assert texto.startswith(lectura.TITULO)
    for salida in (celdas, robustez):
        assert (salida["tipo"] == "exploratorio").all() and (salida["publicado"] == "no").all()
        assert (salida["fecha"] == FECHA).all() and (salida["commit"] == COMMIT).all()


def test_las_salidas_llevan_nombres_y_ningun_codigo(ejecutada):
    celdas = _celdas(ejecutada)
    for ruta in (ejecucion.RESULTADOS, ejecucion.CARPETA / "celdas.csv", ejecucion.CARPETA / "robustez.csv"):
        assert not agregados._CODIGO.search((ejecutada / ruta).read_text(encoding="utf-8"))
    assert "FC Barcelona" in set(celdas["club"])


def test_las_celdas_van_en_el_orden_de_la_rejilla(ejecutada, montada):
    celdas = _celdas(ejecutada)
    rejilla = ejecucion.la_rejilla(ejecucion.cargar(montada, medidas=MEDIDAS))
    nombres = {codigo(c): n for c, n in (("ES-club1", "Club ES 1"), ("EN-club3", "Club EN 3"))}
    columnas = ["liga", "medida", "ventana", "desde", "hasta"]
    assert celdas[columnas].values.tolist() == rejilla[columnas].values.tolist()
    for c, n in nombres.items():
        assert (celdas["club"] == n).tolist() == (rejilla["equipo"] == c).tolist()
    assert celdas["temporadas"].iloc[0] == lectura.periodo(int(celdas["desde"].iloc[0]), int(celdas["hasta"].iloc[0]))


def test_la_celda_desviada_se_destaca_y_es_favorable(ejecutada):
    celdas = _celdas(ejecutada)
    suyas = celdas[(celdas["club"] == "Club ES 1") & (celdas["ventana"] == 3)]
    assert (suyas["veredicto"] == DESTACADA).any()
    assert (pd.to_numeric(suyas.loc[suyas["veredicto"] == DESTACADA, "efecto"]) > 0).all()
    texto = (ejecutada / ejecucion.RESULTADOS).read_text(encoding="utf-8")
    assert "Se destaca: Club ES 1, penaltis" in texto


def test_las_destacadas_se_repiten_con_los_tiros(ejecutada):
    celdas, robustez = _celdas(ejecutada), _robustez(ejecutada)
    destacadas = celdas[celdas["veredicto"] == DESTACADA]
    con_tiros = robustez[robustez["repeticion"] == "con_tiros"]
    assert len(con_tiros) == len(destacadas)
    assert set(robustez["robustez"]) <= {"se mantiene", "cambia", "sin contraste"}


def test_una_ventana_con_una_temporada_afectada_se_repite(ejecutada):
    celdas, robustez = _celdas(ejecutada), _robustez(ejecutada)
    con_2019 = celdas[(celdas["desde"] <= 2019) & (celdas["hasta"] >= 2019)]
    sin_publico = robustez[robustez["repeticion"] == "sin_publico"]
    assert set(zip(sin_publico["club"], sin_publico["temporadas"], strict=True)) >= set(
        zip(con_2019["club"], con_2019["temporadas"], strict=True)
    )
    sin_afectar = celdas[celdas["hasta"] < 2014]
    assert sin_afectar.empty or not set(sin_afectar["temporadas"]) & set(sin_publico["temporadas"])
    # Las estadísticas solo tocan los penaltis de ES1 2023/24; el recambio, EN1 2014/15.
    estadisticas = robustez[robustez["repeticion"] == "con_estadisticas"]
    assert len(estadisticas) and (estadisticas["liga"] == "ES1").all()
    recambio = robustez[robustez["repeticion"] == "sin_recambio"]
    assert len(recambio) and (recambio["liga"] == "EN1").all()


def test_una_repeticion_sin_temporadas_queda_sin_contraste(ejecutada):
    robustez = _robustez(ejecutada)
    vacias = robustez[(robustez["repeticion"] == "sin_publico") & (robustez["temporadas"] == "2019/20")]
    assert len(vacias)
    assert (vacias["veredicto"] == SIN_CONTRASTE).all() and (vacias["motivo"] == "SinTemporadas").all()
    assert (vacias["quedan"] == 0).all()
    # No cuenta como un cambio de la conclusión: la variante no deja nada que comparar.
    assert (vacias["robustez"] == "sin contraste").all()


def test_la_columna_robustez_distingue_las_que_quedan_sin_contraste():
    principal = pd.Series({"veredicto": DESTACADA, "efecto": 0.3})
    assert ejecucion._robustez(principal, pd.Series({"veredicto": DESTACADA, "efecto": 0.2})) == "se mantiene"
    assert ejecucion._robustez(principal, pd.Series({"veredicto": "no se destaca", "efecto": 0.2})) == "cambia"
    assert ejecucion._robustez(principal, pd.Series({"veredicto": SIN_CONTRASTE, "efecto": None})) == "sin contraste"
    sin = pd.Series({"veredicto": SIN_CONTRASTE, "efecto": None})
    assert ejecucion._robustez(sin, sin) == "se mantiene"


def test_lo_ya_visto_marca_la_celda_exacta(ejecutada):
    celdas = _celdas(ejecutada)
    marcadas = celdas[celdas["ya_visto"].notna()]
    assert set(marcadas["ya_visto"]) == {"7", "8"}
    fila = marcadas[marcadas["ya_visto"] == "7"].iloc[0]
    assert (fila["club"], fila["temporadas"]) == ("Club ES 1", "2015/16–2017/18")


def _sin_calcular(monkeypatch):
    def calcular(*argumentos, **opciones):
        raise AssertionError("calculó alguna celda")

    monkeypatch.setattr(ejecucion.metodo, "celda", calcular)


def test_una_fila_de_ya_visto_que_no_es_una_celda_detiene_antes_de_calcular(montada, monkeypatch):
    datos = ejecucion.cargar(montada, medidas=MEDIDAS)
    otra = pd.DataFrame([("9", "ES1", DESVIADO, "penaltis", "2015-2016")], columns=datos.ya_visto.columns)
    _sin_calcular(monkeypatch)
    with pytest.raises(ValueError, match="fila 9 de ya_visto.csv no coincide"):
        ejecucion.calcular_con(replace(datos, ya_visto=otra), {}, SAL, commit=COMMIT, fecha=FECHA, opciones=OPCIONES, n_sim=N_SIM)
    ajena = pd.DataFrame([("5", "ES1", "ES-barca", "penaltis", "2015-2017")], columns=datos.ya_visto.columns)
    with pytest.raises(ValueError, match="fila 5 de ya_visto.csv lleva una clave"):
        ejecucion.calcular_con(replace(datos, ya_visto=ajena), {}, SAL, commit=COMMIT, fecha=FECHA, opciones=OPCIONES, n_sim=N_SIM)


@pytest.mark.parametrize("nombre", ["calibracion", "nivel", "potencia"])
def test_las_tablas_de_la_parte_ii_dicen_con_que_opciones_se_hicieron(montada, nombre):
    tabla = pd.read_csv(montada / ejecucion.CARPETA / f"{nombre}.csv")
    assert list(tabla.columns[-3:]) == ["n", "puesto_en_una", "sin_icc_en_una"]
    assert (tabla["n"] == OPCIONES.n).all()
    assert not tabla["puesto_en_una"].any() and not tabla["sin_icc_en_una"].any()


@pytest.mark.parametrize("nombre", ["calibracion", "nivel", "potencia"])
def test_unas_tablas_de_la_parte_ii_con_otras_opciones_detienen_antes_de_calcular(montada, monkeypatch, nombre):
    datos = ejecucion.cargar(montada, medidas=MEDIDAS)
    otras = {**datos.parte_ii, nombre: datos.parte_ii[nombre].assign(n=10_000)}
    _sin_calcular(monkeypatch)
    with pytest.raises(ejecucion.Incoherente, match=nombre):
        ejecucion.calcular_con(replace(datos, parte_ii=otras), {}, SAL, commit=COMMIT, fecha=FECHA, opciones=OPCIONES, n_sim=N_SIM)
    sin_columna = {**datos.parte_ii, nombre: datos.parte_ii[nombre].drop(columns=["sin_icc_en_una"])}
    with pytest.raises(ejecucion.Incoherente, match=nombre):
        ejecucion.calcular_con(replace(datos, parte_ii=sin_columna), {}, SAL, commit=COMMIT, fecha=FECHA,
                               opciones=OPCIONES, n_sim=N_SIM)  # fmt: skip


def test_una_calibracion_de_otra_familia_detiene(montada):
    datos = ejecucion.cargar(montada, medidas=MEDIDAS)
    for nombre in ("calibracion", "nivel"):
        tabla = datos.parte_ii[nombre].copy()
        tabla.loc[tabla["medida"] == "total", "celdas"] = 1
        with pytest.raises(ejecucion.Incoherente, match=nombre):
            ejecucion.calcular_con(replace(datos, parte_ii={**datos.parte_ii, nombre: tabla}), {}, SAL,
                                   commit=COMMIT, fecha=FECHA, opciones=OPCIONES, n_sim=N_SIM)  # fmt: skip


def test_las_comprobaciones_solo_dicen_el_nombre_del_error(monkeypatch, capsys, tmp_path):
    def fallar(*argumentos, **opciones):
        raise KeyError("E-0123456789")

    monkeypatch.setattr(comprobaciones, "ejecutar", fallar)
    assert comprobaciones.main(["--solo", "suelo"], raiz=tmp_path) == 1
    salida = capsys.readouterr()
    assert "E-0123456789" not in salida.out + salida.err
    assert salida.err.strip() == "KeyError"


def test_con_la_misma_fecha_se_reproduce_byte_a_byte(ejecutada):
    rutas = [ejecutada / ejecucion.RESULTADOS, ejecutada / ejecucion.CARPETA / "celdas.csv",
             ejecutada / ejecucion.CARPETA / "robustez.csv"]  # fmt: skip
    antes = [ruta.read_bytes() for ruta in rutas]
    ejecucion.ejecutar(ejecutada, sal=SAL, commit=COMMIT, fecha=FECHA, opciones=OPCIONES, medidas=MEDIDAS, n_sim=N_SIM)
    assert [ruta.read_bytes() for ruta in rutas] == antes


def test_un_error_al_escribir_no_deja_nada(tmp_path, monkeypatch):
    salidas = {tmp_path / "a.csv": "uno\n", tmp_path / "b" / "c.md": "dos\n", tmp_path / "d.csv": "tres\n"}
    escritas = []
    original = type(tmp_path).write_text

    def fallar(self, *argumentos, **opciones):
        escritas.append(self)
        if len(escritas) == 2:
            raise OSError("disco lleno")
        return original(self, *argumentos, **opciones)

    monkeypatch.setattr(type(tmp_path), "write_text", fallar)
    with pytest.raises(OSError):
        ejecucion.escribir_todo(salidas)
    monkeypatch.undo()
    assert not [ruta for ruta in tmp_path.rglob("*") if ruta.is_file()]


def test_una_decision_que_no_cuadra_detiene():
    celdas = pd.DataFrame({
        "liga": ["ES1", "ES1"], "equipo": ["E-a", "E-b"], "medida": ["penaltis"] * 2, "ventana": [1, 3],
        "desde": [2015, 2015], "por_clubes": [False, True], "veredicto": [None, None],
    })  # fmt: skip
    decide = celdas[CLAVES_CELDA].assign(por_clubes=[False, True], sin_contraste=[False, False])
    ejecucion.comprobar_decision(celdas, decide, Opciones())
    with pytest.raises(ejecucion.Incoherente):
        ejecucion.comprobar_decision(celdas, decide.assign(por_clubes=[True, True]), Opciones())
    with pytest.raises(ejecucion.Incoherente):
        ejecucion.comprobar_decision(celdas, decide.assign(sin_contraste=[True, False]), Opciones())
    with pytest.raises(ejecucion.Incoherente):
        ejecucion.comprobar_decision(celdas, decide.iloc[:1], Opciones())
    # Con la opción (iv), en una temporada decide siempre el de los conjuntos.
    ejecucion.comprobar_decision(celdas, decide.assign(por_clubes=[True, True]), Opciones(sin_icc_en_una=True))


def test_faltar_una_medida_en_el_modelo_detiene(capa, tmp_path):
    shutil.copytree(capa, tmp_path, dirs_exist_ok=True)
    ruta = tmp_path / "analisis" / "004-elo-y-modelo" / "modelo.csv"
    modelo = pd.read_csv(ruta)
    modelo[modelo["medida"] != "faltas"].to_csv(ruta, index=False)
    with pytest.raises(ValueError, match="faltas"):
        ejecucion.cargar(tmp_path)


def test_main_solo_dice_el_nombre_del_error(monkeypatch, capsys, tmp_path):
    def fallar(raiz):
        raise ValueError("E-0123456789 no debe salir")

    monkeypatch.setattr(ejecucion.congelado_barrido, "exigir", fallar)
    assert ejecucion.main([], raiz=tmp_path) == 1
    salida = capsys.readouterr()
    assert "E-0123456789" not in salida.out + salida.err
    assert salida.err.strip() == "ValueError"


def test_las_repeticiones_salen_de_modelo_csv(capa):
    modelo = pd.read_csv(capa / "analisis" / "004-elo-y-modelo" / "modelo.csv")
    ficheros = ejecucion.repeticiones_del_modelo(modelo)
    assert ficheros[("penaltis", "principal")] == archivo("penaltis", "principal")
    assert ficheros[("penaltis", "con_tiros")] == archivo("penaltis", "con_tiros")
    assert ficheros[("expulsiones", "sin_publico")] == archivo("expulsiones", "sin_publico")
    assert ("expulsiones", "sin_recambio") not in ficheros


# --- El ensayo mudo -------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def ensayado(montada):
    datos = ejecucion.cargar(montada, medidas=MEDIDAS)
    return datos, ensayo.ensayar(datos, opciones=OPCIONES, n_sim=N_SIM)


def test_el_ensayo_solo_da_recuentos(ensayado):
    _, tabla = ensayado
    agregados.exigir_agregado(tabla)
    assert list(tabla.columns) == list(ensayo.COLUMNAS)
    assert tabla["terminan"].all() and (tabla["errores"] == "").all()
    assert (tabla["incoherencias"] == 0).all()
    assert set(tabla["medida"]) == set(MEDIDAS)


def test_el_ensayo_no_lee_la_anomalia_real(ensayado):
    datos, tabla = ensayado
    revuelta = {clave: saldos.assign(anomalia=saldos["anomalia"] * -7 + 3) for clave, saldos in datos.saldos.items()}
    otra = ensayo.ensayar(replace(datos, saldos=revuelta), opciones=OPCIONES, n_sim=N_SIM)
    columnas = [c for c in ensayo.COLUMNAS if c != "segundos"]
    pd.testing.assert_frame_equal(otra[columnas], tabla[columnas])


def test_el_ensayo_cuenta_un_error_por_su_nombre(ensayado, monkeypatch):
    datos, _ = ensayado

    def fallar(*argumentos, **opciones):
        raise ZeroDivisionError("E-0123456789")

    monkeypatch.setattr(ensayo.ejecucion, "calcular_con", fallar)
    tabla = ensayo.ensayar(datos, opciones=OPCIONES, n_sim=N_SIM)
    assert (tabla["errores"] == "ZeroDivisionError").all() and not tabla["terminan"].any()


def test_los_guiones_se_lanzan_desde_la_raiz():
    # Se importan por su nombre desnudo: tienen que poder lanzarse como guiones.
    for guion in ("ejecucion.py", "ensayo.py", "comprobaciones.py"):
        hecho = subprocess.run([sys.executable, str(ejecucion.RAIZ / ejecucion.CARPETA / guion), "--help"],
                               capture_output=True, text=True, check=False)  # fmt: skip
        assert hecho.returncode == 0, hecho.stderr


def test_con_varias_medidas_las_celdas_siguen_el_orden_de_la_rejilla(capa, monkeypatch):
    def celda_de_mentira(tabla, dominios, equipo, desde, hasta, *, opciones):
        return {"p_decide": 0.5, "efecto": 0.1, "minimo": 1e-4, "veredicto": None, "partidos": 1}

    monkeypatch.setattr(ejecucion.metodo, "celda", celda_de_mentira)
    datos = ejecucion.cargar(capa)
    celdas = ejecucion.principales(datos, comprobar=False)
    columnas = ["liga", "equipo", "medida", "ventana", "desde"]
    assert celdas[columnas].values.tolist() == ejecucion.la_rejilla(datos)[columnas].values.tolist()
    assert celdas["medida"].nunique() == 5 and celdas["medida"].iloc[0] != celdas["medida"].iloc[-1]


def test_una_calibracion_con_otro_numero_de_conjuntos_simulados_detiene(montada):
    """Que no se publique la pasada de 10 conjuntos con que se mide el tiempo (precisión 11)."""
    datos = ejecucion.cargar(montada, medidas=MEDIDAS)
    ejecucion.comprobar_parte_ii(datos.parte_ii, OPCIONES, n_sim=N_SIM)
    with pytest.raises(ejecucion.Incoherente, match="calibracion"):
        ejecucion.comprobar_parte_ii(datos.parte_ii, OPCIONES)
    otra = {**datos.parte_ii, "calibracion": datos.parte_ii["calibracion"].assign(n_sim=10)}
    with pytest.raises(ejecucion.Incoherente, match="calibracion"):
        ejecucion.comprobar_parte_ii(otra, OPCIONES, n_sim=N_SIM)
