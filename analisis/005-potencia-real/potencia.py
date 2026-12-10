"""Potencia con el método real y falsos positivos de cada contraste (plan 3, tarea 14).

Uso: python analisis/005-potencia-real/potencia.py

Lee las anomalías que `analisis/004-elo-y-modelo/ajuste.py` deja en `datos/modelo/`, la familia de
cada ajuste (`modelo.csv` de ese análisis), la capa ciega y la tabla de tasas. Antes del desvelado
no se sabe qué código lleva el club contrastado, así que cada cálculo se hace para todos los clubes
que podrían serlo y solo se escribe el rango entre ellos:

- en las hipótesis A y B, los clubes de La Liga presentes en todas las temporadas del periodo;
- en la C, esos mismos clubes del periodo B, con sus partidos clasificados por árbitro;
- en el control europeo, los clubes con 30 partidos europeos o más en el periodo.

De cada club solo se usa lo que el modelo espera en sus partidos, nunca lo que pasó en ellos. Lo
que pasó entra por sus comparables, en el umbral del contraste. Las tareas que se reparten entre
procesos no llevan el código del club.

Deja `potencia.csv` (la menor razón detectable con cada potencia), `falsos_positivos.csv` (los
rechazos sin efecto), `icc.csv` (la correlación intraclase de las anomalías de temporada) y
`mecanismo.csv` (los partidos de La Liga desde 2018/19 por tipo de árbitro).
"""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import agregados, europa, mecanismo, placebos
from arbitraje import potencia_real as pr
from arbitraje.manifiesto import RAIZ
from arbitraje.modelo import Ajuste
from arbitraje.tabla import MEDIDAS, TASAS, VENTANAS, que_entran, temporadas

AQUI = Path(__file__).resolve().parent
CIEGO = RAIZ / "datos" / "ciego"
MODELO = RAIZ / "datos" / "modelo"
AJUSTES = RAIZ / "analisis" / "004-elo-y-modelo" / "modelo.csv"
LIGA = "ES1"
# Medidas del control europeo (protocolo, sección 14).
EUROPEAS = ("penaltis", "expulsiones", "amarillas_por_falta")
HIPOTESIS = ("A", "B")
SIMULACIONES_SIN_EFECTO = 200
SIMULACIONES_C = 500
SIMULACIONES_EUROPA = 2000
ESPERADOS = ["esperado_propio", "esperado_rival"]


@dataclass(frozen=True)
class Tarea:
    """Lo que hace falta para la potencia de un club en un contraste, sin su código."""

    contraste: str
    medida: str
    orden: int
    esperados: pd.DataFrame
    umbral: float | None = None
    ajuste: tuple[str, float] = ("poisson", 0.0)
    esperados_europa: pd.DataFrame | None = None
    ajuste_europa: tuple[str, float] | None = None


def ajuste_de(ajustes: pd.DataFrame, ambito: str, medida: str) -> tuple[str, float]:
    """Familia y dispersión del ajuste de la variante principal, especificación base."""
    suyo = ajustes[
        (ajustes["ambito"] == ambito)
        & (ajustes["medida"] == medida)
        & (ajustes["variante"] == "principal")
        & (ajustes["especificacion"] == "base")
    ]
    if len(suyo) != 1:
        raise ValueError(f"{len(suyo)} ajustes principales de {medida} en {ambito}")
    return str(suyo["familia"].iloc[0]), float(suyo["alfa"].iloc[0])


def _ajuste(familia: str, alfa: float) -> Ajuste:
    """Un ajuste con lo único que usa la simulación: la familia y su dispersión."""
    vacia = pd.Series(dtype=float)
    return Ajuste(familia, alfa, float("nan"), True, 0, vacia, vacia, ())


