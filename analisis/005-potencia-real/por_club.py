"""Tasa de rechazos sin efecto de cada club y dispersión por tercios de dominio (plan 4, tarea 8).

Uso: python analisis/005-potencia-real/por_club.py

Comprobación a ciegas, anterior a la etiqueta del método. No calcula ningún contraste. La tabla
`falsos_positivos.csv` da la tasa de rechazos sin efecto media entre clubes; una media dentro del
margen puede esconder clubes fuera de él, y el club contrastado es uno solo. Para las hipótesis A
y B y cada medida, con los mismos clubes de La Liga que `potencia.py`:

- `por_club.csv`: el mínimo y el máximo entre clubes de la tasa de rechazos sin efecto, con
  `SIMULACIONES` simulaciones por club. Solo el rango, y solo si los clubes son tres o más.
- `dispersion_dominio.csv`: por medida, las club-temporadas de las cinco ligas repartidas en
  tercios de dominio (el 1, las de menos) y, en cada tercio, la media de la anomalía de temporada
  al cuadrado entre su varianza esperada. Vale uno si las anomalías tienen el tamaño que espera
  el modelo; si cambia con el dominio, el umbral que sale de los comparables no le queda igual de
  ancho a un club dominante que a uno que no lo es.

De cada club solo se usa lo que el modelo espera en sus partidos. Lo que pasó entra por sus
comparables, en el umbral, y por las club-temporadas de todas las ligas, en la dispersión.
"""

from pathlib import Path

import pandas as pd

from arbitraje import agregados, placebos
from arbitraje import potencia_real as pr
from arbitraje.manifiesto import RAIZ
from arbitraje.modelo import Ajuste
from arbitraje.tabla import MEDIDAS, TASAS, que_entran, temporadas

AQUI = Path(__file__).resolve().parent
MODELO = RAIZ / "datos" / "modelo"
AJUSTES = RAIZ / "analisis" / "004-elo-y-modelo" / "modelo.csv"
LIGA = "ES1"
HIPOTESIS = ("A", "B")
SIMULACIONES = 2000
TERCIOS = 3
ESPERADOS = ["esperado_propio", "esperado_rival"]


def por_tercios(club_temporadas: pd.DataFrame, dominios: pd.DataFrame) -> pd.DataFrame:
    """Dispersión de las anomalías de temporada en cada tercio de dominio; se niega con pocos clubes."""
    universo = club_temporadas.merge(dominios, on=placebos.CLAVES)
    universo["tercio"] = pd.qcut(universo["dominio"], TERCIOS, labels=False) + 1
    universo["relativa"] = universo["suma"] ** 2 / universo["varianza"]
    tabla = universo.groupby("tercio", as_index=False).agg(
        club_temporadas=("relativa", "size"), clubes=("equipo", "nunique"), dispersion=("relativa", "mean")
    )
    if len(tabla) < TERCIOS or (tabla["clubes"] < pr.MIN_CLUBES).any():
        raise pr.PocosClubes("un tercio de dominio con menos de tres clubes los señalaría")
    return tabla.assign(dispersion=tabla["dispersion"].round(3))


def fila_de_tasas(contraste: str, medida: str, del_periodo: tuple[int, ...], tasas: list[float], simulaciones: int) -> dict:
    """El rango entre clubes de la tasa de rechazos sin efecto; se niega con menos de tres."""
    minima, maxima = pr.rango(tasas)
    return {
        "contraste": contraste,
        "medida": medida,
        "periodo": f"{min(del_periodo)}-{max(del_periodo)}",
        "clubes": len(tasas),
        "simulaciones": simulaciones,
        "tasa_min": round(minima, 4),
        "tasa_max": round(maxima, 4),
    }


def _ajuste(ajustes: pd.DataFrame, medida: str) -> Ajuste:
    """Del ajuste de liga de la variante principal, lo que usa la simulación: familia y dispersión."""
    suyo = ajustes[
        (ajustes["ambito"] == "liga")
        & (ajustes["medida"] == medida)
        & (ajustes["variante"] == "principal")
        & (ajustes["especificacion"] == "base")
    ]
    if len(suyo) != 1:
        raise ValueError(f"{len(suyo)} ajustes principales de {medida}")
    vacia = pd.Series(dtype=float)
    return Ajuste(str(suyo["familia"].iloc[0]), float(suyo["alfa"].iloc[0]), float("nan"), True, 0, vacia, vacia, ())


def _tasas(saldos, club_temporadas, dominios, medida, ajuste, del_periodo) -> list[float]:
    """La tasa de rechazos sin efecto de cada club presente en todo el periodo."""
    esperados, umbrales = {}, {}
    for club in pr.permanentes(club_temporadas, LIGA, del_periodo):
        comparables, _ = placebos.comparables(club_temporadas, dominios, club, del_periodo)
        suyos = saldos[(saldos["equipo"] == club) & saldos["temporada"].isin(list(del_periodo))]
        esperados[club] = suyos[ESPERADOS].reset_index(drop=True)
        umbrales[club] = pr.umbral(comparables, len(del_periodo))
    return pr.tasas_sin_efecto(esperados, umbrales, medida, ajuste, n_sim=SIMULACIONES)


def main() -> None:
    tasas = pd.read_csv(TASAS)
    ajustes = pd.read_csv(AJUSTES)
    dominios = pd.read_parquet(MODELO / "dominio.parquet")
    de_tasas, de_tercios = [], []
    for nombre, medida in MEDIDAS.items():
        saldos = pd.read_parquet(MODELO / f"saldos_liga_{nombre}_principal.parquet")
        club_temporadas = placebos.por_club_temporada(saldos)
        ajuste = _ajuste(ajustes, nombre)
        entran = que_entran(tasas, medida)
        de_tercios.append(por_tercios(club_temporadas, dominios).assign(medida=nombre))
        for hipotesis in HIPOTESIS:
            del_periodo = temporadas(hipotesis, entran, LIGA)
            por_club = _tasas(saldos, club_temporadas, dominios, medida, ajuste, del_periodo)
            de_tasas.append(fila_de_tasas(hipotesis, nombre, del_periodo, por_club, SIMULACIONES))
        agregados.decir(f"{nombre}: hecho")
    columnas = ["medida", "tercio", "club_temporadas", "clubes", "dispersion"]
    salidas = {
        "por_club.csv": pd.DataFrame(de_tasas),
        "dispersion_dominio.csv": pd.concat(de_tercios, ignore_index=True)[columnas],
    }
    for nombre, tabla in salidas.items():
        agregados.escribir(tabla, AQUI / nombre)
        agregados.decir(nombre)
        agregados.imprimir(tabla)


if __name__ == "__main__":
    main()
