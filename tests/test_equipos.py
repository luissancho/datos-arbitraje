"""Un nombre de equipo sin equivalencia detiene la ingesta: nunca se adivina."""

from pathlib import Path

import pandas as pd
import pytest

from arbitraje.equipos import (
    EquipoDesconocido,
    EquivalenciasInvalidas,
    cargar_equivalencias,
    clave_de,
    pendientes,
)

TABLA = cargar_equivalencias(Path(__file__).parent / "datos" / "equivalencias.csv")


def test_nombre_conocido():
    assert clave_de("Alfa", "football_data", "ES1", TABLA) == "ES-alfa"


def test_misma_grafia_en_otra_liga_es_otro_equipo():
    assert clave_de("Alfa", "football_data", "EN1", TABLA) == "EN-alfa"


def test_alias_lleva_a_la_misma_clave():
    assert clave_de("Alfa CF", "otra", "ES1", TABLA) == "ES-alfa"


def test_espacios_alrededor_no_cuentan():
    assert clave_de("  Alfa ", "football_data", "ES1", TABLA) == "ES-alfa"


def test_nombre_desconocido_detiene():
    with pytest.raises(EquipoDesconocido):
        clave_de("Omega", "football_data", "ES1", TABLA)


def test_no_adivina_por_parecido():
    with pytest.raises(EquipoDesconocido):
        clave_de("Alfa B", "football_data", "ES1", TABLA)
    with pytest.raises(EquipoDesconocido):
        clave_de("alfa", "football_data", "ES1", TABLA)
    with pytest.raises(EquipoDesconocido):
        clave_de("Alfa CF", "football_data", "ES1", TABLA)


def test_pendientes_lista_los_que_faltan():
    assert pendientes(["Beta", "Omega", "Alfa", "Omega", "Zeta"], "football_data", "ES1", TABLA) == [
        "Omega",
        "Zeta",
    ]


def test_tabla_ambigua_no_carga(tmp_path):
    ruta = tmp_path / "equipos.csv"
    ruta.write_text(
        "clave,liga,fuente,nombre\nES-alfa,ES1,f,Alfa\nES-beta,ES1,f,Alfa\n", encoding="utf-8"
    )
    with pytest.raises(EquivalenciasInvalidas):
        cargar_equivalencias(ruta)


def test_tabla_con_otra_cabecera_no_carga(tmp_path):
    ruta = tmp_path / "equipos.csv"
    ruta.write_text("clave,liga,nombre\nES-alfa,ES1,Alfa\n", encoding="utf-8")
    with pytest.raises(EquivalenciasInvalidas):
        cargar_equivalencias(ruta)


def test_la_tabla_del_repositorio_carga():
    assert list(cargar_equivalencias().columns) == ["clave", "liga", "fuente", "nombre"]


def _partidos(filas):
    from datetime import date, timedelta

    inicio = date(2020, 9, 1)
    return pd.DataFrame(
        [(inicio + timedelta(days=d), local, visitante, gl, gv) for d, local, visitante, gl, gv in filas],
        columns=["fecha", "local", "visitante", "goles_local", "goles_visitante"],
    )


def test_casar_por_resultados():
    from arbitraje.equipos import casar_por_resultados

    fuente = _partidos([(7 * i, "Alfa FC", "Beta CF", i % 3, 1) for i in range(12)])
    referencia = _partidos([(7 * i, "XX-alfa", "XX-beta", i % 3, 1) for i in range(12)])
    r = casar_por_resultados(fuente, referencia)
    assert list(r.columns) == ["nombre", "clave", "votos", "partidos"]
    assert r.values.tolist() == [["Alfa FC", "XX-alfa", 12, 12], ["Beta CF", "XX-beta", 12, 12]]


def test_un_marcador_repetido_el_mismo_dia_no_vota():
    from arbitraje.equipos import casar_por_resultados

    fuente = _partidos([(0, "Alfa FC", "Beta CF", 1, 1)])
    referencia = _partidos([(0, "XX-alfa", "XX-beta", 1, 1), (0, "XX-gamma", "XX-delta", 1, 1)])
    assert casar_por_resultados(fuente, referencia).empty


def test_dos_partidos_de_la_fuente_que_reclaman_el_mismo_de_la_referencia_no_votan():
    from arbitraje.equipos import casar_por_resultados

    # A la referencia le falta Gamma–Delta: sin esta regla, Gamma votaría por la clave de Alfa.
    fuente = _partidos([(0, "Alfa FC", "Beta CF", 1, 0), (0, "Gamma FC", "Delta CF", 1, 0)])
    referencia = _partidos([(0, "XX-alfa", "XX-beta", 1, 0)])
    assert casar_por_resultados(fuente, referencia).empty
    # Un tercer partido, con otro marcador, sigue votando.
    fuente = _partidos([(0, "Alfa FC", "Beta CF", 1, 0), (0, "Gamma FC", "Delta CF", 1, 0), (7, "Alfa FC", "Beta CF", 3, 2)])
    referencia = _partidos([(0, "XX-alfa", "XX-beta", 1, 0), (7, "XX-alfa", "XX-beta", 3, 2)])
    r = casar_por_resultados(fuente, referencia)
    assert r.values.tolist() == [["Alfa FC", "XX-alfa", 1, 2], ["Beta CF", "XX-beta", 1, 2]]


def test_un_dia_de_diferencia_vale_y_dos_no():
    from arbitraje.equipos import casar_por_resultados

    referencia = _partidos([(1, "XX-alfa", "XX-beta", 2, 0)])
    cerca = casar_por_resultados(_partidos([(0, "Alfa FC", "Beta CF", 2, 0)]), referencia)
    assert cerca.values.tolist() == [["Alfa FC", "XX-alfa", 1, 1], ["Beta CF", "XX-beta", 1, 1]]
    assert casar_por_resultados(_partidos([(3, "Alfa FC", "Beta CF", 2, 0)]), referencia).empty


def test_equivalencias_que_se_proponen_solas():
    from arbitraje.equipos import propuestas

    votos = pd.DataFrame(
        [("Alfa FC", "XX-alfa", 30, 38), ("Alfa FC", "XX-otro", 1, 38), ("Beta CF", "XX-beta", 9, 9),
         ("Gamma", "XX-gamma", 12, 30), ("Gamma", "XX-delta", 8, 30)],
        columns=["nombre", "clave", "votos", "partidos"],
    )
    seguras, dudosas = propuestas(votos)
    assert seguras.values.tolist() == [["Alfa FC", "XX-alfa", 30, 38]]
    assert sorted(set(dudosas["nombre"])) == ["Beta CF", "Gamma"]