def resolver(tarea: Tarea) -> dict:
    """La menor razón detectable con cada potencia y, en la C y en Europa, los rechazos sin efecto."""
    medida, ajuste = MEDIDAS[tarea.medida], _ajuste(*tarea.ajuste)
    if tarea.contraste == "C":
        sin_efecto = pr.potencia_c(tarea.esperados, 1.0, medida, ajuste, n_sim=SIMULACIONES_C)
        detectable = {
            p: pr.detectable_c(tarea.esperados, medida, ajuste, p, n_sim=SIMULACIONES_C)
            for p in pr.POTENCIAS
        }
    elif tarea.esperados_europa is not None:
        fijos = (tarea.esperados, tarea.esperados_europa, tarea.umbral)
        los_dos = (medida, ajuste, _ajuste(*tarea.ajuste_europa))
        sin_efecto = pr.potencia_europa(*fijos, 1.0, *los_dos, n_sim=SIMULACIONES_EUROPA)
        detectable = {
            p: pr.detectable_europa(*fijos, *los_dos, p, n_sim=SIMULACIONES_EUROPA)
            for p in pr.POTENCIAS
        }
    else:
        sin_efecto = None
        detectable = {
            p: pr.detectable(tarea.esperados, tarea.umbral, medida, ajuste, p) for p in pr.POTENCIAS
        }
    return {"detectable": detectable, "sin_efecto": sin_efecto}


def _extremo(valores: list, elegir):
    """El mínimo o el máximo, o nada si a algún club le falta el dato."""
    return None if any(valor is None for valor in valores) else elegir(valores)


def filas_de_potencia(contraste: str, medida: str, periodo: str, clubes: list[dict]) -> list[dict]:
    """Una fila por potencia con el rango entre clubes; se niega con menos de tres."""
    filas = []
    for potencia in pr.POTENCIAS:
        minimo, maximo = pr.rango([club["detectable"][potencia] for club in clubes])
        partidos = [club["partidos"] for club in clubes]
        comparables = [club["comparables"] for club in clubes]
        filas.append({
            "contraste": contraste,
            "medida": medida,
            "periodo": periodo,
            "clubes": len(clubes),
            "partidos_min": min(partidos),
            "partidos_max": max(partidos),
            "comparables_min": _extremo(comparables, min),
            "comparables_max": _extremo(comparables, max),
            "banda_max": _extremo([club["banda"] for club in clubes], max),
            "potencia": potencia,
            "detectable_min": minimo,
            "detectable_max": maximo,
        })  # fmt: skip
    return filas


def partidos_por_arbitro(
    partidos: pd.DataFrame, veteranos: set[str], liga: str, ventana: tuple[int, int]
) -> pd.DataFrame:
    """Por temporada, los partidos jugados de la liga con árbitro veterano, nuevo o sin árbitro."""
    suyos = partidos[
        (partidos["liga"] == liga)
        & (partidos["estado"] == "jugado")
        & partidos["temporada"].between(*ventana)
    ]
    con_arbitro = suyos["arbitro"].notna()
    veterano = suyos["arbitro"].isin(veteranos)
    datos = pd.DataFrame({
        "temporada": suyos["temporada"],
        "partidos": 1,
        "con_veterano": (con_arbitro & veterano).astype(int),
        "con_nuevo": (con_arbitro & ~veterano).astype(int),
        "sin_arbitro": (~con_arbitro).astype(int),
    })  # fmt: skip
    return datos.groupby("temporada", as_index=False).sum()


def _periodo(del_periodo: tuple[int, ...]) -> str:
    return f"{min(del_periodo)}-{max(del_periodo)}"


def _del_club(saldos: pd.DataFrame, club: str, del_periodo: tuple[int, ...]) -> pd.DataFrame:
    return saldos[(saldos["equipo"] == club) & saldos["temporada"].isin(list(del_periodo))]


