"""Coteja partido a partido las fuentes que dan una misma medida.

Uso: python analisis/002-cotejo-fuentes/cotejo.py

Lee las tablas de `datos/intermedio/` y escribe aquí:

- `cotejo.csv`: por medida, par de fuentes, liga y temporada, cuántos recuentos por equipo y
  partido dan las dos fuentes, cuántos coinciden y la concordancia;
- `por_debajo.csv`: las filas que no llegan al 97 %;
- `por_temporada.csv`: lo mismo que `cotejo.csv` con las cinco ligas juntas, por temporada;
- `totales.csv`: los totales por liga y temporada de Sportmonks y de Football Events, el conjunto
  de Kaggle que no está en el esquema común y solo puede cotejarse así;
- `coherencia.csv`: cuántas veces cada fuente de penaltis da menos penaltis que goles de penalti
  da el volcado en el mismo equipo y partido;
- `no_aptas.csv`: de las medidas principales, las ligas y temporadas en que una fuente cuenta al
  menos un 10 % menos que la otra, partido a partido o en los totales, y cuál de las dos es.
  `otro_proveedor` dice si las dos fuentes son de proveedores distintos: desde la versión 1.4 del
  protocolo, solo entonces la fuente falla;
- `discrepancias_cegadas.csv`: de las medidas principales, cada recuento en que las dos fuentes
  difieren, con el partido y el equipo en código. Exige la sal sellada.

Nada va por equipo con nombre. La salida imprime un resumen por par de fuentes y por liga, y las
ligas y temporadas de las medidas principales que quedan por debajo del umbral.
"""

from pathlib import Path

import pandas as pd

from arbitraje import ciego
from arbitraje.cotejo import (
    COLUMNAS,
    cotejar,
    de_otro_proveedor,
    diferencia,
    discrepancias,
    fallan,
    por_debajo,
)
from arbitraje.manifiesto import RAIZ
from arbitraje.viabilidad import es_apta

AQUI = Path(__file__).resolve().parent
INTERMEDIO = RAIZ / "datos" / "intermedio"
# Medida, fuente principal y la otra. Los penaltis se cotejan por los goles de penalti, que es lo
# que dan las dos fuentes: el volcado de Transfermarkt no anota los fallados.
PARES = (
    ("expulsiones", "football_data", "sportmonks"),
    ("expulsiones", "football_data", "transfermarkt_datasets"),
    ("expulsiones", "football_data", "kaggle_esd"),
    ("expulsiones", "football_data", "sportmonks_estadisticas"),
    ("goles_penalti", "sportmonks", "transfermarkt_datasets"),
    ("goles_penalti", "sportmonks", "kaggle_esd"),
    ("penaltis_favor", "sportmonks", "kaggle_esd"),
    ("penaltis_favor", "sportmonks", "sportmonks_estadisticas"),
    ("amarillas", "football_data", "sportmonks"),
    ("amarillas", "football_data", "transfermarkt_datasets"),
)
PRINCIPALES = ("expulsiones", "goles_penalti", "penaltis_favor")
CLAVES = ["medida", "fuente_a", "fuente_b"]


VIABILIDAD = RAIZ / "analisis" / "001-viabilidad-fuentes"
KAGGLE = "kaggle_football_events"
# Fuentes de las que se comprueba que no dan menos penaltis que goles de penalti da el volcado.
CON_PENALTIS = ("sportmonks", "sportmonks_estadisticas", "kaggle_esd")


def _totales_con_kaggle() -> pd.DataFrame:
    """Totales por liga y temporada de Sportmonks y de Football Events.

    Football Events es el conjunto de Kaggle que no está en el esquema común: solo hay sus totales
    del análisis 001. Entran las ligas y temporadas en que trae eventos en el 98 % de los partidos.
    Los penaltis señalados, marcados más fallados, solo se comparan donde anota algún fallado.
    """
    sportmonks = pd.read_csv(VIABILIDAD / "sportmonks_temporadas.csv")
    suya = pd.read_csv(VIABILIDAD / f"{KAGGLE}_temporadas.csv")
    suya = suya[[es_apta(c, e) for c, e in zip(suya["con_eventos"], suya["esperados"], strict=True)]]
    par = {"fuente_a": "sportmonks", "fuente_b": KAGGLE}
    juntas = suya.merge(sportmonks, on=["liga", "temporada"], suffixes=("_k", "_sm"))
    con_fallados = juntas[juntas["penaltis_fallados_k"] > 0]
    trozos = [
        juntas.assign(medida="goles_penalti", suma_a=juntas["goles_penalti_sm"], suma_b=juntas["goles_penalti_k"], **par),
        con_fallados.assign(
            medida="penaltis_favor",
            suma_a=con_fallados["goles_penalti_sm"] + con_fallados["penaltis_fallados_sm"],
            suma_b=con_fallados["goles_penalti_k"] + con_fallados["penaltis_fallados_k"],
            **par,
        ),
    ]
    columnas = [*CLAVES, "liga", "temporada", "suma_a", "suma_b"]
    return pd.concat([trozo[columnas] for trozo in trozos], ignore_index=True)


def _coherencia(penaltis: pd.DataFrame, goles: pd.DataFrame, partidos: pd.DataFrame) -> pd.DataFrame:
    """Por liga y temporada, cuántas veces una fuente da menos penaltis que goles de penalti da otra.

    Un gol de penalti es un penalti señalado: una fuente completa nunca queda por debajo.
    """
    suyos = penaltis.loc[penaltis["medida"] == "penaltis_favor", ["id_partido", "equipo", "valor"]]
    otros = goles.loc[goles["medida"] == "goles_penalti", ["id_partido", "equipo", "valor"]]
    cruce = suyos.merge(otros, on=["id_partido", "equipo"], suffixes=("_penaltis", "_goles"))
    cruce = cruce.merge(partidos, on="id_partido")
    cruce["por_debajo"] = cruce["valor_penaltis"] < cruce["valor_goles"]
    return cruce.groupby(["liga", "temporada"], as_index=False).agg(
        comunes=("por_debajo", "size"),
        por_debajo=("por_debajo", "sum"),
        penaltis=("valor_penaltis", "sum"),
        goles_penalti=("valor_goles", "sum"),
    )


