"""Por qué algunas tasas de falsos positivos se salen del margen (plan 3, tarea 14, paso 2).

Uso: python analisis/005-potencia-real/causa.py

Comprobación exploratoria y a ciegas. No calcula ningún contraste ni cambia el protocolo. Para las
hipótesis A y B y cada medida, con los mismos clubes de La Liga que `potencia.py`, mira dos cosas:

- **La escala.** El estadístico es la anomalía media por partido, y su ruido depende de cuántos
  sucesos espera el modelo. `razon` es la varianza esperada del estadístico de un club entre la de
  un conjunto típico de sus comparables: por encima de uno, el umbral que sale de los comparables
  le queda estrecho al club. `tasa_a_escala` repite los rechazos sin efecto llevando el ruido
  simulado del club al tamaño del de sus comparables. Si con eso vuelve al 5 %, la escala explica
  la tasa.
- **La dispersión.** La media, entre todas las club-temporadas de la medida, de la anomalía de
  temporada al cuadrado entre su varianza esperada. Vale uno si las anomalías reales tienen el
  tamaño que espera el modelo; por encima, los clubes difieren entre sí más de lo que el modelo
  recoge y el umbral queda ancho.

Deja `causa.csv`, con el rango de la razón entre clubes y las tasas medias. De cada club solo se
usa lo que el modelo espera en sus partidos.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import agregados, placebos
from arbitraje import potencia_real as pr
from arbitraje.manifiesto import RAIZ
from arbitraje.modelo import Ajuste
from arbitraje.tabla import MEDIDAS, TASAS, Medida, que_entran, temporadas

AQUI = Path(__file__).resolve().parent
MODELO = RAIZ / "datos" / "modelo"
AJUSTES = RAIZ / "analisis" / "004-elo-y-modelo" / "modelo.csv"
LIGA = "ES1"
HIPOTESIS = ("A", "B")
SIMULACIONES = 2000


def varianza_esperada(saldos: pd.DataFrame, medida: Medida, familia: str, alfa: float) -> pd.Series:
    """Varianza que el modelo espera de la anomalía del saldo en cada partido."""

    def de_un_recuento(esperado: pd.Series) -> pd.Series:
        return esperado if familia == "poisson" else esperado + alfa * esperado**2

    propia = de_un_recuento(saldos["esperado_propio"])
    if medida.saldo == "sin_saldo":
        return propia
    return propia + de_un_recuento(saldos["esperado_rival"])


def por_club_temporada(saldos: pd.DataFrame, varianza: pd.Series) -> pd.DataFrame:
    """Por club y temporada: partidos, suma de la anomalía y suma de su varianza esperada."""
    return (
        saldos.assign(varianza=varianza.to_numpy())
        .groupby(placebos.CLAVES, as_index=False)
        .agg(partidos=("anomalia", "size"), suma=("anomalia", "sum"), varianza=("varianza", "sum"))
    )


def razon_de_escala(del_club: pd.DataFrame, comparables: pd.DataFrame, tamano: int) -> float:
    """Varianza esperada del estadístico del club entre la de un conjunto típico de comparables."""
    suya = del_club["varianza"].sum() / del_club["partidos"].sum() ** 2
    tipica = (
        tamano * comparables["varianza"].mean() / (tamano * comparables["partidos"].mean()) ** 2
    )
    return float(suya / tipica)


def dispersion(club_temporadas: pd.DataFrame) -> float:
    """Media de la anomalía de temporada al cuadrado entre su varianza esperada."""
    return float((club_temporadas["suma"] ** 2 / club_temporadas["varianza"]).mean())


def _familia(ajustes: pd.DataFrame, medida: str) -> tuple[str, float]:
    """Familia y dispersión del ajuste de liga de la variante principal, especificación base."""
    suyo = ajustes[
        (ajustes["ambito"] == "liga")
        & (ajustes["medida"] == medida)
        & (ajustes["variante"] == "principal")
        & (ajustes["especificacion"] == "base")
    ]
    if len(suyo) != 1:
        raise ValueError(f"{len(suyo)} ajustes principales de {medida}")
    return str(suyo["familia"].iloc[0]), float(suyo["alfa"].iloc[0])


def _del_contraste(
    hipotesis, nombre, saldos, club_temporadas, dominios, ajuste, del_periodo
) -> dict:
    """La razón de escala de cada club y los rechazos sin efecto, tal cual y a escala."""
    clubes = pr.permanentes(club_temporadas, LIGA, del_periodo)
    razones, tasas, a_escala = [], [], []
    for orden, club in enumerate(clubes):
        comparables, _ = placebos.comparables(club_temporadas, dominios, club, del_periodo)
        en_periodo = saldos["temporada"].isin(list(del_periodo))
        suyos = saldos[(saldos["equipo"] == club) & en_periodo]
        sus_temporadas = club_temporadas[
            (club_temporadas["equipo"] == club)
            & club_temporadas["temporada"].isin(list(del_periodo))
        ]
        razon = razon_de_escala(sus_temporadas, comparables, len(del_periodo))
        umbral = pr.umbral(comparables, len(del_periodo))
        azar = np.random.default_rng(pr.SEMILLA + orden)
        simulado = np.abs(
            pr.simular(suyos, 1.0, MEDIDAS[nombre], ajuste, azar, SIMULACIONES).mean(axis=1)
        )
        razones.append(razon)
        tasas.append(float((simulado > umbral).mean()))
        a_escala.append(float((simulado / np.sqrt(razon) > umbral).mean()))
    return {
        "contraste": hipotesis,
        "medida": nombre,
        "periodo": f"{min(del_periodo)}-{max(del_periodo)}",
        "clubes": len(clubes),
        "simulaciones": len(clubes) * SIMULACIONES,
        "razon_min": round(min(razones), 3),
        "razon_max": round(max(razones), 3),
        "tasa": round(float(np.mean(tasas)), 4),
        "tasa_a_escala": round(float(np.mean(a_escala)), 4),
    }


def main() -> None:
    tasas = pd.read_csv(TASAS)
    ajustes = pd.read_csv(AJUSTES)
    dominios = pd.read_parquet(MODELO / "dominio.parquet")
    vacia = pd.Series(dtype=float)
    filas = []
    for nombre, medida in MEDIDAS.items():
        saldos = pd.read_parquet(MODELO / f"saldos_liga_{nombre}_principal.parquet")
        familia, alfa = _familia(ajustes, nombre)
        ajuste = Ajuste(familia, alfa, float("nan"), True, 0, vacia, vacia, ())
        club_temporadas = por_club_temporada(
            saldos, varianza_esperada(saldos, medida, familia, alfa)
        )
        de_la_medida = round(dispersion(club_temporadas), 3)
        entran = que_entran(tasas, medida)
        for hipotesis in HIPOTESIS:
            fila = _del_contraste(
                hipotesis,
                nombre,
                saldos,
                club_temporadas,
                dominios,
                ajuste,
                temporadas(hipotesis, entran, LIGA),
            )
            filas.append({**fila, "dispersion": de_la_medida})
        agregados.decir(f"{nombre}: hecho")
    tabla = pd.DataFrame(filas)
    agregados.escribir(tabla, AQUI / "causa.csv")
    agregados.imprimir(tabla)


if __name__ == "__main__":
    main()
