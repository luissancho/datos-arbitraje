"""El script del análisis 011, de punta a punta con una raíz de mentira. No lee `datos/`."""

import re
import warnings
from datetime import date

import datos_de_prueba_escalera as datos
import de_la_cifra
import escalera
import pandas as pd
import pytest
import relato

from arbitraje import ciego, congelado

SAL = "sal-de-prueba"
FECHA, COMMIT = date(2026, 12, 30), "abc1234"
CELDAS = "barrido/009-barrido/celdas.csv"
RESULTADOS = "analisis/006-contrastes/resultados.csv"
EN_GIT = "fuera-de-protocolo/011-de-la-cifra-al-contraste"
HECHOS = [
    "mc_penaltis_2015_2017", "mc_penaltis_2018_2020", "ml_penaltis_2013_2020",
    "ml_expulsiones_2013_2020", "mc_expulsiones_2016_2025", "rmtv_expulsiones_2005_2017",
    "rmtv_amarillas_2005_2017",
]  # fmt: skip
DEL_ENSAYO = dict(zip(de_la_cifra.RECUENTOS, (7, 2, 2, 3, 0, 6, 18, 8, 12), strict=True))


@pytest.fixture
def sitio(tmp_path):
    """La raíz de mentira y la carpeta del análisis, con su README y sus hechos."""
    return datos.raiz_de_prueba(tmp_path, SAL)


def _ejecutar(sitio, commit=COMMIT):
    raiz, carpeta = sitio
    return de_la_cifra.ejecutar(raiz, carpeta, sal=SAL, fecha=FECHA, commit=commit)


def _ficheros(carpeta) -> dict[str, bytes]:
    return {ruta.name: ruta.read_bytes() for ruta in sorted(carpeta.iterdir())}


def _cambiar(raiz, relativa, columna, valor, donde=None):
    """Cambia una columna de una tabla CSV de la raíz: entera, o donde diga `donde`."""
    tabla = pd.read_csv(raiz / relativa, dtype=str, keep_default_na=False)
    filas = pd.Series(True, index=tabla.index) if donde is None else donde(tabla)
    assert filas.any()
    tabla.loc[filas, columna] = valor
    tabla.to_csv(raiz / relativa, index=False, lineterminator="\n")


def _la_de_2015(tabla):
    """La celda del primer hecho, en una tabla leída como texto."""
    return (
        (tabla["club"] == datos.BARCELONA) & (tabla["medida"] == "penaltis")
        & (tabla["desde"] == "2015") & (tabla["hasta"] == "2017")
    )  # fmt: skip


def test_la_ejecucion_escribe_las_cuatro_salidas_y_el_resultado(sitio):
    _, carpeta = sitio
    assert sorted(_ficheros(carpeta)) == ["README.md", "hechos.csv"]
    assert _ejecutar(sitio) == 0
    assert sorted(_ficheros(carpeta)) == sorted([*de_la_cifra.SALIDAS, "README.md", "hechos.csv"])
    peldanos = pd.read_csv(carpeta / "escalera.csv")
    assert list(peldanos.columns) == [*escalera.ESCALERA, "fecha", "commit"]
    assert peldanos["hecho"].tolist() == HECHOS
    assert peldanos["partidos"].tolist() == [6, 6, 14, 14, 20, 26, 26]
    assert peldanos["saldo"].tolist() == [6, 6, 14, -14, -20, -26, -26]
    assert peldanos["partidos_del_cotejo"].tolist() == peldanos["partidos"].tolist()
    assert set(peldanos["fecha"]) == {"2026-12-30"} and set(peldanos["commit"]) == {COMMIT}
    assert peldanos["efecto_con_tiros"].notna().tolist() == [True] * 6 + [False]
    assert peldanos["m"].dropna().tolist() == [51, 51]
    corregidas = pd.read_csv(carpeta / "familias.csv")
    assert list(corregidas.columns) == ["hecho", *de_la_cifra.familias.CORREGIDAS]
    assert corregidas["hecho"].tolist() == [HECHOS[0]] * 9 + [HECHOS[1]] * 9
    clubes = pd.read_csv(carpeta / "clubes.csv")
    assert list(clubes.columns) == ["hecho", *de_la_cifra.familias.CLUBES]
    assert clubes["hecho"].tolist() == [HECHOS[0]] * 4 + [HECHOS[1]] * 4


