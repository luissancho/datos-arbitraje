"""Comprobaciones de la parte II, sobre los datos reales y a ciegas (plan 5, tareas 12 y 13).

Cobertura, identidades, equilibrio de la asignación, nivel, potencia y suelo. Ningún paso usa la
anomalía observada: se pone a cero antes de nada, y lo que se calcula sale de la estructura de
los partidos (quién dirige a quién y cuándo), de lo que espera el modelo y de simulaciones. Todo
se escribe por la guardia de `arbitraje.agregados`: por liga, temporada, medida y tramo.

Uso:
    python exploratorio/008-arbitros/comprobaciones.py
    python exploratorio/008-arbitros/comprobaciones.py --solo nivel
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Mapping
from pathlib import Path

import identidad
import lectura
import metodo
import nivel
import pandas as pd
from ejecucion import CARPETA, Datos, _de_la_liga, _familia, cargar
from metodo import MEDIDAS, MIN_COLECTIVO, MIN_INDIVIDUAL, Q, SinParejas
from seudonimos import TABLAS

from arbitraje import agregados
from arbitraje.esquema import LIGAS
from arbitraje.manifiesto import RAIZ

SALIDAS = (
    "cobertura", "por_tamano", "candidatos", "equilibrio", "nivel", "potencia", "suelo", "guardia",
)
COLUMNAS = lectura.COLUMNAS_PARTE_II
SENTIDOS = ("mas", "menos", "contra")


def _sin_anomalia(filas: pd.DataFrame) -> pd.DataFrame:
    """Las filas sin la anomalía observada: nada de aquí puede depender de ella."""
    return filas.assign(anomalia=0.0)


def _filas(datos: Datos) -> dict[tuple[str, str], pd.DataFrame]:
    return {
        (liga, medida): _sin_anomalia(_de_la_liga(datos, medida, "principal", liga))
        for medida in MEDIDAS for liga in LIGAS
    }


def suelo(filas: dict[tuple[str, str], pd.DataFrame], n: int = metodo.N_INDIVIDUAL) -> pd.DataFrame:
    """Por medida y en total: pruebas de la familia individual, si cabe una pareja aislada y
    cuántas tendrían que quedar a la vez en el valor p mínimo."""
    salida = []
    for medida in MEDIDAS:
        m = sum(len(metodo.parejas(f, MIN_INDIVIDUAL)) for (_, de), f in filas.items() if de == medida)
        salida.append({"medida": medida, "parejas_10": m, "m": m})
    total = sum(f["m"] for f in salida)
    salida.append({"medida": "total", "parejas_10": total, "m": total})
    tabla = pd.DataFrame(salida)
    tabla["n"] = n
    tabla["aislada_posible"] = [nivel.aislada_posible(m, n) if m else True for m in tabla["m"]]
    tabla["en_el_suelo"] = [nivel.en_el_suelo(m, n) if m else 0 for m in tabla["m"]]
    return tabla[COLUMNAS["suelo"]]


def _textos_fijos() -> list[str]:
    """Todo texto que la ejecución única pone en una salida y no sale de los datos: frases y
    cabeceras de la lectura, nombres de liga y de medida, columnas y seudónimos posibles."""
    textos: list[str] = []

    def reunir(valor) -> None:
        if isinstance(valor, str):
            textos.append(valor)
        elif isinstance(valor, Mapping):
            for v in valor.values():
                reunir(v)
        elif isinstance(valor, list | tuple):
            for v in valor:
                reunir(v)

    for nombre in dir(lectura):
        if nombre.isupper():
            reunir(getattr(lectura, nombre))
    reunir([*LIGAS.values(), *LIGAS, *MEDIDAS])
    reunir([list(columnas) for columnas in TABLAS.values()])
    reunir([f"{liga}-{i:02d}" for liga in LIGAS for i in range(1, 100)])
    return textos


def guardia(prohibidos: frozenset[str], equipos: pd.DataFrame) -> pd.DataFrame:
    """Cuántas claves o nombres de árbitro (`prohibidos`) chocarían con un texto que la
    ejecución única escribe sin que lleve identidad (un nombre de equipo, una frase fijada, un
    nombre de liga, una columna o un seudónimo), o solo tienen cifras y signos y chocarían con
    un número. Solo el recuento: con alguno, la guardia detendría la ejecución tras la etiqueta."""
    juntos = "\n".join([*_textos_fijos(), *equipos["nombre"].dropna().astype(str)])
    choques = sum(1 for p in prohibidos if p in juntos or not any(c.isalpha() for c in p))
    return pd.DataFrame({"prohibidos": [len(prohibidos)], "choques": [choques]})


def _contrastes(filas) -> int:
    """Cuántos colectivos tienen valor p: ligas y medidas con alguna pareja de 5 partidos."""
    return sum(1 for f in filas.values() if len(f) and len(metodo.parejas(f, MIN_COLECTIVO)))


def comprobar(
    datos: Datos,
    *,
    solo: str | None = None,
    n: int = metodo.N,
    n_sim: int = nivel.N_SIM,
    n_perm: int = nivel.N_PERM,
    avisar: Callable[[str], None] | None = None,
) -> dict[str, pd.DataFrame]:
    """Las tablas de la parte II (o solo la de `solo`)."""
    avisar = avisar or (lambda _: None)
    quiero = (lambda nombre: solo in (None, nombre))
    filas = _filas(datos)
    salida: dict[str, pd.DataFrame] = {}
    principales = {m: datos.saldos[(m, "principal")] for m in MEDIDAS}
    if quiero("cobertura"):
        salida["cobertura"] = identidad.cobertura(principales, datos.fusiones)
    if quiero("por_tamano"):
        por_medida = {m: pd.concat([filas[(liga, m)] for liga in LIGAS]) for m in MEDIDAS}
        salida["por_tamano"] = identidad.por_tamano(por_medida)
    if quiero("guardia"):
        salida["guardia"] = guardia(datos.prohibidos, datos.equipos)
    if quiero("candidatos"):
        salida["candidatos"] = identidad.recuento_de_candidatos(datos.partidos)
    tabla_suelo = suelo(filas)
    if quiero("suelo"):
        salida["suelo"] = tabla_suelo
    m = int(tabla_suelo.loc[tabla_suelo["medida"] == "total", "m"].iloc[0])
    umbral = Q / max(1, _contrastes(filas))
    equilibrio, de_nivel, potencia = [], [], []
    for medida in MEDIDAS:
        familia, alfa = _familia(datos.modelo, medida)
        for liga in LIGAS:
            suyas = filas[(liga, medida)]
            if suyas.empty:
                continue
            if quiero("equilibrio"):
                try:
                    r = nivel.equilibrio(suyas, medida, n=n)
                    equilibrio.append({"liga": liga, "medida": medida, "partidos": r["partidos"],
                                       "parejas": r["parejas"], "efecto": r["efecto"], "p": r["p"]})
                except SinParejas:
                    pass
            if not (quiero("nivel") or quiero("potencia")):
                continue
            try:
                motor = nivel.Motor(suyas, n_perm)
            except SinParejas:
                continue
            if quiero("nivel"):
                tasa = nivel.tasa_colectivo(suyas, medida, familia, alfa, n_sim=n_sim, motor=motor)
                de_nivel.append({"liga": liga, "medida": medida, "alcance": "colectivo", "tramo": "",
                                 "parejas": len(metodo.parejas(suyas, MIN_COLECTIVO)),
                                 "tasa": tasa, "alguna_destacada": None})
                tramos = nivel.tasas_individual(suyas, medida, familia, alfa, m=m, n_sim=n_sim,
                                                motor=motor)
                for t in tramos.itertuples(index=False):
                    de_nivel.append({"liga": liga, "medida": medida, "alcance": "individual",
                                     "tramo": t.tramo, "parejas": t.parejas, "tasa": t.tasa,
                                     "alguna_destacada": t.alguna_destacada})
            if quiero("potencia"):
                for escenario in ("una", "diez_por_ciento"):
                    al_50, al_80 = nivel.detectable_colectivo(
                        suyas, medida, familia, alfa, escenario=escenario, umbral=umbral,
                        n_sim=n_sim, motor=motor,
                    )
                    potencia.append({"alcance": "colectivo", "liga": liga, "medida": medida,
                                     "escenario": escenario, "sentido": "", "al_50": al_50,
                                     "al_80": al_80})
                for tramo, _, _ in nivel.TRAMOS:
                    for sentido in SENTIDOS:
                        al_50, al_80 = nivel.detectable_individual(
                            suyas, medida, familia, alfa, tramo=tramo, sentido=sentido, m=m,
                            n_sim=n_sim,
                        )
                        potencia.append({"alcance": "individual", "liga": liga, "medida": medida,
                                         "escenario": tramo, "sentido": sentido, "al_50": al_50,
                                         "al_80": al_80})
            avisar(f"{liga} {medida}: hecho")
    for nombre, filas_de in (("equilibrio", equilibrio), ("nivel", de_nivel), ("potencia", potencia)):
        if quiero(nombre):
            salida[nombre] = pd.DataFrame(filas_de, columns=COLUMNAS[nombre])
    return {nombre: agregados.exigir_agregado(tabla) for nombre, tabla in salida.items()}


def main(argv: list[str] | None = None, raiz: Path = RAIZ) -> int:
    analizador = argparse.ArgumentParser(description="Comprobaciones a ciegas del análisis de árbitros")
    analizador.add_argument("--solo", choices=SALIDAS)
    argumentos = analizador.parse_args(argv)
    datos = cargar(raiz, parte_ii=False)
    tablas = comprobar(datos, solo=argumentos.solo, avisar=agregados.decir)
    for nombre, tabla in tablas.items():
        agregados.escribir(tabla, raiz / CARPETA / f"{nombre}.csv")
        agregados.decir(f"{nombre}.csv: {len(tabla)} filas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
