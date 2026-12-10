"""La ejecución única de los contrastes, de punta a punta con datos sintéticos (plan 4, tarea 15)."""

import dataclasses
import importlib.util
import os
import re

import pandas as pd
import pytest

import sintetico
from arbitraje import agregados, ciego, congelado, contiene_vetado, contrastes, desvelado, europa
from arbitraje.congelado import NoCongelado
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS

FECHA, COMMIT, N = "2026-12-11", "abc1234", 200
CLUB = desvelado.codigo_del_club(sintetico.SAL)
CON_NOMBRE = ("descriptivo_c", "descriptivo_europa", "cotejo_del_club")
DE_LOS_DATOS = ("sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas")


def _script(carpeta: str, nombre: str):
    ruta = RAIZ / "analisis" / carpeta / f"{nombre}.py"
    espec = importlib.util.spec_from_file_location(f"{nombre}_{carpeta[:3]}", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


@pytest.fixture(scope="module")
def raiz(tmp_path_factory):
    """La capa sintética, con el Elo y el modelo del análisis 004 ajustados sobre ella."""
    raiz = sintetico.capa(tmp_path_factory.mktemp("capa"))
    ajuste = _script("004-elo-y-modelo", "ajuste")
    ajuste.AQUI = raiz / "analisis" / "004-elo-y-modelo"
    ajuste.CIEGO = raiz / "datos" / "ciego"
    ajuste.MODELO = raiz / "datos" / "modelo"
    ajuste.TASAS = raiz / "analisis" / "003-tasas-base" / "tasas.csv"
    ajuste.main()
    return raiz


@pytest.fixture(scope="module")
def nombres(raiz):
    return desvelado.nombres(pd.read_csv(raiz / "datos" / "equivalencias" / "equipos.csv"), sintetico.SAL)


def _calcular(raiz, nombres):
    return contrastes.calcular(contrastes.cargar(raiz), CLUB, nombres, commit=COMMIT, fecha=FECHA, n=N)


@pytest.fixture(scope="module")
def salidas(raiz, nombres):
    return _calcular(raiz, nombres)


@pytest.fixture
def por_id(salidas):
    return salidas["resultados"].set_index("id")


def test_cargar_lee_lo_que_usa_la_ejecucion(raiz):
    datos = contrastes.cargar(raiz)
    assert datos.modelo == raiz / "datos" / "modelo"
    for campo in ("partidos", "recuentos", "elo", "dominios", "tasas", "tasas_misma_fuente", "ajustes", "potencia",
                  "falsos", "causa", "discrepancias", "equivalencias"):  # fmt: skip
        assert len(getattr(datos, campo)) > 0, campo
    with pytest.raises(dataclasses.FrozenInstanceError):
        datos.modelo = raiz


def test_de_punta_a_punta_con_datos_sinteticos(salidas):
    r = salidas["resultados"]
    assert list(r.columns) == list(contrastes.COLUMNAS)
    assert (r["tipo"] == "confirmatorio").sum() == 6
    assert ((r["bloque"] == "secundario") & (r["repeticion"] == "principal")).sum() == 9
    assert ((r["bloque"] == "europeo") & (r["repeticion"] == "principal")).sum() == 6
    assert set(r["veredicto"]) <= set(contrastes.VEREDICTOS)
    assert r["id"].is_unique and (r["fecha"] == FECHA).all() and (r["commit"] == COMMIT).all()
    assert contiene_vetado(salidas["resultados_md"]) == []
    assert list(salidas["descriptivo_c"].columns) == list(desvelado.TABLAS_CON_NOMBRE["descriptivo_c"])
    assert not agregados._CODIGO.search(salidas["resultados_md"])
    # Ninguna celda del texto se queda con un vacío sin traducir.
    assert not re.search(r"<NA>|None|nan", salidas["resultados_md"])
    assert set(salidas) == {"resultados", *CON_NOMBRE, "resultados_md"}


def test_los_recuentos_de_los_resultados_son_enteros(salidas, por_id):
    r = salidas["resultados"]
    for columna in contrastes.ENTERAS:
        assert str(r[columna].dtype) == "Int64", columna
    # Lo que no es de un contraste queda vacío, no a cero.
    assert por_id.at["A-penaltis-principal", "partidos"] > 0
    assert pd.isna(por_id.at["A-penaltis-principal", "partidos_europa"])
    assert pd.isna(por_id.at["C-penaltis-principal", "comparables"])
    assert por_id.at["europa-A-penaltis-principal", "partidos_europa"] >= europa.MIN_PARTIDOS


def test_los_principales_se_calculan_y_llevan_su_efecto_detectable(salidas):
    r = salidas["resultados"]
    principales = r[r["repeticion"] == "principal"]
    assert set(principales["veredicto"]) <= set(contrastes.VEREDICTOS[:3])
    assert principales["p_corregida"].notna().all() and principales["efecto"].notna().all()
    # De las tablas de prueba del análisis 005: de 1,3 a 1,5 en todos.
    assert principales["detectable_min"].eq(1.3).all() and principales["detectable_max"].eq(1.5).all()
    assert r.loc[r["repeticion"] != "principal", "detectable_min"].isna().all()
    assert principales["robustez"].isna().all()
    assert r.loc[r["repeticion"] != "principal", "robustez"].isin(["se mantiene", "cambia"]).all()


def test_las_filas_van_en_el_orden_del_protocolo(salidas):
    r = salidas["resultados"]
    assert list(r.loc[r["tipo"] == "confirmatorio", "id"]) == [
        f"{h}-{m}-principal" for h in "ABC" for m in ("penaltis", "expulsiones")
    ]
    assert list(r["bloque"].drop_duplicates()) == ["confirmatorio", "secundario", "europeo"]
    assert r["id"].iloc[1] == "A-penaltis-sin_recambio"


def test_cada_contraste_lleva_sus_repeticiones(salidas):
    r = salidas["resultados"]

    def de(bloque, hipotesis, medida):
        return set(r.loc[(r["bloque"] == bloque) & (r["hipotesis"] == hipotesis) & (r["medida"] == medida), "repeticion"])

    for hipotesis in "ABC":
        assert de("confirmatorio", hipotesis, "penaltis") == {"principal", *DE_LOS_DATOS, "con_tiros", "sin_club"}
        assert de("confirmatorio", hipotesis, "expulsiones") == {"principal", "sin_recambio", "sin_publico", "con_tiros", "sin_club"}
        assert de("secundario", hipotesis, "faltas") == {"principal", "sin_publico"}
        assert de("secundario", hipotesis, "penaltis_por_tiro") == {"principal", *DE_LOS_DATOS}
    for hipotesis in "AB":
        assert de("europeo", hipotesis, "penaltis") == {"principal", *DE_LOS_DATOS, "sin_elo", "solo_grupos"}
        # La misma fuente en los dos lados solo existe en las amarillas por falta del control europeo.
        assert de("europeo", hipotesis, "amarillas_por_falta") == {"principal", "sin_publico", "sin_elo", "solo_grupos", "misma_fuente"}
        assert de("secundario", hipotesis, "amarillas_por_falta") == {"principal", "sin_publico"}
    assert de("europeo", "C", "penaltis") == set()


def test_una_repeticion_lleva_el_periodo_del_principal_y_las_temporadas_que_quedan(por_id):
    assert por_id.at["A-penaltis-principal", "periodo"] == "2006/07–2017/18"
    assert por_id.at["A-expulsiones-principal", "periodo"] == "2005/06–2017/18"
    assert por_id.at["B-penaltis-sin_publico", "periodo"] == por_id.at["B-penaltis-principal", "periodo"] == "2018/19–2025/26"
    assert (por_id.at["B-penaltis-principal", "temporadas"], por_id.at["B-penaltis-sin_publico", "temporadas"]) == (8, 6)
    assert por_id.at["C-penaltis-sin_publico", "periodo"] == "2018/19–2025/26"
    # En el control europeo las amarillas por falta de A empiezan en 2013/14.
    assert por_id.at["europa-A-amarillas_por_falta-principal", "periodo"] == "2013/14–2017/18"
    assert por_id.at["europa-A-amarillas_por_falta-misma_fuente", "periodo"] == "2013/14–2017/18"
    assert por_id.at["europa-B-penaltis-solo_grupos", "comparables"] == por_id.at["europa-B-penaltis-principal", "comparables"]


def test_sin_el_club_cambia_el_modelo_y_no_el_contraste(por_id):
    con, sin = por_id.loc["A-penaltis-principal"], por_id.loc["A-penaltis-sin_club"]
    assert (sin["partidos"], sin["temporadas"], sin["comparables"]) == (con["partidos"], con["temporadas"], con["comparables"])
    assert sin["efecto"] != con["efecto"] and sin["efecto"] == pytest.approx(con["efecto"], abs=0.05)


def test_las_tablas_con_nombre_llevan_nombres_y_ningun_codigo(salidas, por_id):
    for tipo in CON_NOMBRE:
        tabla = salidas[tipo]
        assert list(tabla.columns) == list(desvelado.TABLAS_CON_NOMBRE[tipo]), tipo
        assert len(tabla) > 0, tipo
        assert not any(agregados._lleva_codigo(tabla[columna]) for columna in tabla.columns), tipo
    de_c = salidas["descriptivo_c"]
    assert list(de_c["medida"].drop_duplicates()) == list(MEDIDAS)
    # Solo clubes de La Liga, por su nombre; el contrastado, con el suyo.
    assert desvelado.NOMBRE_DEL_CLUB in set(de_c["club"])
    assert de_c["club"].str.startswith(("Club ES ", desvelado.NOMBRE_DEL_CLUB)).all()
    assert (de_c["veteranos"] >= 30).all() and (de_c["nuevos"] >= 30).all()
    suya = de_c[(de_c["medida"] == "penaltis") & (de_c["club"] == desvelado.NOMBRE_DEL_CLUB)]
    assert suya["diferencia"].iloc[0] == pytest.approx(por_id.at["C-penaltis-principal", "efecto"])


def test_el_descriptivo_europeo_da_la_diferencia_de_cada_comparable(salidas, por_id):
    de_europa = salidas["descriptivo_europa"]
    assert set(zip(de_europa["hipotesis"], de_europa["medida"], strict=True)) == {
        (h, m) for h in "AB" for m in europa.MEDIDAS
    }
    assert (de_europa["partidos_europa"] >= europa.MIN_PARTIDOS).all()
    de_a = de_europa[(de_europa["hipotesis"] == "A") & (de_europa["medida"] == "penaltis")]
    assert len(de_a) == por_id.at["europa-A-penaltis-principal", "comparables"] + 1
    assert list(de_a["club"]) == sorted(de_a["club"])
    suya = de_a[de_a["club"] == desvelado.NOMBRE_DEL_CLUB]
    assert suya["diferencia"].iloc[0] == pytest.approx(por_id.at["europa-A-penaltis-principal", "efecto"])
    assert suya["tipificada"].iloc[0] == pytest.approx(por_id.at["europa-A-penaltis-principal", "estadistico"])


def test_el_cotejo_del_club_sale_de_las_discrepancias(salidas):
    cotejo = salidas["cotejo_del_club"]
    assert set(cotejo["lado"]) == {"club", "rival"} and set(cotejo["periodo"]) <= {"A", "B", "fuera"}
    assert (cotejo["suma_b"] == cotejo["suma_a"] + cotejo["filas"]).all()


def test_dos_ejecuciones_dan_lo_mismo(raiz, nombres, salidas):
    otra = _calcular(raiz, nombres)
    assert otra["resultados_md"] == salidas["resultados_md"]
    for tabla in ("resultados", *CON_NOMBRE):
        pd.testing.assert_frame_equal(otra[tabla], salidas[tabla])


def test_un_club_sin_nombre_detiene_sin_decir_su_codigo():
    codigos = pd.Series(["E-0123456789", "E-aaaaaaaaaa"])
    assert list(contrastes.nombrar(codigos, {"E-0123456789": "Uno", "E-aaaaaaaaaa": "Otro"})) == ["Uno", "Otro"]
    with pytest.raises(ValueError, match="sin nombre") as error:
        contrastes.nombrar(codigos, {"E-0123456789": "Uno"})
    assert not agregados._CODIGO.search(str(error.value))


def test_cotejo_del_club_separa_sus_filas_de_las_del_rival():
    partidos = pd.DataFrame(
        [
            ("p1", "ES1", 2010, "c0", "c1"),
            ("p2", "ES1", 2020, "c2", "c0"),
            ("p3", "ES1", 2020, "c1", "c2"),
            ("p4", "EN1", 2020, "c0", "c9"),
            ("p5", "ES1", 2001, "c0", "c1"),
            ("p6", "ES1", 2011, "c1", "c0"),
        ],
        columns=["id_partido", "liga", "temporada", "local", "visitante"],
    )
    discrepancias = pd.DataFrame(
        [
            ("penaltis_favor", "a", "b", "p1", "c0", 1, 2),
            ("penaltis_favor", "a", "b", "p1", "c1", 0, 1),
            ("penaltis_favor", "a", "b", "p6", "c0", 0, 1),
            ("penaltis_favor", "a", "b", "p2", "c0", 2, 0),
            ("penaltis_favor", "a", "b", "p2", "c2", 1, 3),
            ("penaltis_favor", "a", "b", "p3", "c1", 0, 1),  # el club no juega
            ("penaltis_favor", "a", "b", "p4", "c0", 5, 6),  # no es de La Liga
            ("penaltis_favor", "a", "b", "p5", "c0", 1, 0),  # fuera de las dos ventanas
            ("expulsiones", "a", "c", "p1", "c0", 0, 1),
            ("expulsiones", "a", "c", "p9", "c0", 0, 1),  # un partido que no está en lo consolidado
        ],
        columns=["medida", "fuente_a", "fuente_b", "id_partido", "equipo", "valor_a", "valor_b"],
    )
    cotejo = contrastes.cotejo_del_club(discrepancias, partidos, "c0")
    assert list(cotejo.columns) == list(desvelado.TABLAS_CON_NOMBRE["cotejo_del_club"])
    assert [tuple(fila) for fila in cotejo.itertuples(index=False)] == [
        ("expulsiones", "a", "c", "A", "club", 1, 0, 1),
        ("penaltis_favor", "a", "b", "A", "club", 2, 1, 3),
        ("penaltis_favor", "a", "b", "A", "rival", 1, 0, 1),
        ("penaltis_favor", "a", "b", "B", "club", 1, 2, 0),
        ("penaltis_favor", "a", "b", "B", "rival", 1, 1, 3),
        ("penaltis_favor", "a", "b", "fuera", "club", 1, 1, 0),
    ]


def test_cotejo_del_club_sin_discrepancias_da_la_tabla_vacia():
    partidos = pd.DataFrame([("p1", "ES1", 2010, "c0", "c1")], columns=["id_partido", "liga", "temporada", "local", "visitante"])
    vacias = pd.DataFrame(columns=["medida", "fuente_a", "fuente_b", "id_partido", "equipo", "valor_a", "valor_b"])
    cotejo = contrastes.cotejo_del_club(vacias, partidos, "c0")
    assert list(cotejo.columns) == list(desvelado.TABLAS_CON_NOMBRE["cotejo_del_club"]) and cotejo.empty


# --- Escribir todo o nada ---


def _a_escribir(carpeta):
    de_c = pd.DataFrame([("penaltis", "Club ES 1", 40, 41, 0.1)], columns=list(desvelado.TABLAS_CON_NOMBRE["descriptivo_c"]))
    salidas = {
        carpeta / "RESULTADOS.md": "texto\n",
        carpeta / "resultados.csv": pd.DataFrame({"id": ["A-penaltis-principal"], "p": [0.5]}),
        carpeta / "descriptivo_c.csv": de_c,
    }
    return salidas, {carpeta / "descriptivo_c.csv": "descriptivo_c"}


def test_escribir_todo_deja_cada_salida_en_su_sitio(tmp_path):
    contrastes.escribir_todo(*_a_escribir(tmp_path))
    assert sorted(ruta.name for ruta in tmp_path.iterdir()) == ["RESULTADOS.md", "descriptivo_c.csv", "resultados.csv"]
    assert (tmp_path / "RESULTADOS.md").read_text(encoding="utf-8") == "texto\n"
    assert pd.read_csv(tmp_path / "resultados.csv")["p"].tolist() == [0.5]
    assert pd.read_csv(tmp_path / "descriptivo_c.csv")["club"].tolist() == ["Club ES 1"]


def test_si_falla_la_ultima_escritura_no_queda_nada(tmp_path, monkeypatch):
    def sin_sitio(*_):
        raise OSError("no queda sitio")

    monkeypatch.setattr(desvelado, "escribir_con_nombre", sin_sitio)
    with pytest.raises(OSError):
        contrastes.escribir_todo(*_a_escribir(tmp_path))
    assert list(tmp_path.iterdir()) == []


def test_una_tabla_con_codigos_no_se_escribe_y_no_queda_nada(tmp_path):
    salidas, tipos = _a_escribir(tmp_path)
    salidas[tmp_path / "resultados.csv"] = pd.DataFrame({"id": ["E-0123456789"]})
    with pytest.raises(agregados.NoEsAgregado):
        contrastes.escribir_todo(salidas, tipos)
    assert list(tmp_path.iterdir()) == []


def test_una_tabla_con_nombre_tiene_que_tener_sus_columnas(tmp_path):
    salidas, tipos = _a_escribir(tmp_path)
    salidas[tmp_path / "descriptivo_c.csv"] = salidas[tmp_path / "descriptivo_c.csv"].assign(de_mas=1)
    with pytest.raises(agregados.NoEsAgregado):
        contrastes.escribir_todo(salidas, tipos)
    assert list(tmp_path.iterdir()) == []


def test_si_falla_un_renombrado_vuelve_lo_que_habia(tmp_path, monkeypatch):
    (tmp_path / "RESULTADOS.md").write_text("antes\n", encoding="utf-8")
    renombrar = os.replace

    def a_medias(origen, destino):
        if os.fspath(destino).endswith("resultados.csv"):
            raise OSError("no se puede renombrar")
        renombrar(origen, destino)

    monkeypatch.setattr(os, "replace", a_medias)
    with pytest.raises(OSError):
        contrastes.escribir_todo(*_a_escribir(tmp_path))
    assert [ruta.name for ruta in tmp_path.iterdir()] == ["RESULTADOS.md"]
    assert (tmp_path / "RESULTADOS.md").read_text(encoding="utf-8") == "antes\n"


# --- El script ---


@pytest.fixture
def script(raiz, monkeypatch):
    modulo = _script("006-contrastes", "contrastes")
    monkeypatch.setattr(modulo, "RAIZ", raiz)
    monkeypatch.setattr(modulo, "AQUI", raiz / "analisis" / "006-contrastes")
    monkeypatch.setattr(modulo, "N", N)
    return modulo


def test_el_script_no_imprime_cifras_ni_codigos(raiz, script, salidas, capsys, monkeypatch):
    monkeypatch.setattr(congelado, "exigir", lambda: COMMIT)
    monkeypatch.setattr(ciego, "cargar_sal", lambda: sintetico.SAL)
    capsys.readouterr()
    assert script.main(["--fecha", FECHA]) == 0
    salida = capsys.readouterr().out
    assert "paso 1 de" in salida and salida.count("\n") == script.PASOS
    assert not re.search(r"\d[.,]\d", salida) and not agregados._CODIGO.search(salida)
    # Lo escrito es lo calculado: el texto, tal cual, y las cuatro tablas en su carpeta.
    assert (raiz / "RESULTADOS.md").read_text(encoding="utf-8") == salidas["resultados_md"]
    aqui = raiz / "analisis" / "006-contrastes"
    assert sorted(ruta.name for ruta in aqui.iterdir()) == [
        "cotejo_del_club.csv", "descriptivo_c.csv", "descriptivo_europa.csv", "resultados.csv",
    ]  # fmt: skip
    escritos = pd.read_csv(aqui / "resultados.csv")
    assert list(escritos.columns) == list(contrastes.COLUMNAS)
    assert list(escritos["id"]) == list(salidas["resultados"]["id"])
    assert list(escritos["p"].round(12)) == list(salidas["resultados"]["p"].astype(float).round(12))
    assert pd.read_csv(aqui / "descriptivo_c.csv")["club"].tolist() == salidas["descriptivo_c"]["club"].tolist()


def test_el_script_se_detiene_si_el_codigo_no_es_el_congelado(script, monkeypatch):
    def no_congelado():
        raise NoCongelado("no coincide con la etiqueta")

    monkeypatch.setattr(congelado, "exigir", no_congelado)
    monkeypatch.setattr(ciego, "cargar_sal", lambda: pytest.fail("no debe leer la sal"))
    monkeypatch.setattr(contrastes, "escribir_todo", lambda *_: pytest.fail("no debe escribir nada"))
    with pytest.raises(NoCongelado):
        script.main([])


def test_el_script_exige_el_congelado_antes_de_leer_la_sal_y_usa_los_conjuntos_del_protocolo(script):
    texto = (RAIZ / "analisis" / "006-contrastes" / "contrastes.py").read_text(encoding="utf-8")
    assert 0 < texto.index("congelado.exigir()") < texto.index("ciego.cargar_sal()")
    assert _script("006-contrastes", "contrastes").N == 10_000


def test_la_fecha_tiene_que_ser_una_fecha(script, monkeypatch):
    monkeypatch.setattr(congelado, "exigir", lambda: pytest.fail("no debe llegar a ejecutarse"))
    with pytest.raises(SystemExit):
        script.main(["--fecha", "ayer"])
