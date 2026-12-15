"""La ejecución única, el ensayo mudo y las comprobaciones, de punta a punta con la capa
sintética (plan 5, tarea 10)."""

import re

import comprobaciones
import congelado_arbitros
import ejecucion
import pandas as pd
import pytest
from ejecucion import calcular, calcular_con, cargar, escribir_todo, periodo, salidas_de
from ensayo import COLUMNAS, barajar, ensayar
from seudonimos import TABLAS, LlevaIdentidad

from arbitraje import agregados, ciego, contiene_vetado, desvelado
from arbitraje.congelado import NoCongelado

SAL, FECHA, COMMIT, N = "sal-de-prueba", "2026-12-12", "abc1234", 200
SEUDONIMO = re.compile(r"^(ES1|EN1|DE1|IT1|FR1)-\d{2,3}$")
CODIGO = re.compile(r"(?<![0-9A-Za-z])[EAP]-[0-9a-f]{10}(?![0-9a-f])")


@pytest.fixture(scope="module")
def raiz(capa_arbitros):
    """La capa con las tablas de la parte II escritas, con pocas simulaciones."""
    tablas = comprobaciones.comprobar(cargar(capa_arbitros, parte_ii=False), n=100, n_sim=20, n_perm=50)
    for nombre, tabla in tablas.items():
        agregados.escribir(tabla, capa_arbitros / ejecucion.CARPETA / f"{nombre}.csv")
    return capa_arbitros


@pytest.fixture(scope="module")
def salidas(raiz):
    return calcular(cargar(raiz), SAL, commit=COMMIT, fecha=FECHA, n=N, n_individual=N)


def test_las_comprobaciones_no_llevan_codigos(raiz):
    for nombre in comprobaciones.SALIDAS:
        tabla = pd.read_csv(raiz / ejecucion.CARPETA / f"{nombre}.csv")
        agregados.exigir_agregado(tabla)
        assert len(tabla) > 0, nombre


def test_las_comprobaciones_no_usan_la_anomalia(raiz):
    datos = cargar(raiz, parte_ii=False)
    otra = ejecucion.Datos(**{**datos.__dict__, "saldos": {
        clave: tabla.assign(anomalia=tabla["anomalia"] * 7 + 3) for clave, tabla in datos.saldos.items()
    }})
    uno = comprobaciones.comprobar(datos, solo="equilibrio", n=50)
    dos = comprobaciones.comprobar(otra, solo="equilibrio", n=50)
    pd.testing.assert_frame_equal(uno["equilibrio"], dos["equilibrio"])


def test_la_potencia_lleva_los_tres_sentidos(raiz):
    tabla = pd.read_csv(raiz / ejecucion.CARPETA / "potencia.csv", keep_default_na=False)
    individual = tabla[tabla["alcance"] == "individual"]
    assert set(individual["sentido"]) == {"mas", "menos", "contra"}


def test_el_suelo_cuenta_la_familia(raiz):
    tabla = pd.read_csv(raiz / ejecucion.CARPETA / "suelo.csv")
    assert tabla["medida"].tolist() == ["penaltis", "expulsiones", "amarillas_por_falta", "total"]
    assert tabla["m"].iloc[-1] == tabla["m"].iloc[:-1].sum()


def test_de_punta_a_punta_con_la_capa_sintetica(salidas):
    assert list(salidas["colectivo"].columns) == list(TABLAS["colectivo"])
    assert list(salidas["parejas"].columns) == list(TABLAS["parejas"])
    assert list(salidas["robustez"].columns) == list(TABLAS["robustez"])
    assert set(salidas["colectivo"]["tipo"]) == set(salidas["parejas"]["tipo"]) == {"exploratorio"}
    assert salidas["texto"].startswith("# Resultados exploratorios: árbitros")
    assert contiene_vetado(salidas["texto"]) == []
    assert not CODIGO.search(salidas["texto"])
    assert not re.search(r"<NA>|None|\bnan\b", salidas["texto"])
    principal = salidas["colectivo"][salidas["colectivo"]["repeticion"] == "principal"]
    assert len(principal) == 15 and principal["id"].is_unique
    assert set(salidas["colectivo"]["veredicto"]) <= {"se rechaza", "no se rechaza", "sin contraste"}
    assert (salidas["colectivo"]["fecha"] == FECHA).all() and (salidas["colectivo"]["commit"] == COMMIT).all()


