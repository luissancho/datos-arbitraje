"""Capa ciega sintética con la forma de la real (plan 4, tarea 15).

Sirve para ensayar de punta a punta la ejecución de los contrastes sin tocar ningún dato real.
`capa` escribe, bajo una carpeta que hace de raíz del repositorio, lo que leen
`analisis/004-elo-y-modelo/ajuste.py` y `contrastes.cargar`: la capa ciega, las tablas de tasas,
las equivalencias de equipos y, con valores de prueba, las tablas de los análisis 002 y 005. Todo
sale de una semilla y de la sal de prueba: ningún número significa nada.

Las cinco ligas tienen 8 clubes a doble vuelta de 1993/94 a 2025/26, con recuentos desde 2005/06 y
6 árbitros por liga, tres de ellos con debut en 2019/20. La Liga de Campeones va de 2005/06 a
2025/26, con los 40 clubes en diez grupos de cuatro a doble vuelta, dos semifinales a ida y vuelta
y una final en campo neutral. Sin las semifinales, toda eliminatoria sería en campo neutral y el
modelo no podría separar una cosa de la otra. Un club de `ES1` lleva la clave del club contrastado.
"""

from __future__ import annotations

import importlib.util
import itertools
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import ciego, consolidar, europa
from arbitraje.desvelado import CLUB_CONTRASTADO
from arbitraje.esquema import (
    COLUMNAS_PARTIDOS,
    COLUMNAS_PARTIDOS_EUROPA,
    COLUMNAS_RECUENTOS,
    LIGAS,
    id_partido,
    id_partido_europeo,
    validar_partidos,
    validar_recuentos,
)
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS

SAL = "sal-de-prueba"
CLUBES = 8
PRIMERA, ULTIMA = 1993, 2025
# Primera temporada con recuentos y con árbitro, y primera de los árbitros nuevos.
CON_RECUENTOS, CON_NUEVOS = 2005, 2019
# Primera temporada con amarillas y faltas en Europa y en la fuente europea de la liga.
CON_FALTAS_EUROPEAS = 2013
COMPETICION = "UCL"
# Media de cada recuento por equipo y partido, y lo que se le suma para que no sea cero.
RECUENTOS: dict[str, tuple[float, int]] = {
    "penaltis_favor": (0.13, 0),
    "expulsiones": (0.10, 0),
    "amarillas": (2.2, 0),
    "faltas": (13.0, 1),
    "tiros": (12.0, 1),
    "tiros_puerta": (4.0, 0),
}
EUROPEOS = ("penaltis_favor", "expulsiones", "amarillas", "faltas")
# Lo que la v1.4 del protocolo saca de la medida en el control europeo.
FUERA_EN_EUROPA = {("expulsiones", 2017), ("penaltis_favor", 2024)}
FUERZA = np.linspace(0.35, -0.35, CLUBES)


def claves(liga: str) -> list[str]:
    """Las claves de los clubes de una liga; la primera de `ES1` es la del club contrastado."""
    suyas = [f"{liga[:2]}-club{i}" for i in range(CLUBES)]
    if liga == "ES1":
        suyas[0] = CLUB_CONTRASTADO
    return suyas


def _de_cada_equipo(rng, ident: str, equipos: tuple[str, str], medidas, fuente_de) -> list[tuple]:
    filas = []
    for equipo in equipos:
        for medida in medidas:
            media, suma = RECUENTOS[medida]
            filas.append((ident, equipo, medida, int(rng.poisson(media)) + suma, fuente_de(medida)))
    return filas


def _goles(rng, fuerza_local: float, fuerza_visitante: float, ventaja: float = 0.25) -> tuple[int, int]:
    return (
        int(rng.poisson(np.exp(ventaja + fuerza_local - fuerza_visitante))),
        int(rng.poisson(np.exp(fuerza_visitante - fuerza_local))),
    )


