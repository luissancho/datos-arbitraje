"""Lo que se fija antes de ejecutar: el registro, el README y las cifras de terceros (plan 4b)."""

from pathlib import Path

import pandas as pd
import pytest
import terceros

from arbitraje import contiene_vetado

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
MARCAS = ("<!-- cotejo:inicio -->", "<!-- cotejo:fin -->")
SECCIONES = ("## Pregunta", "## Clasificación", "## Datos", "## Método", "## Límites", "## Resultado")

OBJETIVOS = CARPETA / "objetivos.csv"
CLAVES = set(pd.read_csv(RAIZ / "datos" / "equivalencias" / "equipos.csv")["clave"])
CABECERA = "objetivo,tercero,url,ventana,liga,clave,etiqueta,magnitud,cifra,partidos_esperados,ya_visto\n"
FILA = "hilo1,Maketo Lari,https://x.com/a,2015_2017,ES1,ES-barcelona,FCB,penaltis_favor,64,114,\n"

# Los saldos que publica cada tercero, copiados aparte de sus cifras: si una cifra se transcribió
# mal, su saldo no cuadra. En expulsiones, las del rival menos las propias; en penaltis, a favor
# menos en contra.
EXPULSIONES = ("expulsiones_rival", "expulsiones_propias")
PENALTIS = ("penaltis_favor", "penaltis_contra")
DEL_HILO = {
    "FCB": (26, 47), "ATH": (17, 17), "SEV": (9, 5), "ESP": (8, 1), "RSO": (5, -7),
    "ATM": (2, 17), "VILL": (-1, -3), "RM": (-6, 26), "CEL": (-12, -4), "VLC": (-15, -9),
}
DE_LA_HOJA_2016_2018 = {
    "Manchester City": 17, "Liverpool": -1, "Manchester United": 2, "Chelsea": 4, "Arsenal": -4,
    "Tottenham": 10, "Bayern": 13, "Borussia Dortmund": 10, "Paris Saint-Germain": 16,
    "Juventus": 11, "Milan": 8, "Inter": 1, "Roma": 7, "Lazio": 9, "Napoli": 11, "Barcelona": 30,
    "Real Madrid": 15, "Sevilla": 1, "Atlético de Madrid": 6, "Real Sociedad": -8,
    "Athletic Club": 5, "Celta": -5, "Valencia": -3, "Málaga": -1, "Las Palmas": -1,
    "Deportivo": 1, "Betis": -1, "Espanyol": -4,
}
DE_LA_HOJA_2019_2021 = {
    "Levante": -2, "Valencia": 0, "Valladolid": -3, "Villarreal": 7, "Alavés": -7, "Celta": 3,
    "Betis": 0, "Real Sociedad": 10, "Athletic Club": 4, "Barcelona": 9, "Eibar": 12, "Sevilla": 3,
    "Atlético de Madrid": 6, "Real Madrid": 5, "Getafe": -3,
}
DEL_VIDEO_2 = {"Barcelona": 25, "Real Madrid": 3, "Atlético de Madrid": -16}
SALDOS = {
    **{("hilo1", club, *EXPULSIONES): saldos[0] for club, saldos in DEL_HILO.items()},
    **{("hilo1", club, *PENALTIS): saldos[1] for club, saldos in DEL_HILO.items()},
    **{("video1_2016_2018", club, *PENALTIS): saldo for club, saldo in DE_LA_HOJA_2016_2018.items()},
    **{("video1_2019_2021", club, *PENALTIS): saldo for club, saldo in DE_LA_HOJA_2019_2021.items()},
    **{("video2", club, *EXPULSIONES): saldo for club, saldo in DEL_VIDEO_2.items()},
}


def test_el_readme_fija_el_metodo_antes_del_resultado():
    texto = (CARPETA / "README.md").read_text(encoding="utf-8")
    posiciones = [texto.index(seccion) for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)
    assert all(texto.count(marca) == 1 for marca in MARCAS)
    assert not contiene_vetado(texto)


