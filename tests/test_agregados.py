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
    for script in [*RAIZ.glob("analisis/004-*/*.py"), *RAIZ.glob("analisis/005-*/*.py")]:
        texto = script.read_text(encoding="utf-8")
        assert "print(" not in texto and ".to_csv(" not in texto, script.name