def _ligas(rng) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Partidos y recuentos de las cinco ligas, los alternativos y los de la fuente europea."""
    partidos, recuentos, alternativos, misma = [], [], [], []
    cruces = list(itertools.permutations(range(CLUBES), 2))
    for liga in LIGAS:
        suyos = claves(liga)
        for temporada in range(PRIMERA, ULTIMA + 1):
            arbitros = 0 if temporada < CON_RECUENTOS else 3 if temporada < CON_NUEVOS else 6
            for jornada, k in enumerate(rng.permutation(len(cruces))):
                i, j = cruces[k]
                ident = id_partido(liga, temporada, suyos[i], suyos[j])
                fecha = date(temporada, 8, 15) + timedelta(days=5 * jornada)
                arbitro = f"{liga}-arb{int(rng.integers(arbitros))}" if arbitros else None
                goles = _goles(rng, FUERZA[i], FUERZA[j])
                partidos.append(
                    (ident, liga, temporada, fecha.isoformat(), suyos[i], suyos[j], *goles, "jugado", arbitro, "football_data")
                )
                if temporada < CON_RECUENTOS:
                    continue
                pareja = (suyos[i], suyos[j])

                def de_lo_consolidado(medida: str, liga=liga, temporada=temporada) -> str:
                    return consolidar.RECAMBIOS.get((medida, liga, temporada), consolidar.ELECCION[medida])

                recuentos += _de_cada_equipo(rng, ident, pareja, RECUENTOS, de_lo_consolidado)
                for (medida, su_liga, su_temporada), fuente in consolidar.ALTERNATIVAS.items():
                    if (su_liga, su_temporada) == (liga, temporada):
                        alternativos += _de_cada_equipo(rng, ident, pareja, (medida,), lambda _, f=fuente: f)
                if temporada >= CON_FALTAS_EUROPEAS:
                    misma += _de_cada_equipo(rng, ident, pareja, consolidar.MISMA_FUENTE, consolidar.MISMA_FUENTE.get)
    return (
        pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS)),
        pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS)),
        pd.DataFrame(alternativos, columns=list(COLUMNAS_RECUENTOS)),
        pd.DataFrame(misma, columns=list(COLUMNAS_RECUENTOS)),
    )


def _europa(rng) -> tuple[pd.DataFrame, pd.DataFrame]:
    """La Liga de Campeones: diez grupos de cuatro, semifinales a ida y vuelta y final en campo neutral."""
    todos = [(clave, FUERZA[i]) for liga in LIGAS for i, clave in enumerate(claves(liga))]
    partidos, recuentos = [], []

    def jugar(temporada: int, fase: str, local: int, visitante: int, fecha: date, neutral: bool) -> None:
        (el_local, fuerza_local), (el_visitante, fuerza_visitante) = todos[local], todos[visitante]
        ident = id_partido_europeo(COMPETICION, temporada, fase, el_local, el_visitante)
        goles = _goles(rng, fuerza_local, fuerza_visitante, 0.0 if neutral else 0.25)
        partidos.append(
            (ident, COMPETICION, temporada, fecha.isoformat(), el_local, el_visitante, *goles, "jugado", None, "sportmonks", fase, neutral)
        )
        recuentos.extend(_de_cada_equipo(rng, ident, (el_local, el_visitante), EUROPEOS, lambda _: "sportmonks"))

    for temporada in range(CON_RECUENTOS, ULTIMA + 1):
        sorteo = [int(k) for k in rng.permutation(len(todos))]
        for grupo in range(len(todos) // 4):
            del_grupo = sorteo[4 * grupo : 4 * grupo + 4]
            for jornada, (local, visitante) in enumerate(itertools.permutations(del_grupo, 2)):
                jugar(temporada, "grupos", local, visitante, date(temporada, 9, 15) + timedelta(days=7 * jornada), False)
        for ida, (uno, otro) in enumerate(((sorteo[0], sorteo[4]), (sorteo[8], sorteo[12]))):
            jugar(temporada, "eliminatorias", uno, otro, date(temporada + 1, 4, 20 + ida), False)
            jugar(temporada, "eliminatorias", otro, uno, date(temporada + 1, 4, 27 + ida), False)
        jugar(temporada, "eliminatorias", sorteo[0], sorteo[8], date(temporada + 1, 5, 30), True)
    return (
        pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS_EUROPA)),
        pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS)),
    )


def _tasas() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Qué entra en cada medida, liga o competición y temporada, y qué entra con la fuente europea."""
    filas, de_misma = [], []
    for liga in LIGAS:
        for temporada in range(PRIMERA, ULTIMA + 1):
            for medida in ("penaltis_favor", "expulsiones", "amarillas", "faltas", "tiros"):
                # Como en la real, los penaltis empiezan una temporada después.
                desde = CON_RECUENTOS + 1 if medida == "penaltis_favor" else CON_RECUENTOS
                filas.append((medida, liga, temporada, temporada >= desde))
            for medida in consolidar.MISMA_FUENTE:
                de_misma.append((medida, liga, temporada, temporada >= CON_FALTAS_EUROPEAS))
    for temporada in range(CON_RECUENTOS, ULTIMA + 1):
        for medida in EUROPEOS:
            desde = CON_FALTAS_EUROPEAS if medida in consolidar.MISMA_FUENTE else CON_RECUENTOS
            filas.append((medida, COMPETICION, temporada, temporada >= desde and (medida, temporada) not in FUERA_EN_EUROPA))
    columnas = ["medida", "liga", "temporada", "entra"]
    return pd.DataFrame(filas, columns=columnas), pd.DataFrame(de_misma, columns=columnas)


