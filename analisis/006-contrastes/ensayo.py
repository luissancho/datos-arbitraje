"""El ensayo mudo de la ejecución única (plan 4, tareas 16 y 21).

Uso: python analisis/006-contrastes/ensayo.py

La ejecución única se hace una vez y con la sal ya publicada: si se detiene a medias con los datos
de verdad, ya no hay vuelta atrás. Este script la ensaya antes, sin mirar ningún resultado: no
comprueba la etiqueta del método ni lee la sal. Toma los clubes de La Liga que están en todo el
periodo A o en todo el periodo B, por sus expulsiones, y con cada uno hace el cálculo entero como
si fuera el contrastado, con nombres de mentira. De cada cálculo se queda solo con recuentos y
escribe `ensayo.csv`, una fila por bloque de contrastes:

- `clubes`, los ensayados, y `terminan`, aquellos cuyo cálculo acabó;
- `sin_contraste` y `optimistas`: filas principales con ese veredicto, o con el valor p de los
  conjuntos marcado como optimista, sumadas entre clubes;
- `incoherencias`: filas, repeticiones incluidas, con un valor p fuera de (0, 1], un valor
  infinito o un valor p corregido menor que el que decide; un vacío no cuenta;
- `errores`: el nombre de la excepción de cada cálculo que no acabó, con su recuento y sin mensaje;
- `segundos_max`: lo que tardó el club más lento.

Ninguna otra cosa sale: ni efecto, ni estadístico, ni valor p, ni puesto. Por el terminal solo van
el avance y cuántas filas de `discrepancias_cegadas.csv` son de un partido que no está en la capa
ciega: el cotejo del club las busca por el identificador y, si no casaran, saldría vacío sin avisar.
Con menos de tres clubes se detiene: un recuento entre uno o dos los señalaría.
"""

import time
from collections import Counter
from collections.abc import Sequence
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import agregados, contrastes, placebos
from arbitraje import potencia_real as pr
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS, que_entran
from arbitraje.tabla import temporadas as temporadas_de_la_liga

AQUI = Path(__file__).resolve().parent
# Conjuntos de comparables, permutaciones y remuestreos: los de la ejecución única.
N = placebos.N
# La medida que dice qué clubes están en todo un periodo (plan 4, decisión k).
MEDIDA = "expulsiones"
COMMIT = "ensayo"
RECUENTOS = ("sin_contraste", "optimistas", "incoherencias")
COLUMNAS = ("bloque", "clubes", "terminan", *RECUENTOS, "errores", "segundos_max")
VALORES_P = ("p", "p_clubes", "p_sin_tipificar", "p_decide", "p_corregida")
NUMERICAS = ("efecto", "ic_bajo", "ic_alto", "estadistico", "dispersion", "icc", "detectable_min", "detectable_max", *VALORES_P)  # fmt: skip
SIN_CONTRASTE = contrastes.VEREDICTOS[-1]


def clubes_del_ensayo(datos: contrastes.Datos) -> list[str]:
    """Clubes de La Liga que están en todo el periodo A o en todo el B, por sus expulsiones.

    Se detiene si en alguno de los dos periodos son menos de tres.
    """
    saldos = pd.read_parquet(datos.modelo / f"saldos_liga_{MEDIDA}_{contrastes.ARCHIVO['principal']}.parquet")
    club_temporadas = placebos.por_club_temporada(saldos)
    entran = que_entran(datos.tasas, MEDIDAS[MEDIDA])
    clubes: set[str] = set()
    for hipotesis in contrastes.HIPOTESIS:
        del_periodo = temporadas_de_la_liga(hipotesis, entran, contrastes.LIGA)
        clubes |= set(pr.permanentes(club_temporadas, contrastes.LIGA, del_periodo))
    return sorted(clubes)


