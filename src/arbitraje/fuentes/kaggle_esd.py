"""European Soccer Database (Kaggle, Hugo Mathien): partidos de 2008/09 a 2015/16.

Volcado de terceros, aceptado por Luis el 8 de diciembre de 2026. Es un único
fichero SQLite que descarga Luis con su cuenta y se anota a mano en el
manifiesto. Los eventos de cada partido vienen como XML en columnas de texto.
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Iterable

import pandas as pd

from arbitraje.equipos import (
    cargar_equivalencias,
    casar_por_resultados,
    clave_de,
    pendientes,
    propuestas,
)
from arbitraje.esquema import (
    COLUMNAS_PARTIDOS,
    COLUMNAS_RECUENTOS,
    LIGAS,
    TEMPORADA_MAX,
    TEMPORADA_MIN,
    comprobar_calendario,
    equipos_esperados,
    id_partido,
    validar_partidos,
    validar_recuentos,
)
from arbitraje.manifiesto import RAIZ, NoRegistrado, ruta_verificada
from arbitraje.viabilidad import CABECERA_MATRIZ, filas_de_eventos

FUENTE = "kaggle_esd"
INTERMEDIO = RAIZ / "datos" / "intermedio" / FUENTE
# Un club se nombra en la tabla de equivalencias por su identificador en la base, con este prefijo.
PREFIJO = "esd-"
COLUMNAS_EN_BRUTO = (
    "id_fuente", "temporada", "fecha", "id_local", "id_visitante", "goles_local", "goles_visitante",
    "goal", "card",
)  # fmt: skip
TEMPORADAS_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "kaggle_esd_temporadas.csv"
# Códigos de la etiqueta `comment` de los goles. Su significado se deduce de los
# recuentos y está por confirmar con la documentación del conjunto.
GOL_DE_PENALTI = ("p",)
PENALTI_FALLADO = ("npm", "psm")
PENALTI_REPETIDO = ("rp",)
URL = "https://www.kaggle.com/hugomathien/soccer"
FICHERO = "datos/raw/kaggle/european-soccer-database/database.sqlite"
PAISES = {"Spain": "ES1", "England": "EN1", "Germany": "DE1", "Italy": "IT1", "France": "FR1"}
COLUMNAS_XML = ("goal", "card", "foulcommit", "shoton", "shotoff", "cross", "corner", "possession")
# Columnas que no interesan al mirar el esquema: cuotas de apuestas y alineaciones.
RUIDO = re.compile(r"^(?:[A-Z0-9]{2,5}[HDA]|(?:home|away)_player_.*)$")


class BaseInesperada(Exception):
    """La base de datos no tiene la forma esperada."""


def tablas(con: sqlite3.Connection) -> dict[str, list[str]]:
    """Columnas de cada tabla."""
    nombres = [f[0] for f in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    return {n: [c[1] for c in con.execute(f'PRAGMA table_info("{n}")')] for n in sorted(nombres)}


def ligas(con: sqlite3.Connection) -> dict[int, str]:
    """Identificador de liga de la base para cada una de las cinco ligas."""
    filas = con.execute(
        "SELECT League.id, Country.name FROM League JOIN Country ON Country.id = League.country_id"
    ).fetchall()
    halladas = {int(i): PAISES[pais] for i, pais in filas if pais in PAISES}
    if sorted(halladas.values()) != sorted(PAISES.values()):
        raise BaseInesperada(f"ligas halladas: {sorted(halladas.values())}")
    return halladas


def temporada(texto: str) -> int:
    """Año de inicio de una temporada escrita como "2008/2009"."""
    return int(texto.split("/")[0])


def _valores(textos: Iterable[str | None]):
    """Cada elemento `value` de cada XML no vacío."""
    for texto in textos:
        if not texto:
            continue
        yield from ET.fromstring(texto).iter("value")


def etiquetas_xml(textos: Iterable[str | None]) -> dict[str, int]:
    """Cuántas veces aparece cada etiqueta hija en los eventos."""
    cuenta: Counter[str] = Counter()
    for valor in _valores(textos):
        cuenta.update(hijo.tag for hijo in valor)
    return dict(cuenta)


def valores_frecuentes(textos: Iterable[str | None], maximo: int = 15) -> dict[str, dict[str, int]]:
    """Valores de las etiquetas que toman pocos valores distintos, con su recuento.

    Las etiquetas con más de `maximo` valores (identificadores, minutos) se omiten.
    """
    cuentas: dict[str, Counter[str]] = {}
    for valor in _valores(textos):
        for hijo in valor:
            if len(hijo) == 0:
                cuentas.setdefault(hijo.tag, Counter())[hijo.text or ""] += 1
    return {tag: dict(c) for tag, c in cuentas.items() if len(c) <= maximo}


def _vivos(texto: str | None, etiquetas: tuple[str, ...]) -> list[str]:
    """Valor de la primera etiqueta presente en cada evento no borrado de un XML."""
    if not texto:
        return []
    valores = []
    for evento in ET.fromstring(texto).iter("value"):
        if (evento.findtext("del") or "").strip() == "1":
            continue
        for etiqueta in etiquetas:
            hallado = evento.findtext(etiqueta)
            if hallado:
                valores.append(hallado.strip())
                break
    return valores


def resumen_por_temporada(con: sqlite3.Connection) -> pd.DataFrame:
    """Por liga y temporada: partidos, cuántos traen eventos y recuentos de penaltis y tarjetas."""
    de_liga = ligas(con)
    marcas = ",".join("?" * len(de_liga))
    cuentas: dict[tuple[str, int], Counter[str]] = {}
    for liga_id, texto_temporada, goles, tarjetas in con.execute(
        f"SELECT league_id, season, goal, card FROM Match WHERE league_id IN ({marcas})",
        list(de_liga),
    ):
        c = cuentas.setdefault((de_liga[liga_id], temporada(texto_temporada)), Counter())
        c["partidos"] += 1
        c["con_eventos"] += bool(goles) and bool(tarjetas)
        for codigo in _vivos(goles, ("comment",)):
            c["goles_penalti"] += codigo in GOL_DE_PENALTI
            c["penaltis_fallados"] += codigo in PENALTI_FALLADO
            c["penaltis_repetidos"] += codigo in PENALTI_REPETIDO
        for codigo in _vivos(tarjetas, ("card_type", "comment")):
            c["rojas"] += codigo == "r"
            c["segundas_amarillas"] += codigo == "y2"
            c["amarillas"] += codigo == "y"
    columnas = ["partidos", "esperados", "con_eventos", "goles_penalti", "penaltis_fallados",
                "penaltis_repetidos", "rojas", "segundas_amarillas", "amarillas"]
    filas = []
    for (liga, temp), c in sorted(cuentas.items()):
        if not TEMPORADA_MIN <= temp <= TEMPORADA_MAX:
            continue
        n = equipos_esperados(liga, temp)
        c["esperados"] = n * (n - 1)
        filas.append({"liga": liga, "temporada": temp, **{k: int(c[k]) for k in columnas}})
    return pd.DataFrame(filas, columns=["liga", "temporada", *columnas])


def filas_matriz(resumen: pd.DataFrame) -> pd.DataFrame:
    return filas_de_eventos(resumen, FUENTE)


def matriz_desde_bruto() -> pd.DataFrame:
    try:
        return filas_matriz(resumen_por_temporada(conectar()))
    except NoRegistrado:
        return pd.DataFrame(columns=CABECERA_MATRIZ.split(","))


def _resumen() -> int:
    resumen = resumen_por_temporada(conectar())
    resumen.to_csv(TEMPORADAS_CSV, index=False, lineterminator="\n")
    print(f"{len(resumen)} filas en {TEMPORADAS_CSV.name}")
    return 0


def partidos_en_bruto(con: sqlite3.Connection, liga: str) -> pd.DataFrame:
    """Partidos de una liga: fecha, marcador, eventos y cada club por su identificador en la base."""
    de_liga = {codigo: identificador for identificador, codigo in ligas(con).items()}
    filas = con.execute(
        "SELECT match_api_id, season, date, home_team_api_id, away_team_api_id, home_team_goal, "
        "away_team_goal, goal, card FROM Match WHERE league_id = ? ORDER BY date, match_api_id",
        (de_liga[liga],),
    ).fetchall()
    tabla = pd.DataFrame(filas, columns=list(COLUMNAS_EN_BRUTO))
    tabla["temporada"] = tabla["temporada"].map(temporada)
    tabla["fecha"] = pd.to_datetime(tabla["fecha"]).dt.date
    tabla["local"] = PREFIJO + tabla["id_local"].astype(str)
    tabla["visitante"] = PREFIJO + tabla["id_visitante"].astype(str)
    return tabla


def votos(en_bruto: pd.DataFrame, referencia: pd.DataFrame) -> pd.DataFrame:
    """Votos de cada club de la base por cada clave, sumando las temporadas de una liga.

    `referencia` trae los partidos de esa liga ya con claves, con `temporada` y lo que pide
    `casar_por_resultados`.
    """
    partes = [
        casar_por_resultados(en_bruto[en_bruto["temporada"] == t], referencia[referencia["temporada"] == t])
        for t in sorted(set(en_bruto["temporada"]))
    ]
    if not partes:
        return pd.DataFrame(columns=["nombre", "clave", "votos", "partidos"])
    suma = pd.concat(partes).groupby(["nombre", "clave"], as_index=False)[["votos", "partidos"]].sum()
    return suma.sort_values(["nombre", "votos"], ascending=[True, False]).reset_index(drop=True)


def _por_equipo(texto: str, etiquetas: tuple[str, ...]) -> Counter[tuple[str, str]]:
    """Eventos no borrados de un XML, por equipo y por el valor de la primera etiqueta presente."""
    cuenta: Counter[tuple[str, str]] = Counter()
    for evento in ET.fromstring(texto).iter("value"):
        if (evento.findtext("del") or "").strip() == "1":
            continue
        equipo = (evento.findtext("team") or "").strip()
        for etiqueta in etiquetas:
            hallado = evento.findtext(etiqueta)
            if hallado:
                cuenta[(equipo, hallado.strip())] += 1
                break
    return cuenta


def leer(
    en_bruto: pd.DataFrame, liga: str, temporada: int, tabla: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Partidos y recuentos de una liga y temporada, en el esquema común.

    `en_bruto` es la tabla de `partidos_en_bruto`. Un partido que trae los eventos de goles y de
    tarjetas lleva penaltis, goles de penalti, expulsiones y amarillas de los dos equipos, también
    los ceros; uno al que le falta alguno de los dos no lleva recuentos. Los penaltis son los
    marcados más los fallados. Un evento borrado, sin equipo o de un equipo que no juega el
    partido no cuenta. La base no dice si un expulsado estaba en el banquillo.
    """
    partidos, recuentos = [], []
    for f in en_bruto[en_bruto["temporada"] == temporada].itertuples(index=False):
        local = clave_de(f.local, FUENTE, liga, tabla)
        visitante = clave_de(f.visitante, FUENTE, liga, tabla)
        identificador = id_partido(liga, temporada, local, visitante)
        partidos.append(
            {
                "id_partido": identificador,
                "liga": liga,
                "temporada": temporada,
                "fecha": f.fecha,
                "local": local,
                "visitante": visitante,
                "goles_local": int(f.goles_local),
                "goles_visitante": int(f.goles_visitante),
                "estado": "jugado",
                "arbitro": None,
                "fuente": FUENTE,
            }
        )
        if not (isinstance(f.goal, str) and f.goal and isinstance(f.card, str) and f.card):
            continue
        goles = _por_equipo(f.goal, ("comment",))
        tarjetas = _por_equipo(f.card, ("card_type", "comment"))
        for suya, equipo in ((local, str(f.id_local)), (visitante, str(f.id_visitante))):
            marcados = sum(goles[(equipo, codigo)] for codigo in GOL_DE_PENALTI)
            fallados = sum(goles[(equipo, codigo)] for codigo in PENALTI_FALLADO)
            expulsiones = tarjetas[(equipo, "r")] + tarjetas[(equipo, "y2")]
            recuentos += [
                (identificador, suya, "penaltis_favor", marcados + fallados, FUENTE),
                (identificador, suya, "goles_penalti", marcados, FUENTE),
                (identificador, suya, "expulsiones", expulsiones, FUENTE),
                (identificador, suya, "amarillas", tarjetas[(equipo, "y")], FUENTE),
            ]
    tabla_partidos = pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS))
    tabla_partidos["arbitro"] = tabla_partidos["arbitro"].astype(object)
    tabla_recuentos = pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS))
    validar_partidos(tabla_partidos)
    validar_recuentos(tabla_recuentos)
    return tabla_partidos, tabla_recuentos