def _contrastes_del_005() -> list[tuple[str, str]]:
    de_liga = [(contraste, medida) for contraste in ("A", "B", "C") for medida in MEDIDAS]
    return de_liga + [(f"europa {hipotesis}", medida) for hipotesis in ("A", "B") for medida in europa.MEDIDAS]


def _del_005() -> dict[str, pd.DataFrame]:
    """Las tablas del análisis 005 que lee la ejecución, con valores de prueba."""
    de_potencia, de_falsos, de_causa, de_por_club = [], [], [], []
    for contraste, medida in _contrastes_del_005():
        for potencia, minimo, maximo in ((0.5, 1.2, 1.3), (0.8, 1.3, 1.5)):
            de_potencia.append((contraste, medida, "2005-2025", 3, 100, 100, 100, 100, 0.5, potencia, minimo, maximo))
        de_falsos.append((contraste, medida, "2005-2025", 3, 600, 0.001 if medida == "faltas" else 0.05))
        if contraste in ("A", "B"):
            de_causa.append((contraste, medida, "2005-2025", 3, 600, 3.5 if medida == "faltas" else 1.0))
            de_por_club.append((contraste, medida, "2005-2025", 3, 200, 0.03, 0.07))
    return {
        "potencia.csv": pd.DataFrame(
            de_potencia,
            columns=[
                "contraste", "medida", "periodo", "clubes", "partidos_min", "partidos_max", "comparables_min",
                "comparables_max", "banda_max", "potencia", "detectable_min", "detectable_max",
            ],
        ),
        "falsos_positivos.csv": pd.DataFrame(
            de_falsos, columns=["contraste", "medida", "periodo", "clubes", "simulaciones", "tasa"]
        ),
        "causa.csv": pd.DataFrame(
            de_causa, columns=["contraste", "medida", "periodo", "clubes", "simulaciones", "dispersion"]
        ),
        "por_club.csv": pd.DataFrame(
            de_por_club, columns=["contraste", "medida", "periodo", "clubes", "simulaciones", "tasa_min", "tasa_max"]
        ),
    }  # fmt: skip


def _discrepancias(rng, recuentos: pd.DataFrame, cuantas: int = 600) -> pd.DataFrame:
    """Discrepancias inventadas entre dos fuentes en los recuentos principales, ya cegados."""
    principales = recuentos[recuentos["medida"].isin(["penaltis_favor", "expulsiones"])]
    elegidas = principales.iloc[np.sort(rng.choice(len(principales), size=cuantas, replace=False))]
    return pd.DataFrame({
        "medida": elegidas["medida"].to_numpy(),
        "fuente_a": elegidas["fuente"].to_numpy(),
        "fuente_b": "transfermarkt_datasets",
        "id_partido": elegidas["id_partido"].to_numpy(),
        "equipo": elegidas["equipo"].to_numpy(),
        "valor_a": elegidas["valor"].to_numpy(),
        "valor_b": elegidas["valor"].to_numpy() + 1,
    })  # fmt: skip


