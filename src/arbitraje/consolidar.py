"""Consolidación: de las tablas de cada fuente, una de partidos y otra de recuentos.

Regla de elección, según la sección 4 del protocolo:

- los partidos y su resultado salen de football-data.co.uk;
- los penaltis, de Sportmonks; expulsiones, amarillas, faltas y tiros, de football-data.co.uk;
- donde la fuente principal falla el cotejo, la medida sale de la fuente de recambio de
  `RECAMBIOS`: la lista cerrada de la sección 4 del protocolo, versión 1.4;
- el árbitro sale de la fuente principal de cada liga (`arbitros.PRINCIPAL`) y pasa a su clave
  con la tabla de equivalencias. Un nombre sin clave detiene la consolidación.

La salida de la orden no lleva nombres: solo recuentos de filas por liga.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from arbitraje import arbitros
from arbitraje.esquema import (
    COLUMNAS_PARTIDOS,
    COLUMNAS_RECUENTOS,
    LIGAS,
    validar_partidos,
    validar_recuentos,
)

INTERMEDIO = arbitros.INTERMEDIO
DESTINO = INTERMEDIO / "consolidado"

# Fuente de los partidos y de su resultado.
RESULTADOS = "football_data"
# Fuente de cada medida.
ELECCION = {
    "penaltis_favor": "sportmonks",
    "expulsiones": "football_data",
    "amarillas": "football_data",
    "faltas": "football_data",
    "tiros": "football_data",
    "tiros_puerta": "football_data",
}
# Fuente de recambio de una medida en las ligas y temporadas en que la principal falla el cotejo.
# Es la lista cerrada de la sección 4 del protocolo, versión 1.4 (Desviación 4): cualquier otro
# cambio de fuente exige una desviación nueva.
RECAMBIOS: dict[tuple[str, str, int], str] = {
    ("penaltis_favor", "EN1", 2008): "kaggle_esd",
    ("penaltis_favor", "DE1", 2014): "kaggle_esd",
    **{("penaltis_favor", liga, 2024): "sportmonks_estadisticas" for liga in LIGAS},
    ("expulsiones", "EN1", 2025): "transfermarkt_datasets",
}
# Recuentos que no entran en lo consolidado y se guardan aparte, para repetir con ellos un contraste.
# Lista cerrada de la sección 4 del protocolo, versión 1.4: los penaltis de La Liga 2023/24 siguen
# saliendo de los eventos, y todo contraste que los use se repite con las estadísticas.
ALTERNATIVAS: dict[tuple[str, str, int], str] = {
    ("penaltis_favor", "ES1", 2023): "sportmonks_estadisticas",
}
ALTERNATIVOS = "recuentos_alternativos.parquet"
# Amarillas y faltas de liga tomadas de la fuente del control europeo, para su robustez «misma
# fuente en los dos lados» (protocolo, sección 14; plan 4, precisión 1). Tampoco entran en lo
# consolidado: las amarillas salen de los eventos de Sportmonks y las faltas, de sus estadísticas.
MISMA_FUENTE: dict[str, str] = {"amarillas": "sportmonks", "faltas": "sportmonks_estadisticas"}
DE_MISMA_FUENTE = "recuentos_misma_fuente.parquet"
# Fuentes de las que se leen recuentos: las principales y las de recambio.
CON_RECUENTOS = tuple(sorted({*ELECCION.values(), *RECAMBIOS.values()}))
# Fuente que completa el árbitro de una liga, y la primera temporada que ya no completa. En La
# Liga el volcado de Transfermarkt empieza en 2012/13: antes, el árbitro sale de Sportmonks.
COMPLEMENTO = {"ES1": ("sportmonks", 2012)}


class ArbitroSinClave(Exception):
    """Un nombre de árbitro de la fuente no está en la tabla de equivalencias."""


def arbitro_por_partido(partidos: dict[str, pd.DataFrame], equivalencias: pd.DataFrame) -> pd.Series:
    """La clave del árbitro de cada partido que lo tiene, con `id_partido` como índice.

    `partidos` da la tabla de partidos de cada fuente, con el nombre que esa fuente da al
    árbitro. Antes de `arbitros.INICIO_ARBITRO` la liga no lleva árbitro.
    """
    trozos = []
    for liga in LIGAS:
        desde = arbitros.INICIO_ARBITRO.get(liga, 0)
        origenes: list[tuple[str, int | None]] = [(arbitros.PRINCIPAL[liga], None)]
        if liga in COMPLEMENTO:
            origenes.append(COMPLEMENTO[liga])
        de_la_liga = equivalencias[equivalencias["liga"] == liga]
        for fuente, antes_de in origenes:
            suya = partidos[fuente]
            entra = (suya["liga"] == liga) & (suya["temporada"] >= desde) & suya["arbitro"].notna()
            if antes_de is not None:
                entra &= suya["temporada"] < antes_de
            nombres = suya.loc[entra, ["id_partido", "arbitro"]]
            suyas = de_la_liga[de_la_liga["fuente"] == fuente]
            claves = dict(zip(suyas["nombre"], suyas["clave"], strict=True))
            sin_clave = set(nombres["arbitro"]) - set(claves)
            if sin_clave:
                raise ArbitroSinClave(
                    f"{liga} {fuente}: {len(sin_clave)} nombres de árbitro sin clave; "
                    "se ven con `python -m arbitraje.arbitros proponer`"
                )
            trozos.append(nombres.assign(arbitro=nombres["arbitro"].map(claves).astype(object)))
    juntos = pd.concat([t for t in trozos if len(t)] or trozos[:1])
    # La principal va delante: si las dos fuentes dan el partido, vale la suya.
    return juntos.drop_duplicates("id_partido", keep="first").set_index("id_partido")["arbitro"]


def _fuente_de(partidos: pd.DataFrame, medida: str) -> pd.Series:
    """La fuente de la que sale la medida en cada partido, con `id_partido` como índice."""
    claves = zip(partidos["liga"], partidos["temporada"], strict=True)
    fuentes = [RECAMBIOS.get((medida, liga, int(temporada)), ELECCION[medida]) for liga, temporada in claves]
    return pd.Series(fuentes, index=partidos["id_partido"].to_numpy(), dtype=object)


def _elegidos(recuentos: dict[str, pd.DataFrame], partidos: pd.DataFrame) -> pd.DataFrame:
    """Los recuentos de cada medida, tomados de la fuente que le toca en cada partido.

    Un recuento de la fuente principal cuyo partido no está en `partidos` se conserva, para que
    `sin_partido` lo cuente; uno de una fuente de recambio, no.
    """
    trozos = []
    for medida, principal in ELECCION.items():
        fuente_de = _fuente_de(partidos, medida)
        for fuente in sorted({principal, *fuente_de.unique()}):
            suyos = recuentos[fuente]
            suyos = suyos[suyos["medida"] == medida]
            elegida = suyos["id_partido"].map(fuente_de)
            entra = elegida == fuente
            if fuente == principal:
                entra |= elegida.isna()
            trozos.append(suyos[entra])
    return pd.concat([t for t in trozos if len(t)] or trozos[:1], ignore_index=True)


def sin_partido(recuentos: dict[str, pd.DataFrame], partidos: pd.DataFrame) -> int:
    """Cuántos recuentos elegidos se quedan fuera porque su partido no está en lo consolidado."""
    elegidos = _elegidos(recuentos, partidos)
    return int((~elegidos["id_partido"].isin(set(partidos["id_partido"]))).sum())


def consolidar(
    partidos: dict[str, pd.DataFrame], recuentos: dict[str, pd.DataFrame], equivalencias: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Las tablas consolidadas de partidos y de recuentos, con el esquema común.

    `partidos` y `recuentos` dan las tablas de cada fuente; `equivalencias`, la tabla de árbitros.
    """
    base = partidos[RESULTADOS].copy()
    claves = arbitro_por_partido(partidos, equivalencias)
    base["arbitro"] = base["id_partido"].map(claves).astype(object)
    base["arbitro"] = base["arbitro"].where(base["arbitro"].notna(), None)
    # Un partido que otra fuente da como suspendido o resuelto en los despachos lo sigue siendo.
    for fuente, suya in partidos.items():
        if fuente == RESULTADOS:
            continue
        otros = suya.loc[suya["estado"] != "jugado"].set_index("id_partido")["estado"]
        toca = base["id_partido"].isin(otros.index) & (base["estado"] == "jugado")
        base.loc[toca, "estado"] = base.loc[toca, "id_partido"].map(otros)
    base = base.sort_values(["liga", "temporada", "fecha", "id_partido"], ignore_index=True)
    base = base[list(COLUMNAS_PARTIDOS)]

    elegidos = _elegidos(recuentos, base)
    elegidos = elegidos[elegidos["id_partido"].isin(set(base["id_partido"]))]
    elegidos = elegidos.sort_values(["id_partido", "medida", "equipo"], ignore_index=True)
    elegidos = elegidos[list(COLUMNAS_RECUENTOS)]

    validar_partidos(base)
    validar_recuentos(elegidos)
    return base, elegidos


