"""Por qué rechaza de más el control europeo sin ningún efecto (análisis 005, tras la revisión final).

Uso: python analisis/005-potencia-real/causa_europa.py

Comprobación exploratoria y a ciegas. No calcula ningún contraste. Con los mismos clubes que
`potencia.py`, los que tienen 30 partidos europeos o más en el periodo, simula sus partidos de liga
y de Europa sin ningún efecto y cuenta cuántas veces rechazaría el control europeo:

- `nivel`: lo que debería rechazar. Con n comparables el valor p es (1 + extremos) / (n + 1); con
  entre 20 y 39 solo baja de 0,05 si el club es el más extremo, una vez de cada n + 1.
- `razon`: la varianza esperada de la diferencia de un club, entre la media de las de sus
  comparables. Por encima de uno, el umbral que sale de los comparables le queda estrecho.
- `tasa_por_partido`: con el estadístico de la sección 14 del protocolo, la anomalía media por
  partido en la liga menos la de Europa.
- `tasa_tipificada`: con esa diferencia dividida por su desviación típica esperada.
- `dispersion`: la media, entre los clubes, de la diferencia tipificada observada al cuadrado. Vale
  uno si las diferencias reales tienen el tamaño que espera el modelo; por encima, los clubes
  difieren entre sí más de lo que el modelo recoge. `dispersion_pocos` y `dispersion_muchos` son
  la de la mitad de clubes con menos partidos europeos y la de la mitad con más: si los clubes
  difieren de verdad, la tipificada crece con los partidos y la segunda sale mayor.

Deja `causa_europa.csv`, con el rango de la razón entre clubes y las tasas medias. De cada club
solo sale lo que el modelo espera en sus partidos; lo observado, solo en medias entre clubes.
"""

import math
from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import agregados, europa
from arbitraje import potencia_real as pr
from arbitraje.manifiesto import RAIZ
from arbitraje.modelo import Ajuste
from arbitraje.tabla import MEDIDAS, TASAS, que_entran, temporadas

AQUI = Path(__file__).resolve().parent
MODELO = RAIZ / "datos" / "modelo"
AJUSTES = RAIZ / "analisis" / "004-elo-y-modelo" / "modelo.csv"
LIGA = "ES1"
HIPOTESIS = ("A", "B")
EUROPEAS = ("penaltis", "expulsiones", "amarillas_por_falta")
ESPERADOS = ["esperado_propio", "esperado_rival"]
SIMULACIONES = 2000


def _de_la_media(saldos: pd.DataFrame, del_periodo, sufijo: str) -> pd.DataFrame:
    suyos = saldos[saldos["temporada"].isin(list(del_periodo))]
    por_club = suyos.groupby("equipo").agg(
        partidos=("anomalia", "size"), media=("anomalia", "mean"), varianza=("varianza", "sum")
    )
    por_club["varianza"] = por_club["varianza"] / por_club["partidos"] ** 2
    return por_club.add_suffix(f"_{sufijo}")


def tipificadas(saldos_liga: pd.DataFrame, saldos_europa: pd.DataFrame, del_periodo) -> pd.DataFrame:
    """Por club con partidos en los dos sitios: la diferencia, su varianza esperada y la tipificada."""
    tabla = _de_la_media(saldos_liga, del_periodo, "liga").join(
        _de_la_media(saldos_europa, del_periodo, "europa"), how="inner"
    )
    tabla["diferencia"] = tabla["media_liga"] - tabla["media_europa"]
    tabla["varianza"] = tabla["varianza_liga"] + tabla["varianza_europa"]
    tabla["tipificada"] = tabla["diferencia"] / np.sqrt(tabla["varianza"])
    columnas = ["equipo", "partidos_europa", "diferencia", "varianza", "tipificada"]
    return tabla.reset_index()[columnas]


def nivel(comparables: int, alfa: float = pr.ALFA) -> float:
    """Proporción de rechazos sin efecto si el club es uno más entre sus comparables."""
    permitidos = math.ceil(alfa * (comparables + 1) - 1) - 1
    return max(permitidos + 1, 0) / (comparables + 1)


def dispersion(de_los_clubes: pd.Series) -> float:
    """Media de la diferencia tipificada al cuadrado."""
    return float((de_los_clubes**2).mean())


def _ajuste(ajustes: pd.DataFrame, ambito: str, medida: str) -> Ajuste:
    """El ajuste de la variante principal, especificación base: su familia y su dispersión."""
    suyo = ajustes[
        (ajustes["ambito"] == ambito)
        & (ajustes["medida"] == medida)
        & (ajustes["variante"] == "principal")
        & (ajustes["especificacion"] == "base")
    ]
    if len(suyo) != 1:
        raise ValueError(f"{len(suyo)} ajustes principales de {medida} en {ambito}")
    vacia = pd.Series(dtype=float)
    familia, alfa = str(suyo["familia"].iloc[0]), float(suyo["alfa"].iloc[0])
    return Ajuste(familia, alfa, float("nan"), True, 0, vacia, vacia, ())