def _equivalencias() -> pd.DataFrame:
    filas = []
    for liga in LIGAS:
        for i, clave in enumerate(claves(liga)):
            nombre = "Barcelona" if clave == CLUB_CONTRASTADO else f"Club {liga[:2]} {i}"
            filas.append((clave, liga, "football_data", nombre))
    return pd.DataFrame(filas, columns=["clave", "liga", "fuente", "nombre"])


def capa(destino: Path, sal: str = SAL, semilla: int = 1) -> Path:
    """Escribe la capa sintética bajo `destino`, que hace de raíz del repositorio, y lo devuelve."""
    rng = np.random.default_rng(semilla)
    partidos, recuentos, alternativos, misma = _ligas(rng)
    partidos_europa, recuentos_europa = _europa(rng)
    validar_partidos(partidos)
    validar_partidos(partidos_europa, europa=True)
    for tabla in (recuentos, alternativos, misma, recuentos_europa):
        validar_recuentos(tabla)

    del_ciego = destino / "datos" / "ciego"
    carpetas = {
        nombre: destino / "analisis" / nombre
        for nombre in ("002-cotejo-fuentes", "003-tasas-base", "004-elo-y-modelo", "005-potencia-real", "006-contrastes")
    }
    for carpeta in (del_ciego, destino / "datos" / "modelo", destino / "datos" / "equivalencias", *carpetas.values()):
        carpeta.mkdir(parents=True, exist_ok=True)

    partidos, recuentos = ciego.cegar(partidos, recuentos, sal)
    partidos_europa, recuentos_europa = ciego.cegar(partidos_europa, recuentos_europa, sal)
    cegadas = {
        "partidos.parquet": partidos,
        "recuentos.parquet": recuentos,
        ciego.ALTERNATIVOS: ciego.cegar_recuentos(alternativos, sal),
        ciego.DE_MISMA_FUENTE: ciego.cegar_recuentos(misma, sal),
        "partidos_europa.parquet": partidos_europa,
        "recuentos_europa.parquet": recuentos_europa,
    }
    for nombre, tabla in cegadas.items():
        tabla.to_parquet(del_ciego / nombre, index=False)

    tasas, de_misma = _tasas()
    tasas.to_csv(carpetas["003-tasas-base"] / "tasas.csv", index=False)
    de_misma.to_csv(carpetas["003-tasas-base"] / "tasas_misma_fuente.csv", index=False)
    for nombre, tabla in _del_005().items():
        tabla.to_csv(carpetas["005-potencia-real"] / nombre, index=False)
    _discrepancias(rng, recuentos).to_csv(carpetas["002-cotejo-fuentes"] / "discrepancias_cegadas.csv", index=False)
    _equivalencias().to_csv(destino / "datos" / "equivalencias" / "equipos.csv", index=False)
    return destino


def script(carpeta: str, nombre: str):
    """Un script de `analisis/`, cargado como módulo."""
    ruta = RAIZ / "analisis" / carpeta / f"{nombre}.py"
    espec = importlib.util.spec_from_file_location(f"{nombre}_{carpeta[:3]}", ruta)
    modulo = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(modulo)
    return modulo


def capa_ajustada(destino: Path) -> Path:
    """La capa sintética, con el Elo y el modelo del análisis 004 ajustados sobre ella."""
    raiz = capa(destino)
    ajuste = script("004-elo-y-modelo", "ajuste")
    ajuste.AQUI = raiz / "analisis" / "004-elo-y-modelo"
    ajuste.CIEGO = raiz / "datos" / "ciego"
    ajuste.MODELO = raiz / "datos" / "modelo"
    ajuste.TASAS = raiz / "analisis" / "003-tasas-base" / "tasas.csv"
    ajuste.main()
    return raiz
