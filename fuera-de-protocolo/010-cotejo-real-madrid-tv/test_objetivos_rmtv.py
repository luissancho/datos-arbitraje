"""Lo que se fija antes de ejecutar: el registro, el README y las cifras del vídeo."""

from pathlib import Path

import pandas as pd
import rmtv
import test_rmtv

from arbitraje import contiene_vetado

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
MARCAS = ("<!-- cotejo:inicio -->", "<!-- cotejo:fin -->")
SECCIONES = ("## Pregunta", "## Clasificación", "## Datos", "## Método", "## Límites", "## Resultado")

# Las 16 cifras del vídeo, copiadas aparte de `objetivos.csv`: gráfico, periodo, club y cifra.
DEL_VIDEO = {
    (1, "2001/02–2017/18", "Real Madrid", -147), (1, "2001/02–2017/18", "FC Barcelona", 1114),
    (2, "1984/85–2000/01", "Real Madrid", 22), (2, "1984/85–2000/01", "FC Barcelona", 21),
    (2, "2001/02–2017/18", "Real Madrid", -15), (2, "2001/02–2017/18", "FC Barcelona", 73),
    (3, "2001/02–2017/18", "FC Barcelona", 551), (3, "2001/02–2017/18", "Real Madrid", 278),
    (4, "2001/02–2017/18", "FC Barcelona", 69), (4, "2001/02–2017/18", "Real Madrid", 96),
    (4, "2001/02–2017/18", "Bayern de Múnich", 61), (4, "2001/02–2017/18", "Manchester City", 38),
    (4, "2001/02–2017/18", "Inter de Milán", 69), (4, "2001/02–2017/18", "Paris Saint-Germain", 62),
    (5, "desde el año 2000", "FC Barcelona", 12), (5, "desde el año 2000", "Real Madrid", 23),
}  # fmt: skip
SE_COTEJAN = {
    ("saldo_amarillas", "ES-barcelona", 551), ("saldo_amarillas", "ES-real-madrid", 278),
    ("saldo_expulsiones", "ES-barcelona", 73), ("saldo_expulsiones", "ES-real-madrid", -15),
    ("expulsiones_en_clasicos", "ES-barcelona", 12), ("expulsiones_en_clasicos", "ES-real-madrid", 23),
}  # fmt: skip


def test_las_cifras_del_video_son_las_dieciseis_leidas():
    objetivos = rmtv.cargar_objetivos(CARPETA / "objetivos.csv")
    leidas = set(zip(objetivos["grafico"], objetivos["periodo"], objetivos["club"], objetivos["cifra"], strict=True))
    assert len(objetivos) == 16 and leidas == DEL_VIDEO


def test_se_cotejan_seis_y_las_demas_dicen_por_que_no():
    objetivos = rmtv.cargar_objetivos(CARPETA / "objetivos.csv")
    en_parte = objetivos[objetivos["cotejo"] == "en_parte"]
    assert set(zip(en_parte["medida"], en_parte["clave"], en_parte["cifra"], strict=True)) == SE_COTEJAN
    assert (objetivos["motivo"] != "").all()
    assert set(objetivos.loc[objetivos["cotejo"] == "no", "grafico"]) == {1, 2, 4}


def test_la_ventana_es_una_sola_y_es_la_fijada():
    assert (rmtv.VENTANA.desde, rmtv.VENTANA.hasta, rmtv.VENTANA.corte) == (2005, 2017, None)
    assert not hasattr(rmtv, "VENTANA_CLASICOS")
    assert rmtv.CLUBES == {"ES-barcelona": "FC Barcelona", "ES-real-madrid": "Real Madrid"}
    assert rmtv.CONTRASTES == ("A-expulsiones-principal", "A-amarillas_por_falta-principal")
    readme = (CARPETA / "README.md").read_text(encoding="utf-8")
    metodo = readme[readme.index("## Método") : readme.index("## Límites")]
    assert "**Ventana.** Una sola, de 2005/06 a 2017/18, para las tres medidas" in metodo
    assert "2021/22" not in metodo