def _decimales(valor: float) -> str:
    return f"{valor:.4f}"


def main() -> None:
    fuentes = sorted({f for _medida, a, b in PARES for f in (a, b)})
    recuentos = {f: pd.read_parquet(INTERMEDIO / f / "recuentos.parquet") for f in fuentes}
    partidos = pd.concat(
        [pd.read_parquet(INTERMEDIO / f / "partidos.parquet")[["id_partido", "liga", "temporada"]] for f in fuentes]
    ).drop_duplicates("id_partido")
    tablas, distintos = [], []
    for medida, a, b in PARES:
        par = {"medida": medida, "fuente_a": a, "fuente_b": b}
        tablas.append(cotejar(recuentos[a], recuentos[b], partidos, medida).assign(**par))
        if medida in PRINCIPALES:
            distintos.append(discrepancias(recuentos[a], recuentos[b], medida).assign(**par))
    cotejo = pd.concat(tablas, ignore_index=True)[[*CLAVES, *COLUMNAS]]
    cotejo.to_csv(AQUI / "cotejo.csv", index=False, lineterminator="\n", float_format="%.4f")
    bajas = por_debajo(cotejo)
    bajas.to_csv(AQUI / "por_debajo.csv", index=False, lineterminator="\n", float_format="%.4f")
    no_aptas = fallan(cotejo[cotejo["medida"].isin(PRINCIPALES)])
    no_aptas["falla"] = no_aptas["fuente_a"].where(no_aptas["cuenta_menos"] == "a", no_aptas["fuente_b"])
    no_aptas = no_aptas[[*CLAVES, "liga", "temporada", "suma_a", "suma_b", "diferencia", "concordancia", "falla"]]
    totales = _totales_con_kaggle()
    totales = totales.assign(diferencia=diferencia(totales))
    totales.to_csv(AQUI / "totales.csv", index=False, lineterminator="\n", float_format="%.4f")
    de_totales = fallan(totales)
    de_totales["falla"] = de_totales["fuente_a"].where(de_totales["cuenta_menos"] == "a", de_totales["fuente_b"])
    no_aptas = pd.concat([no_aptas, de_totales.reindex(columns=no_aptas.columns)], ignore_index=True)
    no_aptas["otro_proveedor"] = de_otro_proveedor(no_aptas)
    no_aptas.to_csv(AQUI / "no_aptas.csv", index=False, lineterminator="\n", float_format="%.4f")
    coherencia = pd.concat(
        [
            _coherencia(recuentos[f], recuentos["transfermarkt_datasets"], partidos).assign(fuente=f)
            for f in CON_PENALTIS
        ],
        ignore_index=True,
    )
    coherencia.to_csv(AQUI / "coherencia.csv", index=False, lineterminator="\n")
    cuentas = ["comunes", "iguales", "suma_a", "suma_b"]
    por_temporada = cotejo[cotejo["comunes"] > 0].groupby([*CLAVES, "temporada"], sort=False)[cuentas].sum()
    por_temporada.reset_index().to_csv(AQUI / "por_temporada.csv", index=False, lineterminator="\n")

    try:
        sal = ciego.cargar_sal()
    except ciego.SalInvalida as error:
        print(f"No se escriben las discrepancias cegadas: {error}")
    else:
        cegadas = pd.concat(distintos, ignore_index=True)
        cegadas["id_partido"] = cegadas["id_partido"].map(lambda clave: ciego.codigo(clave, "partido", sal))
        cegadas["equipo"] = cegadas["equipo"].map(lambda clave: ciego.codigo(clave, "equipo", sal))
        cegadas = cegadas[[*CLAVES, "id_partido", "equipo", "valor_a", "valor_b"]]
        cegadas = cegadas.sort_values([*CLAVES, "id_partido", "equipo"])
        cegadas.to_csv(AQUI / "discrepancias_cegadas.csv", index=False, lineterminator="\n")
        print(f"{len(cegadas)} discrepancias cegadas de las medidas principales")

    resumen = cotejo.groupby(CLAVES, sort=False).agg(
        temporadas=("comunes", lambda s: int((s > 0).sum())),
        comunes=("comunes", "sum"),
        iguales=("iguales", "sum"),
        suma_a=("suma_a", "sum"),
        suma_b=("suma_b", "sum"),
        minima=("concordancia", "min"),
    )
    resumen["concordancia"] = resumen["iguales"] / resumen["comunes"]
    resumen["por_debajo"] = bajas.groupby(CLAVES).size().reindex(resumen.index, fill_value=0)
    print(resumen.reset_index().to_string(index=False, float_format=_decimales))
    por_liga = cotejo.groupby([*CLAVES, "liga"], sort=False)[["comunes", "iguales"]].sum()
    print((por_liga["iguales"] / por_liga["comunes"]).unstack("liga").to_string(float_format=_decimales))
    print(bajas[bajas["medida"].isin(PRINCIPALES)].to_string(index=False, float_format=_decimales))
    print("Una fuente cuenta al menos un 10 % menos que la otra:")
    print(no_aptas.to_string(index=False, float_format=_decimales))
    ligas = no_aptas.groupby(["medida", "falla", "temporada"])["liga"].agg(lambda s: " ".join(sorted(set(s))))
    print(ligas.to_string())


if __name__ == "__main__":
    main()
