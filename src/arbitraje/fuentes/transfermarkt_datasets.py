"""Volcado abierto `dcaribou/transfermarkt-datasets`.

Volcado de terceros: su autor lo publica bajo CC0-1.0, pero los datos salen de
Transfermarkt. Luis aceptó usar volcados de terceros el 8 de diciembre de 2026.
El volcado no se resube y su origen se dice en cada publicación.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

from arbitraje.descarga import descargar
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
    TEMPORADA_MAX,
    TEMPORADA_MIN,
    TEMPORADAS_INCOMPLETAS,
    comprobar_calendario,
    equipos_esperados,
    id_partido,
    validar_partidos,
    validar_recuentos,
)
from arbitraje.manifiesto import RAIZ, HuellaDistinta, NoRegistrado, ruta_verificada
from arbitraje.viabilidad import CABECERA_MATRIZ, es_apta

FUENTE = "transfermarkt_datasets"
LICENCIA = "CC0-1.0 declarada por el autor del volcado; datos de origen: Transfermarkt"
BASE = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"
BRUTO = RAIZ / "datos" / "raw" / "transfermarkt-datasets"
TABLAS = ("competitions", "games", "game_events")
PAISES = {"Spain": "ES1", "England": "EN1", "Germany": "DE1", "Italy": "IT1", "France": "FR1"}
TEMPORADAS_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "volcado_temporadas.csv"
INTERMEDIO = RAIZ / "datos" / "intermedio" / FUENTE
COLUMNAS_PARTIDOS_FUENTE = (
    "id_fuente", "fecha", "local", "visitante", "goles_local", "goles_visitante", "arbitro",
)
COLUMNAS_GAMES = [
    "game_id", "competition_id", "season", "date", "home_club_id", "away_club_id",
    "home_club_goals", "away_club_goals", "referee",
]
COLUMNAS_EVENTS = ["game_id", "type", "club_id", "description"]
CATEGORIAS = ("goles_penalti", "penaltis_fallados", "rojas", "segundas_amarillas", "amarillas")
_PLURAL = {
    "gol_penalti": "goles_penalti",
    "penalti_fallado": "penaltis_fallados",
    "roja": "rojas",
    "segunda_amarilla": "segundas_amarillas",
    "amarilla": "amarillas",
}


class VolcadoInesperado(Exception):
    """El volcado no tiene la forma esperada."""


def objetivos() -> list[tuple[str, Path]]:
    """Dirección y destino de cada tabla que se descarga."""
    return [(f"{BASE}/{tabla}.csv.gz", BRUTO / f"{tabla}.csv.gz") for tabla in TABLAS]


def columnas(ruta: Path) -> list[str]:
    """Nombres de las columnas de una tabla comprimida."""
    with gzip.open(ruta, "rt", encoding="utf-8", newline="") as f:
        return next(csv.reader(f))


def tipos_de_evento(ruta: Path) -> dict[str, int]:
    """Cuántos eventos hay de cada tipo en la tabla de eventos."""
    cuenta: Counter[str] = Counter()
    with gzip.open(ruta, "rt", encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f):
            cuenta[fila["type"]] += 1
    return dict(cuenta)


def ligas_del_volcado(competitions: pd.DataFrame) -> dict[str, str]:
    """Identificador de competición del volcado para cada una de las cinco ligas."""
    primeras = competitions[
        (competitions["sub_type"] == "first_tier") & competitions["country_name"].isin(PAISES)
    ]
    if sorted(primeras["country_name"]) != sorted(PAISES):
        raise VolcadoInesperado(f"primeras divisiones halladas: {sorted(primeras['country_name'])}")
    return {
        fila.competition_id: PAISES[fila.country_name] for fila in primeras.itertuples(index=False)
    }


def clasificar(tipo: str, descripcion: str | None) -> str | None:
    """Categoría de un evento según su tipo y su descripción, o None si no interesa."""
    texto = descripcion.lower() if isinstance(descripcion, str) else ""
    if tipo == "Goals":
        # La forma del gol va antes de "Assist:"; lo de detrás describe la asistencia. Un gol tras
        # el rechace de un penalti ("Penalty rebound") no es un gol de penalti.
        gol = texto.partition("assist:")[0]
        if "penalty" not in gol or "penalty rebound" in gol:
            return None
        return "penalti_fallado" if "miss" in gol or "saved" in gol else "gol_penalti"
    if tipo == "Cards":
        if "second yellow" in texto:
            return "segunda_amarilla"
        if "red card" in texto:
            return "roja"
        return "amarilla" if "yellow card" in texto else None
    return None


def resumen_por_temporada(
    games: pd.DataFrame, events: pd.DataFrame, competitions: pd.DataFrame
) -> pd.DataFrame:
    """Por liga y temporada: partidos, cuántos traen árbitro y eventos, y recuentos por categoría."""
    ligas = ligas_del_volcado(competitions)
    partidos = games[games["competition_id"].isin(ligas)].copy()
    partidos["liga"] = partidos["competition_id"].map(ligas)
    partidos["temporada"] = partidos["season"].astype(int)
    partidos = partidos[partidos["temporada"].between(TEMPORADA_MIN, TEMPORADA_MAX)]
    partidos["con_arbitro"] = partidos["referee"].fillna("").astype(str).str.strip() != ""

    de_liga = events[events["game_id"].isin(partidos["game_id"])].copy()
    de_liga["categoria"] = [
        clasificar(t, d) for t, d in zip(de_liga["type"], de_liga["description"], strict=True)
    ]
    partidos["con_eventos"] = partidos["game_id"].isin(de_liga["game_id"])
    clave = partidos.set_index("game_id")[["liga", "temporada"]]
    de_liga = de_liga.join(clave, on="game_id")

    filas = []
    for (liga, temporada), grupo in partidos.groupby(["liga", "temporada"], sort=True):
        suyos = de_liga[(de_liga["liga"] == liga) & (de_liga["temporada"] == temporada)]
        cuenta = suyos["categoria"].map(_PLURAL).value_counts()
        n = equipos_esperados(liga, int(temporada))
        fila = {
            "liga": liga,
            "temporada": int(temporada),
            "partidos": len(grupo),
            "esperados": n * (n - 1),
            "con_arbitro": int(grupo["con_arbitro"].sum()),
            "con_eventos": int(grupo["con_eventos"].sum()),
        }
        fila.update({c: int(cuenta.get(c, 0)) for c in CATEGORIAS})
        tarjetas = suyos[suyos["type"] == "Cards"]
        fila["sin_clasificar"] = int(tarjetas["categoria"].isna().sum())
        filas.append(fila)
    return pd.DataFrame(filas)


def penaltis_por_fecha(
    games: pd.DataFrame, events: pd.DataFrame, competicion: str, temporada: int
) -> pd.DataFrame:
    """Goles de penalti por fecha y lado en una competición y temporada. Sin nombres.

    El volcado no anota los penaltis fallados. Sirve para cotejar con otra fuente sin
    tener que casar los partidos uno a uno.
    """
    partidos = games[
        (games["competition_id"] == competicion) & (games["season"].astype(int) == temporada)
    ].copy()
    partidos["fecha"] = partidos["date"].astype(str).str[:10]
    goles = events[events["game_id"].isin(partidos["game_id"])]
    es_penalti = [
        clasificar(t, d) == "gol_penalti" for t, d in zip(goles["type"], goles["description"], strict=True)
    ]
    goles = goles[es_penalti].merge(partidos, on="game_id")
    filas = []
    for fecha, grupo in partidos.groupby("fecha", sort=True):
        suyos = goles[goles["fecha"] == fecha]
        filas.append(
            {
                "fecha": fecha,
                "partidos": len(grupo),
                "goles_penalti_local": int((suyos["club_id"] == suyos["home_club_id"]).sum()),
                "goles_penalti_visitante": int((suyos["club_id"] == suyos["away_club_id"]).sum()),
            }
        )
    return pd.DataFrame(
        filas, columns=["fecha", "partidos", "goles_penalti_local", "goles_penalti_visitante"]
    )


def penaltis_por_fecha_desde_bruto(liga: str, temporada: int) -> pd.DataFrame:
    """Goles de penalti por fecha y lado de una liga y temporada, del volcado anotado."""
    competiciones = {v: k for k, v in ligas_del_volcado(pd.read_csv(verificada("competitions"))).items()}
    columnas_partidos = ["game_id", "competition_id", "season", "date", "home_club_id", "away_club_id"]
    games = pd.read_csv(verificada("games"), usecols=columnas_partidos)
    events = pd.read_csv(
        verificada("game_events"), usecols=["game_id", "type", "club_id", "description"]
    )
    return penaltis_por_fecha(games, events, competiciones[liga], temporada)


def _club(identificador) -> str:
    """Nombre de un club del volcado en la tabla de equivalencias."""
    return f"tm-{int(identificador)}"


def partidos_de(games: pd.DataFrame, competicion: str, temporada: int) -> pd.DataFrame:
    """Partidos de una competición y temporada del volcado, sin pasar aún a claves.

    `local` y `visitante` son el identificador del club en el volcado, con el prefijo `tm-`:
    es lo que se casa con las claves, porque el nombre cambia y a veces falta.
    """
    suyos = games[(games["competition_id"] == competicion) & (games["season"].astype(int) == temporada)]
    filas = []
    for g in suyos.sort_values(["date", "game_id"]).itertuples(index=False):
        if pd.isna(g.home_club_goals) or pd.isna(g.away_club_goals):
            raise VolcadoInesperado(f"partido {g.game_id} sin marcador")
        arbitro = g.referee.strip() if isinstance(g.referee, str) else ""
        filas.append(
            (
                int(g.game_id),
                pd.Timestamp(g.date).date(),
                _club(g.home_club_id),
                _club(g.away_club_id),
                int(g.home_club_goals),
                int(g.away_club_goals),
                arbitro or None,
            )
        )
    tabla = pd.DataFrame(filas, columns=list(COLUMNAS_PARTIDOS_FUENTE))
    tabla["arbitro"] = tabla["arbitro"].astype(object).where(tabla["arbitro"].notna(), None)
    return tabla


def leer(
    games: pd.DataFrame,
    events: pd.DataFrame,
    competicion: str,
    liga: str,
    temporada: int,
    tabla: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Partidos y recuentos de una liga y temporada del volcado, en el esquema común.

    Un partido con algún evento lleva expulsiones, amarillas y goles de penalti de los dos
    equipos, también los ceros. Uno sin eventos lleva su fila de partido y ningún recuento.
    El volcado no anota penaltis fallados, así que no da `penaltis_favor`: sus goles de
    penalti solo sirven para cotejar. Tampoco dice si el expulsado estaba en el banquillo.
    """
    de_la_fuente = partidos_de(games, competicion, temporada)
    suyos = events[events["game_id"].isin(de_la_fuente["id_fuente"])]
    por_partido: dict[int, list[tuple[str, str | None]]] = {}
    for e in suyos.itertuples(index=False):
        categoria = clasificar(e.type, e.description)
        if categoria is None and e.type == "Cards":
            raise VolcadoInesperado(f"partido {e.game_id}: tarjeta sin clasificar")
        club = None if pd.isna(e.club_id) else _club(e.club_id)
        por_partido.setdefault(int(e.game_id), []).append((club, categoria))
    medidas = {
        "expulsiones": ("roja", "segunda_amarilla"),
        "amarillas": ("amarilla",),
        "goles_penalti": ("gol_penalti",),
    }
    partidos, recuentos = [], []
    vistos: dict[str, int] = {}
    for f in de_la_fuente.itertuples(index=False):
        local = clave_de(f.local, FUENTE, liga, tabla)
        visitante = clave_de(f.visitante, FUENTE, liga, tabla)
        identificador = id_partido(liga, temporada, local, visitante)
        if identificador in vistos:
            raise VolcadoInesperado(
                f"{liga} {temporada}: emparejamiento repetido en los partidos {vistos[identificador]} y {f.id_fuente}"
            )
        vistos[identificador] = f.id_fuente
        partidos.append(
            (identificador, liga, temporada, f.fecha, local, visitante, f.goles_local, f.goles_visitante,
             "jugado", f.arbitro, FUENTE)
        )
        eventos = por_partido.get(f.id_fuente)
        if not eventos:
            continue
        contados = [(club, c) for club, c in eventos if c is not None]
        if any(club not in (f.local, f.visitante) for club, _c in contados):
            raise VolcadoInesperado(f"partido {f.id_fuente}: evento de un club que no lo juega")
        for club, clave in ((f.local, local), (f.visitante, visitante)):
            for medida, categorias in medidas.items():
                valor = sum(1 for suyo, c in contados if suyo == club and c in categorias)
                recuentos.append((identificador, clave, medida, valor, FUENTE))
    tabla_partidos = pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS))
    tabla_partidos["arbitro"] = tabla_partidos["arbitro"].astype(object).where(
        tabla_partidos["arbitro"].notna(), None
    )
    tabla_recuentos = pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS))
    validar_partidos(tabla_partidos)
    validar_recuentos(tabla_recuentos)
    return tabla_partidos, tabla_recuentos


