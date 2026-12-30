"""Los siete hechos del análisis 011: lo que se fija antes de leer ningún dato."""

from datetime import date
from pathlib import Path

import escalera
import pandas as pd
import pytest

from arbitraje import contiene_vetado

CARPETA = Path(__file__).resolve().parent
NOMBRES = [
    "mc_penaltis_2015_2017", "mc_penaltis_2018_2020", "ml_penaltis_2013_2020",
    "ml_expulsiones_2013_2020", "mc_expulsiones_2016_2025", "rmtv_expulsiones_2005_2017",
    "rmtv_amarillas_2005_2017",
]  # fmt: skip


def _reales() -> list[escalera.Hecho]:
    return escalera.cargar_hechos(CARPETA / "hechos.csv")


def test_son_los_siete_del_plan():
    hechos = _reales()
    ventana = escalera.terceros.Ventana
    hasta_febrero = ventana(2013, 2019, date(2020, 2, 3))
    assert [hecho.hecho for hecho in hechos] == NOMBRES
    assert [hecho.ventana for hecho in hechos] == [
        ventana(2015, 2017), ventana(2018, 2020), hasta_febrero, hasta_febrero,
        ventana(2016, 2025), ventana(2005, 2017), ventana(2005, 2017),
    ]  # fmt: skip
    assert [hecho.medida for hecho in hechos] == [
        "penaltis", "penaltis", "penaltis", "expulsiones", "expulsiones", "expulsiones",
        "amarillas_por_falta",
    ]  # fmt: skip
    assert [hecho.tercero for hecho in hechos] == [
        "Mister Chip", "Mister Chip", "Maketo Lari", "Maketo Lari", "Mister Chip",
        "Real Madrid TV", "Real Madrid TV",
    ]  # fmt: skip


def test_referencias_del_plan():
    hechos = _reales()
    assert [hecho.referencia for hecho in hechos] == [
        "celda", "celda", "ninguna", "ninguna", "ninguna", "contraste", "contraste",
    ]  # fmt: skip
    assert [hecho.contraste for hecho in hechos] == [
        None, None, None, None, None, "A-expulsiones-principal",
        "A-amarillas_por_falta-principal",
    ]  # fmt: skip


def test_cada_hecho_dice_de_que_cotejo_sale():
    hechos = _reales()
    assert [(hecho.cotejo, hecho.clave_del_cotejo) for hecho in hechos] == [
        ("007", "video1_2016_2018"), ("007", "video1_2019_2021"), ("007", "hilo1"),
        ("007", "hilo1"), ("007", "video2"), ("010", "saldo_expulsiones"),
        ("010", "saldo_amarillas"),
    ]  # fmt: skip


def test_las_descripciones_son_las_del_plan_y_no_llevan_palabras_vetadas():
    hechos = _reales()
    plan = (CARPETA.parents[1] / "docs" / "planes" / "plan-06c.md").read_text(encoding="utf-8")
    for hecho in hechos:
        assert f"| `{hecho.hecho}` | {hecho.descripcion} |" in plan, hecho.hecho
        assert contiene_vetado(hecho.descripcion) == []


CAMBIOS = {
    "una medida que no es del análisis": (0, "medida", "faltas"),
    "una referencia que no existe": (0, "referencia", "vecina"),
    "referencia contraste sin contraste": (5, "contraste", ""),
    "contraste con otra referencia": (0, "contraste", "A-penaltis-principal"),
    "hasta antes que desde": (0, "hasta", "2014"),
    "un hecho repetido": (1, "hecho", "mc_penaltis_2015_2017"),
    "un corte fuera de la última temporada": (2, "corte", "2018-02-03"),
    "un corte que no es una fecha": (2, "corte", "febrero"),
    "un corte en una ventana con referencia": (2, "referencia", "celda"),
    "un año que no es un entero": (0, "desde", "2015/16"),
    "un cotejo que no existe": (0, "cotejo", "008"),
    "sin clave del cotejo": (0, "clave_del_cotejo", ""),
    "sin descripción": (0, "descripcion", ""),
}


@pytest.mark.parametrize("caso", CAMBIOS)
def test_rechaza_lo_que_no_se_puede_calcular(tmp_path, caso):
    fila, columna, valor = CAMBIOS[caso]
    tabla = pd.read_csv(CARPETA / "hechos.csv", dtype=str, keep_default_na=False)
    tabla.loc[fila, columna] = valor
    tabla.to_csv(tmp_path / "hechos.csv", index=False)
    with pytest.raises(escalera.HechoInvalido):
        escalera.cargar_hechos(tmp_path / "hechos.csv")


@pytest.mark.parametrize("cambio", ["de_mas", "de_menos"])
def test_rechaza_una_columna_de_mas_o_de_menos(tmp_path, cambio):
    tabla = pd.read_csv(CARPETA / "hechos.csv", dtype=str, keep_default_na=False)
    tabla = tabla.assign(nota="x") if cambio == "de_mas" else tabla.drop(columns="tercero")
    tabla.to_csv(tmp_path / "hechos.csv", index=False)
    with pytest.raises(escalera.HechoInvalido):
        escalera.cargar_hechos(tmp_path / "hechos.csv")
