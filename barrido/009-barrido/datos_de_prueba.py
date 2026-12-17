"""Capa sintética del barrido: dos ligas con descensos y temporadas fuera de la medida (plan 6b, tarea 1).

Escribe, bajo una carpeta que hace de raíz del repositorio, lo que lee el barrido: las tablas de
saldos del análisis 004 de las cinco medidas y de sus repeticiones, el dominio, `tasas.csv`,
`modelo.csv`, las equivalencias de equipos y la cabecera de `ya_visto.csv`. Todo sale de una
semilla y de la sal de prueba: ningún número significa nada.

Cada liga tiene una bolsa de diez clubes. Seis están siempre; de los otros cuatro juegan dos, que
cambian cada dos temporadas, así que descienden y vuelven. El club 5 desciende una sola temporada,
2017/18. Los penaltis empiezan en 2013/14, una temporada después que lo demás, como en la capa
real, y las faltas de `ES1` no entran en 2016/17: corta las ventanas de las faltas y de las
amarillas por falta. Las anomalías salen de recuentos simulados con `arbitraje.modelo.saldos`.
"""

from __future__ import annotations

import itertools
import shutil
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import ciego, modelo
from arbitraje.desvelado import CLUB_CONTRASTADO
from arbitraje.tabla import MEDIDAS

SAL = "sal-de-prueba"
LIGAS = ("ES1", "EN1")
PRIMERA, ULTIMA = 2012, 2024
BOLSA = 10
FUERZA = np.linspace(0.35, -0.35, BOLSA)
CARPETA = Path(__file__).resolve().parent
# Media por equipo y partido de cada medida, familia y dispersión con que se simula.
SIMULACION: dict[str, tuple[float, str, float]] = {
    "penaltis": (0.13, "poisson", 0.0),
    "expulsiones": (0.10, "poisson", 0.0),
    "amarillas_por_falta": (2.2, "binomial negativa", 0.05),
    "faltas": (13.0, "binomial negativa", 0.02),
    "penaltis_por_tiro": (0.13, "poisson", 0.0),
}
# Primera temporada de cada recuento y las ligas y temporadas que no entran.
DESDE = {"penaltis_favor": PRIMERA + 1}
FUERA = {("faltas", "ES1", 2016)}
# Repeticiones de cada medida: de su nombre a lo que cambia. Quitar temporadas o volver a sortear.
QUITAN = {
    "sin_publico": {("*", 2019), ("*", 2020)},
    "sin_recambio": {("EN1", 2014)},
    "sin_completadas": {("EN1", 2020)},
}
REPETICIONES: dict[str, tuple[str, ...]] = {
    "penaltis": ("sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas", "con_tiros"),
    "expulsiones": ("sin_publico", "con_tiros"),
    "amarillas_por_falta": ("sin_publico",),
    "faltas": ("sin_publico",),
    "penaltis_por_tiro": ("sin_recambio", "sin_publico", "con_estadisticas"),
}
# La liga y temporada de `consolidar.ALTERNATIVAS`: los penaltis de La Liga 2023/24.
CON_ESTADISTICAS = ("ES1", 2023)


def claves(liga: str) -> list[str]:
    """La bolsa de claves de una liga; la primera de `ES1` es la del FC Barcelona."""
    suyas = [f"{liga[:2]}-club{i}" for i in range(BOLSA)]
    if liga == "ES1":
        suyas[0] = CLUB_CONTRASTADO
    return suyas


def codigo(clave: str, sal: str = SAL) -> str:
    return ciego.codigo(clave, "equipo", sal)


