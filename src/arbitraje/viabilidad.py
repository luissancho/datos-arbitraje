"""Criterios de viabilidad de una fuente y matriz de cobertura.

Los umbrales se fijaron en el plan 2, antes de ver ningún dato, y no se
retocan. La matriz agrega por fuente, medida, liga y temporada: no lleva
equipos ni árbitros.
"""

from __future__ import annotations

from collections.abc import Mapping

import pandas as pd

from arbitraje.esquema import LIGAS, MEDIDAS, TEMPORADAS_INCOMPLETAS, equipos_esperados

COBERTURA_MINIMA = 0.98
CONVERSION_PENALTIS = (0.65, 0.90)
MUESTRA_TEMPORADAS = (2000, 2001, 2005, 2010, 2017, 2018, 2025)
CABECERA_MATRIZ = "fuente,medida,liga,temporada,partidos_jugados,partidos_con_dato,cobertura,apta"
BLOQUE_TEMPORADAS = 5
ORIGENES_PREFERIDOS = ("propio", "licenciado")
# Faltas por partido, sumando los dos equipos, entre las que un total de temporada es verosímil.
FALTAS_POR_PARTIDO = (15.0, 40.0)
# Tablas de `datos/intermedio` que salen de una fuente de `datos/fuentes.csv` con otro nombre.
TABLAS_DE_OTRA_FUENTE = {"sportmonks_estadisticas": "sportmonks", "sportmonks_europa": "sportmonks"}


def fuente_de(tabla: str) -> str:
    """La fuente de `datos/fuentes.csv` de la que sale una tabla de `datos/intermedio`."""
    return TABLAS_DE_OTRA_FUENTE.get(tabla, tabla)


def es_apta(con_dato: int, jugados: int) -> bool:
    """Si la medida llega a la cobertura mínima en esa liga y temporada."""
    return jugados > 0 and con_dato / jugados >= COBERTURA_MINIMA


def faltas_verosimiles(faltas: int, con_faltas: int) -> bool:
    """Si la media de faltas de los partidos que traen el dato cabe en un partido de fútbol.

    Una fuente puede traer el campo en todos los partidos y dejarlo casi vacío.
    """
    if con_faltas <= 0:
        return False
    minimo, maximo = FALTAS_POR_PARTIDO
    return minimo <= faltas / con_faltas <= maximo


def motivo_de_exclusion(
    medida: str, apta: bool, con_fallados: bool, falla_cotejo: bool, total: int, con_dato: int
) -> str:
    """Por qué una liga y temporada no entra en una medida; cadena vacía si entra.

    `total` es el de los dos equipos en los `con_dato` partidos que traen el dato. Las faltas de
    una temporada solo entran si su media por partido es verosímil.
    """
    if not apta:
        return "sin dato"
    if medida == "penaltis_favor" and not con_fallados:
        return "sin fallados"
    if falla_cotejo:
        return "cotejo"
    if medida == "faltas" and not faltas_verosimiles(total, con_dato):
        return "faltas inverosímiles"
    return ""


def conversion_plausible(goles: int, senalados: int) -> bool:
    """Si la proporción de penaltis marcados indica que la fuente anota los fallados."""
    if senalados <= 0:
        return False
    minimo, maximo = CONVERSION_PENALTIS
    return minimo <= goles / senalados <= maximo


def cobertura(partidos: pd.DataFrame, recuentos: pd.DataFrame, medida: str) -> pd.DataFrame:
    """Por liga y temporada, cuántos partidos jugados traen el dato de los dos equipos.

    `medida` es una de `esquema.MEDIDAS` o "arbitro".
    """
    jugados = partidos[partidos["estado"] == "jugado"]
    if medida == "arbitro":
        con_dato = set(jugados.loc[jugados["arbitro"].notna(), "id_partido"])
    elif medida in MEDIDAS:
        de_la_medida = recuentos[recuentos["medida"] == medida]
        por_partido = de_la_medida.groupby("id_partido")["equipo"].nunique()
        con_dato = set(por_partido[por_partido >= 2].index)
    else:
        raise ValueError(f"medida desconocida: {medida}")
    filas = []
    for (liga, temporada), grupo in jugados.groupby(["liga", "temporada"], sort=True):
        n = len(grupo)
        k = int(grupo["id_partido"].isin(con_dato).sum())
        filas.append(
            {
                "liga": liga,
                "temporada": int(temporada),
                "partidos_jugados": n,
                "partidos_con_dato": k,
                "cobertura": round(k / n, 4),
                "apta": es_apta(k, n),
            }
        )
    return pd.DataFrame(
        filas,
        columns=["liga", "temporada", "partidos_jugados", "partidos_con_dato", "cobertura", "apta"],
    )


