"""Football Events (Kaggle, Alin Secareanu): eventos de 2011/12 a 2016/17.

Volcado de terceros, aceptado por Luis el 8 de diciembre de 2026. Lo descarga
Luis con su cuenta y se anota a mano en el manifiesto. Los eventos salen de
comentarios de texto de los partidos; `dictionary.txt` da el significado de
cada código.
"""

from __future__ import annotations

import argparse

import pandas as pd

from arbitraje.esquema import TEMPORADA_MAX, TEMPORADA_MIN, equipos_esperados
from arbitraje.manifiesto import RAIZ, NoRegistrado, ruta_verificada
from arbitraje.viabilidad import CABECERA_MATRIZ, filas_de_eventos

FUENTE = "kaggle_football_events"
CARPETA = "datos/raw/kaggle/football-events"
TEMPORADAS_CSV = (
    RAIZ / "analisis" / "001-viabilidad-fuentes" / "kaggle_football_events_temporadas.csv"
)
PAISES = {"spain": "ES1", "england": "EN1", "germany": "DE1", "italy": "IT1", "france": "FR1"}

# Códigos de dictionary.txt.
INTENTO, AMARILLA, SEGUNDA_AMARILLA, ROJA, PENALTI_SENALADO = 1, 4, 5, 6, 11
PUNTO_DE_PENALTI = 14


def temporada_de(fecha: str) -> int:
    """Año de inicio de la temporada a la que pertenece una fecha AAAA-MM-DD."""
    anno, mes = int(fecha[:4]), int(fecha[5:7])
    return anno if mes >= 7 else anno - 1


def resumen_por_temporada(ginf: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """Por liga y temporada: partidos, cuántos traen eventos y recuentos de penaltis y tarjetas."""
    partidos = ginf[ginf["country"].str.lower().isin(PAISES)].copy()
    partidos["liga"] = partidos["country"].str.lower().map(PAISES)
    partidos["temporada"] = [temporada_de(str(f)) for f in partidos["date"]]
    partidos["con_eventos"] = partidos["adv_stats"].astype(str).str.lower() == "true"
    partidos = partidos[partidos["temporada"].between(TEMPORADA_MIN, TEMPORADA_MAX)]

    suyos = events.merge(partidos[["id_odsp", "liga", "temporada"]], on="id_odsp")
    desde_el_punto = (suyos["event_type"] == INTENTO) & (suyos["location"] == PUNTO_DE_PENALTI)
    marcas = pd.DataFrame(
        {
            "liga": suyos["liga"],
            "temporada": suyos["temporada"],
            "penaltis_senalados": suyos["event_type"] == PENALTI_SENALADO,
            "goles_penalti": desde_el_punto & (suyos["is_goal"] == 1),
            "penaltis_fallados": desde_el_punto & (suyos["is_goal"] == 0),
            "rojas": suyos["event_type"] == ROJA,
            "segundas_amarillas": suyos["event_type"] == SEGUNDA_AMARILLA,
            "amarillas": suyos["event_type"] == AMARILLA,
        }
    )
    recuentos = marcas.groupby(["liga", "temporada"]).sum()
    filas = []
    for (liga, temp), grupo in partidos.groupby(["liga", "temporada"], sort=True):
        n = equipos_esperados(liga, int(temp))
        fila = {
            "liga": liga,
            "temporada": int(temp),
            "partidos": len(grupo),
            "esperados": n * (n - 1),
            "con_eventos": int(grupo["con_eventos"].sum()),
        }
        for columna in recuentos.columns:
            hay = (liga, temp) in recuentos.index
            fila[columna] = int(recuentos.loc[(liga, temp), columna]) if hay else 0
        filas.append(fila)
    return pd.DataFrame(filas)


def filas_matriz(resumen: pd.DataFrame) -> pd.DataFrame:
    return filas_de_eventos(resumen, FUENTE)


def resumen_desde_bruto() -> pd.DataFrame:
    ginf = pd.read_csv(
        ruta_verificada(f"{CARPETA}/ginf.csv"), usecols=["id_odsp", "date", "country", "adv_stats"]
    )
    events = pd.read_csv(
        ruta_verificada(f"{CARPETA}/events.csv"),
        usecols=["id_odsp", "event_type", "location", "is_goal"],
    )
    return resumen_por_temporada(ginf, events)


def matriz_desde_bruto() -> pd.DataFrame:
    try:
        return filas_matriz(resumen_desde_bruto())
    except NoRegistrado:
        return pd.DataFrame(columns=CABECERA_MATRIZ.split(","))


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Football Events")
    analizador.add_argument("orden", choices=("resumen",))
    analizador.parse_args(argv)
    resumen = resumen_desde_bruto()
    resumen.to_csv(TEMPORADAS_CSV, index=False, lineterminator="\n")
    print(f"{len(resumen)} filas en {TEMPORADAS_CSV.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
