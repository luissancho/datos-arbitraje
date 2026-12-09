"""Identidad de los árbitros: equivalencias entre el nombre de cada fuente y una clave.

Los nombres de dos fuentes se casan por los partidos que dirigieron: mismo partido,
mismo árbitro. Nunca por el parecido del nombre.
"""

from __future__ import annotations

import argparse

import pandas as pd

from arbitraje.equipos import UMBRAL_VOTOS, VOTOS_MINIMOS
from arbitraje.esquema import LIGAS
from arbitraje.manifiesto import RAIZ

INTERMEDIO = RAIZ / "datos" / "intermedio"
FUENTES = ("transfermarkt_datasets", "sportmonks", "football_data")
COLUMNAS_VOTOS = ["nombre", "clave", "votos", "partidos"]
MEDICION_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "arbitros_entre_fuentes.csv"


def casar_por_partidos(de_la_fuente: pd.DataFrame, de_referencia: pd.DataFrame) -> pd.DataFrame:
    """Votos de cada nombre de árbitro de una fuente por cada clave de la referencia.

    Las dos tablas traen `id_partido` y `arbitro`: la de la fuente con nombres y la de
    referencia con claves. Un partido vota si trae árbitro en las dos. `partidos` es cuántos
    dirigió ese nombre en la fuente; `votos`, cuántos de ellos llevan esa clave en la referencia.
    """
    suyos = de_la_fuente.dropna(subset=["arbitro"])
    dirigidos = suyos.groupby("arbitro")["id_partido"].count()
    juntos = suyos.merge(de_referencia.dropna(subset=["arbitro"]), on="id_partido", suffixes=("", "_ref"))
    cuenta = juntos.groupby(["arbitro", "arbitro_ref"]).size()
    filas = [(nombre, clave, int(n), int(dirigidos[nombre])) for (nombre, clave), n in cuenta.items()]
    filas.sort(key=lambda fila: (fila[0], -fila[2], fila[1]))
    return pd.DataFrame(filas, columns=COLUMNAS_VOTOS)


def situaciones(votos: pd.DataFrame) -> pd.DataFrame:
    """Para cada nombre, su clave más votada y si el voto es seguro, escaso o repartido.

    Seguro: la clave reúne el 90 % de los votos del nombre, con 10 o más. Escaso: los reúne,
    con menos de 10. Repartido: no los reúne.
    """
    filas = []
    for nombre, grupo in votos.groupby("nombre", sort=True):
        primera = grupo.sort_values(["votos", "clave"], ascending=[False, True]).iloc[0]
        parte = primera["votos"] / grupo["votos"].sum()
        if parte < UMBRAL_VOTOS:
            situacion = "repartido"
        elif primera["votos"] < VOTOS_MINIMOS:
            situacion = "escaso"
        else:
            situacion = "seguro"
        filas.append((nombre, primera["clave"], int(primera["votos"]), int(primera["partidos"]), situacion))
    return pd.DataFrame(filas, columns=[*COLUMNAS_VOTOS, "situacion"])


def _arbitros_de(fuente: str, liga: str) -> pd.DataFrame:
    ruta = INTERMEDIO / fuente / "partidos.parquet"
    partidos = pd.read_parquet(ruta, columns=["id_partido", "liga", "arbitro"])
    return partidos.loc[partidos["liga"] == liga, ["id_partido", "arbitro"]]


def medir() -> pd.DataFrame:
    """Por liga y par de fuentes: cómo casan los nombres de una con los de la otra. Sin nombres."""
    filas = []
    for liga in LIGAS:
        tablas = {fuente: _arbitros_de(fuente, liga) for fuente in FUENTES}
        for fuente, suya in tablas.items():
            nombres = suya["arbitro"].dropna().nunique()
            for referencia, otra in tablas.items():
                if referencia == fuente:
                    continue
                cuenta = situaciones(casar_por_partidos(suya, otra))["situacion"].value_counts()
                con_voto = int(cuenta.sum())
                filas.append(
                    {
                        "liga": liga,
                        "fuente": fuente,
                        "referencia": referencia,
                        "nombres": int(nombres),
                        "seguros": int(cuenta.get("seguro", 0)),
                        "escasos": int(cuenta.get("escaso", 0)),
                        "repartidos": int(cuenta.get("repartido", 0)),
                        "sin_voto": int(nombres) - con_voto,
                    }
                )
    return pd.DataFrame(filas)


def _medir() -> int:
    tabla = medir()
    tabla.to_csv(MEDICION_CSV, index=False, lineterminator="\n")
    print(tabla.to_string(index=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Equivalencias de árbitros")
    ordenes = {"medir": _medir}
    analizador.add_argument("orden", choices=tuple(ordenes))
    return ordenes[analizador.parse_args(argv).orden]()


if __name__ == "__main__":
    raise SystemExit(main())
