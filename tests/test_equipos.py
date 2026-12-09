"""Un nombre de equipo sin equivalencia detiene la ingesta: nunca se adivina."""

from pathlib import Path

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
