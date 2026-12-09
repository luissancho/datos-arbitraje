"""Lista por competición las temporadas en que las faltas de Sportmonks son aptas.

Uso: python analisis/001-viabilidad-fuentes/faltas_aptas.py

Lee `sportmonks_estadisticas.csv`, que solo trae totales por competición y temporada.
Una temporada es apta si el 98 % de sus partidos trae las faltas de los dos equipos y
la media por partido es verosímil. Las que tienen cobertura y un total inverosímil se
listan aparte: el campo viene, pero casi vacío.
"""

from pathlib import Path

import pandas as pd

from arbitraje.viabilidad import es_apta, faltas_verosimiles

AQUI = Path(__file__).resolve().parent
ORDEN = ("ES1", "EN1", "DE1", "IT1", "FR1", "UCL", "UEL", "UECL")


def _tramos(temporadas: list[int]) -> str:
    """Temporadas seguidas como «2016–2025»; sueltas, separadas por comas."""
    if not temporadas:
        return "ninguna"
    tramos, inicio, anterior = [], temporadas[0], temporadas[0]
    for t in temporadas[1:] + [None]:
        if t is not None and t == anterior + 1:
            anterior = t
            continue
        tramos.append(str(inicio) if inicio == anterior else f"{inicio}–{anterior}")
        if t is not None:
            inicio = anterior = t
    return ", ".join(tramos)


def main() -> None:
    tabla = pd.read_csv(AQUI / "sportmonks_estadisticas.csv")
    print("| Competición | Temporadas aptas | Con cobertura y total inverosímil |")
    print("|---|---|---|")
    for competicion in ORDEN:
        aptas, descartadas = [], []
        for f in tabla[tabla["liga"] == competicion].sort_values("temporada").itertuples(index=False):
            if not es_apta(int(f.con_faltas), int(f.partidos)):
                continue
            destino = aptas if faltas_verosimiles(int(f.faltas), int(f.con_faltas)) else descartadas
            destino.append(int(f.temporada))
        print(f"| {competicion} | {_tramos(aptas)} | {_tramos(descartadas)} |")


if __name__ == "__main__":
    main()
