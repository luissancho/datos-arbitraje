"""Amarillas de liga de Sportmonks frente a football-data.co.uk, según qué se haga con las tarjetas sin jugador.

Desde 2024/25 muchas amarillas de Sportmonks llegan sin jugador. Tres reglas: contarlas todas;
no contar las que además son de banquillo, que es la que aplica el adaptador; y no contar
ninguna. Solo totales por temporada de las cinco ligas juntas, en los recuentos que traen las
dos fuentes. Escribe `amarillas_sin_jugador.csv`.

    python analisis/002-cotejo-fuentes/amarillas_sin_jugador.py
"""

from pathlib import Path

import pandas as pd

from arbitraje.fuentes import sportmonks
from arbitraje.manifiesto import RAIZ

AQUI = Path(__file__).resolve().parent
INTERMEDIO = RAIZ / "datos" / "intermedio"
CLAVES = ["id_partido", "equipo"]
REGLAS = ["todas", "sin_las_de_banquillo", "sin_las_sin_jugador"]


def _amarillas(fuente: str, nombre: str) -> pd.DataFrame:
    tabla = pd.read_parquet(INTERMEDIO / fuente / "recuentos.parquet")
    return tabla.loc[tabla["medida"] == "amarillas", [*CLAVES, "valor"]].rename(columns={"valor": nombre})


def main() -> None:
    # Lo intermedio de Sportmonks ya aplica la regla del adaptador: sin las de banquillo sin jugador.
    juntas = _amarillas("sportmonks", "sin_las_de_banquillo").merge(_amarillas("football_data", "football_data"), on=CLAVES)
    partidos = pd.read_parquet(INTERMEDIO / "sportmonks" / "partidos.parquet")[["id_partido", "temporada"]]
    juntas = juntas.merge(partidos, on="id_partido")
    juntas = juntas.merge(sportmonks.amarillas_sin_jugador_desde_bruto(), on=CLAVES, how="left")
    # Un equipo sin fila no tiene ninguna amarilla sin jugador en ese partido: aquí el cero es un dato.
    juntas[["sin_jugador", "de_banquillo"]] = juntas[["sin_jugador", "de_banquillo"]].fillna(0).astype(int)
    juntas["todas"] = juntas["sin_las_de_banquillo"] + juntas["de_banquillo"]
    juntas["sin_las_sin_jugador"] = juntas["todas"] - juntas["sin_jugador"]
    por_temporada = juntas.groupby("temporada")[["football_data", *REGLAS]].sum()
    por_temporada.insert(0, "recuentos", juntas.groupby("temporada").size())
    for regla in REGLAS:
        iguales = (juntas[regla] == juntas["football_data"]).groupby(juntas["temporada"]).sum()
        por_temporada[f"iguales_{regla}"] = iguales
    por_temporada.reset_index().to_csv(AQUI / "amarillas_sin_jugador.csv", index=False, lineterminator="\n")
    print(por_temporada.to_string())


if __name__ == "__main__":
    main()
