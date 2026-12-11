"""Tasas base por partido, por liga y temporada, desde la capa ciega: penaltis, expulsiones y, desde
el plan 3, amarillas, faltas y tiros.

Uso: python analisis/003-tasas-base/tasas.py

Lee las tablas cegadas de `datos/ciego/`, de las cinco ligas y de las competiciones europeas, y
escribe aquí:

- `tasas.csv`: por medida, competición y temporada, los partidos jugados, los que traen el dato de
  los dos equipos, el total, la tasa por partido (los dos equipos juntos), si la temporada entra
  en la medida y, si no entra, por qué;
- `excluidos.csv`: por competición y temporada, los partidos suspendidos o resueltos en los
  despachos y, en las temporadas que entran, los jugados que no traen el dato;
- `tasas_misma_fuente.csv`: lo mismo que `tasas.csv` para las amarillas y las faltas de liga
  tomadas de la fuente europea (`datos/ciego/recuentos_misma_fuente.parquet`), que solo usa la
  robustez «misma fuente» del control europeo (protocolo, sección 14).

Una temporada entra en una medida si el 98 % de sus partidos trae el dato, si la fuente anota ese
año los penaltis fallados (solo para los penaltis) y si la fuente de la que sale el dato, la
principal o la de recambio de `consolidar.RECAMBIOS`, no falla el cotejo del análisis 002 frente a
otra de un proveedor distinto (protocolo v1.4, sección 4). En Europa, donde no hay segunda fuente de
otro proveedor, sale de la medida la temporada en que los eventos de Sportmonks fallan en tres o
más de las cinco ligas (sección 14).

Solo agregados de liga: nada va por equipo ni por árbitro.
"""

from pathlib import Path

import pandas as pd

from arbitraje.consolidar import ELECCION, RECAMBIOS
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS as DEL_MODELO
from arbitraje.tabla import que_entran
from arbitraje.viabilidad import motivo_de_exclusion, tasas

AQUI = Path(__file__).resolve().parent
CIEGO = RAIZ / "datos" / "ciego"
VIABILIDAD = RAIZ / "analisis" / "001-viabilidad-fuentes"
COTEJO = RAIZ / "analisis" / "002-cotejo-fuentes"
# Cada medida, con las medidas por las que se coteja.
MEDIDAS = {
    "penaltis_favor": ("goles_penalti", "penaltis_favor"),
    "expulsiones": ("expulsiones",),
    # Las secundarias no se cotejan: entran con el 98 % de cobertura y, las faltas, si su media por
    # partido es verosímil (plan 3, precisión 9).
    "amarillas": (),
    "faltas": (),
    "tiros": (),
}
FUENTE_EUROPEA = "sportmonks"
LIGAS_CON_DEFECTO = 3
DESDE = 2005
COLUMNAS = [
    "medida", "liga", "temporada", "partidos_jugados", "partidos_con_dato", "total", "por_partido",
    "entra", "motivo",
]  # fmt: skip


def _pares(tabla: pd.DataFrame) -> set[tuple[str, int]]:
    return set(zip(tabla["liga"], tabla["temporada"].astype(int), strict=True))


def de_misma_fuente(partidos: pd.DataFrame, recuentos: pd.DataFrame) -> pd.DataFrame:
    """Tasas de las amarillas y las faltas de liga tomadas de la fuente europea.

    Con los criterios de la sección 14 del protocolo: una liga y temporada entra con el 98 % de
    sus partidos con el dato de los dos equipos y, las faltas, con una media verosímil por partido.
    No hay cotejo ni penaltis fallados que mirar.
    """
    tabla = pd.concat(
        [tasas(partidos, recuentos, medida).assign(medida=medida) for medida in ("amarillas", "faltas")],
        ignore_index=True,
    )
    tabla["motivo"] = [
        motivo_de_exclusion(f.medida, f.apta, True, False, f.total, f.partidos_con_dato)
        for f in tabla.itertuples(index=False)
    ]
    tabla["entra"] = tabla["motivo"] == ""
    return tabla[COLUMNAS]


def resumir(entran: pd.DataFrame) -> pd.DataFrame:
    """Por medida y liga, las temporadas que entran: cuántas, de cuál a cuál, sus tasas y cuáles son."""
    resumen = entran.groupby(["medida", "liga"], sort=False).agg(
        temporadas=("temporada", "size"),
        primera=("temporada", "min"),
        ultima=("temporada", "max"),
        partidos=("partidos_con_dato", "sum"),
        total=("total", "sum"),
        minima=("por_partido", "min"),
        maxima=("por_partido", "max"),
    )
    resumen["por_partido"] = (resumen["total"] / resumen["partidos"]).round(4)
    cuales = entran.groupby(["medida", "liga"], sort=False)["temporada"]
    resumen["cuales"] = cuales.agg(lambda s: " ".join(str(int(t)) for t in sorted(s)))
    return resumen.reset_index()


