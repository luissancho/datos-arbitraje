"""Coteja partido a partido las fuentes que dan una misma medida.

Uso: python analisis/002-cotejo-fuentes/cotejo.py

Lee las tablas de `datos/intermedio/` y escribe aquí:

- `cotejo.csv`: por medida, par de fuentes, liga y temporada, cuántos recuentos por equipo y
  partido dan las dos fuentes, cuántos coinciden y la concordancia;
- `por_debajo.csv`: las filas que no llegan al 97 %;
- `por_temporada.csv`: lo mismo que `cotejo.csv` con las cinco ligas juntas, por temporada;
- `discrepancias_cegadas.csv`: de las medidas principales, cada recuento en que las dos fuentes
  difieren, con el partido y el equipo en código. Exige la sal sellada.

Nada va por equipo con nombre. La salida imprime un resumen por par de fuentes y por liga, y las
ligas y temporadas de las medidas principales que quedan por debajo del umbral.
"""

from pathlib import Path

import pandas as pd

from arbitraje import ciego
from arbitraje.cotejo import COLUMNAS, cotejar, discrepancias, por_debajo
from arbitraje.manifiesto import RAIZ

AQUI = Path(__file__).resolve().parent
INTERMEDIO = RAIZ / "datos" / "intermedio"
# Medida, fuente principal y la otra. Los penaltis se cotejan por los goles de penalti, que es lo
# que dan las dos fuentes: el volcado de Transfermarkt no anota los fallados.
PARES = (
    ("expulsiones", "football_data", "sportmonks"),
    ("expulsiones", "football_data", "transfermarkt_datasets"),
    ("goles_penalti", "sportmonks", "transfermarkt_datasets"),
    ("amarillas", "football_data", "sportmonks"),
    ("amarillas", "football_data", "transfermarkt_datasets"),
)
PRINCIPALES = ("expulsiones", "goles_penalti")
CLAVES = ["medida", "fuente_a", "fuente_b"]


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


if __name__ == "__main__":
    main()
