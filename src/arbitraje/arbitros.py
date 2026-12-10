"""Identidad de los árbitros: equivalencias entre el nombre de cada fuente y una clave.

Los nombres de dos fuentes se casan por los partidos que dirigieron: mismo partido,
mismo árbitro. Nunca por el parecido del nombre.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from datetime import date

import pandas as pd

from arbitraje.equipos import COLUMNAS, UMBRAL_VOTOS, VOTOS_MINIMOS, cargar_equivalencias
from arbitraje.esquema import LIGAS
from arbitraje.manifiesto import RAIZ
from arbitraje.mecanismo import CORTE

INTERMEDIO = RAIZ / "datos" / "intermedio"
FUENTES = ("transfermarkt_datasets", "sportmonks", "football_data")
COLUMNAS_VOTOS = ["nombre", "clave", "votos", "partidos"]
MEDICION_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "arbitros_entre_fuentes.csv"
ARBITROS = RAIZ / "datos" / "equivalencias" / "arbitros.csv"
# Lo decidido a mano con Luis: nombres repartidos entre dos árbitros o con muy pocos partidos.
DECISIONES = RAIZ / "datos" / "equivalencias" / "arbitros_a_mano.csv"
COLUMNAS_DECISIONES = ["liga", "fuente", "nombre", "clave", "motivo"]
# Árbitros nuevos con muy pocos partidos, para que Luis los mire: con nombre y fuera de git.
ESCASOS = RAIZ / ".superpowers" / "arbitros_escasos.csv"
COLUMNAS_ESCASOS = ["clave", "primer_partido", "partidos"]
# Primera temporada en que el árbitro de una liga entra en la tabla. En la Premier, antes de
# 2009/10 solo lo da football-data.co.uk, que escribe a un mismo árbitro de varias formas, y no
# hay segunda fuente con la que casarlas. Decisión de Luis del 9 de diciembre de 2026.
INICIO_ARBITRO = {"EN1": 2009}
# Fuente principal del árbitro de campo en cada liga, según la sección 4 del protocolo.
PRINCIPAL = {
    "ES1": "transfermarkt_datasets",
    "EN1": "football_data",
    "DE1": "sportmonks",
    "IT1": "sportmonks",
    "FR1": "sportmonks",
}


def casar_por_partidos(de_la_fuente: pd.DataFrame, de_referencia: pd.DataFrame) -> pd.DataFrame:
    """Votos de cada nombre de árbitro de una fuente por cada clave de la referencia.

    Las dos tablas traen `id_partido` y `arbitro`: la de la fuente con nombres y la de
    referencia con claves. Un partido vota si trae árbitro en las dos. `partidos` es cuántos
    dirigió ese nombre en la fuente; `votos`, cuántos de ellos llevan esa clave en la referencia.
    """
    suyos = de_la_fuente.dropna(subset=["arbitro"])
    dirigidos = suyos.groupby("arbitro")["id_partido"].count()
    juntos = suyos.merge(de_referencia.dropna(subset=["arbitro"]), on="id_partido", suffixes=("", "_ref"))
    cuenta = juntos.groupby(["arbitro", "arbitro_ref"]).size()
    filas = [(nombre, clave, int(n), int(dirigidos[nombre])) for (nombre, clave), n in cuenta.items()]
    filas.sort(key=lambda fila: (fila[0], -fila[2], fila[1]))
    return pd.DataFrame(filas, columns=COLUMNAS_VOTOS)


def situaciones(votos: pd.DataFrame) -> pd.DataFrame:
    """Para cada nombre, su clave más votada y si el voto es seguro, escaso o repartido.

    Seguro: la clave reúne el 90 % de los votos del nombre, con 10 o más. Escaso: los reúne,
    con menos de 10. Repartido: no los reúne.
    """
    filas = []
    for nombre, grupo in votos.groupby("nombre", sort=True):
        primera = grupo.sort_values(["votos", "clave"], ascending=[False, True]).iloc[0]
        parte = primera["votos"] / grupo["votos"].sum()
        if parte < UMBRAL_VOTOS:
            situacion = "repartido"
        elif primera["votos"] < VOTOS_MINIMOS:
            situacion = "escaso"
        else:
            situacion = "seguro"
        filas.append(
            (nombre, primera["clave"], int(primera["votos"]), int(primera["partidos"]), situacion,
             int(grupo["votos"].sum()))
        )
    return pd.DataFrame(filas, columns=[*COLUMNAS_VOTOS, "situacion", "partidos_con_voto"])


def clave_nueva(nombre: str, liga: str) -> str:
    """Clave de un árbitro a partir de su nombre: sin acentos ni signos, con el país de la liga."""
    sin_acentos = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode("ascii")
    return f"{liga[:2]}-" + re.sub(r"[^a-z0-9]+", "-", sin_acentos.lower()).strip("-")


COLUMNAS_NUEVAS = ["clave", "liga", "fuente", "nombre", "motivo"]
COLUMNAS_DUDAS = ["liga", "fuente", "nombre", "candidata", "votos", "partidos", "motivo", "detalle"]


class DecisionInvalida(Exception):
    """Una decisión a mano no encaja con los datos o con la tabla."""


def proponer(
    tablas: dict[str, pd.DataFrame], liga: str, tabla: pd.DataFrame, decisiones=()
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filas nuevas para la tabla de árbitros de una liga, y los nombres que hay que decidir a mano.

    `tablas` da, por fuente y en orden de preferencia, `id_partido` y `arbitro` con el nombre de
    esa fuente. `tabla` es la de equivalencias que ya existe. Cada fuente se casa con las claves
    de las anteriores por los partidos que comparten:

    - seguro: la clave reúne el 90 % de los votos del nombre, con 10 o más;
    - escaso y unánime: menos de 10 votos, todos para la misma clave, y en los partidos de esa
      clave la fuente no usa ningún nombre que no sea ya suyo;
    - sin ningún partido en común: clave nueva, sacada del nombre, si no está ya usada.

    Lo demás queda por decidir: nunca se casa por el parecido del nombre.

    `decisiones` trae lo ya decidido a mano, como (liga, fuente, nombre, clave). Ese nombre no
    vota: recibe la clave que se decidió, que tiene que existir ya o salir de su propio nombre.
    """
    de_la_liga = tabla[tabla["liga"] == liga]
    claves = {(f.fuente, f.nombre): f.clave for f in de_la_liga.itertuples(index=False)}
    usadas = set(de_la_liga["clave"])
    nuevas: list[tuple] = []
    dudas: list[tuple] = []
    referencias: list[pd.DataFrame] = []

    def anotar(fuente: str, nombre: str, clave: str, motivo: str) -> None:
        claves[(fuente, nombre)] = clave
        usadas.add(clave)
        nuevas.append((clave, liga, fuente, nombre, motivo))

    de_esta_liga = [d for d in decisiones if d[0] == liga]
    for _liga, fuente, nombre, _clave in de_esta_liga:
        if fuente not in tablas:
            raise DecisionInvalida(f"{liga}: la fuente {fuente} no entra en la tabla ({nombre})")

    for fuente, suya in tablas.items():
        suya = suya.dropna(subset=["arbitro"])
        dirigidos = suya.groupby("arbitro")["id_partido"].count()
        a_mano = {}
        for _liga, suya_fuente, nombre, clave in de_esta_liga:
            if suya_fuente != fuente:
                continue
            if nombre not in dirigidos.index:
                raise DecisionInvalida(f"{liga} {fuente}: {nombre} no aparece en los datos")
            if (fuente, nombre) in claves:
                if claves[(fuente, nombre)] != clave:
                    raise DecisionInvalida(f"{liga} {fuente}: {nombre} ya tiene la clave {claves[(fuente, nombre)]}")
                continue
            a_mano[nombre] = clave
        for nombre in [n for n, clave in a_mano.items() if clave in usadas]:
            anotar(fuente, nombre, a_mano.pop(nombre), "a mano")
        suyos_con_clave = {n for (f, n) in claves if f == fuente}
        sin_clave = suya[~suya["arbitro"].isin(suyos_con_clave | set(a_mano))]
        referencia = (
            pd.concat(referencias, ignore_index=True).drop_duplicates()
            if referencias
            else pd.DataFrame(columns=["id_partido", "arbitro"])
        )
        votos = casar_por_partidos(sin_clave, referencia)
        reparto = {
            nombre: "; ".join(f"{f.clave}: {f.votos}" for f in grupo.itertuples(index=False))
            for nombre, grupo in votos.groupby("nombre", sort=False)
        }
        estado = situaciones(votos)
        for f in estado[estado["situacion"] == "seguro"].itertuples(index=False):
            anotar(fuente, f.nombre, f.clave, "seguro")
        juntos = suya.merge(referencia, on="id_partido", suffixes=("", "_ref"))
        nombres_de = juntos.groupby("arbitro_ref")["arbitro"].agg(set).to_dict()
        for f in estado[estado["situacion"] == "escaso"].itertuples(index=False):
            ajenos = {
                n for n in nombres_de.get(f.clave, set()) if n != f.nombre and claves.get((fuente, n)) != f.clave
            }
            if f.votos == f.partidos_con_voto and not ajenos:
                anotar(fuente, f.nombre, f.clave, "escaso y unánime")
            else:
                detalle = reparto[f.nombre]
                if ajenos:
                    detalle += "; en esos partidos también: " + ", ".join(sorted(ajenos))
                dudas.append((liga, fuente, f.nombre, f.clave, f.votos, f.partidos, "escaso", detalle))
        for f in estado[estado["situacion"] == "repartido"].itertuples(index=False):
            dudas.append((liga, fuente, f.nombre, f.clave, f.votos, f.partidos, "repartido", reparto[f.nombre]))
        con_voto = set(estado["nombre"])
        for nombre in sorted(set(sin_clave["arbitro"]) - con_voto):
            clave = clave_nueva(nombre, liga)
            if clave in usadas:
                dudas.append((liga, fuente, nombre, clave, 0, int(dirigidos[nombre]), "clave ya usada", ""))
            else:
                anotar(fuente, nombre, clave, "nombre nuevo")
        for nombre, clave in a_mano.items():
            if clave not in usadas and clave != clave_nueva(nombre, liga):
                raise DecisionInvalida(f"{liga} {fuente}: la clave {clave} no existe ni sale de {nombre}")
            anotar(fuente, nombre, clave, "a mano")
        con_clave = suya[suya["arbitro"].isin({n for (f, n) in claves if f == fuente})].copy()
        con_clave["arbitro"] = [claves[(fuente, n)] for n in con_clave["arbitro"]]
        referencias.append(con_clave[["id_partido", "arbitro"]])
    return (
        pd.DataFrame(nuevas, columns=COLUMNAS_NUEVAS),
        pd.DataFrame(dudas, columns=COLUMNAS_DUDAS),
    )


