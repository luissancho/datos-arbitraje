"""Escribe matriz.csv: cobertura de cada fuente ingerida, por medida, liga y temporada.

Uso: python analisis/001-viabilidad-fuentes/matriz.py

Lee las tablas con nombres de datos/intermedio/<fuente>/ y solo escribe
agregados por liga y temporada, desde 2000/01. De una fuente ya llevada al
esquema común, las medidas salen de ahí, partido a partido; de su resumen en
bruto solo se toman las que el esquema común no tiene, como `penaltis_fallados`.
"""

from pathlib import Path

import pandas as pd

from arbitraje.esquema import MEDIDAS, TEMPORADA_MIN
from arbitraje.fuentes import (
    api_football,
    kaggle_esd,
    kaggle_football_events,
    sportmonks,
    transfermarkt_datasets,
)
from arbitraje.manifiesto import RAIZ
from arbitraje.viabilidad import CABECERA_MATRIZ, matriz

AQUI = Path(__file__).resolve().parent
INTERMEDIO = RAIZ / "datos" / "intermedio"


def main() -> None:
    partes = []
    for carpeta in sorted(p for p in INTERMEDIO.glob("*") if p.name != "consolidado"):
        if not (carpeta / "partidos.parquet").is_file():
            continue
        partidos = pd.read_parquet(carpeta / "partidos.parquet")
        recuentos = pd.read_parquet(carpeta / "recuentos.parquet")
        partidos = partidos[partidos["temporada"] >= TEMPORADA_MIN]
        partes.append(matriz(partidos, recuentos, carpeta.name, (*MEDIDAS, "arbitro")))
    modulos = (
        api_football,
        sportmonks,
        transfermarkt_datasets,
        kaggle_esd,
        kaggle_football_events,
    )
    ya_medidas = {
        (fuente, medida)
        for parte in partes
        for fuente, medida in zip(parte["fuente"], parte["medida"], strict=True)
    }
    for otra in (modulo.matriz_desde_bruto() for modulo in modulos):
        pares = zip(otra["fuente"], otra["medida"], strict=True)
        otra = otra[[par not in ya_medidas for par in pares]]
        if len(otra):
            partes.append(otra)
    columnas = CABECERA_MATRIZ.split(",")
    tabla = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=columnas)
    tabla.to_csv(AQUI / "matriz.csv", index=False, lineterminator="\n")
    print(f"{len(tabla)} filas en matriz.csv")


if __name__ == "__main__":
    main()
