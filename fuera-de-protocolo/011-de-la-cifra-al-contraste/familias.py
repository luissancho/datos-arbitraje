"""Según entre cuántas celdas se elija (análisis 011, fuera de protocolo 3 y exploratorio).

Para una celda del barrido, la corrección de su valor p ya publicado dentro de una lista cerrada de
familias, de la más estrecha a la más ancha, y cuántos clubes tienen alguna ventana igual de
extrema. No se calcula ningún valor p nuevo: solo se corrigen de varias maneras los publicados.
Solo la rejilla entera se fijó antes de ver ninguna celda; las demás familias se fijaron después,
con las cifras a la vista, y ninguna da un veredicto.
"""

from __future__ import annotations

from collections.abc import Mapping

import pandas as pd

from arbitraje import correccion, tabla

FAMILIAS = (
    "sola", "club_medida_ventana_periodo", "club_medida_ventana", "club_medida",
    "club_principales", "club", "liga_medida_ventana", "liga", "rejilla",
)  # fmt: skip
Q = 0.05
PRINCIPALES = ("penaltis", "expulsiones")
TOLERANCIA = 1e-9
CORREGIDAS = [
    "familia", "celdas", "p", "p_bh", "p_holm", "debajo_bh", "debajo_holm", "podia_sola",
    "fijada_antes",
]  # fmt: skip
CLUBES = ["ambito", "quienes", "clubes", "con_alguna", "a_favor", "en_contra"]


class RejillaNoCuadra(Exception):
    """La familia de la rejilla entera no da lo que publicó el barrido para esa celda."""


def periodo_de(desde: int, hasta: int) -> str | None:
    """El periodo de hipótesis en que cae entera una ventana; None si va a caballo de los dos."""
    if hasta <= tabla.VENTANAS["A"][1]:
        return "A"
    if desde >= tabla.VENTANAS["B"][0]:
        return "B"
    return None


def miembros(celdas: pd.DataFrame, celda: pd.Series, familia: str) -> pd.DataFrame | None:
    """Las celdas con valor p de una familia de la celda; None si no existe para ella."""
    con_p = celdas[celdas["p_decide"].notna()]
    de_liga = con_p["liga"] == celda["liga"]
    del_club = de_liga & (con_p["club"] == celda["club"])
    de_medida = con_p["medida"] == celda["medida"]
    de_longitud = con_p["ventana"] == celda["ventana"]
    if familia == "sola":
        return con_p[con_p.index == celda.name]
    if familia == "club_medida_ventana_periodo":
        suyo = periodo_de(int(celda["desde"]), int(celda["hasta"]))
        if suyo is None:
            return None
        periodos = [
            periodo_de(int(desde), int(hasta))
            for desde, hasta in zip(con_p["desde"], con_p["hasta"], strict=True)
        ]
        en_el_suyo = pd.Series(periodos, index=con_p.index) == suyo
        return con_p[del_club & de_medida & de_longitud & en_el_suyo]
    if familia == "club_principales" and celda["medida"] not in PRINCIPALES:
        return None
    filtros = {
        "club_medida_ventana": del_club & de_medida & de_longitud,
        "club_medida": del_club & de_medida,
        "club_principales": del_club & con_p["medida"].isin(PRINCIPALES),
        "club": del_club,
        "liga_medida_ventana": de_liga & de_medida & de_longitud,
        "liga": de_liga,
        "rejilla": pd.Series(True, index=con_p.index),
    }
    return con_p[filtros[familia]]


