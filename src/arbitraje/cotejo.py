"""Cotejo entre fuentes: cuánto coinciden dos fuentes en un mismo recuento por equipo y partido.

El protocolo (sección 4) obliga a cotejar cada recuento con una segunda fuente donde exista y a
publicar las discrepancias. La concordancia se da por liga y temporada, nunca por equipo. Una liga
y temporada que no llegue a `CONCORDANCIA_MINIMA` se investiga antes de seguir.
"""

from __future__ import annotations

import pandas as pd

# Umbral del plan 2, aprobado por Luis el 8 de diciembre de 2026.
CONCORDANCIA_MINIMA = 0.97
# Regla de los sucesos raros, penaltis y expulsiones, donde casi todos los recuentos son cero y la
# concordancia apenas baja aunque falte una parte grande de los sucesos. Luis la aprobó el 10 de
# diciembre de 2026, vistas las tablas del cotejo por liga y temporada y antes de ver ningún
# resultado: falla la fuente que cuenta al menos un 10 % menos que la otra.
DIFERENCIA_MAXIMA = 0.10
# Proveedor de cada fuente. Desde la versión 1.4 del protocolo una fuente solo falla frente a otra
# de un proveedor distinto: los eventos y las estadísticas de Sportmonks no son independientes.
PROVEEDOR = {
    "football_data": "football-data.co.uk",
    "sportmonks": "Sportmonks",
    "sportmonks_estadisticas": "Sportmonks",
    "transfermarkt_datasets": "Transfermarkt",
    "kaggle_esd": "European Soccer Database",
    "kaggle_football_events": "Football Events",
}
CUENTAS = ("comunes", "solo_a", "solo_b", "iguales", "suma_a", "suma_b")
COLUMNAS = ("liga", "temporada", "comunes", "solo_a", "solo_b", "iguales", "concordancia", "suma_a", "suma_b")
COLUMNAS_DISCREPANCIAS = ("id_partido", "equipo", "valor_a", "valor_b")


def _cruce(a: pd.DataFrame, b: pd.DataFrame, medida: str) -> pd.DataFrame:
    """Los recuentos de la medida en una fuente, en la otra o en las dos, por partido y equipo."""
    lados = [
        tabla.loc[tabla["medida"] == medida, ["id_partido", "equipo", "valor"]].rename(
            columns={"valor": f"valor_{lado}"}
        )
        for lado, tabla in (("a", a), ("b", b))
    ]
    return lados[0].merge(lados[1], on=["id_partido", "equipo"], how="outer", indicator=True)


def cotejar(a: pd.DataFrame, b: pd.DataFrame, partidos: pd.DataFrame, medida: str) -> pd.DataFrame:
    """Concordancia de una medida entre dos tablas de recuentos, por liga y temporada.

    `comunes` son los recuentos por equipo y partido que dan las dos fuentes; `iguales`, los que
    coinciden; `solo_a` y `solo_b`, los que da una sola, que no cuentan como discrepancia.
    `suma_a` y `suma_b` suman los comunes y dicen qué fuente cuenta más. Nunca va por equipo.
    """
    ligas = partidos[["id_partido", "liga", "temporada"]].drop_duplicates("id_partido")
    cruce = _cruce(a, b, medida).merge(ligas, on="id_partido", how="left")
    if cruce["liga"].isna().any():
        raise ValueError(f"{int(cruce['liga'].isna().sum())} recuentos de partidos que no están en la tabla")
    comun = cruce["_merge"] == "both"
    cruce = cruce.assign(
        comunes=comun,
        solo_a=cruce["_merge"] == "left_only",
        solo_b=cruce["_merge"] == "right_only",
        iguales=comun & (cruce["valor_a"] == cruce["valor_b"]),
        suma_a=cruce["valor_a"].where(comun, 0),
        suma_b=cruce["valor_b"].where(comun, 0),
    )
    tabla = cruce.groupby(["liga", "temporada"], as_index=False)[list(CUENTAS)].sum()
    tabla = tabla.astype({"temporada": int, **{columna: int for columna in CUENTAS}})
    tabla["concordancia"] = (tabla["iguales"] / tabla["comunes"]).where(tabla["comunes"] > 0)
    return tabla[list(COLUMNAS)]


def discrepancias(a: pd.DataFrame, b: pd.DataFrame, medida: str) -> pd.DataFrame:
    """Cada recuento que dan las dos fuentes con distinto valor.

    Lleva partido y equipo con su clave: solo se publica en su versión cegada.
    """
    cruce = _cruce(a, b, medida)
    distintos = cruce[(cruce["_merge"] == "both") & (cruce["valor_a"] != cruce["valor_b"])]
    tabla = distintos[list(COLUMNAS_DISCREPANCIAS)].astype({"valor_a": int, "valor_b": int})
    return tabla.sort_values(["id_partido", "equipo"], ignore_index=True)


def por_debajo(tabla: pd.DataFrame, umbral: float = CONCORDANCIA_MINIMA) -> pd.DataFrame:
    """Las ligas y temporadas cuya concordancia no llega al umbral."""
    return tabla[tabla["concordancia"] < umbral].reset_index(drop=True)


def diferencia(tabla: pd.DataFrame) -> pd.Series:
    """Lo que le falta a la fuente que menos cuenta, como proporción del total de la que más cuenta.

    Sale de `suma_a` y `suma_b`. Queda vacía donde las dos suman cero.
    """
    mayor = tabla[["suma_a", "suma_b"]].max(axis=1)
    return ((tabla["suma_a"] - tabla["suma_b"]).abs() / mayor).where(mayor > 0)


def fallan(tabla: pd.DataFrame, umbral: float = DIFERENCIA_MAXIMA) -> pd.DataFrame:
    """Las ligas y temporadas en que una fuente cuenta al menos un `umbral` menos que la otra.

    Añade `diferencia` y `cuenta_menos`, que vale `a` o `b`: la fuente que falla es la que cuenta
    menos, porque el defecto que se busca es que a una fuente le falten sucesos.
    """
    con = tabla.assign(diferencia=diferencia(tabla))
    con["cuenta_menos"] = (con["suma_a"] < con["suma_b"]).map({True: "a", False: "b"})
    return con[con["diferencia"] >= umbral].reset_index(drop=True)


def de_otro_proveedor(tabla: pd.DataFrame) -> pd.Series:
    """Si las dos fuentes de cada fila, `fuente_a` y `fuente_b`, son de proveedores distintos.

    Una fuente que no esté en `PROVEEDOR` detiene el cotejo.
    """
    a, b = tabla["fuente_a"].map(PROVEEDOR), tabla["fuente_b"].map(PROVEEDOR)
    if a.isna().any() or b.isna().any():
        raise KeyError("hay una fuente sin proveedor en `cotejo.PROVEEDOR`")
    return a != b