def test_las_entradas_son_las_doce(sitio):
    raiz, carpeta = sitio
    _ejecutar(sitio)
    entradas = pd.read_csv(carpeta / "entradas.csv")
    assert list(entradas.columns) == ["fichero", "sha256", "filas"]
    del_modelo = [
        f"datos/modelo/saldos_liga_{medida}_principal{variante}.parquet"
        for variante, medidas in (("", escalera.MEDIDAS), ("_con_tiros", de_la_cifra.CON_TIROS))
        for medida in medidas
    ]
    assert entradas["fichero"].tolist() == [
        "datos/ciego/partidos.parquet", "datos/ciego/recuentos.parquet", *del_modelo,
        f"{CELDAS} (sin publicado)", f"{RESULTADOS} (sin publicado)",
        "fuera-de-protocolo/007-cotejo-de-terceros/celdas.csv",
        "fuera-de-protocolo/010-cotejo-real-madrid-tv/celdas.csv", f"{EN_GIT}/hechos.csv",
    ]  # fmt: skip
    assert len(entradas) == 12 and entradas["sha256"].str.fullmatch("[0-9a-f]{64}").all()
    filas = dict(zip(entradas["fichero"], entradas["filas"], strict=True))
    assert filas["datos/ciego/partidos.parquet"] == 63 and filas[f"{EN_GIT}/hechos.csv"] == 7
    assert filas[f"{CELDAS} (sin publicado)"] == 52
    assert filas[f"{RESULTADOS} (sin publicado)"] == 6
    assert not (raiz / "datos" / "intermedio").exists()


def test_el_readme_conserva_lo_fijado_y_gana_el_texto(sitio):
    _, carpeta = sitio
    _ejecutar(sitio)
    readme = (carpeta / "README.md").read_text(encoding="utf-8")
    inicio, fin = de_la_cifra.MARCAS
    assert readme.startswith("# 011\n\nLo fijado.\n\n## Resultado\n\n" + inicio + "\n")
    assert readme.endswith("\n" + fin + "\n\nDespués.\n")
    assert readme.count(inicio) == 1 and readme.count(fin) == 1
    dentro = readme[readme.index(inicio) + len(inicio) : readme.index(fin)].strip("\n")
    assert dentro.startswith(relato.ENTRADA) and dentro.endswith(relato.CIERRE)
    for hecho in escalera.cargar_hechos(carpeta / "hechos.csv"):
        assert f"**{hecho.descripcion}.**" in dentro
    assert dentro.count(relato.S_SEGUN) == 2
    assert "(n.º 1, 18)" in dentro and "no baja de 1 entre 18" in dentro
    assert "(n.º 18)" in dentro
    assert "| A-expulsiones-principal | confirmatorio | 2005/06–2017/18 | -0,7500 | 26 |" in dentro


def test_todo_o_nada(sitio, monkeypatch):
    raiz, carpeta = sitio
    antes = _ficheros(carpeta)

    def falla(*_):
        raise relato.FraseFalsa("a medias")

    with monkeypatch.context() as contexto:
        contexto.setattr(relato, "texto", falla)
        with pytest.raises(relato.FraseFalsa):
            _ejecutar(sitio)
    assert _ficheros(carpeta) == antes
    with monkeypatch.context() as contexto:
        contexto.setattr(relato, "CIERRE", "Esto demuestra que no.")
        with pytest.raises(de_la_cifra.TextoVetado):
            _ejecutar(sitio)
    assert _ficheros(carpeta) == antes
    publicado = (raiz / "RESULTADOS.md").read_text(encoding="utf-8")
    (raiz / "RESULTADOS.md").write_text(publicado.replace("-0,7500", "-0,7400"), encoding="utf-8")
    with pytest.raises(relato.FraseFalsa):
        _ejecutar(sitio)
    assert _ficheros(carpeta) == antes