def corregidas(celdas: pd.DataFrame, celda: pd.Series) -> pd.DataFrame:
    """La p corregida de la celda en cada familia, con Benjamini-Hochberg y con Holm.

    `celda` es una fila de `celdas`. `podia_sola` dice si la celda, con su valor p mínimo posible y
    las demás sin efecto, podía quedar por debajo de `Q` en esa familia: la misma cuenta que hace
    el barrido con toda la rejilla. Se detiene si la familia de la rejilla no reproduce lo
    publicado: su número de celdas, la p corregida de la celda y si podía destacarse.
    """
    if not celdas.index.is_unique:
        raise ValueError("la tabla de celdas tiene el índice repetido")
    if pd.isna(celda["p_decide"]):
        raise ValueError("la celda no tiene valor p")
    filas = []
    for familia in FAMILIAS:
        suyas = miembros(celdas, celda, familia)
        if suyas is None:
            continue
        if celda.name not in suyas.index:
            raise ValueError(f"la celda no está en su familia {familia}")
        valores = [float(valor) for valor in suyas["p_decide"]]
        lugar = list(suyas.index).index(celda.name)
        p_bh = correccion.benjamini_hochberg(valores)[lugar]
        p_holm = correccion.holm(valores)[lugar]
        filas.append({
            "familia": familia, "celdas": len(suyas), "p": float(celda["p_decide"]),
            "p_bh": p_bh, "p_holm": p_holm, "debajo_bh": p_bh < Q, "debajo_holm": p_holm < Q,
            "podia_sola": float(celda["minimo"]) < Q / len(suyas),
            "fijada_antes": familia == "rejilla",
        })  # fmt: skip
    rejilla = filas[-1]
    if rejilla["celdas"] != int(celda["m"]):
        raise RejillaNoCuadra("la rejilla no tiene las celdas que publicó el barrido")
    if abs(rejilla["p_bh"] - float(celda["p_corregida"])) > TOLERANCIA:
        raise RejillaNoCuadra("la rejilla no da la p corregida que publicó el barrido")
    if rejilla["podia_sola"] != bool(celda["podia_destacar"]):
        raise RejillaNoCuadra("la rejilla no dice lo mismo que el barrido de si podía destacarse")
    return pd.DataFrame(filas, columns=CORREGIDAS)


def clubes_iguales(celdas: pd.DataFrame, celda: pd.Series) -> pd.DataFrame:
    """Cuántos clubes tienen alguna ventana de esa medida y longitud con un valor p igual o menor.

    Un club es una pareja de liga y club. El de la celda no cuenta en ningún recuento ni en ningún
    denominador, y sí para saber cuántas ventanas tiene el que más de su liga: «completos» son los
    clubes que tienen tantas como ese. Es un recuento con su denominador, no una probabilidad.
    """
    con_p = celdas[celdas["p_decide"].notna()]
    suyas = con_p[(con_p["medida"] == celda["medida"]) & (con_p["ventana"] == celda["ventana"])]
    cuantas = suyas.groupby(["liga", "club"]).size()
    la_que_mas = cuantas.groupby(level="liga").transform("max")
    completos = set(cuantas[cuantas == la_que_mas].index)
    el_suyo = (celda["liga"], celda["club"])
    iguales = suyas[suyas["p_decide"] <= float(celda["p_decide"])]

    def de_los(tabla_: pd.DataFrame) -> set:
        return set(zip(tabla_["liga"], tabla_["club"], strict=True)) - {el_suyo}

    todos = de_los(suyas)
    con_alguna = de_los(iguales)
    a_favor = de_los(iguales[iguales["efecto"] > 0])
    en_contra = de_los(iguales[iguales["efecto"] < 0])
    filas = []
    for quienes, entran in (("todos", todos), ("completos", todos & completos)):
        for ambito in ("liga", "cinco_ligas"):
            en_todas = ambito == "cinco_ligas"
            dentro = {club for club in entran if en_todas or club[0] == celda["liga"]}
            filas.append({
                "ambito": ambito, "quienes": quienes, "clubes": len(dentro),
                "con_alguna": len(dentro & con_alguna), "a_favor": len(dentro & a_favor),
                "en_contra": len(dentro & en_contra),
            })  # fmt: skip
    return pd.DataFrame(filas, columns=CLUBES)


def de_las_celdas(
    celdas: pd.DataFrame, suyas: Mapping[str, pd.Series]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Las familias y los clubes de cada hecho que es una celda, con el hecho en su columna."""
    de_familias = [pd.DataFrame(columns=["hecho", *CORREGIDAS])]
    de_clubes = [pd.DataFrame(columns=["hecho", *CLUBES])]
    for hecho, celda in suyas.items():
        de_familias.append(corregidas(celdas, celda).assign(hecho=hecho))
        de_clubes.append(clubes_iguales(celdas, celda).assign(hecho=hecho))
    if not suyas:
        return de_familias[0], de_clubes[0]
    return (
        pd.concat(de_familias[1:], ignore_index=True)[["hecho", *CORREGIDAS]],
        pd.concat(de_clubes[1:], ignore_index=True)[["hecho", *CLUBES]],
    )