def tasas(partidos: pd.DataFrame, recuentos: pd.DataFrame, medida: str) -> pd.DataFrame:
    """Por liga y temporada, el total de una medida y su tasa por partido.

    Cuenta solo los partidos jugados que traen el dato de los dos equipos; `por_partido` suma los
    de ambos. Es un agregado de liga: la tabla no lleva equipos.
    """
    base = cobertura(partidos, recuentos, medida)
    de_la_medida = recuentos[recuentos["medida"] == medida]
    por_partido = de_la_medida.groupby("id_partido").agg(equipos=("equipo", "nunique"), total=("valor", "sum"))
    completos = por_partido.loc[por_partido["equipos"] >= 2, "total"]
    jugados = partidos.loc[partidos["estado"] == "jugado", ["id_partido", "liga", "temporada"]]
    totales = jugados.merge(completos, left_on="id_partido", right_index=True)
    totales = totales.groupby(["liga", "temporada"])["total"].sum()
    claves = pd.MultiIndex.from_frame(base[["liga", "temporada"]])
    base["total"] = totales.reindex(claves, fill_value=0).to_numpy().astype(int)
    con_dato = base["partidos_con_dato"]
    base["por_partido"] = (base["total"] / con_dato).where(con_dato > 0).round(4)
    return base[["liga", "temporada", "partidos_jugados", "partidos_con_dato", "apta", "total", "por_partido"]]


def del_calendario(partidos: pd.DataFrame) -> dict[tuple[str, int], int]:
    """Partidos jugados de cada liga y temporada de una fuente, según el calendario de la liga.

    Son los que corresponden a la liga (`esquema.equipos_esperados`) menos los que la fuente da
    por suspendidos o resueltos en los despachos, y nunca menos que los jugados que trae. Donde
    no hay calendario documentado, como en una competición europea, o la temporada no se
    completó, son los jugados que trae la fuente.
    """
    cuenta = {}
    for (liga, temporada), grupo in partidos.groupby(["liga", "temporada"], sort=True):
        jugados = int((grupo["estado"] == "jugado").sum())
        equipos = equipos_esperados(liga, int(temporada)) if liga in LIGAS else None
        if equipos is not None and (liga, int(temporada)) not in TEMPORADAS_INCOMPLETAS:
            jugados = max(equipos * (equipos - 1) - (len(grupo) - jugados), jugados)
        cuenta[(liga, int(temporada))] = jugados
    return cuenta


def matriz(
    partidos: pd.DataFrame, recuentos: pd.DataFrame, fuente: str, medidas: tuple[str, ...]
) -> pd.DataFrame:
    """Cobertura de una fuente para varias medidas, con la cabecera de `matriz.csv`.

    El denominador es el calendario de la liga (`del_calendario`), no los partidos que trae la
    fuente: una a la que le faltan partidos no llega por eso al cien por cien.
    """
    calendario = del_calendario(partidos)
    partes = []
    for medida in medidas:
        parte = cobertura(partidos, recuentos, medida)
        jugados = [calendario[clave] for clave in zip(parte["liga"], parte["temporada"], strict=True)]
        con_dato = [int(k) for k in parte["partidos_con_dato"]]
        parte["partidos_jugados"] = jugados
        parte["cobertura"] = [round(k / n, 4) for k, n in zip(con_dato, jugados, strict=True)]
        parte["apta"] = [es_apta(k, n) for k, n in zip(con_dato, jugados, strict=True)]
        parte.insert(0, "medida", medida)
        parte.insert(0, "fuente", fuente)
        partes.append(parte)
    return pd.concat(partes, ignore_index=True)[CABECERA_MATRIZ.split(",")]


def resumir(tabla: pd.DataFrame) -> pd.DataFrame:
    """Por fuente, medida y liga: primera y última temporada apta, cuántas lo son y los huecos.

    Un hueco es una temporada no apta entre la primera y la última apta.
    """
    filas = []
    for (fuente, medida, liga), grupo in tabla.groupby(["fuente", "medida", "liga"], sort=True):
        aptas = sorted(int(t) for t in grupo.loc[grupo["apta"].astype(bool), "temporada"])
        todas = sorted(int(t) for t in grupo["temporada"])
        huecos = [t for t in todas if aptas and aptas[0] < t < aptas[-1] and t not in aptas]
        filas.append(
            {
                "fuente": fuente,
                "medida": medida,
                "liga": liga,
                "primera_apta": aptas[0] if aptas else pd.NA,
                "ultima_apta": aptas[-1] if aptas else pd.NA,
                "aptas": len(aptas),
                "no_aptas": len(todas) - len(aptas),
                "huecos": " ".join(str(t) for t in huecos),
            }
        )
    return pd.DataFrame(
        filas,
        columns=[
            "fuente",
            "medida",
            "liga",
            "primera_apta",
            "ultima_apta",
            "aptas",
            "no_aptas",
            "huecos",
        ],
    )