def _arbitros_de(fuente: str, liga: str, desde: int = 0) -> pd.DataFrame:
    ruta = INTERMEDIO / fuente / "partidos.parquet"
    partidos = pd.read_parquet(ruta, columns=["id_partido", "liga", "temporada", "arbitro"])
    suyos = (partidos["liga"] == liga) & (partidos["temporada"] >= desde)
    return partidos.loc[suyos, ["id_partido", "arbitro"]]


def fuentes_utiles(tablas: dict[str, pd.DataFrame], principal: str) -> dict[str, pd.DataFrame]:
    """Las fuentes que entran en la tabla de una liga, en el mismo orden.

    Entra la principal y toda la que comparta con otra algún partido con árbitro en las dos:
    una fuente sin ningún partido en común no sirve ni para cotejar.
    """
    con_arbitro = {fuente: set(t.dropna(subset=["arbitro"])["id_partido"]) for fuente, t in tablas.items()}
    utiles = {}
    for fuente, tabla in tablas.items():
        comparte = any(con_arbitro[fuente] & otros for otra, otros in con_arbitro.items() if otra != fuente)
        if fuente == principal or comparte:
            utiles[fuente] = tabla
    return utiles


def escribir_filas(nuevas: pd.DataFrame, salida) -> None:
    """Escribe las filas nuevas con el formato de la tabla de equivalencias."""
    escritor = csv.writer(salida, lineterminator="\n")
    for f in nuevas.itertuples(index=False):
        escritor.writerow([f.clave, f.liga, f.fuente, f.nombre])