def test_las_cifras_reales_pasan_por_el_calculo_y_el_texto_cuadra_con_lo_publicado(tmp_path):
    """Con las cifras del vídeo y las tablas publicadas de verdad; los recuentos, hechos a mano."""
    objetivos = rmtv.cargar_objetivos(CARPETA / "objetivos.csv")
    tablas = test_rmtv.datos()
    celdas, por_fuente = rmtv.calcular(
        objetivos, tablas, lambda clave: clave, {"football_data": tablas}, test_rmtv._tasas()
    )
    assert celdas["cifra_del_video"].tolist() == [551, 278, 73, -15, 12, 23]
    assert celdas["grafico"].tolist() == [3, 3, 2, 2, 5, 5]
    contrastes = pd.read_csv(
        RAIZ / "analisis" / "006-contrastes" / "resultados.csv", dtype=str, keep_default_na=False
    )
    texto = rmtv.texto(celdas, por_fuente, contrastes)
    rmtv.cuadra_con_resultados(texto, (RAIZ / "RESULTADOS.md").read_text(encoding="utf-8"))
    assert [linea for linea in texto.splitlines() if linea.startswith("| A-")] == [
        ("| A-expulsiones-principal | confirmatorio | 2005/06–2017/18 | +0,0427 | 494 "
         "| 110 club-temporadas de 18 clubes | 2 de 19 | 0,3492 | no se rechaza |"),
        ("| A-amarillas_por_falta-principal | secundario | 2005/06–2017/18 | -0,0899 | 494 "
         "| 106 club-temporadas de 17 clubes | 13 de 18 | 0,7500 | no se rechaza |"),
    ]  # fmt: skip
    assert "que con 17 comparables no baja de 0,0556. Se lee por el puesto." in texto
    assert "El vídeo da +551 en 17 temporadas, +32,41 por temporada." in texto
    assert "El vídeo da 23 «desde el año 2000»" in texto
    assert contiene_vetado(texto) == []
    rmtv.terceros.sin_codigos(texto)


def test_el_readme_lleva_sus_secciones_y_las_dos_marcas():
    readme = (CARPETA / "README.md").read_text(encoding="utf-8")
    posiciones = [readme.index(seccion) for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)
    assert all(readme.count(marca) == 1 for marca in MARCAS)
    assert readme.index("## Resultado") < readme.index(MARCAS[0]) < readme.index(MARCAS[1])
    assert "Fuera de protocolo 2" in readme
    assert contiene_vetado(readme) == []


def test_las_frases_fijadas_no_llevan_vocabulario_vetado():
    frases = [valor for nombre, valor in vars(rmtv).items() if nombre.isupper() and isinstance(valor, str)]
    frases += [valor for tabla in (rmtv.TITULOS, rmtv.LECTURAS) for valor in tabla.values()]
    assert len(frases) > 10
    assert [frase for frase in frases if contiene_vetado(frase)] == []


def test_la_peticion_esta_anotada_antes_de_ejecutar():
    desviaciones = (RAIZ / "DESVIACIONES.md").read_text(encoding="utf-8")
    assert "## Fuera de protocolo 2 — 2026-12-30" in desviaciones
    entrada = desviaciones[desviaciones.index("## Fuera de protocolo 2") :]
    for campo in ("Qué se pide", "Por qué queda fuera", "Qué no cambia", "Dónde está"):
        assert f"- **{campo}:**" in entrada, campo
    assert "fuera-de-protocolo/010-cotejo-real-madrid-tv/" in entrada
    indice = (RAIZ / "fuera-de-protocolo" / "README.md").read_text(encoding="utf-8")
    assert "`010-cotejo-real-madrid-tv/`" in indice
    hechos = (RAIZ / "docs" / "hechos-verificados.md").read_text(encoding="utf-8")
    assert "## 11. Llegado al proyecto después de los resultados" in hechos
    cuando = "precisó que fue después del 18 de diciembre de 2026"
    assert cuando in hechos and cuando in entrada