def temporadas_de(games: pd.DataFrame, competicion: str) -> list[int]:
    """Temporadas de una competición que trae el volcado, dentro del alcance del proyecto."""
    suyas = games.loc[games["competition_id"] == competicion, "season"].astype(int)
    return sorted(t for t in set(suyas) if TEMPORADA_MIN <= t <= TEMPORADA_MAX)


def votos(games: pd.DataFrame, competicion: str, referencia: pd.DataFrame) -> pd.DataFrame:
    """Votos de cada club del volcado por cada clave, sumando las temporadas de una liga.

    `referencia` trae los partidos de esa liga ya con claves: `temporada`, `fecha` y lo que
    pide `casar_por_resultados`.
    """
    partes = [
        casar_por_resultados(partidos_de(games, competicion, t), referencia[referencia["temporada"] == t])
        for t in temporadas_de(games, competicion)
    ]
    if not partes:
        return pd.DataFrame(columns=["nombre", "clave", "votos", "partidos"])
    suma = pd.concat(partes).groupby(["nombre", "clave"], as_index=False)[["votos", "partidos"]].sum()
    return suma.sort_values(["nombre", "votos"], ascending=[True, False]).reset_index(drop=True)


def filas_matriz(resumen: pd.DataFrame) -> pd.DataFrame:
    """Filas de `matriz.csv`. Un partido sin ningún evento cuenta como sin dato de eventos."""
    filas = []
    for r in resumen.itertuples(index=False):
        incompleta = (r.liga, r.temporada) in TEMPORADAS_INCOMPLETAS
        jugados = r.partidos if incompleta else r.esperados
        medidas = {
            "arbitro": r.con_arbitro,
            "expulsiones": r.con_eventos,
            "penaltis_favor": r.con_eventos,
            "penaltis_fallados": r.con_eventos if r.penaltis_fallados > 0 else 0,
        }
        for medida, con_dato in medidas.items():
            filas.append(
                {
                    "fuente": FUENTE,
                    "medida": medida,
                    "liga": r.liga,
                    "temporada": r.temporada,
                    "partidos_jugados": jugados,
                    "partidos_con_dato": con_dato,
                    "cobertura": round(con_dato / jugados, 4) if jugados else 0.0,
                    "apta": es_apta(con_dato, jugados),
                }
            )
    return pd.DataFrame(filas, columns=CABECERA_MATRIZ.split(","))


