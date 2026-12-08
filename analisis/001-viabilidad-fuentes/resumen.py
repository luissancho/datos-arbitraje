"""Imprime en Markdown el resumen de matriz.csv: tramo apto de cada fuente, medida y liga.

Uso: python analisis/001-viabilidad-fuentes/resumen.py
"""

from pathlib import Path

import pandas as pd

from arbitraje.viabilidad import resumir

AQUI = Path(__file__).resolve().parent


def main() -> None:
    resumen = resumir(pd.read_csv(AQUI / "matriz.csv"))
    print("| Fuente | Medida | Liga | Primera apta | Última apta | Aptas | No aptas | Huecos |")
    print("|---|---|---|---|---|---|---|---|")
    for f in resumen.itertuples(index=False):
        primera = "—" if pd.isna(f.primera_apta) else int(f.primera_apta)
        ultima = "—" if pd.isna(f.ultima_apta) else int(f.ultima_apta)
        print(
            f"| {f.fuente} | {f.medida} | {f.liga} | {primera} | {ultima} "
            f"| {f.aptas} | {f.no_aptas} | {f.huecos or '—'} |"
        )


if __name__ == "__main__":
    main()