def cargar(ruta=ARBITROS) -> pd.DataFrame:
    """La tabla de equivalencias de árbitros, o una vacía si aún no existe."""
    return cargar_equivalencias(ruta) if ruta.exists() else pd.DataFrame(columns=COLUMNAS)


def cargar_decisiones(ruta=DECISIONES) -> list[tuple[str, str, str, str]]:
    """Las decisiones tomadas a mano, como (liga, fuente, nombre, clave)."""
    if not ruta.exists():
        return []
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False, encoding="utf-8")
    if list(tabla.columns) != COLUMNAS_DECISIONES:
        raise DecisionInvalida(f"columnas {list(tabla.columns)}; se esperaban {COLUMNAS_DECISIONES}")
    if (tabla == "").any().any():
        raise DecisionInvalida("hay casillas vacías")
    repetidas = tabla[tabla.duplicated(["liga", "fuente", "nombre"], keep=False)]
    if not repetidas.empty:
        raise DecisionInvalida(f"nombres decididos dos veces: {sorted(set(repetidas['nombre']))}")
    return [(f.liga, f.fuente, f.nombre, f.clave) for f in tabla.itertuples(index=False)]


def _propuestas() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, str]]:
    """Filas nuevas y dudas de las cinco ligas, y qué fuentes no entran en cada una."""
    tabla, decisiones = cargar(), cargar_decisiones()
    nuevas, dudas, fuera = [], [], {}
    for liga in LIGAS:
        todas = {fuente: _arbitros_de(fuente, liga, INICIO_ARBITRO.get(liga, 0)) for fuente in FUENTES}
        tablas = fuentes_utiles(todas, PRINCIPAL[liga])
        suyas, sus_dudas = proponer(tablas, liga, tabla, decisiones)
        nuevas.append(suyas)
        dudas.append(sus_dudas)
        fuera[liga] = ", ".join(f for f in todas if f not in tablas) or "ninguna"
    return pd.concat(nuevas, ignore_index=True), pd.concat(dudas, ignore_index=True), fuera