def alternativos(recuentos: dict[str, pd.DataFrame], partidos: pd.DataFrame) -> pd.DataFrame:
    """Los recuentos de `ALTERNATIVAS`, de los partidos consolidados de su liga y temporada."""
    trozos = []
    for (medida, liga, temporada), fuente in ALTERNATIVAS.items():
        suyos = partidos[(partidos["liga"] == liga) & (partidos["temporada"] == temporada)]
        de_la_fuente = recuentos[fuente]
        entra = (de_la_fuente["medida"] == medida) & de_la_fuente["id_partido"].isin(set(suyos["id_partido"]))
        trozos.append(de_la_fuente[entra])
    tabla = pd.concat(trozos, ignore_index=True)
    tabla = tabla.sort_values(["id_partido", "medida", "equipo"], ignore_index=True)[list(COLUMNAS_RECUENTOS)]
    if len(tabla):
        validar_recuentos(tabla)
    return tabla


def misma_fuente(recuentos: dict[str, pd.DataFrame], partidos: pd.DataFrame) -> pd.DataFrame:
    """Los recuentos de `MISMA_FUENTE`, cada medida de su fuente, de los partidos consolidados."""
    consolidados = set(partidos["id_partido"])
    trozos = []
    for medida, fuente in MISMA_FUENTE.items():
        de_la_fuente = recuentos[fuente]
        entra = (de_la_fuente["medida"] == medida) & de_la_fuente["id_partido"].isin(consolidados)
        trozos.append(de_la_fuente[entra])
    tabla = pd.concat(trozos, ignore_index=True)
    tabla = tabla.sort_values(["id_partido", "medida", "equipo"], ignore_index=True)[list(COLUMNAS_RECUENTOS)]
    if len(tabla):
        validar_recuentos(tabla)
    return tabla


