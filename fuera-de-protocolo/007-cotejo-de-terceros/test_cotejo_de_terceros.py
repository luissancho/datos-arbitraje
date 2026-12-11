"""La ejecución única del cotejo de terceros, de punta a punta con tablas hechas a mano (plan 4b)."""

from datetime import date

import cotejo_de_terceros
import pandas as pd
import pytest
import terceros

from arbitraje import ciego

SAL = "sal-de-prueba"
FECHA, COMMIT = date(2026, 12, 12), "abc1234"
CLAVES = {"uno": "ES-uno", "dos": "ES-dos", "tres": "ES-tres"}
PARTIDOS = [
    ("p1", "ES1", 2015, date(2015, 8, 22), "uno", "dos", 1, 0, "jugado", None, "f"),
    ("p2", "ES1", 2015, date(2015, 8, 29), "tres", "uno", 0, 0, "jugado", None, "f"),
    ("p3", "ES1", 2016, date(2016, 8, 20), "uno", "tres", 2, 1, "jugado", None, "f"),
    ("p4", "ES1", 2016, date(2016, 8, 27), "dos", "uno", 3, 0, "despachos", None, "f"),
]
RECUENTOS = [
    ("p1", "uno", "penaltis_favor", 2, "sportmonks"), ("p1", "dos", "penaltis_favor", 0, "sportmonks"),
    ("p2", "tres", "penaltis_favor", 1, "sportmonks"), ("p2", "uno", "penaltis_favor", 0, "sportmonks"),
    ("p3", "uno", "penaltis_favor", 1, "sportmonks"), ("p3", "tres", "penaltis_favor", 3, "sportmonks"),
    ("p1", "uno", "expulsiones", 0, "football_data"), ("p1", "dos", "expulsiones", 1, "football_data"),
    ("p2", "tres", "expulsiones", 2, "football_data"), ("p2", "uno", "expulsiones", 1, "football_data"),
    ("p3", "uno", "expulsiones", 0, "football_data"), ("p3", "tres", "expulsiones", 0, "football_data"),
]
OBJETIVOS = """objetivo,tercero,url,ventana,liga,clave,etiqueta,magnitud,cifra,partidos_esperados,ya_visto
hilo1,Maketo Lari,https://x.com/a,2015_2017,ES1,ES-uno,UNO,penaltis_favor,3,3,
hilo1,Maketo Lari,https://x.com/a,2015_2017,ES1,ES-uno,UNO,penaltis_contra,5,3,
hilo1,Maketo Lari,https://x.com/a,2015_2017,ES1,ES-uno,UNO,expulsiones_rival,3,3,
video1_totales,Mister Chip,https://youtu.be/b,2015_2017,ES1,,La Liga,penaltis_liga,7,,
"""
RESULTADOS = """id,medida,periodo,efecto,partidos,comparables,clubes,p_corregida,veredicto
A-penaltis-principal,penaltis,2006/07–2017/18,0.020065418041775324,456,109,17,1.0,no se rechaza
A-expulsiones-principal,expulsiones,2005/06–2017/18,0.04274657885525745,494,110,18,0.3491650834916508,no se rechaza
B-penaltis-principal,penaltis,2018/19–2025/26,-0.021920236635899096,304,104,18,1.0,no se rechaza
B-expulsiones-principal,expulsiones,2018/19–2025/26,0.023943623968383895,304,112,18,1.0,no se rechaza
"""
RESULTADOS_MD = """# Resultados

| id | fecha | periodo | n | comparables | efecto | p | p corregida | veredicto |
|---|---|---|---|---|---|---|---|---|
| A-penaltis-principal | 2026-12-11 | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,7 | +0,0201 | 0,4440 | 1,0000 | no se rechaza |
| A-expulsiones-principal | 2026-12-11 | 2005/06–2017/18 | 494 partidos en 13 temporadas | 110 club-temporadas de 18 clubes; banda 0,7 | +0,0427 | 0,0698 | 0,3492 | no se rechaza |
| B-penaltis-principal | 2026-12-11 | 2018/19–2025/26 | 304 partidos en 8 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | -0,0219 | 0,5324 | 1,0000 | no se rechaza |
| B-expulsiones-principal | 2026-12-11 | 2018/19–2025/26 | 304 partidos en 8 temporadas | 112 club-temporadas de 18 clubes; banda 0,5 | +0,0239 | 0,3940 | 1,0000 | no se rechaza |
"""
README = "# 007\n\nLo fijado.\n\n## Resultado\n\n<!-- cotejo:inicio -->\nSin ejecutar.\n<!-- cotejo:fin -->\n\nDespués.\n"
COLUMNAS_PARTIDOS = ["id_partido", "liga", "temporada", "fecha", "local", "visitante", "goles_local",
                     "goles_visitante", "estado", "arbitro", "fuente"]