def test_las_parejas_llevan_seudonimo_y_nombre(salidas):
    parejas = salidas["parejas"]
    assert len(parejas) > 0 and parejas["seudonimo"].map(lambda s: bool(SEUDONIMO.match(s))).all()
    assert desvelado.NOMBRE_DEL_CLUB in set(parejas["equipo"])
    assert not parejas["equipo"].map(lambda e: bool(CODIGO.search(e))).any()
    assert set(parejas.loc[parejas["liga"] == "ES1", "veterano"]) <= {"sí", "no"}
    assert set(parejas.loc[parejas["liga"] != "ES1", "veterano"]) == {""}
    assert (parejas["partidos"] >= 10).all()


def test_las_repeticiones_son_las_del_modelo(salidas):
    repeticiones = salidas["colectivo"].groupby("medida")["repeticion"].agg(set).to_dict()
    assert "con_tiros" in repeticiones["penaltis"] and "con_tiros" not in repeticiones["amarillas_por_falta"]
    assert "misma_fuente" not in set(salidas["colectivo"]["repeticion"])
    otras = salidas["colectivo"][salidas["colectivo"]["repeticion"] != "principal"]
    assert set(otras["robustez"]) <= {"se mantiene", "cambia"}


def test_dos_ejecuciones_dan_lo_mismo_byte_a_byte(raiz, salidas, tmp_path):
    otra = calcular(cargar(raiz), SAL, commit=COMMIT, fecha=FECHA, n=N, n_individual=N)
    uno, tipos = salidas_de(tmp_path / "uno", salidas)
    dos, _ = salidas_de(tmp_path / "dos", otra)
    escribir_todo(uno, tipos, frozenset())
    escribir_todo(dos, {r: t for r, t in zip(dos, tipos.values(), strict=True)}, frozenset())
    for a, b in zip(uno, dos, strict=True):
        if a.name != "entradas.csv":
            assert a.read_bytes() == b.read_bytes(), a.name


def test_escribe_las_seis_salidas(raiz, salidas, tmp_path):
    rutas, tipos = salidas_de(tmp_path, salidas)
    escribir_todo(rutas, tipos, cargar(raiz).prohibidos)
    assert (tmp_path / "RESULTADOS-ARBITROS.md").exists()
    for nombre in ("colectivo.csv", "parejas.csv", "robustez.csv", "entradas.csv"):
        assert (tmp_path / ejecucion.CARPETA / nombre).exists()
    assert not list(tmp_path.rglob("*.tmp"))


def test_si_falla_la_ultima_escritura_no_queda_nada(tmp_path, monkeypatch, salidas):
    rutas, tipos = salidas_de(tmp_path, salidas)
    original, ultima = ejecucion.Path.write_text, list(rutas)[-1]

    def falla_en_la_ultima(self, *a, **k):
        if self.name == f".{ultima.name}.tmp":
            raise OSError("disco lleno")
        return original(self, *a, **k)

    monkeypatch.setattr(ejecucion.Path, "write_text", falla_en_la_ultima)
    with pytest.raises(OSError):
        escribir_todo(rutas, tipos, frozenset())
    assert not [r for r in tmp_path.rglob("*") if r.is_file()]


def test_una_identidad_en_una_salida_no_deja_nada(tmp_path, salidas):
    rutas, tipos = salidas_de(tmp_path, salidas)
    texto = next(r for r in rutas if r.name == "RESULTADOS-ARBITROS.md")
    rutas = {**rutas, texto: rutas[texto] + "\nÁrbitro ES1 Número 0\n"}
    with pytest.raises(LlevaIdentidad):
        escribir_todo(rutas, tipos, frozenset({"Árbitro ES1 Número 0"}))
    assert not [r for r in tmp_path.rglob("*") if r.is_file()]


