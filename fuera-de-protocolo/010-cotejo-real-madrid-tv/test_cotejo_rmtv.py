"""La ejecución única del cotejo con el vídeo, de punta a punta con tablas hechas a mano."""

from datetime import date

import cotejo_rmtv
import pandas as pd
import pytest
import rmtv
import test_rmtv

from arbitraje import ciego, congelado

SAL = "sal-de-prueba"
FECHA, COMMIT = date(2026, 12, 30), "abc1234"
RESULTADOS = ",".join(test_rmtv.CONTRASTES.columns) + "\n" + "\n".join(
    ",".join(fila) for fila in test_rmtv.CONTRASTES.itertuples(index=False)
) + "\n"  # fmt: skip
README = "# 010\n\nLo fijado.\n\n## Resultado\n\n<!-- cotejo:inicio -->\nSin ejecutar.\n<!-- cotejo:fin -->\n\nDespués.\n"


def _tablas(carpeta, tablas):
    carpeta.mkdir(parents=True)
    tablas.partidos.to_parquet(carpeta / "partidos.parquet", index=False)
    tablas.recuentos.to_parquet(carpeta / "recuentos.parquet", index=False)


@pytest.fixture
def sitio(tmp_path):
    """Una raíz mínima, con la capa cifrada y dos fuentes con claves, y la carpeta del cotejo."""
    raiz, carpeta = tmp_path / "raiz", tmp_path / "010"
    _tablas(raiz / "datos" / "ciego", test_rmtv.datos(lambda clave: ciego.codigo(clave, "equipo", SAL)))
    _tablas(raiz / "datos" / "intermedio" / "football_data", test_rmtv.datos())
    a_medias = test_rmtv.datos()
    falta = a_medias.recuentos["id_partido"] == "c1"
    _tablas(
        raiz / "datos" / "intermedio" / "sportmonks",
        rmtv.terceros.Tablas(a_medias.partidos, a_medias.recuentos[~falta]),
    )
    (raiz / "analisis" / "003-tasas-base").mkdir(parents=True)
    test_rmtv._tasas().to_csv(raiz / "analisis" / "003-tasas-base" / "tasas.csv", index=False)
    (raiz / "analisis" / "006-contrastes").mkdir()
    (raiz / "analisis" / "006-contrastes" / "resultados.csv").write_text(RESULTADOS, encoding="utf-8")
    (raiz / "RESULTADOS.md").write_text(test_rmtv.RESULTADOS_MD, encoding="utf-8")
    carpeta.mkdir()
    (carpeta / "objetivos.csv").write_text(test_rmtv.OBJETIVOS, encoding="utf-8")
    (carpeta / "README.md").write_text(README, encoding="utf-8")
    return raiz, carpeta


def _ejecutar(sitio):
    raiz, carpeta = sitio
    return cotejo_rmtv.ejecutar(raiz, carpeta, sal=SAL, fecha=FECHA, commit=COMMIT)


def _sin_salidas(carpeta):
    return sorted(ruta.name for ruta in carpeta.iterdir()) == ["README.md", "objetivos.csv"]


def test_la_ejecucion_escribe_las_tres_salidas_y_el_resultado(sitio):
    _, carpeta = sitio
    assert _ejecutar(sitio) == 0
    assert sorted(ruta.name for ruta in carpeta.iterdir()) == sorted(
        ["README.md", "objetivos.csv", *cotejo_rmtv.SALIDAS]
    )
    celdas = pd.read_csv(carpeta / "celdas.csv")
    assert list(celdas.columns) == [*rmtv.CELDAS, "fecha", "commit"]
    assert celdas["cifra_nuestra"].tolist() == [31, -5, 14, -14, 1, 2]
    assert celdas["cifra_del_video"].tolist() == [40, 100, 20, -10, 4, 1]
    assert celdas["hasta"].tolist() == ["2017/18"] * 6
    assert celdas["lectura"].tolist() == [
        "dentro_del_rango", "fuera_del_rango", "sin_lectura", "sin_lectura", "cabe", "no_cabe",
    ]  # fmt: skip
    assert celdas["clave"].tolist() == ["ES-barcelona", "ES-real-madrid"] * 3
    assert set(celdas["fecha"]) == {"2026-12-30"} and set(celdas["commit"]) == {"abc1234"}
    por_fuente = pd.read_csv(carpeta / "por_fuente.csv")
    assert por_fuente["fuente"].unique().tolist() == ["football_data", "sportmonks"]
    de = {fuente: suyas["cifra"] for fuente, suyas in por_fuente.groupby("fuente", sort=False)}
    assert de["football_data"].tolist() == [31, -5, 14, -14, 1, 2]
    assert de["sportmonks"].isna().all()
    entradas = pd.read_csv(carpeta / "entradas.csv")
    assert list(entradas.columns) == ["fichero", "sha256", "filas"]
    assert entradas["fichero"].tolist() == [
        "datos/ciego/partidos.parquet",
        "datos/ciego/recuentos.parquet",
        "datos/intermedio/football_data/partidos.parquet",
        "datos/intermedio/football_data/recuentos.parquet",
        "datos/intermedio/sportmonks/partidos.parquet",
        "datos/intermedio/sportmonks/recuentos.parquet",
        "analisis/003-tasas-base/tasas.csv",
        "analisis/006-contrastes/resultados.csv",
        "fuera-de-protocolo/010-cotejo-real-madrid-tv/objetivos.csv",
    ]
    assert entradas["filas"].tolist() == [32, 124, 32, 124, 32, 120, 34, 3, 7]
    assert entradas["sha256"].str.fullmatch("[0-9a-f]{64}").all()


