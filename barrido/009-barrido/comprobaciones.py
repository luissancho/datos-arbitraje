"""Los agregados de la parte II del barrido, a ciegas (plan 6b, tareas 11 y 12).

Ninguna orden calcula el estadístico, el valor p, el puesto ni el efecto de ninguna celda real:

- `rejilla`: celdas y clubes por liga, medida y ventana (`rejilla.csv`).
- `suelo`: por medida y ventana, las celdas y las que quedan sin contraste por tener menos
  comparables que temporadas; y, en total, m, el valor p mínimo con n conjuntos, si una celda
  aislada puede destacarse y cuántas tendrían que estar a la vez en ese mínimo (`suelo.csv`).
- `decide`: si decide el valor p por clubes en cada celda, por la correlación intraclase de sus
  comparables, sin el club (precisión 13). Con códigos y fuera de git, `datos/barrido/decide.parquet`;
  en git, solo sus recuentos por medida y ventana (`decide.csv`).
- `calibracion`: la calibración y el nivel, con conjuntos simulados sin ningún efecto
  (`calibracion.csv` y `nivel.csv`); dice cuánto tardó.
- `potencia`: el efecto detectable por medida, ventana, liga y sentido (`potencia.csv`).

Las opciones candidatas de la Desviación 8 se calibran con `--n`, `--puesto-en-una` y
`--sin-icc-en-una`, y `--sufijo` separa sus tablas de las del protocolo.

Uso:
    python barrido/009-barrido/comprobaciones.py --solo rejilla|suelo|decide|calibracion|potencia
"""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Sequence
from pathlib import Path

import calibracion
import ejecucion
import pandas as pd
import potencia
import rejilla
from ejecucion import CARPETA, DECIDE, PRINCIPAL, Datos
from metodo import Opciones, Q, a_la_vez, con_opciones

from arbitraje import agregados, placebos
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS

SOLOS = ("rejilla", "suelo", "decide", "calibracion", "potencia")
COLUMNAS_SUELO = ("medida", "ventana", "celdas", "sin_contraste", "m", "n", "aislada_posible", "a_la_vez")


def _tablas(datos: Datos) -> dict[str, pd.DataFrame]:
    return {m: placebos.por_club_temporada(datos.saldos[(m, PRINCIPAL)]) for m in datos.medidas}


def _sin_contraste(rejilla_: pd.DataFrame, tablas, dominios) -> list[bool]:
    """Si cada celda tiene menos comparables que temporadas. Solo cuenta comparables."""
    salida = []
    for celda in rejilla_.itertuples(index=False):
        try:
            placebos.comparables(tablas[celda.medida], dominios, celda.equipo, range(celda.desde, celda.hasta + 1))
            salida.append(False)
        except placebos.SinComparables:
            salida.append(True)
    return salida


def tabla_suelo(datos: Datos, n: int) -> pd.DataFrame:
    rejilla_ = ejecucion.la_rejilla(datos)
    rejilla_ = rejilla_.assign(sin_contraste=_sin_contraste(rejilla_, _tablas(datos), datos.dominios))
    filas = [
        (medida, int(ventana), len(suyas), int(suyas["sin_contraste"].sum()), None, None, None, None)
        for (medida, ventana), suyas in rejilla_.groupby(["medida", "ventana"], sort=False)
    ]
    m = int((~rejilla_["sin_contraste"]).sum())
    minimo = 1 / (n + 1)
    filas.append(("total", "total", len(rejilla_), int(rejilla_["sin_contraste"].sum()), m, n,
                  bool(m and minimo < Q / m), a_la_vez(m, minimo) if m else None))  # fmt: skip
    return pd.DataFrame(filas, columns=list(COLUMNAS_SUELO))


def _decide(datos: Datos) -> pd.DataFrame:
    if datos.decide is None:
        raise FileNotFoundError(f"falta {DECIDE.as_posix()}: antes, --solo decide")
    return datos.decide


def _escribir(raiz: Path, nombre: str, tabla: pd.DataFrame, inicio: float) -> None:
    agregados.escribir(tabla, raiz / CARPETA / nombre)
    agregados.decir(f"escrito {nombre} en {time.perf_counter() - inicio:.1f} s")