def resumen_desde_bruto() -> pd.DataFrame:
    """El resumen por temporada, leído de las tablas anotadas en el manifiesto."""
    games = pd.read_csv(
        verificada("games"), usecols=["game_id", "competition_id", "season", "referee"]
    )
    events = pd.read_csv(verificada("game_events"), usecols=["game_id", "type", "description"])
    return resumen_por_temporada(games, events, pd.read_csv(verificada("competitions")))


def matriz_desde_bruto() -> pd.DataFrame:
    try:
        return filas_matriz(resumen_desde_bruto())
    except NoRegistrado:
        return pd.DataFrame(columns=CABECERA_MATRIZ.split(","))


def verificada(tabla: str) -> Path:
    return ruta_verificada((BRUTO / f"{tabla}.csv.gz").relative_to(RAIZ).as_posix())


def _descargar() -> int:
    nuevos = 0
    for direccion, destino in objetivos():
        try:
            ruta_verificada(destino.relative_to(RAIZ).as_posix())
            continue
        except (NoRegistrado, HuellaDistinta):
            pass
        descargar(direccion, destino, fuente=FUENTE, licencia=LICENCIA, tipo="binario")
        nuevos += 1
    print(f"{nuevos} ficheros nuevos de {len(TABLAS)}")
    return 0