def test_sin_las_marcas_no_escribe_nada(sitio):
    _, carpeta = sitio
    (carpeta / "README.md").write_text("# 011\n\nSin marcas.\n", encoding="utf-8")
    antes = _ficheros(carpeta)
    with pytest.raises(de_la_cifra.SinMarcas):
        _ejecutar(sitio)
    assert _ficheros(carpeta) == antes


def test_ninguna_salida_lleva_codigos(sitio):
    raiz, carpeta = sitio
    antes = _ficheros(carpeta)
    _cambiar(raiz, CELDAS, "ya_visto", ciego.codigo("ES-otro", "equipo", SAL), _la_de_2015)
    with pytest.raises(escalera.terceros.LlevaCodigos):
        _ejecutar(sitio)
    assert _ficheros(carpeta) == antes
    with pytest.raises(escalera.terceros.LlevaCodigos):
        de_la_cifra.ensayo(raiz, carpeta, sal=SAL)


@pytest.mark.parametrize(("columna", "donde"), [("tercero", "tabla"), ("descripcion", "texto")])
def test_un_codigo_solo_en_una_tabla_o_solo_en_el_texto_tambien_detiene(sitio, columna, donde):
    _, carpeta = sitio
    hechos = pd.read_csv(carpeta / "hechos.csv", dtype=str, keep_default_na=False)
    hechos.loc[0, columna] = "Alguien, de " + ciego.codigo("ES-otro", "equipo", SAL)
    hechos.to_csv(carpeta / "hechos.csv", index=False, lineterminator="\n")
    antes = _ficheros(carpeta)
    with pytest.raises(escalera.terceros.LlevaCodigos):
        _ejecutar(sitio)
    assert _ficheros(carpeta) == antes


def test_lo_ya_visto_se_copia_como_texto(sitio):
    raiz, carpeta = sitio
    _cambiar(raiz, CELDAS, "ya_visto", "", _la_de_2015)
    assert _ejecutar(sitio) == 0
    readme = (carpeta / "README.md").read_text(encoding="utf-8")
    assert "(n.º 18)" in readme and "18.0" not in readme and "(n.º 1, 18)" not in readme
    peldanos = pd.read_csv(carpeta / "escalera.csv", dtype=str, keep_default_na=False)
    assert peldanos["ya_visto"].tolist() == ["", "18", "", "", "", "", ""]


def test_un_fallo_al_escribir_no_deja_nada_a_medias(sitio, monkeypatch):
    _, carpeta = sitio
    antes = _ficheros(carpeta)
    de_verdad, veces = pd.DataFrame.to_csv, []

    def a_la_tercera(tabla, *argumentos, **opciones):
        veces.append(1)
        if len(veces) == 3:
            raise OSError("disco lleno")
        return de_verdad(tabla, *argumentos, **opciones)

    monkeypatch.setattr(pd.DataFrame, "to_csv", a_la_tercera)
    with pytest.raises(OSError):
        _ejecutar(sitio)
    assert len(veces) == 3 and _ficheros(carpeta) == antes


def test_se_reproduce_byte_a_byte(sitio):
    _, carpeta = sitio
    _ejecutar(sitio)
    primera = _ficheros(carpeta)
    _ejecutar(sitio)
    assert _ficheros(carpeta) == primera
    _ejecutar(sitio, commit="fedcba9")
    otra = _ficheros(carpeta)
    assert [nombre for nombre in primera if primera[nombre] != otra[nombre]] == ["escalera.csv"]