def con_las_dos(de_la_misma: pd.DataFrame) -> pd.DataFrame:
    """Por liga, las temporadas en que entran las amarillas y las faltas: las de las amarillas por falta."""
    entran = sorted(que_entran(de_la_misma, DEL_MODELO["amarillas_por_falta"]))
    pares = pd.DataFrame(entran, columns=["liga", "temporada"])
    por_liga = pares.groupby("liga")["temporada"]
    tabla = pd.DataFrame({"temporadas": por_liga.size(), "cuales": por_liga.agg(lambda s: " ".join(map(str, s)))})
    return tabla.reset_index()


def main() -> None:
    matriz = pd.read_csv(VIABILIDAD / "matriz.csv")
    europa = pd.read_csv(VIABILIDAD / "sportmonks_europa.csv")
    no_aptas = pd.read_csv(COTEJO / "no_aptas.csv")
    de_liga = matriz[(matriz["fuente"] == "sportmonks") & (matriz["medida"] == "penaltis_fallados")]
    con_fallados = _pares(de_liga[de_liga["apta"]]) | _pares(europa[europa["penaltis_fallados"] > 0])

    tablas, fallan = [], set()
    for sufijo in ("", "_europa"):
        partidos = pd.read_parquet(CIEGO / f"partidos{sufijo}.parquet")
        recuentos = pd.read_parquet(CIEGO / f"recuentos{sufijo}.parquet")
        estados = partidos[partidos["estado"] != "jugado"].groupby(["liga", "temporada", "estado"]).size()
        tablas.append((partidos, estados))
        for medida, cotejadas in MEDIDAS.items():
            # Una fuente solo falla frente a otra de un proveedor distinto.
            del_cotejo = no_aptas[no_aptas["medida"].isin(cotejadas) & no_aptas["otro_proveedor"]]
            if sufijo:
                suyas = del_cotejo[del_cotejo["falla"] == FUENTE_EUROPEA]
                ligas = suyas.groupby("temporada")["liga"].nunique()
                malas = set(ligas[ligas >= LIGAS_CON_DEFECTO].index)
                fallan |= {(medida, c, int(t)) for c in set(partidos["liga"]) for t in malas}
            else:
                # Falla la liga y temporada cuya fuente en uso, la principal o la de recambio, falla.
                temporadas = del_cotejo["temporada"].astype(int).tolist()
                fallan |= {
                    (medida, liga, temporada)
                    for liga, temporada, falla in zip(del_cotejo["liga"], temporadas, del_cotejo["falla"], strict=True)
                    if falla == RECAMBIOS.get((medida, liga, temporada), ELECCION[medida])
                }
            tablas[-1] += (tasas(partidos, recuentos, medida).assign(medida=medida),)
    tabla = pd.concat([t for grupo in tablas for t in grupo[2:]], ignore_index=True)
    tabla["motivo"] = [
        motivo_de_exclusion(
            f.medida, f.apta, (f.liga, f.temporada) in con_fallados, (f.medida, f.liga, f.temporada) in fallan,
            f.total, f.partidos_con_dato,
        )
        for f in tabla.itertuples(index=False)
    ]
    tabla["entra"] = tabla["motivo"] == ""
    tabla = tabla[COLUMNAS]
    tabla.to_csv(AQUI / "tasas.csv", index=False, lineterminator="\n")
    aparte = CIEGO / "recuentos_misma_fuente.parquet"
    if aparte.exists():
        de_la_misma = de_misma_fuente(tablas[0][0], pd.read_parquet(aparte))
        de_la_misma.to_csv(AQUI / "tasas_misma_fuente.csv", index=False, lineterminator="\n")

    no_jugados = pd.concat([grupo[1] for grupo in tablas]).unstack(fill_value=0)
    entran = tabla[tabla["entra"]].assign(sin_dato=lambda t: t["partidos_jugados"] - t["partidos_con_dato"])
    sin_dato = entran.pivot(index=["liga", "temporada"], columns="medida", values="sin_dato").add_prefix("sin_")
    excluidos = no_jugados.join(sin_dato, how="outer").fillna(0).astype(int).reset_index()
    excluidos = excluidos[excluidos.drop(columns=["liga", "temporada"]).sum(axis=1) > 0]
    excluidos.to_csv(AQUI / "excluidos.csv", index=False, lineterminator="\n")

    print(resumir(entran).to_string(index=False))
    if aparte.exists():
        print("Con la misma fuente que en Europa, temporadas que entran:")
        print(resumir(de_la_misma[de_la_misma["entra"]]).to_string(index=False))
        print("Amarillas por falta con la misma fuente, temporadas que entran:")
        print(con_las_dos(de_la_misma).to_string(index=False))
    fuera = tabla[~tabla["entra"] & (tabla["temporada"] >= DESDE)]
    print(f"Temporadas desde {DESDE} que no entran, por motivo:")
    listas = fuera.groupby(["medida", "liga", "motivo"])["temporada"].agg(lambda s: " ".join(str(t) for t in sorted(s)))
    print(listas.to_string())
    print("Partidos excluidos:")
    print(excluidos[excluidos["temporada"] >= DESDE].to_string(index=False))


if __name__ == "__main__":
    main()
