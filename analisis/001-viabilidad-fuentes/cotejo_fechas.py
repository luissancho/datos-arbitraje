"""Coteja por fecha los goles de penalti de Sportmonks con los del volcado de Transfermarkt.

Uso: python analisis/001-viabilidad-fuentes/cotejo_fechas.py LIGA TEMPORADA [--desde F] [--hasta F]

Compara, fecha a fecha, cuántos partidos hay y cuántos goles de penalti marcaron los
locales y los visitantes. No hace falta casar los partidos uno a uno ni usar nombres.
Los datos de Sportmonks incluyen los partidos completados a mano en
`datos/correcciones.csv`. El volcado no anota los penaltis fallados, así que esos no
se pueden cotejar aquí.

Con --desde y --hasta imprime todas las fechas del tramo; sin ellos, solo las que no
coinciden. La última línea da el recuento.
"""

import argparse

from arbitraje.esquema import LIGAS
from arbitraje.fuentes import sportmonks, transfermarkt_datasets

COMUNES = ["partidos", "goles_penalti_local", "goles_penalti_visitante"]


def main() -> None:
    analizador = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analizador.add_argument("liga", choices=LIGAS)
    analizador.add_argument("temporada", type=int)
    analizador.add_argument("--desde")
    analizador.add_argument("--hasta")
    o = analizador.parse_args()

    de_sportmonks = sportmonks.penaltis_por_fecha_desde_bruto(o.liga, o.temporada)
    del_volcado = transfermarkt_datasets.penaltis_por_fecha_desde_bruto(o.liga, o.temporada)
    tabla = de_sportmonks[["fecha", *COMUNES]].merge(
        del_volcado, on="fecha", how="outer", suffixes=("_sm", "_tm")
    )
    tabla = tabla.fillna(0).sort_values("fecha")
    for columna in COMUNES:
        tabla[[f"{columna}_sm", f"{columna}_tm"]] = tabla[[f"{columna}_sm", f"{columna}_tm"]].astype(int)
    tabla["coincide"] = [
        all(getattr(f, f"{c}_sm") == getattr(f, f"{c}_tm") for c in COMUNES)
        for f in tabla.itertuples(index=False)
    ]
    en_tramo = tabla
    if o.desde:
        en_tramo = en_tramo[en_tramo["fecha"] >= o.desde]
    if o.hasta:
        en_tramo = en_tramo[en_tramo["fecha"] <= o.hasta]
    mostradas = en_tramo if (o.desde or o.hasta) else en_tramo[~en_tramo["coincide"]]

    print("| Fecha | Partidos (SM / TM) | Marcados local (SM / TM) | Marcados visitante (SM / TM) | Coincide |")
    print("|---|---|---|---|---|")
    for f in mostradas.itertuples(index=False):
        print(
            f"| {f.fecha} | {f.partidos_sm} / {f.partidos_tm} "
            f"| {f.goles_penalti_local_sm} / {f.goles_penalti_local_tm} "
            f"| {f.goles_penalti_visitante_sm} / {f.goles_penalti_visitante_tm} "
            f"| {'sí' if f.coincide else 'no'} |"
        )
    print(f"\n{o.liga} {o.temporada}: {len(en_tramo)} fechas, {int(en_tramo['coincide'].sum())} coinciden.")


if __name__ == "__main__":
    main()