def test_la_peticion_esta_anotada():
    registro = (RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8")
    assert "## Fuera de protocolo 1 — 2026-12-11" in registro


def test_las_celdas_son_las_del_anexo():
    objetivos = terceros.cargar_objetivos(OBJETIVOS, CLAVES)
    assert objetivos.groupby("objetivo").size().to_dict() == {
        "hilo1": 40, "video1_2016_2018": 56, "video1_2019_2021": 30,
        "video1_totales": 6, "video1_racha": 1, "video2": 6,
    }
    assert objetivos["url"].str.startswith("https://").all()
    assert objetivos.loc[objetivos["ya_visto"].notna(), ["clave", "cifra"]].values.tolist() == [
        ["ES-barcelona", 33], ["ES-barcelona", 3],
    ]


def test_los_saldos_que_publica_cada_tercero_cuadran():
    objetivos = terceros.cargar_objetivos(OBJETIVOS, CLAVES)
    assert len(SALDOS) == 66
    for (objetivo, etiqueta, mas, menos), saldo in SALDOS.items():
        suyas = objetivos[(objetivos["objetivo"] == objetivo) & (objetivos["etiqueta"] == etiqueta)]
        cifra = suyas.set_index("magnitud")["cifra"]
        assert cifra[mas] - cifra[menos] == saldo, (objetivo, etiqueta)


@pytest.mark.parametrize("filas", [
    FILA + FILA,                                              # celda repetida
    FILA.replace("2015_2017", "2014_2016"),                   # ventana que no existe
    FILA.replace("penaltis_favor", "corners"),                # magnitud que no existe
    FILA.replace("ES-barcelona", "ES-nadie"),                 # clave sin equivalencia
    FILA.replace("penaltis_favor", "penaltis_liga"),          # total de liga con clave
    FILA.replace("ES-barcelona", ""),                         # magnitud de club sin clave
    FILA.replace(",64,", ",,"),                               # sin cifra
    FILA.replace(",64,", ",-1,"),                             # cifra negativa
    FILA.replace(",64,", ",6.5,"),                            # cifra que no es un entero
])
def test_un_objetivo_mal_escrito_detiene(tmp_path, filas):
    ruta = tmp_path / "objetivos.csv"
    ruta.write_text(CABECERA + filas, encoding="utf-8")
    with pytest.raises(terceros.ObjetivoInvalido):
        terceros.cargar_objetivos(ruta, CLAVES)


def test_un_objetivo_bien_escrito_se_carga(tmp_path):
    ruta = tmp_path / "objetivos.csv"
    ruta.write_text(CABECERA + FILA, encoding="utf-8")
    objetivos = terceros.cargar_objetivos(ruta, CLAVES)
    assert objetivos.loc[0, "cifra"] == 64 and objetivos.loc[0, "partidos_esperados"] == 114
    assert pd.isna(objetivos.loc[0, "ya_visto"])


def test_las_descripciones_dicen_los_clubes_y_las_ligas_que_hay_en_los_objetivos():
    objetivos = terceros.cargar_objetivos(OBJETIVOS, CLAVES)
    de_club = objetivos[objetivos["clave"] != ""]
    clubes = de_club.groupby("objetivo")["clave"].nunique().to_dict()
    ligas = de_club.groupby("objetivo")["liga"].unique().map(sorted).to_dict()
    assert clubes == {"hilo1": 10, "video1_2016_2018": 28, "video1_2019_2021": 15, "video1_racha": 1, "video2": 3}
    assert "diez clubes" in terceros.DESCRIPCIONES["hilo1"] and ligas["hilo1"] == ["ES1"]
    assert "28 clubes de cinco ligas" in terceros.DESCRIPCIONES["video1_2016_2018"]
    assert len(ligas["video1_2016_2018"]) == 5
    assert "15 clubes de La Liga" in terceros.DESCRIPCIONES["video1_2019_2021"]
    assert ligas["video1_2019_2021"] == ["ES1"]
    assert set(de_club.loc[de_club["objetivo"] == "video2", "etiqueta"]) == {
        "Barcelona", "Real Madrid", "Atlético de Madrid"
    }
    assert "diez temporadas de 2016/17 a 2025/26" in terceros.S_APROXIMADO
    ventanas = objetivos.groupby("objetivo")["ventana"].unique().map(list).to_dict()
    assert ventanas["hilo1"] == ["2013_2019_hasta_2020_02_03"] and ventanas["video2"] == ["2016_2025"]
    assert ventanas["video1_2016_2018"] == ["2015_2017"] and ventanas["video1_2019_2021"] == ["2018_2020"]
    assert ventanas["video1_racha"] == ["2015_2017"]