def _de_placebos(hipotesis, nombre, saldos, club_temporadas, dominios, ajuste, del_periodo):
    """Tareas de A o de B, lo que se sabe de cada club y la tasa de rechazos sin efecto."""
    clubes = pr.permanentes(club_temporadas, LIGA, del_periodo)
    tareas, de_cada_club, esperados, umbrales = [], [], {}, {}
    for orden, club in enumerate(clubes):
        comparables, banda = placebos.comparables(club_temporadas, dominios, club, del_periodo)
        esperados[club] = _del_club(saldos, club, del_periodo)[ESPERADOS].reset_index(drop=True)
        umbrales[club] = pr.umbral(comparables, len(del_periodo))
        tareas.append(Tarea(hipotesis, nombre, orden, esperados[club], umbrales[club], ajuste))
        de_cada_club.append(
            {"partidos": len(esperados[club]), "comparables": len(comparables), "banda": banda}
        )
    tasa = pr.falsos_positivos(
        esperados, umbrales, MEDIDAS[nombre], _ajuste(*ajuste), n_sim=SIMULACIONES_SIN_EFECTO
    )
    return tareas, de_cada_club, tasa, clubes


def _de_mecanismo(nombre, saldos, clubes, veteranos, ajuste, del_periodo):
    """Tareas de C: los partidos de cada club desde 2018/19, clasificados por árbitro."""
    tareas, de_cada_club = [], []
    for orden, club in enumerate(clubes):
        clasificados, _ = mecanismo.clasificar(_del_club(saldos, club, del_periodo), veteranos)
        if clasificados["grupo"].nunique() < 2:
            raise mecanismo.SinGrupo("a un club le faltan partidos con veteranos o con nuevos")
        suyos = clasificados[["temporada", "grupo", *ESPERADOS]].reset_index(drop=True)
        tareas.append(Tarea("C", nombre, orden, suyos, None, ajuste))
        de_cada_club.append({"partidos": len(suyos), "comparables": None, "banda": None})
    return tareas, de_cada_club


def _de_europa(hipotesis, nombre, saldos, saldos_europa, ajuste, ajuste_europa, del_periodo):
    """Tareas del control europeo: los clubes con partidos europeos suficientes en el periodo."""
    diferencias = europa.diferencias(saldos, saldos_europa, del_periodo)
    aptos = diferencias[diferencias["partidos_europa"] >= europa.MIN_PARTIDOS]
    tareas, de_cada_club = [], []
    for orden, club in enumerate(aptos["equipo"]):
        otros = aptos.loc[aptos["equipo"] != club, "tipificada"]
        en_europa = _del_club(saldos_europa, club, del_periodo)[ESPERADOS].reset_index(drop=True)
        en_liga = _del_club(saldos, club, del_periodo)[ESPERADOS].reset_index(drop=True)
        tareas.append(
            Tarea(
                f"europa {hipotesis}",
                nombre,
                orden,
                en_liga,
                pr.umbral_europeo(otros),
                ajuste,
                en_europa,
                ajuste_europa,
            )
        )
        de_cada_club.append({"partidos": len(en_europa), "comparables": len(otros), "banda": None})
    return tareas, de_cada_club


