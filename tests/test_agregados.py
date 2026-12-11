"""Guardia de salida de la fase 3: nada por equipo, árbitro o partido, tampoco con código."""

import pandas as pd
import pytest

from arbitraje.agregados import NoEsAgregado, decir, escribir, exigir_agregado, imprimir
from arbitraje.manifiesto import RAIZ


def test_rechaza_columna_de_equipo():
    with pytest.raises(NoEsAgregado):
        exigir_agregado(pd.DataFrame({"equipo": ["x"], "n": [1]}))


def test_rechaza_codigo_en_cualquier_columna():
    with pytest.raises(NoEsAgregado):
        exigir_agregado(pd.DataFrame({"nota": ["E-0123456789"]}))


def test_rechaza_codigo_en_el_indice():
    with pytest.raises(NoEsAgregado):
        exigir_agregado(pd.DataFrame({"n": [1]}, index=["A-0123456789"]))


def test_acepta_agregado_de_liga(tmp_path):
    t = pd.DataFrame({"liga": ["ES1"], "temporada": [2010], "n": [380]})
    escribir(t, tmp_path / "a.csv")
    assert (tmp_path / "a.csv").read_text() == "liga,temporada,n\nES1,2010,380\n"


def test_imprimir_y_decir_pasan_por_la_guardia(capsys):
    imprimir(pd.DataFrame({"liga": ["ES1"], "n": [380]}))
    decir("hecho")
    assert "ES1" in capsys.readouterr().out
    with pytest.raises(NoEsAgregado):
        imprimir(pd.DataFrame({"club": ["x"]}))
    with pytest.raises(NoEsAgregado):
        decir("el club E-0123456789 destaca")


def test_scripts_de_fase_3_solo_salen_por_la_guardia():
    scripts = [RAIZ.glob(f"analisis/{numero}-*/*.py") for numero in ("004", "005", "006")]
    for script in [s for encontrados in scripts for s in encontrados]:
        texto = script.read_text(encoding="utf-8")
        assert "print(" not in texto and ".to_csv(" not in texto, script.name



def test_rechaza_codigo_pegado_con_guion_bajo():
    with pytest.raises(NoEsAgregado):
        exigir_agregado(pd.DataFrame({"nota": ["club_E-0123456789_x"]}))


@pytest.mark.parametrize("valor", [["E-0123456789"], ("x", "A-0123456789"), {"p": "P-0123456789"}])
def test_rechaza_codigo_dentro_de_una_lista_una_tupla_o_un_diccionario(valor):
    with pytest.raises(NoEsAgregado):
        exigir_agregado(pd.DataFrame({"nota": [valor]}))


def test_rechaza_columna_vetada_en_una_cabecera_de_varios_niveles():
    tabla = pd.DataFrame([[1]], columns=pd.MultiIndex.from_tuples([("suma", "equipo")]))
    with pytest.raises(NoEsAgregado):
        exigir_agregado(tabla)


def test_rechaza_cabecera_con_un_nivel_que_se_llama_como_una_columna_vetada():
    cabecera = pd.MultiIndex.from_tuples([("suma", "x")], names=[None, "equipo"])
    with pytest.raises(NoEsAgregado):
        exigir_agregado(pd.DataFrame([[1]], columns=cabecera))


def test_rechaza_codigo_en_una_cabecera_de_varios_niveles():
    tabla = pd.DataFrame([[1]], columns=pd.MultiIndex.from_tuples([("suma", "E-0123456789")]))
    with pytest.raises(NoEsAgregado):
        exigir_agregado(tabla)


def test_decir_rechaza_codigo_pegado_con_guion_bajo():
    with pytest.raises(NoEsAgregado):
        decir("fila_A-0123456789")


def test_acepta_numeros_listas_sin_codigo_y_textos_parecidos():
    tabla = pd.DataFrame({"liga": ["ES1"], "n": [3], "tasa": [0.25], "nota": [["ES1-2005", "UE-12"]]})
    assert exigir_agregado(tabla) is tabla