def _esquema() -> int:
    for tabla in TABLAS:
        print(f"{tabla}: {', '.join(columnas(verificada(tabla)))}")
    print(f"tipos de evento: {tipos_de_evento(verificada('game_events'))}")
    return 0


def _resumen() -> int:
    resumen = resumen_desde_bruto()
    resumen.to_csv(TEMPORADAS_CSV, index=False, lineterminator="\n")
    print(f"{len(resumen)} filas en {TEMPORADAS_CSV.name}")
    return 0


def _tablas_en_bruto() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, str]]:
    """Partidos y eventos de las cinco ligas, y la competición del volcado de cada una."""
    competiciones = {v: k for k, v in ligas_del_volcado(pd.read_csv(verificada("competitions"))).items()}
    games = pd.read_csv(verificada("games"), usecols=COLUMNAS_GAMES)
    games = games[games["competition_id"].isin(competiciones.values())]
    events = pd.read_csv(verificada("game_events"), usecols=COLUMNAS_EVENTS)
    return games, events[events["game_id"].isin(games["game_id"])], competiciones


def _nombres() -> int:
    """Propone filas de equivalencia para los clubes del volcado que aún no la tienen.

    Imprime identificadores de club y claves, sin ninguna medida.
    """
    tabla = cargar_equivalencias()
    games, _events, competiciones = _tablas_en_bruto()
    referencia = pd.read_parquet(RAIZ / "datos" / "intermedio" / "football_data" / "partidos.parquet")
    referencia["fecha"] = pd.to_datetime(referencia["fecha"]).dt.date
    for liga, competicion in sorted(competiciones.items()):
        de_la_liga = votos(games, competicion, referencia[referencia["liga"] == liga])
        sin_clave = set(pendientes(de_la_liga["nombre"], FUENTE, liga, tabla))
        seguras, dudosas = propuestas(de_la_liga[de_la_liga["nombre"].isin(sin_clave)])
        for f in seguras.itertuples(index=False):
            print(f"{f.clave},{liga},{FUENTE},{f.nombre}")
        for f in dudosas.itertuples(index=False):
            print(f"POR DECIDIR {liga}: {f.nombre} -> {f.clave} ({f.votos} votos)", file=sys.stderr)
        resumen = f"{liga}: {len(seguras)} propuestas, {dudosas['nombre'].nunique()} clubes por decidir"
        print(resumen, file=sys.stderr)
    return 0


def _ingerir() -> int:
    """Lleva las cinco ligas del volcado al esquema común, las escribe y comprueba el calendario."""
    tabla = cargar_equivalencias()
    games, events, competiciones = _tablas_en_bruto()
    partidos, recuentos = [], []
    for liga, competicion in sorted(competiciones.items()):
        for temporada in temporadas_de(games, competicion):
            p, r = leer(games, events, competicion, liga, temporada, tabla)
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
    raros = [
        (f.liga, f.temporada)
        for f in calendario.itertuples()
        if not f.completo and (f.liga, f.temporada) not in TEMPORADAS_INCOMPLETAS
    ]
    print(f"{len(todos_partidos)} partidos y {len(todos_recuentos)} recuentos en {INTERMEDIO.name}/")
    if raros:
        print(f"Calendarios que no cuadran: {raros}", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Volcado abierto de Transfermarkt")
    ordenes = {
        "descargar": _descargar,
        "esquema": _esquema,
        "resumen": _resumen,
        "nombres": _nombres,
        "ingerir": _ingerir,
    }
    analizador.add_argument("orden", choices=tuple(ordenes))
    return ordenes[analizador.parse_args(argv).orden]()


if __name__ == "__main__":
    raise SystemExit(main())