COLUMNAS_RECUENTOS = ["id_partido", "equipo", "medida", "valor", "fuente"]


def _tablas(carpeta, de_equipo):
    carpeta.mkdir(parents=True)
    partidos = pd.DataFrame(PARTIDOS, columns=COLUMNAS_PARTIDOS)
    partidos[["local", "visitante"]] = partidos[["local", "visitante"]].map(de_equipo)
    recuentos = pd.DataFrame(RECUENTOS, columns=COLUMNAS_RECUENTOS)
    recuentos["equipo"] = recuentos["equipo"].map(de_equipo)
    partidos.to_parquet(carpeta / "partidos.parquet", index=False)
    recuentos.to_parquet(carpeta / "recuentos.parquet", index=False)


@pytest.fixture
def sitio(tmp_path):
    """Una raíz mínima, con la capa cifrada y una fuente con claves, y la carpeta del análisis."""
    raiz, carpeta = tmp_path / "raiz", tmp_path / "007"
    _tablas(raiz / "datos" / "ciego", lambda corto: ciego.codigo(CLAVES[corto], "equipo", SAL))
    _tablas(raiz / "datos" / "intermedio" / "football_data", CLAVES.get)
    (raiz / "datos" / "equivalencias").mkdir()
    equipos = pd.DataFrame({"clave": list(CLAVES.values()), "liga": "ES1", "fuente": "football_data",
                            "nombre": list(CLAVES)})
    equipos.to_csv(raiz / "datos" / "equivalencias" / "equipos.csv", index=False)
    (raiz / "analisis" / "003-tasas-base").mkdir(parents=True)
    tasas = pd.DataFrame(
        [(medida, "ES1", temporada, 380, 380, 100, 0.26, True, "")
         for medida in ("penaltis_favor", "expulsiones") for temporada in (2015, 2016, 2017)],
        columns=["medida", "liga", "temporada", "partidos_jugados", "partidos_con_dato", "total",
                 "por_partido", "entra", "motivo"],
    )
    tasas.to_csv(raiz / "analisis" / "003-tasas-base" / "tasas.csv", index=False)
    (raiz / "analisis" / "006-contrastes").mkdir()
    (raiz / "analisis" / "006-contrastes" / "resultados.csv").write_text(RESULTADOS, encoding="utf-8")
    (raiz / "RESULTADOS.md").write_text(RESULTADOS_MD, encoding="utf-8")
    carpeta.mkdir()
    (carpeta / "objetivos.csv").write_text(OBJETIVOS, encoding="utf-8")
    (carpeta / "README.md").write_text(README, encoding="utf-8")
    return raiz, carpeta


def _ejecutar(sitio, **otros):
    raiz, carpeta = sitio
    return cotejo_de_terceros.ejecutar(raiz, carpeta, sal=SAL, fecha=FECHA, commit=COMMIT, **otros)


def _sin_salidas(carpeta):
    return sorted(ruta.name for ruta in carpeta.iterdir()) == ["README.md", "objetivos.csv"]


