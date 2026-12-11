"""Script del análisis 004: la especificación «misma fuente» de las amarillas por falta de liga."""

import importlib.util
import itertools

import numpy as np
import pandas as pd
import pytest

from arbitraje.esquema import COLUMNAS_PARTIDOS, COLUMNAS_RECUENTOS
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS

TEMPORADAS = (2016, 2017)
SIN_FALTAS = "p2017-0-1"
VACIO = pd.DataFrame(columns=list(COLUMNAS_RECUENTOS))
TASAS = pd.DataFrame(
    [(medida, "ES1", t, True) for medida in ("amarillas", "faltas") for t in TEMPORADAS],
    columns=["medida", "liga", "temporada", "entra"],
)
# Con la misma fuente, las faltas solo entran en la segunda temporada.
TASAS_MISMA = TASAS.assign(entra=(TASAS["medida"] == "amarillas") | (TASAS["temporada"] == 2017))
ARCHIVO = "saldos_liga_amarillas_por_falta_principal_misma_fuente.parquet"


@pytest.fixture
def script(tmp_path, monkeypatch):
    ruta = RAIZ / "analisis" / "004-elo-y-modelo" / "ajuste.py"
    espec = importlib.util.spec_from_file_location("ajuste_004", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    monkeypatch.setattr(modulo, "MODELO", tmp_path)
    return modulo


def _capa(semilla=7):
    """Seis clubes a doble vuelta en dos temporadas; a la misma fuente le faltan las faltas de un partido."""
    rng = np.random.default_rng(semilla)
    partidos, recuentos, misma, elos = [], [], [], []
    for temporada in TEMPORADAS:
        for i, j in itertools.permutations(range(6), 2):
            ident = f"p{temporada}-{i}-{j}"
            fila = (ident, "ES1", temporada, f"{temporada}-09-01", f"c{i}", f"c{j}", 1, 0, "jugado", "arb", "football_data")
            partidos.append(fila)
            elos.append((ident, 1500 + 60 * i + rng.normal(0, 10), 1500 + 60 * j + rng.normal(0, 10)))
            for club in (f"c{i}", f"c{j}"):
                recuentos.append((ident, club, "amarillas", int(rng.poisson(2.5)), "football_data"))
                recuentos.append((ident, club, "faltas", int(rng.poisson(14)) + 1, "football_data"))
                misma.append((ident, club, "amarillas", int(rng.poisson(2.5)), "sportmonks"))
                if ident != SIN_FALTAS:
                    misma.append((ident, club, "faltas", int(rng.poisson(14)) + 1, "sportmonks_estadisticas"))
    return (
        pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS)),
        pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS)),
        pd.DataFrame(misma, columns=list(COLUMNAS_RECUENTOS)),
        pd.DataFrame(elos, columns=["id_partido", "elo_local", "elo_visitante"]),
    )


def test_misma_fuente_es_una_especificacion_mas_de_las_amarillas_por_falta_de_liga(script, tmp_path):
    partidos, recuentos, misma, elos = _capa()
    del_modelo, excluidos, calibraciones = script._ajustar_ambito(
        "liga", partidos, recuentos, VACIO, elos, TASAS, ("amarillas_por_falta",), misma=misma, tasas_misma=TASAS_MISMA
    )
    # La base usa las dos temporadas; la misma fuente, solo la que entra con ella, menos el
    # partido que esa fuente no trae: no lo rellena con las faltas de la principal.
    assert [(f["variante"], f["especificacion"], f["n"]) for f in del_modelo] == [
        ("principal", "base", 120),
        ("principal", "misma_fuente", 58),
    ]
    assert [(f["especificacion"], f["sin_dato"]) for f in excluidos] == [("base", 0), ("misma_fuente", 1)]
    saldos = pd.read_parquet(tmp_path / ARCHIVO)
    assert set(saldos["temporada"]) == {2017}
    assert len(saldos) == 58
    assert SIN_FALTAS not in set(saldos["id_partido"])
    assert len(calibraciones) == 1


def test_sin_recuentos_de_la_misma_fuente_no_hay_esa_especificacion(script, tmp_path):
    partidos, recuentos, _, elos = _capa()
    del_modelo, _, _ = script._ajustar_ambito("liga", partidos, recuentos, VACIO, elos, TASAS, ("amarillas_por_falta",))
    assert [f["especificacion"] for f in del_modelo] == ["base"]
    assert not (tmp_path / ARCHIVO).exists()


def test_la_misma_fuente_no_toca_las_faltas_como_medida(script):
    partidos, recuentos, misma, elos = _capa()
    del_modelo, _, _ = script._ajustar_ambito(
        "liga", partidos, recuentos, VACIO, elos, TASAS, ("faltas",), misma=misma, tasas_misma=TASAS_MISMA
    )
    assert [f["especificacion"] for f in del_modelo] == ["base"]


def test_la_misma_fuente_es_solo_de_liga_y_de_la_variante_principal(script):
    medida = MEDIDAS["amarillas_por_falta"]
    assert script._especificaciones("liga", medida, "principal", misma=True) == ("base", "misma_fuente")
    assert script._especificaciones("liga", medida, "sin_publico", misma=True) == ("base",)
    assert script._especificaciones("europa", medida, "principal", misma=True) == ("base", "sin_elo", "solo_grupos")
    assert script._especificaciones("liga", MEDIDAS["penaltis"], "principal", misma=True) == ("base", "con_tiros")
