"""Por qué se cambió el estadístico del contraste (Desviación 5; plan 3, tarea 14, paso 2).

Uso: python analisis/005-potencia-real/causa.py

Comprobación exploratoria y a ciegas. No calcula ningún contraste. Para las hipótesis A y B y cada
medida, con los mismos clubes de La Liga que `potencia.py`, simula sus partidos sin ningún efecto
y cuenta cuántas veces rechazaría el contraste:

- `tasa_por_partido`: con el estadístico de la versión 1.4 del protocolo, la anomalía media por
  partido. Su ruido depende de cuántos sucesos espera el modelo, y los comparables salen de todas
  las ligas y temporadas.
- `razon`: la varianza esperada de ese estadístico para un club, entre la de un conjunto típico
  de sus comparables. Por encima de uno, el umbral que sale de los comparables le queda estrecho.
- `tasa_a_escala`: la anterior, llevando el ruido simulado del club al tamaño del de sus
  comparables. Si con eso vuelve al 5 %, la escala explica la tasa.
- `tasa_tipificada`: con el estadístico de la versión 1.5, la suma de las anomalías entre la raíz
  de la suma de sus varianzas esperadas.
- `dispersion`: la media, entre todas las club-temporadas de la medida, de la anomalía de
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
from arbitraje.tabla import MEDIDAS, TASAS, que_entran, temporadas

AQUI = Path(__file__).resolve().parent
MODELO = RAIZ / "datos" / "modelo"
AJUSTES = RAIZ / "analisis" / "004-elo-y-modelo" / "modelo.csv"
LIGA = "ES1"
HIPOTESIS = ("A", "B")
SIMULACIONES = 2000


def razon_de_escala(del_club: pd.DataFrame, comparables: pd.DataFrame, tamano: int) -> float:
    """Varianza esperada de la anomalía media del club entre la de un conjunto típico de comparables."""
    suya = del_club["varianza"].sum() / del_club["partidos"].sum() ** 2
    tipica = tamano * comparables["varianza"].mean() / (tamano * comparables["partidos"].mean()) ** 2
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


def _del_contraste(hipotesis, nombre, saldos, club_temporadas, dominios, ajuste, del_periodo) -> dict:
    """La razón de escala de cada club y sus rechazos sin efecto con cada estadístico."""
    clubes = pr.permanentes(club_temporadas, LIGA, del_periodo)
    tamano = len(del_periodo)
    razones, por_partido, a_escala, tipificadas = [], [], [], []
    for orden, club in enumerate(clubes):
        comparables, _ = placebos.comparables(club_temporadas, dominios, club, del_periodo)
        suyos = saldos[(saldos["equipo"] == club) & saldos["temporada"].isin(list(del_periodo))]
        sus_temporadas = club_temporadas[
            (club_temporadas["equipo"] == club) & club_temporadas["temporada"].isin(list(del_periodo))
        ]
        razon = razon_de_escala(sus_temporadas, comparables, tamano)
        azar = np.random.default_rng(pr.SEMILLA + orden)
        simuladas = pr.simular(suyos, 1.0, MEDIDAS[nombre], ajuste, azar, SIMULACIONES)
        media = np.abs(simuladas.mean(axis=1))
        de_antes = pr.umbral(comparables, tamano, por_partido=True)
        tipificado = np.abs(simuladas.sum(axis=1)) / np.sqrt(suyos["varianza"].sum())
        razones.append(razon)
        por_partido.append(float((media > de_antes).mean()))
        a_escala.append(float((media / np.sqrt(razon) > de_antes).mean()))
        tipificadas.append(float((tipificado > pr.umbral(comparables, tamano)).mean()))
    return {
        "contraste": hipotesis,
        "medida": nombre,
        "periodo": f"{min(del_periodo)}-{max(del_periodo)}",
        "clubes": len(clubes),
        "simulaciones": len(clubes) * SIMULACIONES,
        "razon_min": round(min(razones), 3),
        "razon_max": round(max(razones), 3),
        "tasa_por_partido": round(float(np.mean(por_partido)), 4),
        "tasa_a_escala": round(float(np.mean(a_escala)), 4),
        "tasa_tipificada": round(float(np.mean(tipificadas)), 4),
    }


def main() -> None:
    tasas = pd.read_csv(TASAS)
    ajustes = pd.read_csv(AJUSTES)
    dominios = pd.read_parquet(MODELO / "dominio.parquet")
    vacia = pd.Series(dtype=float)
    filas = []
    for nombre, medida in MEDIDAS.items():
        saldos = pd.read_parquet(MODELO / f"saldos_liga_{nombre}_principal.parquet")
        ajuste = Ajuste(*_familia(ajustes, nombre), float("nan"), True, 0, vacia, vacia, ())
        club_temporadas = placebos.por_club_temporada(saldos)
        de_la_medida = round(dispersion(club_temporadas), 3)
        entran = que_entran(tasas, medida)
        for hipotesis in HIPOTESIS:
            del_periodo = temporadas(hipotesis, entran, LIGA)
            fila = _del_contraste(hipotesis, nombre, saldos, club_temporadas, dominios, ajuste, del_periodo)
            filas.append({**fila, "dispersion": de_la_medida})
        agregados.decir(f"{nombre}: hecho")
    tabla = pd.DataFrame(filas)
    agregados.escribir(tabla, AQUI / "causa.csv")
    agregados.imprimir(tabla)


if __name__ == "__main__":
    main()