def test_la_ejecucion_escribe_las_cuatro_salidas_y_el_resultado(sitio):
    _, carpeta = sitio
    assert _ejecutar(sitio) == 0
    assert sorted(ruta.name for ruta in carpeta.iterdir()) == sorted(
        ["README.md", "objetivos.csv", *cotejo_de_terceros.SALIDAS]
    )
    celdas = pd.read_csv(carpeta / "celdas.csv", keep_default_na=False)
    assert list(celdas.columns) == [*terceros.CELDAS, "fecha", "commit"]
    assert celdas["cifra_nuestra"].tolist() == [3, 4, 3, 7]
    assert celdas["categoria"].tolist() == ["igual", "distinta", "igual", "igual"]
    assert celdas["partidos"].tolist() == [3, 3, 3, 3]
    assert celdas["fuente_nuestra"].tolist() == ["sportmonks", "sportmonks", "football_data", "sportmonks"]
    assert set(celdas["fecha"]) == {"2026-12-12"} and set(celdas["commit"]) == {"abc1234"}
    por_fuente = pd.read_csv(carpeta / "por_fuente.csv")
    assert por_fuente["fuente"].unique().tolist() == ["football_data"]
    assert por_fuente["cifra"].tolist() == [3, 4, 3, 7]
    resumen = pd.read_csv(carpeta / "resumen.csv")
    assert resumen[["objetivo", "celdas", "iguales", "distintas"]].values.tolist() == [
        ["hilo1", 3, 2, 1], ["video1_totales", 1, 1, 0],
    ]
    entradas = pd.read_csv(carpeta / "entradas.csv")
    assert list(entradas.columns) == ["fichero", "sha256", "filas"]
    assert entradas["fichero"].tolist() == [
        "datos/ciego/partidos.parquet",
        "datos/ciego/recuentos.parquet",
        "datos/intermedio/football_data/partidos.parquet",
        "datos/intermedio/football_data/recuentos.parquet",
        "analisis/003-tasas-base/tasas.csv",
        "analisis/006-contrastes/resultados.csv",
        "datos/equivalencias/equipos.csv",
    ]
    assert entradas["filas"].tolist() == [4, 12, 4, 12, 6, 4, 3]
    assert entradas["sha256"].str.fullmatch("[0-9a-f]{64}").all()