def _resumir(nuevas: pd.DataFrame, dudas: pd.DataFrame, fuera: dict[str, str]) -> None:
    """Imprime, sin nombres, cuántas filas salen por liga y motivo."""
    for liga in LIGAS:
        motivos = pd.concat(
            [
                nuevas.loc[nuevas["liga"] == liga, "motivo"],
                dudas.loc[dudas["liga"] == liga, "motivo"].map("por decidir, {}".format),
            ]
        ).value_counts()
        resumen = "; ".join(f"{n} {motivo}" for motivo, n in sorted(motivos.items()))
        print(f"RESUMEN {liga}: {resumen or 'nada nuevo'}. Fuentes que no entran: {fuera[liga]}", file=sys.stderr)


def _escribir() -> int:
    """Añade a la tabla de árbitros las filas nuevas, si no queda ningún nombre por decidir."""
    nuevas, dudas, fuera = _propuestas()
    _resumir(nuevas, dudas, fuera)
    if len(dudas):
        print(f"No se escribe nada: quedan {len(dudas)} nombres por decidir.", file=sys.stderr)
        return 1
    ya_hay = ARBITROS.exists()
    with ARBITROS.open("a", encoding="utf-8", newline="") as f:
        if not ya_hay:
            csv.writer(f, lineterminator="\n").writerow(COLUMNAS)
        escribir_filas(nuevas, f)
    print(f"{len(nuevas)} filas nuevas en {ARBITROS.name}; {len(cargar())} en total")
    return 0