def main() -> None:
    tasas = pd.read_csv(TASAS)
    ajustes = pd.read_csv(AJUSTES)
    partidos = pd.read_parquet(CIEGO / "partidos.parquet")
    dominios = pd.read_parquet(MODELO / "dominio.parquet")
    veteranos = mecanismo.veteranos(partidos, LIGA)

    grupos, del_icc = [], []
    for nombre, medida in MEDIDAS.items():
        saldos = pd.read_parquet(MODELO / f"saldos_liga_{nombre}_principal.parquet")
        club_temporadas = placebos.por_club_temporada(saldos)
        ajuste = ajuste_de(ajustes, "liga", nombre)
        entran = que_entran(tasas, medida)
        del_icc.append({
            "medida": nombre,
            "club_temporadas": len(club_temporadas),
            "clubes": club_temporadas["equipo"].nunique(),
            "icc": round(placebos.icc(club_temporadas), 4),
        })  # fmt: skip
        for hipotesis in HIPOTESIS:
            del_periodo = temporadas(hipotesis, entran, LIGA)
            clave = {"medida": nombre, "periodo": _periodo(del_periodo)}
            tareas, clubes, tasa, codigos = _de_placebos(
                hipotesis, nombre, saldos, club_temporadas, dominios, ajuste, del_periodo
            )
            simulaciones = len(clubes) * SIMULACIONES_SIN_EFECTO
            grupos.append(
                {
                    **clave,
                    "contraste": hipotesis,
                    "tareas": tareas,
                    "clubes": clubes,
                    "tasa": tasa,
                    "simulaciones": simulaciones,
                }
            )
            if hipotesis == "B":
                tareas, clubes = _de_mecanismo(
                    nombre, saldos, codigos, veteranos, ajuste, del_periodo
                )
                grupos.append(
                    {
                        **clave,
                        "contraste": "C",
                        "tareas": tareas,
                        "clubes": clubes,
                        "simulaciones": len(clubes) * SIMULACIONES_C,
                    }
                )
            if nombre in EUROPEAS:
                if nombre == "amarillas_por_falta":
                    desde, hasta = europa.VENTANAS_AMARILLAS[hipotesis]
                    del_periodo = tuple(t for t in del_periodo if desde <= t <= hasta)
                saldos_europa = pd.read_parquet(
                    MODELO / f"saldos_europa_{nombre}_principal.parquet"
                )
                tareas, clubes = _de_europa(
                    hipotesis,
                    nombre,
                    saldos,
                    saldos_europa,
                    ajuste,
                    ajuste_de(ajustes, "europa", nombre),
                    del_periodo,
                )
                grupos.append({
                    "medida": nombre,
                    "periodo": _periodo(del_periodo),
                    "contraste": f"europa {hipotesis}",
                    "tareas": tareas,
                    "clubes": clubes,
                    "simulaciones": len(clubes) * SIMULACIONES_EUROPA,
                })  # fmt: skip
        agregados.decir(f"{nombre}: tareas preparadas")

    todas = [tarea for grupo in grupos for tarea in grupo["tareas"]]
    agregados.decir(f"{len(todas)} tareas en {len(grupos)} contrastes")
    with ProcessPoolExecutor() as procesos:
        resultados = iter(list(procesos.map(resolver, todas, chunksize=1)))

    de_potencia, de_falsos = [], []
    for grupo in grupos:
        suyos = [next(resultados) for _ in grupo["tareas"]]
        clubes = [
            {**club, "detectable": suyo["detectable"]}
            for club, suyo in zip(grupo["clubes"], suyos, strict=True)
        ]
        de_potencia += filas_de_potencia(
            grupo["contraste"], grupo["medida"], grupo["periodo"], clubes
        )
        tasa = grupo.get("tasa")
        if tasa is None:
            tasa = float(np.mean([suyo["sin_efecto"] for suyo in suyos]))
        de_falsos.append({
            "contraste": grupo["contraste"],
            "medida": grupo["medida"],
            "periodo": grupo["periodo"],
            "clubes": len(clubes),
            "simulaciones": grupo["simulaciones"],
            "tasa": round(tasa, 4),
        })  # fmt: skip

    enteras = {"comparables_min": "Int64", "comparables_max": "Int64"}
    salidas = {
        "potencia.csv": pd.DataFrame(de_potencia).astype(enteras),
        "falsos_positivos.csv": pd.DataFrame(de_falsos),
        "icc.csv": pd.DataFrame(del_icc),
        "mecanismo.csv": partidos_por_arbitro(partidos, veteranos, LIGA, VENTANAS["B"]),
    }
    for nombre, tabla in salidas.items():
        agregados.escribir(tabla, AQUI / nombre)
        agregados.decir(nombre)
        agregados.imprimir(tabla)


if __name__ == "__main__":
    main()