def test_el_readme_conserva_lo_fijado_y_gana_el_texto(sitio):
    _, carpeta = sitio
    _ejecutar(sitio)
    readme = (carpeta / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# 007\n\nLo fijado.\n\n## Resultado\n\n<!-- cotejo:inicio -->\nEsto no es un contraste.")
    assert readme.endswith("No tenemos esos datos.\n<!-- cotejo:fin -->\n\nDespués.\n")
    assert "Sin ejecutar." not in readme
    assert (
        "| A-penaltis-principal | 2006/07–2017/18 | +0,0201 | 456 | 109 club-temporadas de 17 clubes | 1,0000 |"
    ) in readme
    assert (
        "Cifras: 3. Iguales a nuestros recuentos: 2. Con menos de un 10 % de diferencia: 0. Con un 10 % o "
        "más: 1. Detalle de las de un 10 % o más: UNO, penaltis en contra: 5 según Maketo Lari y 4 en "
        "nuestros datos (3 partidos)."
    ) in readme


def test_repetirla_con_la_misma_fecha_y_el_mismo_commit_no_cambia_nada(sitio):
    _, carpeta = sitio
    _ejecutar(sitio)
    antes = {ruta.name: ruta.read_bytes() for ruta in carpeta.iterdir()}
    _ejecutar(sitio)
    assert {ruta.name: ruta.read_bytes() for ruta in carpeta.iterdir()} == antes


@pytest.mark.parametrize(("fichero", "viejo", "nuevo", "error"), [
    ("analisis/006-contrastes/resultados.csv", "B-expulsiones-principal", "B-otro", terceros.FaltaContraste),
    ("RESULTADOS.md", "| +0,0427 |", "| +0,0428 |", terceros.FraseFalsa),
    ("RESULTADOS.md", "| B-penaltis-principal |", "| B-penaltis-otra |", terceros.FraseFalsa),
    ("RESULTADOS.md", "| 0,0698 | 0,3492 |", "| 0,3492 | 0,0698 |", terceros.FraseFalsa),
    ("RESULTADOS.md", "| efecto | p | p corregida |", "| efecto | p | otra |", terceros.FraseFalsa),
    ("RESULTADOS.md", "| 456 partidos en", "| 457 partidos en", terceros.FraseFalsa),
    ("RESULTADOS.md", "| 109 club-temporadas de 17 clubes;", "| 109 club-temporadas de 16 clubes;", terceros.FraseFalsa),
    ("RESULTADOS.md", "| 0,3492 | no se rechaza |", "| 0,3492 | descriptivo |", terceros.FraseFalsa),
    ("RESULTADOS.md", "| 2026-12-11 | 2006/07–2017/18 |", "| 2026-12-11 | 2007/08–2017/18 |", terceros.FraseFalsa),
    ("007/objetivos.csv", "ES-uno,UNO,penaltis_contra", "ES-uno,un robo,penaltis_contra",
     cotejo_de_terceros.TextoVetado),
    ("007/objetivos.csv", "La Liga", "club E-0123456789", terceros.LlevaCodigos),
    ("007/objetivos.csv", "ES-uno,UNO,penaltis_contra", "ES-nadie,UNO,penaltis_contra", terceros.ObjetivoInvalido),
])
def test_todo_o_nada(sitio, fichero, viejo, nuevo, error):
    raiz, carpeta = sitio
    ruta = carpeta / "objetivos.csv" if fichero.startswith("007/") else raiz / fichero
    ruta.write_text(ruta.read_text(encoding="utf-8").replace(viejo, nuevo), encoding="utf-8")
    with pytest.raises(error):
        _ejecutar(sitio)
    assert _sin_salidas(carpeta)
    assert (carpeta / "README.md").read_text(encoding="utf-8") == README


def test_un_codigo_en_el_texto_detiene_la_escritura(sitio, monkeypatch):
    _, carpeta = sitio
    de_verdad = terceros.texto
    monkeypatch.setattr(terceros, "texto", lambda *tablas: de_verdad(*tablas) + " E-0123456789")
    with pytest.raises(terceros.LlevaCodigos):
        _ejecutar(sitio)
    assert _sin_salidas(carpeta)


def test_un_readme_sin_las_dos_marcas_detiene_antes_de_escribir(sitio):
    _, carpeta = sitio
    (carpeta / "README.md").write_text("# 007\n\nSin marcas.\n", encoding="utf-8")
    with pytest.raises(cotejo_de_terceros.SinMarcas):
        _ejecutar(sitio)
    assert _sin_salidas(carpeta)


def test_el_ensayo_no_escribe_ni_dice_ninguna_cifra_con_nombre(sitio, capsys):
    _, carpeta = sitio
    assert _ejecutar(sitio, ensayo=True) == 0
    assert _sin_salidas(carpeta)
    assert (carpeta / "README.md").read_text(encoding="utf-8") == README
    dicho = capsys.readouterr().out
    assert "Celdas: 4; con cifra: 4" in dicho
    assert "Sin veredicto: 0" in dicho
    assert (
        "Fuentes leídas: 1 de 5; faltan: sportmonks, sportmonks_estadisticas, transfermarkt_datasets, kaggle_esd"
    ) in dicho
    for vetado in ("ES-", "UNO", "Liga", "Maketo", "igual", "cercana", "distinta"):
        assert vetado not in dicho


def test_el_ensayo_se_detiene_donde_se_detendria_la_ejecucion(sitio):
    raiz, carpeta = sitio
    publicado = (raiz / "RESULTADOS.md").read_text(encoding="utf-8")
    (raiz / "RESULTADOS.md").write_text(publicado.replace("| +0,0427 |", "| +0,0428 |"), encoding="utf-8")
    with pytest.raises(terceros.FraseFalsa):
        _ejecutar(sitio, ensayo=True)
    assert _sin_salidas(carpeta)


def test_el_ensayo_cuenta_los_motivos_sin_veredicto(sitio, capsys):
    _, carpeta = sitio
    objetivos = (carpeta / "objetivos.csv").read_text(encoding="utf-8")
    (carpeta / "objetivos.csv").write_text(objetivos.replace("penaltis_favor,3,3,", "penaltis_favor,3,250,"), encoding="utf-8")
    assert _ejecutar(sitio, ensayo=True) == 0
    assert "Sin veredicto: 1 (ventana_distinta: 1)" in capsys.readouterr().out


def test_el_ensayo_dice_cuando_ha_leido_todas_las_fuentes(sitio, capsys):
    raiz, _ = sitio
    for fuente in cotejo_de_terceros.FUENTES[1:]:
        _tablas(raiz / "datos" / "intermedio" / fuente, CLAVES.get)
    assert _ejecutar(sitio, ensayo=True) == 0
    dicho = capsys.readouterr().out
    assert "Fuentes leídas: 5 de 5\n" in dicho and "faltan" not in dicho


def test_solo_se_admiten_cambios_sin_commit_en_las_propias_salidas():
    estado = (
        " M fuera-de-protocolo/007-cotejo-de-terceros/README.md\n"
        "?? fuera-de-protocolo/007-cotejo-de-terceros/celdas.csv\n"
        " M fuera-de-protocolo/007-cotejo-de-terceros/terceros.py\n"
        "?? fuera-de-protocolo/otra/nuevo.py\n"
    )
    assert cotejo_de_terceros.cambios_ajenos(estado) == [
        "fuera-de-protocolo/007-cotejo-de-terceros/terceros.py",
        "fuera-de-protocolo/otra/nuevo.py",
    ]
    assert cotejo_de_terceros.cambios_ajenos("") == []


@pytest.fixture
def orden(monkeypatch):
    """`main` con git, la etiqueta, la sal y el cálculo sustituidos: anota con qué llama a `ejecutar`."""
    llamadas = []

    def falso_git(*argumentos):
        return orden.estado if argumentos[0] == "status" else "fedcba9\n"

    def falso_ejecutar(raiz, carpeta, **otros):
        llamadas.append((raiz, carpeta, otros))
        return 0

    orden = type("Orden", (), {"estado": "", "llamadas": llamadas})
    monkeypatch.setattr(cotejo_de_terceros, "_git", falso_git)
    monkeypatch.setattr(cotejo_de_terceros.congelado, "exigir", lambda: "afd7120")
    monkeypatch.setattr(cotejo_de_terceros.ciego, "cargar_sal", lambda: SAL)
    monkeypatch.setattr(cotejo_de_terceros, "ejecutar", falso_ejecutar)
    return orden


def test_main_no_ejecuta_con_cambios_sin_commit_fuera_de_sus_salidas(orden, capsys):
    orden.estado = " M fuera-de-protocolo/007-cotejo-de-terceros/objetivos.csv\n"
    assert cotejo_de_terceros.main(["--ensayo"]) == 1
    assert orden.llamadas == []
    assert "No se ejecuta" in capsys.readouterr().out


def test_main_no_ejecuta_si_el_metodo_no_es_el_de_la_etiqueta(orden, monkeypatch, capsys):
    def distinto():
        raise cotejo_de_terceros.congelado.NoCongelado("no coincide con la etiqueta")

    monkeypatch.setattr(cotejo_de_terceros.congelado, "exigir", distinto)
    assert cotejo_de_terceros.main([]) == 1
    assert orden.llamadas == []
    assert "No se ejecuta" in capsys.readouterr().out


def test_main_pasa_la_fecha_el_commit_y_el_ensayo(orden):
    orden.estado = " M fuera-de-protocolo/007-cotejo-de-terceros/README.md\n"
    assert cotejo_de_terceros.main(["--fecha", "2026-12-12", "--commit", "abc1234"]) == 0
    assert cotejo_de_terceros.main(["--ensayo"]) == 0
    (raiz, carpeta, primera), (_, _, segunda) = orden.llamadas
    assert carpeta == cotejo_de_terceros.CARPETA and carpeta.parent.parent == raiz
    assert primera == {"sal": SAL, "fecha": FECHA, "commit": COMMIT, "ensayo": False}
    assert segunda["commit"] == "fedcba9" and segunda["ensayo"] is True