def test_marcar_un_hilo_no_cambia_ninguna_salida(sitio):
    raiz, carpeta = sitio
    _ejecutar(sitio)
    primera = _ficheros(carpeta)
    _cambiar(raiz, CELDAS, "publicado", "sí")
    _cambiar(raiz, RESULTADOS, "publicado", "sí")
    _ejecutar(sitio)
    assert _ficheros(carpeta) == primera
    _cambiar(raiz, CELDAS, "banda", "0.6", lambda tabla: tabla["liga"] == "IT1")
    _ejecutar(sitio)
    despues = _ficheros(carpeta)
    assert [nombre for nombre in primera if primera[nombre] != despues[nombre]] == ["entradas.csv"]


def test_la_huella_no_cambia_al_marcar_un_hilo(tmp_path):
    def huella(contenido: str) -> str:
        (tmp_path / "tabla.csv").write_text(contenido, encoding="utf-8")
        return de_la_cifra.huella_sin_publicado(tmp_path / "tabla.csv")

    sin_marcar = huella('id,nota,publicado\na,"1, 18",no\nb,,no\n')
    assert re.fullmatch("[0-9a-f]{64}", sin_marcar)
    assert huella('id,nota,publicado\na,"1, 18",sí\nb,,sí\n') == sin_marcar
    assert huella('id,nota,publicado\na,"1, 19",no\nb,,no\n') != sin_marcar
    assert huella('id,nota,publicado\na,"1, 18",no\n') != sin_marcar
    assert huella('id,publicado,nota\na,no,"1, 18"\nb,no,\n') == sin_marcar
    malas = (
        "id,nota\na,b\n", "id,publicado,publicado\na,no,no\n", "id,publicado\na\n", "",
        "id,nota,publicado\na,1,18,no\n",
    )  # fmt: skip
    for mala in malas:
        with pytest.raises(ValueError):
            huella(mala)


def test_los_recuentos_del_ensayo(sitio):
    raiz, carpeta = sitio
    antes = _ficheros(carpeta)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert de_la_cifra.ensayo(raiz, carpeta, sal=SAL) == DEL_ENSAYO
    assert _ficheros(carpeta) == antes


def test_el_ensayo_cuenta_los_hechos_con_menos_partidos_que_la_ventana(sitio):
    raiz, carpeta = sitio
    ruta = raiz / "datos" / "modelo" / "saldos_liga_penaltis_principal.parquet"
    del_modelo = pd.read_parquet(ruta)
    uno_de_2013 = del_modelo["id_partido"] == "ES1-2013-p1"
    assert uno_de_2013.sum() == 2
    del_modelo[~uno_de_2013].to_parquet(ruta, index=False)
    recuentos = {**DEL_ENSAYO, "con_menos_partidos_que_la_ventana": 1}
    assert de_la_cifra.ensayo(raiz, carpeta, sal=SAL) == recuentos


def test_no_se_ejecuta_con_cambios_ajenos():
    estado = (
        f" M {EN_GIT}/README.md\n"
        f"?? {EN_GIT}/escalera.csv\n"
        f" M {EN_GIT}/familias.csv\n"
        f"?? {EN_GIT}/clubes.csv\n"
        f"?? {EN_GIT}/entradas.csv\n"
        f" M {EN_GIT}/relato.py\n"
        " M fuera-de-protocolo/010-cotejo-real-madrid-tv/celdas.csv\n"
    )
    assert de_la_cifra.cambios_ajenos(estado) == [
        "fuera-de-protocolo/010-cotejo-real-madrid-tv/celdas.csv",
        f"{EN_GIT}/README.md",
        f"{EN_GIT}/relato.py",
    ]
    assert de_la_cifra.cambios_ajenos(" M DESVIACIONES.md\n") == ["DESVIACIONES.md"]
    assert de_la_cifra.cambios_ajenos("") == []
    assert de_la_cifra.VIGILADO == (
        "fuera-de-protocolo", "DESVIACIONES.md", "docs/hechos-verificados.md",
    )  # fmt: skip
    assert de_la_cifra.SALIDAS == ("escalera.csv", "familias.csv", "clubes.csv", "entradas.csv")
    assert de_la_cifra.MARCAS == ("<!-- escalera:inicio -->", "<!-- escalera:fin -->")


