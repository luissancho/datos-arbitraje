"""Coteja por liga y temporada las faltas y los tiros de Sportmonks con los de football-data.co.uk.

Uso: python analisis/001-viabilidad-fuentes/cotejo_faltas.py

Compara totales de liga y temporada, sin equipos: los de las estadísticas de Sportmonks
(`sportmonks_estadisticas.csv`) y los de las tablas ya ingeridas de football-data.co.uk.
Solo entran las ligas y temporadas en que las dos fuentes traen el dato en el 98 % de
los partidos. Imprime un resumen por liga y, aparte, las temporadas en que los totales
difieren más de un 2 %.
"""

from pathlib import Path

import pandas as pd

from arbitraje.manifiesto import RAIZ
from arbitraje.viabilidad import es_apta

AQUI = Path(__file__).resolve().parent
REFERENCIA = RAIZ / "datos" / "intermedio" / "football_data"
MEDIDAS = {"faltas": "con_faltas", "tiros": "con_tiros"}
TOLERANCIA = 0.02


def _de_referencia(medida: str) -> pd.DataFrame:
    partidos = pd.read_parquet(REFERENCIA / "partidos.parquet")[["id_partido", "liga", "temporada"]]
    recuentos = pd.read_parquet(REFERENCIA / "recuentos.parquet")
    suyos = recuentos[recuentos["medida"] == medida].merge(partidos, on="id_partido")
    por_partido = suyos.groupby(["liga", "temporada", "id_partido"])["equipo"].nunique()
    con_dato = (por_partido >= 2).groupby(["liga", "temporada"]).sum().rename("con_dato")
    total = suyos.groupby(["liga", "temporada"])["valor"].sum().rename("total")
    jugados = partidos.groupby(["liga", "temporada"])["id_partido"].count().rename("partidos")
    return pd.concat([jugados, con_dato, total], axis=1).fillna(0).reset_index()


def main() -> None:
    sportmonks = pd.read_csv(AQUI / "sportmonks_estadisticas.csv")
    for medida, con_dato in MEDIDAS.items():
        referencia = _de_referencia(medida)
        tabla = sportmonks.merge(referencia, on=["liga", "temporada"], suffixes=("_sm", "_fd"))
        aptas = tabla[
            [
                es_apta(int(f[con_dato]), int(f["partidos_sm"])) and es_apta(int(f["con_dato"]), int(f["partidos_fd"]))
                for _, f in tabla.iterrows()
            ]
        ].copy()
        aptas["razon"] = aptas[medida] / aptas["total"]
        aptas["cerca"] = (aptas["razon"] - 1).abs() <= TOLERANCIA
        print(f"### {medida.capitalize()}: Sportmonks frente a football-data.co.uk\n")
        print("| Liga | Temporadas comparadas | Dentro del 2 % | Razón mínima | Razón máxima |")
        print("|---|---|---|---|---|")
        for liga, grupo in aptas.groupby("liga", sort=True):
            minimo = f"{grupo['razon'].min():.3f}".replace(".", ",")
            maximo = f"{grupo['razon'].max():.3f}".replace(".", ",")
            print(f"| {liga} | {len(grupo)} | {int(grupo['cerca'].sum())} | {minimo} | {maximo} |")
        lejos = aptas[~aptas["cerca"]]
        if len(lejos):
            print("\n| Liga | Temporada | Sportmonks | football-data.co.uk | Razón |")
            print("|---|---|---|---|---|")
            for f in lejos.itertuples(index=False):
                razon = f"{f.razon:.3f}".replace(".", ",")
                print(f"| {f.liga} | {f.temporada} | {int(getattr(f, medida))} | {int(f.total)} | {razon} |")
        print()


if __name__ == "__main__":
    main()
