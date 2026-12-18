"""Nombres, guardia de salida y «Lo ya visto» (plan 6b, tarea 6)."""

import pandas as pd
import pytest
from datos_de_prueba import SAL, codigo, equivalencias
from nombres import (
    CELDAS,
    ROBUSTEZ,
    SinNombre,
    exigir_sin_codigos,
    leer_ya_visto,
    marcar_ya_visto,
    nombrar,
)

from arbitraje import agregados, desvelado

E1 = codigo("ES-club1")
BARCELONA = codigo("ES-barcelona")
CLAVES = set(equivalencias()["clave"])


def _nombres():
    return desvelado.nombres(equivalencias(), SAL)


def test_cada_club_lleva_su_nombre():
    nombres = nombrar(pd.Series([BARCELONA, E1]), _nombres())
    assert nombres.tolist() == ["FC Barcelona", "Club ES 1"]


def test_un_club_sin_nombre_se_detiene_sin_decir_su_codigo():
    desconocido = codigo("ES-no-existe")
    with pytest.raises(SinNombre) as error:
        nombrar(pd.Series([E1, desconocido]), _nombres())
    assert desconocido not in str(error.value)
    assert not agregados._CODIGO.search(str(error.value))


def test_la_guardia_para_un_codigo_en_una_tabla_o_en_un_texto():
    with pytest.raises(agregados.NoEsAgregado):
        exigir_sin_codigos(pd.DataFrame({"club": [E1]}))
    with pytest.raises(agregados.NoEsAgregado):
        exigir_sin_codigos(f"Se destaca: {E1}, penaltis")
    assert exigir_sin_codigos("Se destaca: FC Barcelona, penaltis") == "Se destaca: FC Barcelona, penaltis"


def test_los_mensajes_de_la_guardia_no_llevan_el_codigo():
    with pytest.raises(agregados.NoEsAgregado) as error:
        exigir_sin_codigos(pd.DataFrame({"club": [E1]}))
    assert E1 not in str(error.value)


def test_las_tablas_con_nombre_llevan_club_y_publicado_y_ningun_codigo():
    for columnas in (CELDAS, ROBUSTEZ):
        assert "club" in columnas and "equipo" not in columnas
        assert columnas[-1] == "publicado" and columnas[0] == "tipo"


def _celdas():
    return pd.DataFrame({
        "liga": ["ES1", "ES1", "ES1", "ES1"],
        "equipo": [BARCELONA, BARCELONA, BARCELONA, E1],
        "medida": ["penaltis", "penaltis", "expulsiones", "penaltis"],
        "desde": [2015, 2015, 2015, 2015],
        "hasta": [2017, 2015, 2017, 2017],
    })  # fmt: skip


def _ya_visto(*filas):
    return pd.DataFrame(filas, columns=["numero", "liga", "clave_equipo", "medida", "temporadas"], dtype=str)


def test_una_celda_que_coincide_en_club_medida_y_temporadas_lleva_su_numero():
    ya_visto = _ya_visto(("1", "ES1", "ES-barcelona", "penaltis", "2015-2017"))
    assert marcar_ya_visto(_celdas(), ya_visto, SAL, CLAVES).tolist() == ["1", None, None, None]


def test_una_fila_que_solo_solapa_no_marca_ninguna_celda_y_se_detiene():
    # La celda de 2015 solapa con 2015-2017 y no lleva número (la prueba de arriba); una fila que
    # no coincide exactamente con ninguna celda no puede marcar nada: se detiene.
    ya_visto = _ya_visto(("1", "ES1", "ES-barcelona", "penaltis", "2015-2017"), ("2", "ES1", "ES-barcelona", "penaltis", "2014-2016"))
    with pytest.raises(ValueError, match="fila 2 de ya_visto.csv no coincide con ninguna celda"):
        marcar_ya_visto(_celdas(), ya_visto, SAL, CLAVES)


def test_una_clave_que_no_esta_en_las_equivalencias_se_detiene():
    ya_visto = _ya_visto(("3", "ES1", "ES-barca", "penaltis", "2015-2017"))
    with pytest.raises(ValueError, match="fila 3 de ya_visto.csv lleva una clave de equipo que no está"):
        marcar_ya_visto(_celdas(), ya_visto, SAL, CLAVES)


def test_una_sola_temporada_se_escribe_sin_guion():
    ya_visto = _ya_visto(("7", "ES1", "ES-barcelona", "penaltis", "2015"))
    assert marcar_ya_visto(_celdas(), ya_visto, SAL, CLAVES).tolist() == [None, "7", None, None]


def test_dos_cifras_de_la_misma_celda_van_juntas():
    ya_visto = _ya_visto(
        ("1", "ES1", "ES-barcelona", "penaltis", "2015-2017"), ("18", "ES1", "ES-barcelona", "penaltis", "2015-2017")
    )
    assert marcar_ya_visto(_celdas(), ya_visto, SAL, CLAVES).tolist()[0] == "1, 18"


def test_ya_visto_se_lee_como_texto_y_comprueba_su_cabecera(tmp_path):
    ruta = tmp_path / "ya_visto.csv"
    ruta.write_text("numero,liga,clave_equipo,medida,temporadas\n01,ES1,ES-barcelona,penaltis,2015-2017\n")
    assert leer_ya_visto(ruta)["numero"].tolist() == ["01"]
    ruta.write_text("numero,liga,equipo,medida\n")
    with pytest.raises(ValueError):
        leer_ya_visto(ruta)


def test_una_medida_o_unas_temporadas_mal_escritas_se_detienen():
    with pytest.raises(ValueError):
        marcar_ya_visto(_celdas(), _ya_visto(("1", "ES1", "ES-barcelona", "corners", "2015-2017")), SAL, CLAVES)
    with pytest.raises(ValueError):
        marcar_ya_visto(_celdas(), _ya_visto(("1", "ES1", "ES-barcelona", "penaltis", "2017-2015")), SAL, CLAVES)