@pytest.fixture
def orden(monkeypatch, sitio):
    """La orden principal sobre el sitio de prueba, con git y lo congelado sustituidos."""
    raiz, carpeta = sitio
    hecho = {
        "estado": "", "fuera": ["PROTOCOLO.md", "PROTOCOLO.sha256"], "cambiadas": [], "ordenes": [],
    }  # fmt: skip
    monkeypatch.setattr(de_la_cifra, "RAIZ", raiz)
    monkeypatch.setattr(de_la_cifra, "CARPETA", carpeta)
    monkeypatch.setattr(congelado, "fuera_de_la_etiqueta", lambda *_: hecho["fuera"])
    monkeypatch.setattr(congelado, "cambiadas", lambda *_: hecho["cambiadas"])
    monkeypatch.setattr(ciego, "cargar_sal", lambda: SAL)

    def git(*argumentos):
        hecho["ordenes"].append(argumentos)
        return hecho["estado"] if argumentos[0] == "status" else "abc1234\n"

    monkeypatch.setattr(de_la_cifra, "_git", git)
    return hecho, carpeta


def test_el_ensayo_solo_dice_recuentos(orden, capsys):
    hecho, carpeta = orden
    antes = _ficheros(carpeta)
    assert de_la_cifra.main(["--ensayo"]) == 0
    dicho = capsys.readouterr()
    lineas = dicho.out.splitlines()
    assert dicho.err == ""
    assert lineas == [f"{nombre}: {cuantos}" for nombre, cuantos in DEL_ENSAYO.items()]
    assert len(lineas) == 9 and all(re.fullmatch(r"[a-z_]+: \d+", linea) for linea in lineas)
    assert _ficheros(carpeta) == antes
    assert hecho["ordenes"][0] == ("status", "--porcelain", "--", *de_la_cifra.VIGILADO)


def test_la_orden_ejecuta_con_el_protocolo_distinto_de_la_etiqueta_y_nada_mas(orden, capsys):
    hecho, carpeta = orden
    assert de_la_cifra.main(["--fecha", "2026-12-30"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "Escritas las cuatro salidas y el resultado del README."
    ]
    assert hecho["ordenes"][0] == ("status", "--porcelain", "--", *de_la_cifra.VIGILADO)
    assert set(pd.read_csv(carpeta / "escalera.csv")["commit"]) == {"abc1234"}


@pytest.mark.parametrize("argumentos", [[], ["--ensayo"]])
@pytest.mark.parametrize(
    ("clave", "valor", "dice"),
    [
        ("fuera", ["PROTOCOLO.md", "src/arbitraje/tabla.py"], "src/arbitraje/tabla.py"),
        ("cambiadas", ["datos/modelo/elo.parquet"], "datos/modelo/elo.parquet"),
        ("estado", f" M {EN_GIT}/relato.py\n", "cambios sin commit"),
        ("estado", f" M {EN_GIT}/README.md\n", "README.md"),
        ("estado", " M DESVIACIONES.md\n", "DESVIACIONES.md"),
    ],
)
def test_la_orden_no_ejecuta_si_algo_no_es_lo_congelado_o_hay_cambios_sin_commit(
    orden, capsys, argumentos, clave, valor, dice
):
    hecho, carpeta = orden
    antes = _ficheros(carpeta)
    hecho[clave] = valor
    assert de_la_cifra.main(argumentos) == 1
    salida = capsys.readouterr().out
    assert "No se ejecuta" in salida and dice in salida
    assert _ficheros(carpeta) == antes


def test_la_orden_admite_el_commit_de_la_ejecucion_para_reproducirla(orden):
    _, carpeta = orden
    assert de_la_cifra.main(["--fecha", "2026-12-30", "--commit", "fedcba9"]) == 0
    assert set(pd.read_csv(carpeta / "escalera.csv")["commit"]) == {"fedcba9"}
    assert set(pd.read_csv(carpeta / "escalera.csv")["fecha"]) == {"2026-12-30"}