def _proponer() -> int:
    """Imprime las filas nuevas de la tabla de árbitros y, aparte, lo que hay que decidir.

    Imprime nombres de árbitro, sin ninguna medida.
    """
    nuevas, dudas, fuera = _propuestas()
    escribir_filas(nuevas, sys.stdout)
    for f in dudas.itertuples(index=False):
        print(
            f"POR DECIDIR {f.liga} {f.fuente}: {f.nombre} -> {f.candidata} "
            f"({f.votos} votos de {f.partidos} partidos; {f.motivo}) [{f.detalle}]",
            file=sys.stderr,
        )
    _resumir(nuevas, dudas, fuera)
    return 0


def medir() -> pd.DataFrame:
    """Por liga y par de fuentes: cómo casan los nombres de una con los de la otra. Sin nombres."""
    filas = []
    for liga in LIGAS:
        tablas = {fuente: _arbitros_de(fuente, liga) for fuente in FUENTES}
        for fuente, suya in tablas.items():
            nombres = suya["arbitro"].dropna().nunique()
            for referencia, otra in tablas.items():
                if referencia == fuente:
                    continue
                cuenta = situaciones(casar_por_partidos(suya, otra))["situacion"].value_counts()
                con_voto = int(cuenta.sum())
                filas.append(
                    {
                        "liga": liga,
                        "fuente": fuente,
                        "referencia": referencia,
                        "nombres": int(nombres),
                        "seguros": int(cuenta.get("seguro", 0)),
                        "escasos": int(cuenta.get("escaso", 0)),
                        "repartidos": int(cuenta.get("repartido", 0)),
                        "sin_voto": int(nombres) - con_voto,
                    }
                )
    return pd.DataFrame(filas)


def _medir() -> int:
    tabla = medir()
    tabla.to_csv(MEDICION_CSV, index=False, lineterminator="\n")
    print(tabla.to_string(index=False))
    return 0


def escasos(partidos: pd.DataFrame, liga: str = "ES1", corte: date = CORTE, menos_de: int = 5) -> pd.DataFrame:
    """Árbitros nuevos de una liga con muy pocos partidos: su clave, su primer partido y cuántos.

    Nuevo es el de la hipótesis C: su primer partido jugado de la liga en los datos es del corte o
    posterior. Uno con muy pocos partidos puede ser otro árbitro con el nombre escrito distinto.
    No lleva ninguna medida.
    """
    suyos = partidos[(partidos["liga"] == liga) & (partidos["estado"] == "jugado") & partidos["arbitro"].notna()]
    fechas = pd.to_datetime(suyos["fecha"])
    por_arbitro = fechas.groupby(suyos["arbitro"]).agg(primer_partido="min", partidos="size")
    pocos = por_arbitro[(por_arbitro["primer_partido"] >= pd.Timestamp(corte)) & (por_arbitro["partidos"] < menos_de)]
    tabla = pocos.rename_axis("clave").reset_index().sort_values("clave", ignore_index=True)
    tabla["primer_partido"] = tabla["primer_partido"].dt.strftime("%Y-%m-%d")
    return tabla[COLUMNAS_ESCASOS]


def _escasos() -> int:
    """Escribe fuera de git los árbitros nuevos con muy pocos partidos y dice solo cuántos son."""
    columnas = ["liga", "fecha", "estado", "arbitro"]
    tabla = escasos(pd.read_parquet(INTERMEDIO / "consolidado" / "partidos.parquet", columns=columnas))
    ESCASOS.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(ESCASOS, index=False, lineterminator="\n")
    print(f"{len(tabla)} árbitros nuevos de La Liga con menos de 5 partidos; la lista, sin ninguna medida, en {ESCASOS.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Equivalencias de árbitros")
    ordenes = {"medir": _medir, "proponer": _proponer, "escribir": _escribir, "escasos": _escasos}
    analizador.add_argument("orden", choices=tuple(ordenes))
    return ordenes[analizador.parse_args(argv).orden]()


if __name__ == "__main__":
    raise SystemExit(main())
