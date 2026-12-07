"""Pruebas del cálculo de potencia con datos simulados."""

import importlib.util
import inspect
from pathlib import Path

import pytest

import arbitraje.potencia
from arbitraje.potencia import efecto_minimo_detectable, potencia_simulada

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "analisis" / "000-potencia-simulada"


def test_razon_mayor_que_uno():
    assert efecto_minimo_detectable(0.14, 646) > 1


def test_mas_partidos_detecta_efectos_menores():
    assert efecto_minimo_detectable(0.14, 646) < efecto_minimo_detectable(0.14, 20)


def test_coincide_con_la_simulacion():
    r = efecto_minimo_detectable(0.14, 646)
    assert abs(potencia_simulada(0.14, 646, r, n_sim=4000, semilla=1) - 0.80) <= 0.03


def test_sin_efecto_no_rechaza_mas_de_lo_que_dice_alfa():
    assert potencia_simulada(0.14, 646, 1.0, n_sim=4000, semilla=2) <= 0.05 + 0.01


@pytest.mark.parametrize(
    "argumentos",
    [
        {"tasa_base": 0.0, "n_partidos": 646},
        {"tasa_base": -0.1, "n_partidos": 646},
        {"tasa_base": 0.14, "n_partidos": 0},
        {"tasa_base": 0.14, "n_partidos": 646, "alfa": 0.0},
        {"tasa_base": 0.14, "n_partidos": 646, "potencia": 1.0},
        {"tasa_base": 0.14, "n_partidos": 646, "alfa": 0.5, "potencia": 0.4},
    ],
)
def test_entradas_invalidas(argumentos):
    with pytest.raises(ValueError):
        efecto_minimo_detectable(**argumentos)


def test_no_lee_ficheros():
    fuente = inspect.getsource(arbitraje.potencia)
    for prohibido in ("open(", "read_", "duckdb", "datos/"):
        assert prohibido not in fuente


def test_la_tabla_del_readme_sale_del_script():
    espec = importlib.util.spec_from_file_location("tabla", CARPETA / "tabla.py")
    tabla = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(tabla)
    assert tabla.generar() in (CARPETA / "README.md").read_text(encoding="utf-8")