def test_el_script_no_imprime_cifras_codigos_ni_nombres(raiz, capsys, monkeypatch):
    monkeypatch.setattr(congelado_arbitros, "exigir", lambda _raiz: ("aaaaaaa", "bbbbbbb"))
    monkeypatch.setattr(ciego, "cargar_sal", lambda: SAL)
    assert ejecucion.main(["--fecha", FECHA], raiz=raiz, n=50, n_individual=50) == 0
    salida = capsys.readouterr()
    lineas = salida.out.strip().splitlines()
    permitidas = re.compile(r"^(paso \d+ de \d+|código y entradas congelados; empieza el cálculo|"
                            r"escrito RESULTADOS-ARBITROS\.md y las tablas del 008)$")
    assert lineas and all(permitidas.match(linea) for linea in lineas), lineas
    assert salida.err == ""
    assert (raiz / "RESULTADOS-ARBITROS.md").read_text(encoding="utf-8").startswith("# Resultados")


def test_el_script_se_detiene_si_no_es_lo_congelado(raiz, monkeypatch, tmp_path, capsys):
    def no_congelado(_raiz):
        raise NoCongelado("no coincide con la etiqueta")

    def sin_sal():
        raise AssertionError("no debe leer la sal")

    monkeypatch.setattr(congelado_arbitros, "exigir", no_congelado)
    monkeypatch.setattr(ciego, "cargar_sal", sin_sal)
    assert ejecucion.main([], raiz=tmp_path) == 1
    assert "NoCongelado: no coincide con la etiqueta" in capsys.readouterr().err
    assert not list(tmp_path.rglob("*"))


def test_el_ensayo_solo_escribe_recuentos_y_no_lee_la_sal(raiz, monkeypatch):
    def prohibido(*_a, **_k):
        raise AssertionError("el ensayo no exige la etiqueta ni lee la sal")

    monkeypatch.setattr(ciego, "cargar_sal", prohibido)
    monkeypatch.setattr(congelado_arbitros, "exigir", prohibido)
    monkeypatch.setattr(desvelado, "nombres", prohibido)
    tabla = ensayar(cargar(raiz), n=100, n_individual=100)
    assert list(tabla.columns) == COLUMNAS
    assert tabla["medida"].tolist() == ["penaltis", "expulsiones", "amarillas_por_falta"]
    assert tabla["terminan"].all() and (tabla["incoherencias"] == 0).all()
    assert (tabla["errores"] == "").all() and (tabla["parejas_10_14"] > 0).all()
    assert {"parejas_15_24", "parejas_25"} <= set(tabla.columns)
    agregados.exigir_agregado(tabla)


def test_el_ensayo_cuenta_un_error_por_su_nombre(raiz, monkeypatch):
    def rompe(*_a, **_k):
        raise ZeroDivisionError

    monkeypatch.setattr(ejecucion.metodo, "colectivo", rompe)
    tabla = ensayar(cargar(raiz), n=20, n_individual=20)
    assert (~tabla["terminan"]).all() and set(tabla["errores"]) == {"ZeroDivisionError"}


def test_el_ensayo_baraja_los_arbitros_dentro_de_liga_y_temporada(raiz):
    datos = cargar(raiz)
    barajados = barajar(datos, 1)
    antes, despues = datos.partidos, barajados.partidos
    for columna in ("liga", "temporada", "id_partido"):
        assert (antes[columna] == despues[columna]).all()
    clave = ["liga", "temporada"]
    a = antes.dropna(subset=["arbitro"]).groupby(clave)["arbitro"].agg(sorted)
    b = despues.dropna(subset=["arbitro"]).groupby(clave)["arbitro"].agg(sorted)
    assert a.equals(b)
    assert (antes["arbitro"].fillna("") != despues["arbitro"].fillna("")).any()
    saldos = barajados.saldos[("penaltis", "principal")]
    assert (saldos.groupby("id_partido")["arbitro"].nunique(dropna=False) == 1).all()
    por_partido = despues.set_index("id_partido")["arbitro"]
    con = saldos.dropna(subset=["arbitro"])
    assert (con["arbitro"].to_numpy() == por_partido.loc[con["id_partido"]].to_numpy()).all()