def _incoherentes(resultados: pd.DataFrame) -> pd.Series:
    """Las filas con un valor p fuera de (0, 1], un valor infinito o un valor p corregido menor que el que decide."""
    numeros = resultados[list(NUMERICAS)].astype(float)
    valores_p = numeros[list(VALORES_P)]
    fuera = ((valores_p <= 0) | (valores_p > 1)).any(axis=1)
    infinito = np.isinf(numeros).any(axis=1)
    return fuera | infinito | (numeros["p_corregida"] < numeros["p_decide"])


def de_un_club(resultados: pd.DataFrame) -> pd.DataFrame:
    """Los recuentos de un cálculo, por bloque: principales sin contraste, principales optimistas e incoherencias."""
    principal = resultados["repeticion"] == "principal"
    marcas = pd.DataFrame(
        {
            "bloque": resultados["bloque"],
            "sin_contraste": principal & (resultados["veredicto"] == SIN_CONTRASTE),
            "optimistas": principal & resultados["optimista"].eq(True),
            "incoherencias": _incoherentes(resultados),
        }
    )
    por_bloque = marcas.groupby("bloque")[list(RECUENTOS)].sum()
    return por_bloque.reindex(list(contrastes.FAMILIAS), fill_value=0).astype(int)


def _nombres_de_mentira(datos: contrastes.Datos) -> dict[str, str]:
    equipos = sorted(set(datos.partidos["local"]) | set(datos.partidos["visitante"]))
    return {equipo: f"club de ensayo {orden}" for orden, equipo in enumerate(equipos, start=1)}


def discrepancias_sin_partido(datos: contrastes.Datos) -> int:
    """Cuántas filas de las discrepancias entre fuentes son de un partido que no está en la capa ciega."""
    return int((~datos.discrepancias["id_partido"].isin(set(datos.partidos["id_partido"]))).sum())


def ensayar(datos: contrastes.Datos, clubes: Sequence[str], n: int = N) -> pd.DataFrame:
    """El cálculo entero con cada club como contrastado; devuelve solo recuentos, una fila por bloque.

    Un cálculo que falla no detiene el ensayo: se cuenta por el nombre de su excepción, sin el
    mensaje, que podría llevar un código.
    """
    if len(clubes) < pr.MIN_CLUBES:
        raise pr.PocosClubes(f"solo {len(clubes)} clubes para el ensayo")
    nombres = _nombres_de_mentira(datos)
    fecha = date.today().isoformat()
    suma = pd.DataFrame(0, index=list(contrastes.FAMILIAS), columns=list(RECUENTOS))
    errores: Counter[str] = Counter()
    terminan, segundos_max = 0, 0.0
    for orden, club in enumerate(clubes, start=1):
        agregados.decir(f"club {orden} de {len(clubes)}")
        inicio = time.perf_counter()
        try:
            salidas = contrastes.calcular(datos, club, nombres, commit=COMMIT, fecha=fecha, n=n)
            suma = suma + de_un_club(salidas["resultados"])
            terminan += 1
        except Exception as error:  # noqa: BLE001 - el ensayo cuenta cualquier fallo y sigue
            errores[type(error).__name__] += 1
        segundos_max = max(segundos_max, time.perf_counter() - inicio)
    tabla = pd.DataFrame(
        {
            "bloque": list(contrastes.FAMILIAS),
            "clubes": len(clubes),
            "terminan": terminan,
            **{recuento: suma[recuento].to_numpy() for recuento in RECUENTOS},
            "errores": "; ".join(f"{nombre}: {cuantos}" for nombre, cuantos in sorted(errores.items())),
            "segundos_max": round(segundos_max, 1),
        }
    )
    return tabla[list(COLUMNAS)]


def main() -> int:
    agregados.decir("leer las entradas")
    datos = contrastes.cargar(RAIZ)
    sin_partido = discrepancias_sin_partido(datos)
    agregados.decir(f"discrepancias cuyo partido no está en la capa ciega: {sin_partido} de {len(datos.discrepancias)}")
    tabla = ensayar(datos, clubes_del_ensayo(datos), n=N)
    agregados.escribir(tabla, AQUI / "ensayo.csv")
    agregados.decir("hecho: ensayo.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