def _referencia() -> pd.DataFrame:
    referencia = pd.read_parquet(RAIZ / "datos" / "intermedio" / "football_data" / "partidos.parquet")
    referencia["fecha"] = pd.to_datetime(referencia["fecha"]).dt.date
    return referencia


def _nombres() -> int:
    """Propone filas de equivalencia para los clubes de la base que aún no la tienen.

    Imprime identificadores de club y claves, sin ninguna medida.
    """
    tabla, con, referencia = cargar_equivalencias(), conectar(), _referencia()
    for liga in LIGAS:
        de_la_liga = votos(partidos_en_bruto(con, liga), referencia[referencia["liga"] == liga])
        sin_clave = set(pendientes(de_la_liga["nombre"], FUENTE, liga, tabla))
        seguras, dudosas = propuestas(de_la_liga[de_la_liga["nombre"].isin(sin_clave)])
        for f in seguras.itertuples(index=False):
            print(f"{f.clave},{liga},{FUENTE},{f.nombre}")
        for f in dudosas.itertuples(index=False):
            print(f"POR DECIDIR {liga}: {f.nombre} -> {f.clave} ({f.votos} votos)", file=sys.stderr)
        print(f"{liga}: {len(seguras)} propuestas, {dudosas['nombre'].nunique()} clubes por decidir", file=sys.stderr)
    return 0