def resumen(partidos: pd.DataFrame, recuentos: pd.DataFrame) -> pd.DataFrame:
    """Por liga: partidos, cuántos llevan árbitro, cuántos no se jugaron y filas de cada medida.

    Solo cuenta filas: no lleva nombres ni suma ninguna medida.
    """
    por_liga = partidos.groupby("liga").agg(
        partidos=("id_partido", "count"),
        con_arbitro=("arbitro", lambda s: int(s.notna().sum())),
        no_jugados=("estado", lambda s: int((s != "jugado").sum())),
    )
    con_liga = recuentos.merge(partidos[["id_partido", "liga"]], on="id_partido")
    filas = con_liga.groupby(["liga", "medida"]).size().unstack(fill_value=0)
    tabla = por_liga.join(filas.reindex(columns=list(ELECCION), fill_value=0)).fillna(0).astype(int)
    return tabla.reset_index()


def _leer(intermedio: Path, tabla: str, fuentes: tuple[str, ...]) -> dict[str, pd.DataFrame]:
    return {f: pd.read_parquet(intermedio / f / f"{tabla}.parquet") for f in fuentes}


def ejecutar(
    intermedio: Path, destino: Path, equivalencias: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Consolida las tablas de `intermedio` y las escribe en `destino`.

    Devuelve las dos tablas y cuántos recuentos quedaron fuera por no tener partido. Si falta
    una clave de árbitro no escribe nada.
    """
    de_las_fuentes = _leer(intermedio, "recuentos", CON_RECUENTOS)
    de_partidos = _leer(intermedio, "partidos", arbitros.FUENTES)
    partidos, recuentos = consolidar(de_partidos, de_las_fuentes, equivalencias)
    destino.mkdir(parents=True, exist_ok=True)
    partidos.to_parquet(destino / "partidos.parquet", index=False)
    recuentos.to_parquet(destino / "recuentos.parquet", index=False)
    alternativos(de_las_fuentes, partidos).to_parquet(destino / ALTERNATIVOS, index=False)
    misma_fuente(de_las_fuentes, partidos).to_parquet(destino / DE_MISMA_FUENTE, index=False)
    return partidos, recuentos, sin_partido(de_las_fuentes, partidos)


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Reúne las fuentes con la regla de elección.")
    analizador.add_argument("--intermedio", type=Path, default=INTERMEDIO)
    analizador.add_argument("--destino", type=Path, default=DESTINO)
    analizador.add_argument("--arbitros", type=Path, default=arbitros.ARBITROS)
    opciones = analizador.parse_args(argv)
    try:
        partidos, recuentos, fuera = ejecutar(
            opciones.intermedio, opciones.destino, arbitros.cargar(opciones.arbitros)
        )
    except ArbitroSinClave as error:
        print(f"No se consolida nada: {error}", file=sys.stderr)
        return 1
    print(resumen(partidos, recuentos).to_string(index=False))
    print("Filas por medida y fuente:")
    print(recuentos.groupby(["medida", "fuente"]).size().to_string())
    print(f"Recuentos descartados por no tener partido: {fuera}")
    print(f"Tablas consolidadas en {opciones.destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