def test_lo_ya_visto_se_cuenta_y_se_marca_fuera_de_git(raiz, salidas):
    datos = cargar(raiz)
    ya_visto = pd.DataFrame([{"numero": "1", "liga": "ES1", "clave_arbitro": "ES1-arb0",
                              "clave_equipo": "", "medida": ""}])
    otros = ejecucion.Datos(**{**datos.__dict__, "ya_visto": ya_visto})
    nombres = desvelado.nombres(datos.equipos, SAL)
    s = calcular_con(otros, nombres, SAL, commit=COMMIT, fecha=FECHA, n=50, n_individual=50)
    assert "Lo ya visto." in s["texto"]
    assert len(s["marcas"]) > 0 and set(s["marcas"]["numero"]) == {"1"}
    assert s["marcas"]["seudonimo"].map(lambda x: bool(SEUDONIMO.match(x))).all()


def test_sin_cifras_ya_vistas_el_texto_dice_que_no_habia_ninguna(salidas):
    texto = salidas["texto"]  # el accesorio carga `ya_visto.csv` solo con su cabecera
    assert "no conocía ninguna cifra sobre árbitros concretos" in texto
    assert "tocan una pareja destacada" not in texto


def test_periodo():
    assert periodo(pd.Series([2005, 2025, 2010])) == "2005/06–2025/26"
    assert periodo(pd.Series([2009])) == "2009/10"
    assert periodo(pd.Series([1999])) == "1999/00"


def test_repeticiones_del_modelo():
    modelo = pd.DataFrame([
        ("liga", "penaltis", "principal", "base"), ("liga", "penaltis", "principal", "con_tiros"),
        ("liga", "penaltis", "sin_publico", "base"),
        ("liga", "amarillas_por_falta", "principal", "misma_fuente"),
        ("europa", "penaltis", "principal", "base"), ("liga", "faltas", "principal", "base"),
    ], columns=["ambito", "medida", "variante", "especificacion"])
    assert ejecucion.repeticiones_del_modelo(modelo) == {
        ("penaltis", "principal"): "saldos_liga_penaltis_principal.parquet",
        ("penaltis", "con_tiros"): "saldos_liga_penaltis_principal_con_tiros.parquet",
        ("penaltis", "sin_publico"): "saldos_liga_penaltis_sin_publico.parquet",
    }


def test_la_cobertura_lleva_las_temporadas_con_huecos(raiz):
    datos = cargar(raiz)
    assert ejecucion._cobertura(datos)[2] == ()
    saldos = dict(datos.saldos)
    for clave in [c for c in saldos if c[1] == "principal"]:
        tabla = saldos[clave]
        quitar = (tabla["liga"] == "ES1") & (tabla["temporada"] == 2010)
        saldos[clave] = tabla.assign(arbitro=tabla["arbitro"].mask(quitar))
    otros = ejecucion.Datos(**{**datos.__dict__, "saldos": saldos})
    _con, sin, huecos = ejecucion._cobertura(otros)
    assert huecos == (("ES1", 2010),) and sin > 0


def _con_un_arbitro_desviado(datos, cuanto=3.0):
    """Los saldos con un árbitro por liga que suma `cuanto` a la anomalía de todos sus partidos."""
    saldos = {}
    for clave, tabla in datos.saldos.items():
        primeros = tabla.dropna(subset=["arbitro"]).groupby("liga")["arbitro"].min()
        desviado = tabla["arbitro"].isin(set(primeros))
        saldos[clave] = tabla.assign(anomalia=tabla["anomalia"] + cuanto * desviado)
    return ejecucion.Datos(**{**datos.__dict__, "saldos": saldos})


@pytest.fixture(scope="module")
def con_destacadas(raiz):
    datos = _con_un_arbitro_desviado(cargar(raiz))
    nombres = desvelado.nombres(datos.equipos, SAL)
    return datos, calcular_con(datos, nombres, SAL, commit=COMMIT, fecha=FECHA, n=200, n_individual=2000)