def _ingerir() -> int:
    """Lleva las cinco ligas de la base al esquema común y las escribe."""
    tabla, con = cargar_equivalencias(), conectar()
    partidos, recuentos = [], []
    for liga in LIGAS:
        en_bruto = partidos_en_bruto(con, liga)
        for t in sorted(set(en_bruto["temporada"])):
            p, r = leer(en_bruto, liga, int(t), tabla)
            partidos.append(p)
            recuentos.append(r)
    todos_partidos = pd.concat(partidos, ignore_index=True)
    todos_recuentos = pd.concat(recuentos, ignore_index=True)
    validar_partidos(todos_partidos)
    validar_recuentos(todos_recuentos)
    INTERMEDIO.mkdir(parents=True, exist_ok=True)
    todos_partidos.to_parquet(INTERMEDIO / "partidos.parquet", index=False)
    todos_recuentos.to_parquet(INTERMEDIO / "recuentos.parquet", index=False)
    calendario = comprobar_calendario(todos_partidos)
    print(calendario.to_string(index=False))
    print(f"{len(todos_partidos)} partidos y {len(todos_recuentos)} recuentos en {INTERMEDIO.name}/")
    print(f"Calendarios que no cuadran: {int((~calendario['completo']).sum())} de {len(calendario)}")
    return 0


