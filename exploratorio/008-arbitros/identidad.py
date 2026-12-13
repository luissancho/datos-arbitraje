"""Cobertura e identidades de los árbitros, a ciegas (plan 5, precisiones 1 y 16).

Las tablas que van a git son agregados por liga, temporada y medida: pasan por la guardia de
`arbitraje.agregados`. La única salida con claves es la lista de candidatos a duplicado de la
orden `lista`, que se escribe fuera de git para que Luis la mire; el terminal solo dice cuántas
filas tiene. Ninguna clave se casa por el nombre: el parecido solo sirve para mirar. La orden
`fusiones` pasa a `fusiones.csv`, con códigos, las parejas que Luis marca en esa lista como un
mismo árbitro, y dice solo cuántas hay por liga.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from collections.abc import Mapping
from datetime import timedelta
from itertools import combinations
from pathlib import Path

import metodo
import pandas as pd

from arbitraje import ciego
from arbitraje.agregados import exigir_agregado
from arbitraje.esquema import LIGAS
from arbitraje.manifiesto import RAIZ

INTERMEDIO = RAIZ / "datos" / "intermedio"
EQUIVALENCIAS = RAIZ / "datos" / "equivalencias" / "arbitros.csv"
CANDIDATOS = RAIZ / ".superpowers" / "arbitros_candidatos.csv"
COLUMNAS_LISTA = [
    "liga", "clave_1", "nombre_1", "clave_2", "nombre_2", "parecido", "motivo", "primer_partido",
    "ultimo_partido", "partidos", "parecidos",
]
MARCA = "une_a"
SI = frozenset({"sí", "si", "s", "x"})
FUSIONES = Path(__file__).resolve().parent / "fusiones.csv"
MINIMO = 20
CONTACTO = timedelta(days=365)
TRAMOS = (5, 10, 15, 25)


def cobertura(
    saldos_por_medida: Mapping[str, pd.DataFrame], fusiones: Mapping[tuple[str, str], str]
) -> pd.DataFrame:
    """Por liga, temporada y medida: partidos, cuántos con árbitro y sin él, y cuántos árbitros.

    Parte de las tablas de saldos enteras, con todas las ligas. En la Premier League solo
    cuentan las temporadas desde 2009/10 (precisión 1).
    """
    filas = []
    for medida, saldos in saldos_por_medida.items():
        for liga in sorted(saldos["liga"].unique()):
            entran, _ = metodo.de_la_liga(saldos, liga, fusiones)
            suyas = saldos[(saldos["liga"] == liga)]
            suyas = suyas[suyas["temporada"] >= metodo.INICIO.get(liga, 0)]
            for temporada, de_la_temporada in suyas.groupby("temporada", sort=True):
                con = entran[entran["temporada"] == temporada]
                partidos = de_la_temporada["id_partido"].nunique()
                con_arbitro = con["id_partido"].nunique()
                filas.append({
                    "liga": liga, "temporada": int(temporada), "medida": medida,
                    "partidos": partidos, "con_arbitro": con_arbitro,
                    "sin_arbitro": partidos - con_arbitro, "arbitros": con["arbitro"].nunique(),
                })
    tabla = pd.DataFrame(filas).sort_values(["liga", "temporada", "medida"], ignore_index=True)
    return exigir_agregado(tabla)


def huecos(cobertura: pd.DataFrame, umbral: float = 0.02) -> tuple[tuple[str, int], ...]:
    """Ligas y temporadas en las que, en alguna medida, falta el árbitro en más del 2 % de los
    partidos (plan 5, tarea 12), en el orden de las ligas y por temporada."""
    if cobertura.empty:
        return ()
    fuera = cobertura[cobertura["sin_arbitro"] > umbral * cobertura["partidos"]]
    pares = {(liga, int(temporada)) for liga, temporada in zip(fuera["liga"], fuera["temporada"], strict=True)}
    orden = list(LIGAS)
    return tuple(sorted(pares, key=lambda par: (orden.index(par[0]), par[1])))


def por_tamano(filas_por_medida: Mapping[str, pd.DataFrame]) -> pd.DataFrame:
    """Por liga y medida: parejas con 5, 10, 15 y 25 partidos o más, y las filas (partidos de
    un equipo) que reúnen las de 10 o más."""
    salida = []
    for medida, filas in filas_por_medida.items():
        for liga, de_la_liga in filas.groupby("liga", sort=True):
            tamanos = de_la_liga.groupby(["arbitro", "equipo"]).size()
            fila = {"liga": liga, "medida": medida}
            for minimo in TRAMOS:
                fila[f"parejas_{minimo}"] = int((tamanos >= minimo).sum())
            fila["partidos_en_parejas_10"] = int(tamanos[tamanos >= 10].sum())
            salida.append(fila)
    return exigir_agregado(pd.DataFrame(salida))


def _jugados(partidos: pd.DataFrame, liga: str) -> pd.DataFrame:
    suyos = partidos[
        (partidos["liga"] == liga)
        & (partidos["estado"] == "jugado")
        & partidos["arbitro"].notna()
        & (partidos["temporada"] >= metodo.INICIO.get(liga, 0))
    ]
    return suyos.assign(fecha=pd.to_datetime(suyos["fecha"]))


def _carreras(suyos: pd.DataFrame) -> pd.DataFrame:
    """Primer y último partido, cuántos y las semanas naturales de cada árbitro."""
    semana = suyos["fecha"].dt.isocalendar()
    suyos = suyos.assign(semana=list(zip(semana["year"], semana["week"], strict=True)))
    return suyos.groupby("arbitro").agg(
        primero=("fecha", "min"), ultimo=("fecha", "max"), partidos=("fecha", "size"),
        semanas=("semana", lambda s: frozenset(s)),
    ).sort_index()


def candidatos(partidos: pd.DataFrame, liga: str, minimo: int = MINIMO) -> pd.DataFrame:
    """Candidatos a ser un mismo árbitro con dos claves (precisión 16), con códigos o claves.

    Dos claves que nunca dirigen la misma semana natural y cuyas carreras se solapan o se tocan
    (la que empieza después lo hace menos de un año tras acabar la otra), y las claves con menos
    de `minimo` partidos jugados, con `arbitro_2` vacío.
    """
    carreras = _carreras(_jugados(partidos, liga))
    filas = []
    for uno, otro in combinations(carreras.index, 2):
        a, b = carreras.loc[uno], carreras.loc[otro]
        hueco = max(a["primero"], b["primero"]) - min(a["ultimo"], b["ultimo"])
        if hueco < CONTACTO and not (a["semanas"] & b["semanas"]):
            filas.append((uno, otro, "semanas_disjuntas"))
    for arbitro, carrera in carreras.iterrows():
        if carrera["partidos"] < minimo:
            filas.append((arbitro, "", "pocos_partidos"))
    return pd.DataFrame(filas, columns=["arbitro_1", "arbitro_2", "motivo"])


def recuento_de_candidatos(partidos: pd.DataFrame, minimo: int = MINIMO) -> pd.DataFrame:
    """Por liga, cuántos candidatos hay de cada clase. Sin códigos."""
    filas = []
    for liga in sorted(partidos["liga"].dropna().unique()):
        motivos = candidatos(partidos, liga, minimo)["motivo"]
        filas.append({
            "liga": liga,
            "pocos_partidos": int((motivos == "pocos_partidos").sum()),
            "semanas_disjuntas": int((motivos == "semanas_disjuntas").sum()),
        })
    return exigir_agregado(pd.DataFrame(filas, columns=["liga", "pocos_partidos", "semanas_disjuntas"]))


def _parecido(uno: str, otro: str) -> float:
    return round(difflib.SequenceMatcher(None, uno, otro).ratio(), 2)


def _parecidos(clave: str, nombres: Mapping[str, str], cuantos: int = 3) -> str:
    """Los nombres de la liga más parecidos al de la clave, de más a menos."""
    propio = nombres.get(clave, clave)
    otros = [(nombre, c) for c, nombre in nombres.items() if c != clave]
    otros.sort(key=lambda par: (-difflib.SequenceMatcher(None, propio, par[0]).ratio(), par[1]))
    return "; ".join(nombre for nombre, _ in otros[:cuantos])


def lista(partidos: pd.DataFrame, equivalencias: pd.DataFrame) -> pd.DataFrame:
    """La lista para Luis, con claves, nombres, fechas y los nombres más parecidos de su liga.

    En cada liga van primero las parejas de claves con los nombres más parecidos (`parecido`, de
    0 a 1; con una sola clave, el del nombre más parecido de la liga). Solo ordena: ninguna clave
    se casa por el nombre (precisión 16).
    """
    filas = []
    for liga in sorted(partidos["liga"].dropna().unique()):
        carreras = _carreras(_jugados(partidos, liga))
        suyas = equivalencias[equivalencias["liga"] == liga].sort_values(["clave", "fuente"])
        nombres = suyas.drop_duplicates("clave").set_index("clave")["nombre"].to_dict()
        for fila in candidatos(partidos, liga).itertuples(index=False):
            claves = [c for c in (fila.arbitro_1, fila.arbitro_2) if c]
            nombre_1 = nombres.get(fila.arbitro_1, fila.arbitro_1)
            nombre_2 = nombres.get(fila.arbitro_2, fila.arbitro_2) if fila.arbitro_2 else ""
            otros = [n for c, n in nombres.items() if c != fila.arbitro_1]
            parecido = (_parecido(nombre_1, nombre_2) if nombre_2
                        else max((_parecido(nombre_1, n) for n in otros), default=0.0))
            filas.append({
                "liga": liga, "clave_1": fila.arbitro_1, "nombre_1": nombre_1,
                "clave_2": fila.arbitro_2, "nombre_2": nombre_2, "parecido": parecido,
                "motivo": fila.motivo,
                "primer_partido": " / ".join(
                    carreras.loc[c, "primero"].strftime("%Y-%m-%d") for c in claves),
                "ultimo_partido": " / ".join(
                    carreras.loc[c, "ultimo"].strftime("%Y-%m-%d") for c in claves),
                "partidos": " / ".join(str(carreras.loc[c, "partidos"]) for c in claves),
                "parecidos": _parecidos(fila.arbitro_1, nombres),
            })
    tabla = pd.DataFrame(filas, columns=COLUMNAS_LISTA)
    orden = tabla["liga"].map({liga: i for i, liga in enumerate(LIGAS)})
    return (tabla.assign(_orden=orden)
            .sort_values(["_orden", "parecido", "clave_1", "clave_2"], ascending=[True, False, True, True],
                         kind="stable", ignore_index=True)
            .drop(columns="_orden"))


class MarcaInvalida(ValueError):
    """Una marca de Luis que no se entiende. El mensaje da la línea, nunca claves ni nombres."""


def _normal(texto: str) -> str:
    return " ".join(str(texto).split()).casefold()


def _destino(valor: str, liga: str, equivalencias: pd.DataFrame, linea: int) -> str:
    """La clave que Luis escribe, o la del nombre que escribe, en su liga."""
    suyas = equivalencias[equivalencias["liga"] == liga]
    if valor.strip() in set(suyas["clave"]):
        return valor.strip()
    claves = set(suyas.loc[suyas["nombre"].map(_normal) == _normal(valor), "clave"])
    if len(claves) != 1:
        cuantas = "ningún árbitro" if not claves else "más de una clave"
        raise MarcaInvalida(f"línea {linea}: lo escrito en {MARCA} no da una clave de la liga ({cuantas})")
    return claves.pop()


def fusiones_de_la_lista(marcada: pd.DataFrame, equivalencias: pd.DataFrame, sal: str) -> pd.DataFrame:
    """De la lista que marca Luis a las filas de `fusiones.csv`, con códigos (decisión D3).

    En una pareja de semanas disjuntas, «sí» en `une_a` une la clave de menos partidos a la de
    más (con los mismos, la primera a la segunda). En una clave de pocos partidos, `une_a` lleva
    el nombre, o la clave, del árbitro de su liga con el que es el mismo. Una fila sin marca no une
    nada. Lo que no se entiende, se repite o se encadena detiene, y solo dice la línea.
    """
    filas, origen = [], {}
    for linea, fila in enumerate(marcada.fillna("").astype(str).itertuples(index=False), start=2):
        marca = getattr(fila, MARCA).strip()
        if not marca:
            continue
        if fila.motivo == "semanas_disjuntas":
            if _normal(marca) not in SI:
                raise MarcaInvalida(f"línea {linea}: en una pareja, {MARCA} solo admite «sí»")
            partidos = [int(p) for p in fila.partidos.split("/")]
            uno, otro = fila.clave_1, fila.clave_2
            desde, hacia = (otro, uno) if partidos[1] < partidos[0] else (uno, otro)
        elif fila.motivo == "pocos_partidos":
            desde, hacia = fila.clave_1, _destino(marca, fila.liga, equivalencias, linea)
        else:
            raise MarcaInvalida(f"línea {linea}: motivo desconocido")
        if desde == hacia:
            raise MarcaInvalida(f"línea {linea}: una clave no se une a sí misma")
        if (fila.liga, desde) in origen:
            raise MarcaInvalida(f"línea {linea}: la clave ya se une a otra (línea {origen[(fila.liga, desde)]})")
        origen[(fila.liga, desde)] = linea
        filas.append({
            "liga": fila.liga,
            "codigo": ciego.codigo(desde, "arbitro", sal),
            "codigo_al_que_se_une": ciego.codigo(hacia, "arbitro", sal),
            "motivo": f"mismo árbitro según Luis, puerta 2 del plan 5 ({fila.motivo})",
        })
    tabla = pd.DataFrame(filas, columns=["liga", "codigo", "codigo_al_que_se_une", "motivo"])
    unidas = set(zip(tabla["liga"], tabla["codigo"], strict=True))
    if any((liga, destino) in unidas for liga, destino in zip(tabla["liga"], tabla["codigo_al_que_se_une"],
                                                               strict=True)):
        raise MarcaInvalida("una unión se encadena con otra: une las dos a la misma clave")
    return tabla


def _fusiones() -> int:
    """Pasa las marcas de Luis a `fusiones.csv` y dice solo cuántas uniones hay por liga."""
    marcada = pd.read_csv(CANDIDATOS, dtype=str, keep_default_na=False)
    if MARCA not in marcada.columns:
        print(f"la lista no lleva la columna {MARCA}: ninguna fusión")
        marcada[MARCA] = ""
    equivalencias = pd.read_csv(EQUIVALENCIAS, dtype=str)
    tabla = fusiones_de_la_lista(marcada, equivalencias, ciego.cargar_sal())
    tabla.to_csv(FUSIONES, index=False, lineterminator="\n")
    metodo.cargar_fusiones(FUSIONES)
    por_liga = tabla.groupby("liga").size()
    detalle = ", ".join(f"{liga} {int(n)}" for liga, n in por_liga.items()) or "ninguna"
    print(f"{len(tabla)} fusiones en {FUSIONES.name} ({detalle})")
    return 0


def _lista() -> int:
    """Escribe fuera de git los candidatos a duplicado y dice solo cuántos son."""
    columnas = ["liga", "temporada", "fecha", "estado", "arbitro"]
    partidos = pd.read_parquet(INTERMEDIO / "consolidado" / "partidos.parquet", columns=columnas)
    equivalencias = pd.read_csv(EQUIVALENCIAS, dtype=str)
    tabla = lista(partidos, equivalencias)
    CANDIDATOS.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(CANDIDATOS, index=False, lineterminator="\n")
    print(f"{len(tabla)} filas de candidatos a duplicado; la lista, sin ninguna medida, en {CANDIDATOS.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Identidades de los árbitros, a ciegas")
    analizador.add_argument("orden", choices=("lista", "fusiones"))
    orden = analizador.parse_args(argv).orden
    try:
        return _lista() if orden == "lista" else _fusiones()
    except (MarcaInvalida, metodo.FusionInvalida) as error:  # sus mensajes no llevan claves
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        return 1
    except Exception as error:  # noqa: BLE001 - el mensaje podría llevar una clave: solo el nombre
        print(type(error).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