def ejecutar(raiz: Path, solo: str, *, opciones: Opciones, n_sim: int | None, max_celdas: int,
             medidas: Sequence[str], sufijo: str = "") -> None:  # fmt: skip
    inicio = time.perf_counter()
    datos = ejecucion.cargar(raiz, medidas=medidas, parte_ii=False)
    rejilla_ = ejecucion.la_rejilla(datos)
    if solo == "rejilla":
        _escribir(raiz, "rejilla.csv", rejilla.recuentos(rejilla_), inicio)
    elif solo == "suelo":
        _escribir(raiz, f"suelo{sufijo}.csv", tabla_suelo(datos, opciones.n), inicio)
    elif solo == "decide":
        decide = calibracion.decidir(rejilla_, _tablas(datos), datos.dominios, avisar=agregados.decir)
        (raiz / DECIDE).parent.mkdir(parents=True, exist_ok=True)
        decide.to_parquet(raiz / DECIDE, index=False)
        _escribir(raiz, "decide.csv", calibracion.recuentos_decide(decide), inicio)
    elif solo == "calibracion":
        simuladores = {
            m: calibracion.Simulador(datos.saldos[(m, PRINCIPAL)], m, *calibracion.familia_de(datos.modelo, m))
            for m in datos.medidas
        }  # fmt: skip
        preparadas = calibracion.preparar(rejilla_, simuladores, datos.dominios, _decide(datos), opciones)
        p = calibracion.calibrar(preparadas, simuladores, n_sim or calibracion.N_SIM, opciones=opciones,
                                 avisar=agregados.decir)  # fmt: skip
        tabla_calibracion, tabla_nivel = calibracion.resumir(preparadas, p)
        _escribir(raiz, f"calibracion{sufijo}.csv", con_opciones(tabla_calibracion, opciones), inicio)
        _escribir(raiz, f"nivel{sufijo}.csv", con_opciones(tabla_nivel, opciones), inicio)
    elif solo == "potencia":
        decide = _decide(datos)
        tabla = potencia.potencia_de_la_rejilla(
            rejilla_, {m: datos.saldos[(m, PRINCIPAL)] for m in datos.medidas}, _tablas(datos),
            datos.dominios, decide, {m: calibracion.familia_de(datos.modelo, m) for m in datos.medidas},
            m=int((~decide["sin_contraste"]).sum()), opciones=opciones, n_sim=n_sim or potencia.N_SIM,
            max_celdas=max_celdas, avisar=agregados.decir,
        )  # fmt: skip
        _escribir(raiz, f"potencia{sufijo}.csv", con_opciones(tabla, opciones), inicio)


def main(argv: list[str] | None = None, raiz: Path = RAIZ) -> int:
    analizador = argparse.ArgumentParser(description="Agregados de la parte II del barrido")
    analizador.add_argument("--solo", choices=SOLOS, required=True)
    analizador.add_argument("--n", type=int, default=Opciones().n, help="conjuntos por celda")
    analizador.add_argument("--n-sim", type=int, default=None, help="conjuntos simulados")
    analizador.add_argument("--max-celdas", type=int, default=potencia.MAX_CELDAS)
    analizador.add_argument("--medidas", nargs="+", default=list(MEDIDAS), choices=list(MEDIDAS))
    analizador.add_argument("--puesto-en-una", action="store_true", help="opción (iii) de la Desviación 8")
    analizador.add_argument("--sin-icc-en-una", action="store_true", help="opción (iv) de la Desviación 8")
    analizador.add_argument("--sufijo", default="", help="para las tablas de una opción candidata")
    a = analizador.parse_args(argv)
    opciones = Opciones(n=a.n, puesto_en_una=a.puesto_en_una, sin_icc_en_una=a.sin_icc_en_una)
    try:
        ejecutar(raiz, a.solo, opciones=opciones, n_sim=a.n_sim, max_celdas=a.max_celdas, medidas=a.medidas,
                 sufijo=a.sufijo)  # fmt: skip
    except Exception as error:  # noqa: BLE001 - el mensaje podría llevar un código: solo el nombre
        print(type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