def test_el_camino_de_las_destacadas(con_destacadas, tmp_path):
    datos, s = con_destacadas
    assert s["parejas"]["destacada"].any()
    assert len(s["robustez"]) > 0 and set(s["robustez"]["robustez"]) <= {"se mantiene", "cambia"}
    assert s["robustez"]["seudonimo"].map(lambda x: bool(SEUDONIMO.match(x))).all()
    rutas, tipos = salidas_de(tmp_path, s)
    escribir_todo(rutas, tipos, datos.prohibidos)
    assert "Desviación estadística en los partidos que dirigió" in s["texto"]


def test_una_pareja_que_cambia_de_signo_cambia():
    pareja = pd.Series({"efecto_sin_contraer": 0.4})
    assert ejecucion.robustez_de_pareja(pareja, pd.Series({"destacada": True, "efecto_sin_contraer": 0.3})) == "se mantiene"
    assert ejecucion.robustez_de_pareja(pareja, pd.Series({"destacada": True, "efecto_sin_contraer": -0.3})) == "cambia"
    assert ejecucion.robustez_de_pareja(pareja, pd.Series({"destacada": False, "efecto_sin_contraer": 0.3})) == "cambia"
    assert ejecucion.robustez_de_pareja(pareja, None) == "cambia"


def test_cada_fila_de_robustez_dice_sus_temporadas(raiz):
    datos = cargar(raiz)
    saldos = dict(datos.saldos)
    tabla = saldos[("penaltis", "sin_publico")]
    ultima = int(tabla["temporada"].max())
    saldos[("penaltis", "sin_publico")] = tabla[tabla["temporada"] < ultima]
    otros = ejecucion.Datos(**{**datos.__dict__, "saldos": saldos})
    s = calcular_con(otros, desvelado.nombres(datos.equipos, SAL), SAL, commit=COMMIT, fecha=FECHA,
                     n=50, n_individual=50)
    c = s["colectivo"].set_index("id")
    assert c.loc["ES1-penaltis-principal", "periodo"] != c.loc["ES1-penaltis-sin_publico", "periodo"]
    assert c.loc["ES1-penaltis-sin_publico", "periodo"].endswith(periodo(pd.Series([ultima - 1])).split("/")[0] + "/" + f"{ultima % 100:02d}")


def test_un_error_solo_dice_su_nombre(raiz, capsys, monkeypatch):
    def falla(*_a, **_k):
        raise KeyError("A-0123456789")

    monkeypatch.setattr(congelado_arbitros, "exigir", lambda _raiz: ("aaaaaaa", "bbbbbbb"))
    monkeypatch.setattr(ciego, "cargar_sal", lambda: SAL)
    monkeypatch.setattr(ejecucion, "calcular", falla)
    assert ejecucion.main([], raiz=raiz) == 1
    salida = capsys.readouterr()
    assert "A-0123456789" not in salida.out + salida.err and "KeyError" in salida.err


def test_la_cobertura_cuenta_las_cadenas_vacias_como_sin_arbitro(raiz):
    datos = cargar(raiz)
    saldos = dict(datos.saldos)
    for clave in [c for c in saldos if c[1] == "principal"]:
        tabla = saldos[clave]
        vaciar = (tabla["liga"] == "ES1") & (tabla["temporada"] == 2010)
        saldos[clave] = tabla.assign(arbitro=tabla["arbitro"].astype(object).mask(vaciar, ""))
    otros = ejecucion.Datos(**{**datos.__dict__, "saldos": saldos})
    _con, sin, huecos = ejecucion._cobertura(otros)
    assert sin > 0 and huecos == (("ES1", 2010),)


def test_la_guardia_cuenta_los_choques_con_los_textos_de_la_salida():
    equipos = pd.DataFrame({"nombre": ["Real Club Celta de Vigo", "Athletic Club"]})
    limpio = comprobaciones.guardia(frozenset({"Ana Uno", "ES-ana-uno"}), equipos)
    assert limpio["choques"].tolist() == [0] and limpio["prohibidos"].tolist() == [2]
    sucio = comprobaciones.guardia(frozenset({"—", "Celta", "12"}), equipos)
    assert sucio["choques"].tolist() == [3]
    agregados.exigir_agregado(sucio)