def de_la_temporada(temporada: int) -> list[int]:
    """Los clubes de la bolsa que juegan una temporada, por su posición."""
    extras = [6, 7] if ((temporada - PRIMERA) // 2) % 2 == 0 else [8, 9]
    fijos = [i for i in range(6) if not (i == 5 and temporada == 2017)]
    return fijos + extras


def _entran(recuento: str, liga: str, temporada: int) -> bool:
    return temporada >= DESDE.get(recuento, PRIMERA) and (recuento, liga, temporada) not in FUERA


def tasas() -> pd.DataFrame:
    filas = [
        (recuento, liga, temporada, _entran(recuento, liga, temporada))
        for recuento in ("penaltis_favor", "expulsiones", "amarillas", "faltas", "tiros")
        for liga in LIGAS
        for temporada in range(PRIMERA, ULTIMA + 1)
    ]
    return pd.DataFrame(filas, columns=["medida", "liga", "temporada", "entra"])


def partidos(sal: str = SAL, semilla: int = 1) -> pd.DataFrame:
    """Dos filas por partido, una por equipo, con la fuerza de cada uno."""
    rng = np.random.default_rng(semilla)
    filas, n = [], 0
    for liga in LIGAS:
        suyas = claves(liga)
        for temporada in range(PRIMERA, ULTIMA + 1):
            juegan = de_la_temporada(temporada)
            cruces = list(itertools.permutations(juegan, 2))
            for jornada, k in enumerate(rng.permutation(len(cruces))):
                i, j = cruces[k]
                fecha = date(temporada, 8, 15) + timedelta(days=3 * jornada)
                ident = f"P-{n:010x}"
                n += 1
                for propio, ajeno, casa in ((i, j, 1), (j, i, 0)):
                    filas.append({
                        "id_partido": ident, "liga": liga, "temporada": temporada, "fecha": fecha,
                        "equipo": codigo(suyas[propio], sal), "rival": codigo(suyas[ajeno], sal),
                        "arbitro": None, "casa": casa, "fuerza": FUERZA[propio] - FUERZA[ajeno],
                    })  # fmt: skip
    return pd.DataFrame(filas)


def _recuentos(mu: np.ndarray, familia: str, alfa: float, rng) -> np.ndarray:
    if familia == "poisson":
        return rng.poisson(mu)
    return rng.negative_binomial(1 / alfa, 1 / (1 + alfa * mu))


def saldos(base: pd.DataFrame, medida: str, rng, *, factor: float = 1.0) -> pd.DataFrame:
    """La tabla de saldos de una medida, como la del análisis 004, con recuentos simulados.

    `factor` cambia lo que se espera: sirve para la especificación con los tiros.
    """
    suya = MEDIDAS[medida]
    media, familia, alfa = SIMULACION[medida]
    entran = {
        (liga, temporada)
        for liga in LIGAS for temporada in range(PRIMERA, ULTIMA + 1)
        if all(_entran(r, liga, temporada) for r in filter(None, (suya.recuento, suya.exposicion)))
    }  # fmt: skip
    pares = list(zip(base["liga"], base["temporada"], strict=True))
    tabla = base[[par in entran for par in pares]].reset_index(drop=True)
    # Un club fuerte saca más del recuento propio en penaltis y menos en los demás.
    signo = 1.0 if medida in ("penaltis", "penaltis_por_tiro") else -1.0
    esperados = media * factor * np.exp(0.2 * tabla["casa"] + signo * 0.6 * tabla["fuerza"])
    tabla = tabla.assign(valor=_recuentos(esperados.to_numpy(), familia, alfa, rng))
    return modelo.saldos(tabla, esperados.to_numpy(), suya, alfa)


def _sin(tabla: pd.DataFrame, quitar: set[tuple[str, int]]) -> pd.DataFrame:
    fuera = pd.Series(
        [(liga, t) in quitar or ("*", t) in quitar for liga, t in zip(tabla["liga"], tabla["temporada"], strict=True)],
        index=tabla.index,
    )
    return tabla[~fuera].reset_index(drop=True)


def _con_estadisticas(tabla: pd.DataFrame, medida: str, rng) -> pd.DataFrame:
    """Los penaltis de `CON_ESTADISTICAS` vueltos a sortear: mismos partidos, otros recuentos."""
    liga, temporada = CON_ESTADISTICAS
    afectadas = (tabla["liga"] == liga) & (tabla["temporada"] == temporada)
    tabla = tabla.copy()
    ruido = rng.normal(0.0, 0.3, int(afectadas.sum()))
    if MEDIDAS[medida].saldo != "sin_saldo":
        # Un mismo ruido por partido, con el signo contrario en la fila del rival.
        por_partido = dict(zip(tabla.loc[afectadas, "id_partido"], ruido, strict=False))
        signo = np.where(tabla.loc[afectadas, "equipo"] < tabla.loc[afectadas, "rival"], 1.0, -1.0)
        ruido = tabla.loc[afectadas, "id_partido"].map(por_partido).to_numpy() * signo
    tabla.loc[afectadas, "anomalia"] = tabla.loc[afectadas, "anomalia"] + ruido
    return tabla


def dominio(base: pd.DataFrame, semilla: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(semilla + 100)
    club = base.drop_duplicates(["liga", "temporada", "equipo"])[["liga", "temporada", "equipo", "fuerza"]]
    club = club.assign(dominio=0.0)
    # El dominio es el Elo medio del club menos el de su liga: aquí, su fuerza más ruido, centrado.
    fuerzas = {}
    for liga in LIGAS:
        for i, clave in enumerate(claves(liga)):
            fuerzas[codigo(clave)] = FUERZA[i]
    bruto = club["equipo"].map(fuerzas) * 200 + rng.normal(0, 15, len(club))
    club = club.assign(dominio=bruto - bruto.groupby([club["liga"], club["temporada"]]).transform("mean"))
    return club[["liga", "temporada", "equipo", "dominio"]].reset_index(drop=True)


def modelo_csv() -> pd.DataFrame:
    filas = []
    for medida, (_, familia, alfa) in SIMULACION.items():
        filas.append(("liga", medida, "principal", "base", familia, alfa))
        for repeticion in REPETICIONES[medida]:
            if repeticion == "con_tiros":
                filas.append(("liga", medida, "principal", "con_tiros", familia, alfa))
            else:
                filas.append(("liga", medida, repeticion, "base", familia, alfa))
    return pd.DataFrame(filas, columns=["ambito", "medida", "variante", "especificacion", "familia", "alfa"])


def equivalencias() -> pd.DataFrame:
    filas = []
    for liga in LIGAS:
        for i, clave in enumerate(claves(liga)):
            nombre = "Barcelona" if clave == CLUB_CONTRASTADO else f"Club {liga[:2]} {i}"
            filas.append((clave, liga, "football_data", nombre))
    return pd.DataFrame(filas, columns=["clave", "liga", "fuente", "nombre"])


def archivo(medida: str, repeticion: str) -> str:
    """El fichero de saldos de una medida y repetición, como los escribe el análisis 004."""
    sufijo = "principal_con_tiros" if repeticion == "con_tiros" else repeticion
    return f"saldos_liga_{medida}_{sufijo}.parquet"


def capa(destino: Path, semilla: int = 1, sal: str = SAL) -> Path:
    """Escribe la capa sintética del barrido bajo `destino`, que hace de raíz del repositorio."""
    rng = np.random.default_rng(semilla)
    base = partidos(sal, semilla)
    del_modelo = destino / "datos" / "modelo"
    carpetas = {n: destino / "analisis" / n for n in ("003-tasas-base", "004-elo-y-modelo")}
    for carpeta in (del_modelo, destino / "datos" / "equivalencias", destino / "barrido" / "009-barrido",
                    *carpetas.values()):
        carpeta.mkdir(parents=True, exist_ok=True)
    for medida in MEDIDAS:
        principal = saldos(base, medida, rng)
        principal.to_parquet(del_modelo / archivo(medida, "principal"), index=False)
        for repeticion in REPETICIONES[medida]:
            if repeticion in QUITAN:
                suya = _sin(principal, QUITAN[repeticion])
            elif repeticion == "con_estadisticas":
                suya = _con_estadisticas(principal, medida, rng)
            else:
                suya = saldos(base, medida, rng, factor=1.1)
            suya.to_parquet(del_modelo / archivo(medida, repeticion), index=False)
    dominio(base, semilla).to_parquet(del_modelo / "dominio.parquet", index=False)
    tasas().to_csv(carpetas["003-tasas-base"] / "tasas.csv", index=False)
    modelo_csv().to_csv(carpetas["004-elo-y-modelo"] / "modelo.csv", index=False)
    equivalencias().to_csv(destino / "datos" / "equivalencias" / "equipos.csv", index=False)
    shutil.copy(CARPETA / "ya_visto.csv", destino / "barrido" / "009-barrido" / "ya_visto.csv")
    return destino