def filas_de_eventos(resumen: pd.DataFrame, fuente: str) -> pd.DataFrame:
    """Filas de `matriz.csv` para una fuente de eventos, a partir de su resumen por temporada.

    El resumen trae `liga`, `temporada`, `partidos`, `esperados`, `con_eventos` y
    `penaltis_fallados`. Un partido sin eventos cuenta como sin dato, y el denominador
    es el número de partidos esperado salvo en las temporadas que no se completaron.
    Si trae `completados`, los partidos completados a mano cuentan para los penaltis,
    que es lo único que se mete a mano, y no para las expulsiones.
    """
    filas = []
    for r in resumen.itertuples(index=False):
        incompleta = (r.liga, r.temporada) in TEMPORADAS_INCOMPLETAS
        jugados = r.partidos if incompleta else r.esperados
        con_penaltis = r.con_eventos + getattr(r, "completados", 0)
        medidas = {
            "expulsiones": r.con_eventos,
            "penaltis_favor": con_penaltis,
            "penaltis_fallados": con_penaltis if r.penaltis_fallados > 0 else 0,
        }
        for medida, con_dato in medidas.items():
            filas.append(
                {
                    "fuente": fuente,
                    "medida": medida,
                    "liga": r.liga,
                    "temporada": r.temporada,
                    "partidos_jugados": jugados,
                    "partidos_con_dato": con_dato,
                    "cobertura": round(con_dato / jugados, 4) if jugados else 0.0,
                    "apta": es_apta(con_dato, jugados),
                }
            )
    return pd.DataFrame(filas, columns=CABECERA_MATRIZ.split(","))


def conversion_por_bloque(resumen: pd.DataFrame, fuente: str) -> pd.DataFrame:
    """Proporción de penaltis marcados por liga y bloque de cinco temporadas.

    El resumen trae `liga`, `temporada`, `goles_penalti` y `penaltis_fallados`. El bloque
    se nombra por su primera temporada (2005 es 2005/06 a 2009/10). Las temporadas sin
    ningún penalti anotado no cuentan, y un bloque sin ninguna no lleva fila.
    """
    filas = []
    con_penaltis = resumen[(resumen["goles_penalti"] + resumen["penaltis_fallados"]) > 0]
    bloques = con_penaltis["temporada"] // BLOQUE_TEMPORADAS * BLOQUE_TEMPORADAS
    for (liga, bloque), grupo in con_penaltis.groupby(["liga", bloques], sort=True):
        goles = int(grupo["goles_penalti"].sum())
        fallados = int(grupo["penaltis_fallados"].sum())
        filas.append(
            {
                "fuente": fuente,
                "liga": liga,
                "bloque": int(bloque),
                "temporadas": len(grupo),
                "goles_penalti": goles,
                "penaltis_fallados": fallados,
                "conversion": round(goles / (goles + fallados), 4),
                "plausible": conversion_plausible(goles, goles + fallados),
            }
        )
    return pd.DataFrame(
        filas,
        columns=[
            "fuente",
            "liga",
            "bloque",
            "temporadas",
            "goles_penalti",
            "penaltis_fallados",
            "conversion",
            "plausible",
        ],
    )


def principal(tabla: pd.DataFrame, origenes: Mapping[str, str]) -> pd.DataFrame:
    """Regla de elección: por medida, la fuente con más ligas y temporadas aptas.

    A igualdad, antes la de origen propio o licenciado que un volcado de terceros.
    Una medida sin ninguna liga y temporada apta no tiene fuente principal.
    """
    filas = []
    for (medida, fuente), grupo in tabla.groupby(["medida", "fuente"], sort=True):
        aptas = grupo[grupo["apta"].astype(bool)]
        filas.append(
            {
                "medida": medida,
                "fuente": fuente,
                "origen": origenes[fuente_de(fuente)],
                "aptas": len(aptas),
                "ligas": int(aptas["liga"].nunique()),
            }
        )
    filas.sort(
        key=lambda f: (f["medida"], -f["aptas"], f["origen"] not in ORIGENES_PREFERIDOS, f["fuente"])
    )
    vistas: set[str] = set()
    for fila in filas:
        fila["principal"] = fila["medida"] not in vistas and fila["aptas"] > 0
        vistas.add(fila["medida"])
    return pd.DataFrame(filas, columns=["medida", "fuente", "origen", "aptas", "ligas", "principal"])
