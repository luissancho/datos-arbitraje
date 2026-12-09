"""Imprime en Markdown las tablas del informe de viabilidad, a partir de los CSV de esta carpeta.

Uso: python analisis/001-viabilidad-fuentes/resumen.py

Seis tablas: el tramo apto de cada fuente, medida y liga; la fuente principal de
cada medida según la regla de elección del plan 2; la conversión de penaltis por liga
y bloque de cinco temporadas; los partidos de Sportmonks que no figuran como jugados;
y, para las competiciones europeas del control de la sección 14 del protocolo, el
tramo apto y la conversión de penaltis. Solo agregados por competición y temporada.
"""

import csv
from pathlib import Path

import pandas as pd

from arbitraje.manifiesto import FUENTES
from arbitraje.viabilidad import conversion_por_bloque, filas_de_eventos, principal, resumir

AQUI = Path(__file__).resolve().parent

# Recuentos por liga y temporada de cada fuente de eventos.
RECUENTOS = {
    "api_football": "api_football_eventos.csv",
    "kaggle_esd": "kaggle_esd_temporadas.csv",
    "kaggle_football_events": "kaggle_football_events_temporadas.csv",
    "sportmonks": "sportmonks_temporadas.csv",
    "transfermarkt_datasets": "volcado_temporadas.csv",
}
# Estados de la documentación de Sportmonks que no son el de partido acabado (5).
ESTADOS = {7: "7, acabado tras prórroga", 10: "10, aplazado", 12: "12, cancelado", 17: "17, adjudicado"}


def _tabla(cabecera: list[str], filas: list[list]) -> None:
    print("| " + " | ".join(cabecera) + " |")
    print("|" + "---|" * len(cabecera))
    for fila in filas:
        print("| " + " | ".join(str(celda) for celda in fila) + " |")


def _si(valor: bool) -> str:
    return "sí" if valor else "no"


def _tramos(matriz: pd.DataFrame) -> None:
    filas = []
    for f in resumir(matriz).itertuples(index=False):
        primera = "—" if pd.isna(f.primera_apta) else int(f.primera_apta)
        ultima = "—" if pd.isna(f.ultima_apta) else int(f.ultima_apta)
        filas.append([f.fuente, f.medida, f.liga, primera, ultima, f.aptas, f.no_aptas, f.huecos or "—"])
    _tabla(
        ["Fuente", "Medida", "Liga", "Primera apta", "Última apta", "Aptas", "No aptas", "Huecos"], filas
    )


def _principales(matriz: pd.DataFrame) -> None:
    with FUENTES.open(encoding="utf-8", newline="") as f:
        origenes = {fila["fuente"]: fila["origen"] for fila in csv.DictReader(f)}
    filas = [
        [f.medida, f.fuente, f.origen, f.aptas, f.ligas, _si(f.principal)]
        for f in principal(matriz, origenes).itertuples(index=False)
    ]
    _tabla(["Medida", "Fuente", "Origen", "Ligas y temporadas aptas", "Ligas", "Principal"], filas)


def _conversiones(recuentos: dict[str, pd.DataFrame]) -> None:
    filas = []
    for fuente, recuento in recuentos.items():
        for f in conversion_por_bloque(recuento, fuente).itertuples(index=False):
            porcentaje = f"{f.conversion * 100:.1f} %".replace(".", ",")
            filas.append(
                [f.fuente, f.liga, f.bloque, f.temporadas, f.goles_penalti, f.penaltis_fallados, porcentaje]
                + [_si(f.plausible)]
            )
    _tabla(
        ["Fuente", "Liga", "Bloque", "Temporadas", "Goles de penalti", "Fallados", "Marcados"]
        + ["Entre 65 % y 90 %"],
        filas,
    )


def _no_jugados() -> None:
    estados = pd.read_csv(AQUI / "sportmonks_estados.csv")
    filas = [
        [f.liga, f.temporada, ESTADOS.get(f.estado, f.estado), f.partidos, f.con_eventos, f.con_marcador]
        for f in estados[estados["estado"] != 5].itertuples(index=False)
    ]
    _tabla(["Liga", "Temporada", "Estado", "Partidos", "Con eventos", "Con marcador"], filas)


def main() -> None:
    matriz = pd.read_csv(AQUI / "matriz.csv")
    print("### Tramo apto de cada fuente, medida y liga\n")
    _tramos(matriz)
    print("\n### Fuente principal de cada medida\n")
    _principales(matriz)
    print("\n### Conversión de penaltis por liga y bloque de cinco temporadas\n")
    _conversiones({fuente: pd.read_csv(AQUI / fichero) for fuente, fichero in RECUENTOS.items()})
    print("\n### Partidos de Sportmonks con un estado distinto de \"acabado\"\n")
    _no_jugados()
    # Competiciones europeas: partidos desde la fase de grupos o de liga hasta la final. El
    # denominador es el número de esos partidos que la fuente da por jugados.
    europa = pd.read_csv(AQUI / "sportmonks_europa.csv")
    europa["esperados"] = europa["partidos"]
    print("\n### Competiciones europeas: tramo apto en Sportmonks\n")
    _tramos(filas_de_eventos(europa, "sportmonks"))
    print("\n### Competiciones europeas: conversión de penaltis por bloque de cinco temporadas\n")
    _conversiones({"sportmonks": europa})


if __name__ == "__main__":
    main()
