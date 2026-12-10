"""Árbitros que debutan y clubes por liga y temporada, sin identidades (plan 4, tarea 9).

Uso: python analisis/005-potencia-real/identidades.py

Comprobación a ciegas, anterior a la etiqueta del método. No calcula ningún contraste ni usa
ninguna medida: solo cuenta árbitros y clubes de `datos/ciego/partidos.parquet`.

- `debuts.csv`: por temporada de La Liga desde 2018/19, cuántos árbitros tienen en ella su primer
  partido jugado, con fecha del 1 de julio de 2018 o posterior, y cuántos de esos tienen menos de
  5 partidos en todos los datos. Son los «nuevos» de la hipótesis C. Uno con muy pocos partidos
  puede ser un veterano con el nombre escrito de otra forma, y contaría en el grupo equivocado.
- `clubes_que_no_cuadran.csv`: las ligas y temporadas desde 2000/01 cuyo número de clubes no es
  el documentado (`esquema.equipos_esperados`). Un club de más es un club partido en dos claves;
  uno de menos, dos clubes con la misma. Tiene que salir vacía.

La lista con nombre de los árbitros escasos no sale de aquí: la escribe, fuera de git,
`python -m arbitraje.arbitros escasos`.
"""

from pathlib import Path

import pandas as pd

from arbitraje import agregados, mecanismo
from arbitraje.esquema import equipos_esperados
from arbitraje.manifiesto import RAIZ

AQUI = Path(__file__).resolve().parent
CIEGO = RAIZ / "datos" / "ciego"


def debuts(partidos: pd.DataFrame, liga: str = "ES1", desde: int = mecanismo.DESDE, escasos: int = 5) -> pd.DataFrame:
    """Por temporada, los árbitros nuevos que debutan y los que tienen menos de `escasos` partidos."""
    de_la_liga = partidos[partidos["liga"] == liga]
    suyos = de_la_liga[(de_la_liga["estado"] == "jugado") & de_la_liga["arbitro"].notna()]
    por_fecha = suyos.assign(fecha=pd.to_datetime(suyos["fecha"])).sort_values("fecha")
    por_arbitro = por_fecha.groupby("arbitro").agg(
        primer_partido=("fecha", "first"), temporada=("temporada", "first"), partidos=("fecha", "size")
    )
    nuevos = por_arbitro[por_arbitro["primer_partido"] >= pd.Timestamp(mecanismo.CORTE)]
    con_pocos = f"con_menos_de_{escasos}"
    filas = []
    for temporada in sorted(t for t in set(de_la_liga["temporada"].astype(int)) if t >= desde):
        de_esa = nuevos[nuevos["temporada"] == temporada]
        filas.append({"temporada": temporada, "debutan": len(de_esa), con_pocos: int((de_esa["partidos"] < escasos).sum())})
    return pd.DataFrame(filas, columns=["temporada", "debutan", con_pocos])


def clubes_que_no_cuadran(partidos: pd.DataFrame) -> pd.DataFrame:
    """Ligas y temporadas cuyo número de clubes no es el documentado, con los dos números."""
    lados = pd.concat(
        [partidos[["liga", "temporada", lado]].set_axis(["liga", "temporada", "clave"], axis=1) for lado in ("local", "visitante")],
        ignore_index=True,
    )
    filas = []
    for (liga, temporada), clubes in lados.groupby(["liga", "temporada"])["clave"].nunique().items():
        esperados = equipos_esperados(liga, int(temporada))
        if esperados is not None and clubes != esperados:
            filas.append((liga, int(temporada), int(clubes), esperados))
    return pd.DataFrame(filas, columns=["liga", "temporada", "clubes", "esperados"])


def main() -> None:
    partidos = pd.read_parquet(CIEGO / "partidos.parquet")
    salidas = {"debuts.csv": debuts(partidos), "clubes_que_no_cuadran.csv": clubes_que_no_cuadran(partidos)}
    for nombre, tabla in salidas.items():
        agregados.escribir(tabla, AQUI / nombre)
        agregados.decir(nombre)
        agregados.imprimir(tabla)


if __name__ == "__main__":
    main()