def test_el_readme_conserva_lo_fijado_y_gana_el_texto(sitio):
    _, carpeta = sitio
    _ejecutar(sitio)
    readme = (carpeta / "README.md").read_text(encoding="utf-8")
    assert readme.startswith(
        "# 010\n\nLo fijado.\n\n## Resultado\n\n<!-- cotejo:inicio -->\nEsto no es un contraste."
    )
    assert readme.endswith("competiciones europeas.\n<!-- cotejo:fin -->\n\nDespués.\n")
    assert "Sin ejecutar." not in readme
    assert "Saldo: +31 en 13 temporadas" in readme
    assert "| A-amarillas_por_falta-principal | secundario | 2005/06–2017/18 | -0,0899 | 494 |" in readme
    assert "no podía rechazar en ningún sentido" in readme


def test_ninguna_salida_lleva_codigos_de_la_capa_ciega(sitio):
    _, carpeta = sitio
    _ejecutar(sitio)
    codigos = {ciego.codigo(clave, "equipo", SAL) for clave in (test_rmtv.BAR, test_rmtv.MAD, test_rmtv.OTR)}
    for nombre in (*cotejo_rmtv.SALIDAS, "README.md"):
        escrito = (carpeta / nombre).read_text(encoding="utf-8")
        assert not any(codigo in escrito for codigo in codigos), nombre


def test_repetirla_no_cambia_ni_un_byte(sitio):
    _, carpeta = sitio
    _ejecutar(sitio)
    antes = {ruta.name: ruta.read_bytes() for ruta in carpeta.iterdir()}
    _ejecutar(sitio)
    assert {ruta.name: ruta.read_bytes() for ruta in carpeta.iterdir()} == antes


def test_sin_las_marcas_no_escribe_nada(sitio):
    _, carpeta = sitio
    (carpeta / "README.md").write_text("# 010\n\nSin marcas.\n", encoding="utf-8")
    with pytest.raises(cotejo_rmtv.SinMarcas):
        _ejecutar(sitio)
    assert _sin_salidas(carpeta)


def test_si_la_tabla_publicada_no_dice_lo_mismo_no_escribe_nada(sitio):
    raiz, carpeta = sitio
    publicado = (raiz / "RESULTADOS.md").read_text(encoding="utf-8")
    (raiz / "RESULTADOS.md").write_text(publicado.replace("| -0,0899 |", "| -0,0900 |"), encoding="utf-8")
    with pytest.raises(rmtv.terceros.FraseFalsa):
        _ejecutar(sitio)
    assert _sin_salidas(carpeta)
    assert (carpeta / "README.md").read_text(encoding="utf-8") == README


def test_un_texto_con_vocabulario_vetado_no_escribe_nada(sitio, monkeypatch):
    _, carpeta = sitio
    monkeypatch.setattr(rmtv, "CIERRE", "Esto demuestra que no.")
    with pytest.raises(cotejo_rmtv.TextoVetado, match="demuestra que"):
        _ejecutar(sitio)
    assert _sin_salidas(carpeta)


def test_una_salida_con_codigos_no_escribe_nada(sitio, monkeypatch):
    _, carpeta = sitio
    codigo = ciego.codigo(test_rmtv.BAR, "equipo", SAL)
    monkeypatch.setattr(rmtv, "CLUBES", {**rmtv.CLUBES, "ES-barcelona": codigo})
    with pytest.raises(rmtv.terceros.LlevaCodigos):
        _ejecutar(sitio)
    assert _sin_salidas(carpeta)