def conectar() -> sqlite3.Connection:
    """Conexión de solo lectura a la base anotada en el manifiesto."""
    ruta = ruta_verificada(FICHERO, raiz=RAIZ)
    return sqlite3.connect(f"file:{ruta}?mode=ro", uri=True)


def _esquema() -> int:
    con = conectar()
    for nombre, columnas in tablas(con).items():
        visibles = [c for c in columnas if not RUIDO.match(c)]
        print(f"{nombre} ({len(columnas)} columnas): {', '.join(visibles)}")
    de_liga = ligas(con)
    marcas = ",".join("?" * len(de_liga))
    print("liga temporada partidos con_goal con_card")
    for liga_id, temp, n, g, c in con.execute(
        f"SELECT league_id, season, COUNT(*), SUM(goal IS NOT NULL AND goal != ''), "
        f"SUM(card IS NOT NULL AND card != '') FROM Match WHERE league_id IN ({marcas}) "
        f"GROUP BY league_id, season ORDER BY league_id, season",
        list(de_liga),
    ):
        print(de_liga[liga_id], temporada(temp), n, g, c)
    for columna in ("goal", "card"):
        textos = [
            f[0]
            for f in con.execute(
                f"SELECT {columna} FROM Match WHERE league_id IN ({marcas})", list(de_liga)
            )
        ]
        print(f"{columna}: etiquetas {etiquetas_xml(textos)}")
        print(f"{columna}: valores {valores_frecuentes(textos)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="European Soccer Database")
    ordenes = {"esquema": _esquema, "resumen": _resumen, "nombres": _nombres, "ingerir": _ingerir}
    analizador.add_argument("orden", choices=tuple(ordenes))
    return ordenes[analizador.parse_args(argv).orden]()


if __name__ == "__main__":
    raise SystemExit(main())