def _del_club(saldos: pd.DataFrame, club: str, del_periodo) -> pd.DataFrame:
    suyos = saldos[(saldos["equipo"] == club) & saldos["temporada"].isin(list(del_periodo))]
    return suyos[ESPERADOS].reset_index(drop=True)


def _del_contraste(hipotesis, nombre, saldos, saldos_europa, ajuste, ajuste_europa, del_periodo):
    """La razón de escala de cada club y sus rechazos sin efecto con cada estadístico."""
    todas = tipificadas(saldos, saldos_europa, del_periodo)
    aptos = todas[todas["partidos_europa"] >= europa.MIN_PARTIDOS].reset_index(drop=True)
    medida = MEDIDAS[nombre]
    razones, por_partido, de_tipificadas = [], [], []
    for fila in aptos.itertuples(index=False):
        otros = aptos[aptos["equipo"] != fila.equipo]
        azar = np.random.default_rng(pr.SEMILLA)
        en_liga = pr.simular(_del_club(saldos, fila.equipo, del_periodo), 1.0, medida, ajuste, azar, SIMULACIONES)
        en_europa = pr.simular(
            _del_club(saldos_europa, fila.equipo, del_periodo), 1.0, medida, ajuste_europa, azar, SIMULACIONES
        )
        simulada = np.abs(en_liga.mean(axis=1) - en_europa.mean(axis=1))
        razones.append(float(fila.varianza / otros["varianza"].mean()))
        por_partido.append(float((simulada > pr.umbral_europeo(otros["diferencia"])).mean()))
        de_tipificadas.append(
            float((simulada / np.sqrt(fila.varianza) > pr.umbral_europeo(otros["tipificada"])).mean())
        )
    razon_min, razon_max = pr.rango(razones)
    mediana = aptos["partidos_europa"].median()
    pocos = aptos.loc[aptos["partidos_europa"] <= mediana, "tipificada"]
    muchos = aptos.loc[aptos["partidos_europa"] > mediana, "tipificada"]
    if min(len(pocos), len(muchos)) < pr.MIN_CLUBES:
        raise pr.PocosClubes("una mitad con menos de tres clubes los señalaría")
    return {
        "contraste": f"europa {hipotesis}",
        "medida": nombre,
        "periodo": f"{min(del_periodo)}-{max(del_periodo)}",
        "clubes": len(aptos),
        "comparables": len(aptos) - 1,
        "simulaciones": len(aptos) * SIMULACIONES,
        "nivel": round(nivel(len(aptos) - 1), 4),
        "razon_min": round(razon_min, 3),
        "razon_max": round(razon_max, 3),
        "tasa_por_partido": round(float(np.mean(por_partido)), 4),
        "tasa_tipificada": round(float(np.mean(de_tipificadas)), 4),
        "dispersion": round(dispersion(aptos["tipificada"]), 3),
        "dispersion_pocos": round(dispersion(pocos), 3),
        "dispersion_muchos": round(dispersion(muchos), 3),
    }


def main() -> None:
    tasas = pd.read_csv(TASAS)
    ajustes = pd.read_csv(AJUSTES)
    filas = []
    for nombre in EUROPEAS:
        saldos = pd.read_parquet(MODELO / f"saldos_liga_{nombre}_principal.parquet")
        saldos_europa = pd.read_parquet(MODELO / f"saldos_europa_{nombre}_principal.parquet")
        ajuste, ajuste_europa = _ajuste(ajustes, "liga", nombre), _ajuste(ajustes, "europa", nombre)
        entran = que_entran(tasas, MEDIDAS[nombre])
        for hipotesis in HIPOTESIS:
            del_periodo = temporadas(hipotesis, entran, LIGA)
            if nombre == "amarillas_por_falta":
                desde, hasta = europa.VENTANAS_AMARILLAS[hipotesis]
                del_periodo = tuple(t for t in del_periodo if desde <= t <= hasta)
            filas.append(
                _del_contraste(hipotesis, nombre, saldos, saldos_europa, ajuste, ajuste_europa, del_periodo)
            )
        agregados.decir(f"{nombre}: hecho")
    tabla = pd.DataFrame(filas)
    agregados.escribir(tabla, AQUI / "causa_europa.csv")
    agregados.imprimir(tabla)


if __name__ == "__main__":
    main()