def test_los_cambios_ajenos_son_los_que_no_son_sus_salidas():
    estado = (
        " M fuera-de-protocolo/010-cotejo-real-madrid-tv/README.md\n"
        "?? fuera-de-protocolo/010-cotejo-real-madrid-tv/celdas.csv\n"
        " M fuera-de-protocolo/010-cotejo-real-madrid-tv/rmtv.py\n"
        "?? fuera-de-protocolo/007-cotejo-de-terceros/otra.csv\n"
    )
    assert cotejo_rmtv.cambios_ajenos(estado) == [
        "fuera-de-protocolo/007-cotejo-de-terceros/otra.csv",
        "fuera-de-protocolo/010-cotejo-real-madrid-tv/README.md",
        "fuera-de-protocolo/010-cotejo-real-madrid-tv/rmtv.py",
    ]
    assert cotejo_rmtv.cambios_ajenos(" M DESVIACIONES.md\n") == ["DESVIACIONES.md"]
    assert cotejo_rmtv.cambios_ajenos("") == []
    assert cotejo_rmtv.VIGILADO == (
        "fuera-de-protocolo", "DESVIACIONES.md", "docs/hechos-verificados.md",
    )  # fmt: skip


@pytest.fixture
def orden(monkeypatch, sitio):
    """La orden principal sobre el sitio de prueba, con git y lo congelado sustituidos."""
    raiz, carpeta = sitio
    hecho = {
        "estado": "", "fuera": ["PROTOCOLO.md", "PROTOCOLO.sha256"], "cambiadas": [], "ordenes": [],
    }  # fmt: skip
    monkeypatch.setattr(cotejo_rmtv, "RAIZ", raiz)
    monkeypatch.setattr(cotejo_rmtv, "CARPETA", carpeta)
    monkeypatch.setattr(congelado, "fuera_de_la_etiqueta", lambda *_: hecho["fuera"])
    monkeypatch.setattr(congelado, "cambiadas", lambda *_: hecho["cambiadas"])
    monkeypatch.setattr(ciego, "cargar_sal", lambda: SAL)


    def git(*argumentos):
        hecho["ordenes"].append(argumentos)
        return hecho["estado"] if argumentos[0] == "status" else "abc1234\n"

    monkeypatch.setattr(cotejo_rmtv, "_git", git)
    return hecho, carpeta


def test_la_orden_ejecuta_con_el_protocolo_distinto_de_la_etiqueta_y_nada_mas(orden, capsys):
    hecho, carpeta = orden
    assert cotejo_rmtv.main(["--fecha", "2026-12-30"]) == 0
    assert "Escritas" in capsys.readouterr().out
    assert hecho["ordenes"][0] == ("status", "--porcelain", "--", *cotejo_rmtv.VIGILADO)
    assert set(pd.read_csv(carpeta / "celdas.csv")["commit"]) == {"abc1234"}


@pytest.mark.parametrize(
    ("clave", "valor", "dice"),
    [
        ("fuera", ["PROTOCOLO.md", "src/arbitraje/tabla.py"], "src/arbitraje/tabla.py"),
        ("cambiadas", ["datos/ciego/recuentos.parquet"], "datos/ciego/recuentos.parquet"),
        ("estado", " M fuera-de-protocolo/010-cotejo-real-madrid-tv/rmtv.py\n", "cambios sin commit"),
        ("estado", " M fuera-de-protocolo/010-cotejo-real-madrid-tv/README.md\n", "README.md"),
        ("estado", " M docs/hechos-verificados.md\n", "docs/hechos-verificados.md"),
    ],
)
def test_la_orden_no_ejecuta_si_algo_no_es_lo_congelado_o_hay_cambios_sin_commit(
    orden, capsys, clave, valor, dice
):
    hecho, carpeta = orden
    hecho[clave] = valor
    assert cotejo_rmtv.main([]) == 1
    salida = capsys.readouterr().out
    assert "No se ejecuta" in salida and dice in salida
    assert _sin_salidas(carpeta)


def test_la_orden_admite_el_commit_de_la_ejecucion_para_reproducirla(orden):
    _, carpeta = orden
    assert cotejo_rmtv.main(["--fecha", "2026-12-30", "--commit", "fedcba9"]) == 0
    assert set(pd.read_csv(carpeta / "celdas.csv")["commit"]) == {"fedcba9"}
