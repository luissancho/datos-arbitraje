"""Sportmonks: partidos, árbitros (de campo y de VAR) y eventos por temporada.

API con clave y licencia: el bruto no se redistribuye. La clave vive en la
variable `SPORTMONKS_KEY` o en el `.env` de la raíz, fuera de git; viaja solo
en la cabecera `Authorization` de cada petición, nunca en la dirección, y no se
imprime ni se anota.

Cada temporada se pide dos veces: una con los eventos y otra, más ligera, con
los equipos de cada partido, su marcador y el nombre de los árbitros, que es lo
que permite enlazar cada evento con su equipo.

Este módulo solo produce agregados por liga y temporada. Llevar los partidos
al esquema común es trabajo de la tarea 9.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from collections.abc import Mapping
from datetime import date
from pathlib import Path

import pandas as pd

from arbitraje.correcciones import (
    FALTA,
    LADOS,
    MEDIDAS_PENALTIS,
    cargar_despachos,
    resueltos_en_despachos,
)
from arbitraje.correcciones import cargar as cargar_correcciones
from arbitraje.descarga import BarreraDetectada, ContenidoInesperado, descargar
from arbitraje.equipos import (
    cargar_equivalencias,
    casar_por_resultados,
    clave_de,
    pendientes,
    propuestas,
)
from arbitraje.esquema import (
    COLUMNAS_PARTIDOS,
    COLUMNAS_PARTIDOS_EUROPA,
    COLUMNAS_RECUENTOS,
    LIGAS,
    TEMPORADA_MAX,
    TEMPORADA_MIN,
    TEMPORADAS_INCOMPLETAS,
    comprobar_calendario,
    equipos_esperados,
    id_partido,
    id_partido_europeo,
    validar_partidos,
    validar_recuentos,
)
from arbitraje.manifiesto import RAIZ, HuellaDistinta, NoRegistrado, ruta_verificada
from arbitraje.viabilidad import CABECERA_MATRIZ, es_apta, faltas_verosimiles, filas_de_eventos

FUENTE = "sportmonks"
LICENCIA = "licencia de Sportmonks; el bruto no se redistribuye"
VARIABLE = "SPORTMONKS_KEY"
FICHERO_ENV = RAIZ / ".env"
BASE = "https://api.sportmonks.com/v3/football"
BRUTO = RAIZ / "datos" / "raw" / "sportmonks"
INTERMEDIO = RAIZ / "datos" / "intermedio" / FUENTE
INTERMEDIO_EUROPA = RAIZ / "datos" / "intermedio" / f"{FUENTE}_europa"
# Las estadísticas por equipo y partido son otro producto de Sportmonks: no salen de los eventos.
FUENTE_ESTADISTICAS = f"{FUENTE}_estadisticas"
INTERMEDIO_ESTADISTICAS = RAIZ / "datos" / "intermedio" / FUENTE_ESTADISTICAS
# Penaltis (47), rojas (83), que cuentan también la doble amarilla, y faltas (56). Las faltas son
# para la robustez «misma fuente» del control europeo (protocolo, sección 14; plan 4, tarea 6).
MEDIDAS_DE_ESTADISTICAS = {47: "penaltis_favor", 83: "expulsiones", 56: "faltas"}
# Medidas en las que un equipo sin el dato no lleva fila: su ausencia no es un cero.
SIN_CERO = frozenset({"faltas"})
TEMPORADAS_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "sportmonks_temporadas.csv"
ENLACE_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "sportmonks_enlace.csv"
ESTADOS_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "sportmonks_estados.csv"
FASES_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "sportmonks_fases.csv"
EUROPA_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "sportmonks_europa.csv"
ESTADISTICAS_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "sportmonks_estadisticas.csv"

LIGAS_API = {"ES1": 564, "EN1": 8, "DE1": 82, "IT1": 384, "FR1": 301}
PAISES_API = {"ES1": "Spain", "EN1": "England", "DE1": "Germany", "IT1": "Italy", "FR1": "France"}
# Competiciones europeas del control de la sección 14 del protocolo. El identificador se
# comprueba contra el nombre que devuelve la API antes de usar sus temporadas.
COMPETICIONES_UEFA = {"UCL": 2, "UEL": 5, "UECL": 2286}
NOMBRES_UEFA = {"UCL": "Champions League", "UEL": "Europa League", "UECL": "Conference League"}
INCLUDES = "fixtures.events;fixtures.referees"
INCLUDES_FASES = "stages"
# Estadísticas por equipo y partido (faltas, tiros...). `tipos` trae además el nombre de cada
# tipo de estadística; pesa más y basta pedirlo para una temporada.
# Solo los tipos que hacen falta para las medidas del protocolo y para cotejarlas: penaltis (47),
# tiros (42), faltas (56), rojas (83), amarillas (84), dobles amarillas (85) y tiros a puerta (86).
TIPOS_ESTADISTICA = {
    47: "penaltis", 42: "tiros", 56: "faltas", 83: "rojas", 84: "amarillas", 85: "segundas_amarillas",
    86: "tiros_puerta",
}  # fmt: skip
INCLUDES_ESTADISTICAS = "fixtures.statistics&filters=fixtureStatisticTypes:" + ",".join(
    str(tipo) for tipo in sorted(TIPOS_ESTADISTICA)
)
INCLUDES_TIPOS = "fixtures.statistics.type"

# Ámbito del control europeo: desde la fase de grupos o de liga hasta la final. Se decide por el
# nombre de la fase, porque el tipo que da Sportmonks no es fiable: marca como eliminatoria o como
# grupo rondas previas enteras. Un nombre que no esté aquí detiene el recuento.
FASES_DE_GRUPOS = ("Group Stage", "Group stage", "1st Group Stage", "2nd Group Stage", "League Stage")
FASES_ELIMINATORIAS = (
    "Knockout Round Play-offs", "Round of 32", "16th Finals", "Round of 16", "8th Finals",
    "Quarter-finals", "Semi-finals", "Final",
)  # fmt: skip
# Rondas previas, y las rondas de la Copa de la UEFA anteriores a su fase de grupos o de temporadas
# que no la tenían.
FASES_FUERA = (
    "Preliminary Round", "Preliminary Round - Semi-finals", "Preliminary Round - Final", "Qualifying",
    "1st Qualifying Round", "2nd Qualifying Round", "3rd Qualifying Round", "1st Round Qualifying",
    "2nd Round Qualifying", "3rd Round Qualifying", "Qualification Round 1", "Qualification Round 2",
    "Qualification Round 3", "Play-offs", "Play-off Round", "Play-offs Round", "1st Round", "2nd Round",
    "3rd Round", "4th Round", "Round of 64",
)  # fmt: skip
# En las ligas solo cuenta la fase regular. Un desempate por el descenso, como el de la Serie A
# 2022/23, no es un partido de liga.
FASES_DE_LIGA = ("Regular Season",)
FASES_FUERA_DE_LIGA = ("Relegation Decider",)
COLUMNAS_ESTADISTICAS = (
    "partidos", "con_faltas", "con_tiros", "faltas", "tiros", "tiros_puerta", "amarillas", "rojas",
    "segundas_amarillas", "penaltis",
)  # fmt: skip
COLUMNAS_EUROPA = (
    "partidos", "de_grupos", "fuera_de_ambito", "con_eventos", "goles_penalti", "penaltis_fallados",
    "rojas", "segundas_amarillas",
)  # fmt: skip
INCLUDES_EQUIPOS = "fixtures.participants;fixtures.scores;fixtures.referees.referee"

# Identificadores de la documentación de Sportmonks.
# Estados que la documentación da por acabados: FT (5), AET (7) y FT_PEN (8). En liga no hay
# prórroga, pero Sportmonks etiqueta así algunos partidos jugados (13 de La Liga 2016/17).
ESTADOS_TERMINADOS = (5, 7, 8)
ESTADO_ADJUDICADO = 17  # resuelto en los despachos
ESTADO_POR_PENALTIS = 8
ARBITRO_PRINCIPAL, ARBITRO_VAR = 6, 10
EVENTOS = {
    16: "goles_penalti",
    17: "penaltis_fallados",
    20: "rojas",
    21: "segundas_amarillas",
    19: "amarillas",
    10: "eventos_var",
    1697: "eventos_var",
}
COLUMNAS = (
    "partidos", "otros_estados", "con_arbitro", "con_var", "con_eventos", "goles_penalti",
    "penaltis_fallados", "rojas", "segundas_amarillas", "amarillas", "eventos_var", "completados",
)  # fmt: skip
COLUMNAS_FECHAS = (
    "partidos", "goles_penalti_local", "goles_penalti_visitante", "penaltis_fallados_local",
    "penaltis_fallados_visitante",
)  # fmt: skip
COLUMNAS_ESTADOS = ("partidos", "con_eventos", "con_marcador")
COLUMNAS_ENLACE = (
    "partidos", "con_equipos", "con_marcador", "eventos", "eventos_enlazados", "arbitros",
    "arbitros_con_nombre",
)  # fmt: skip


class ClaveAusente(Exception):
    """No hay clave de la API en el entorno ni en .env."""


class RespuestaConErrores(Exception):
    """La API respondió con un error en lugar de datos."""


class FaseDesconocida(Exception):
    """Una fase de competición no está clasificada como dentro o fuera del ámbito."""


class LigaInesperada(Exception):
    """El identificador de liga no corresponde al país esperado."""


def clave(entorno: Mapping[str, str] | None = None, fichero_env: Path | None = None) -> str:
    """Clave de la API. Sin argumentos, lee el entorno del proceso y el .env de la raíz."""
    if entorno is None:
        entorno = os.environ
        fichero_env = FICHERO_ENV if fichero_env is None else fichero_env
    valor = entorno.get(VARIABLE)
    if not valor and fichero_env is not None and fichero_env.is_file():
        for linea in fichero_env.read_text(encoding="utf-8").splitlines():
            nombre, separador, resto = linea.partition("=")
            if separador and nombre.strip() == VARIABLE:
                valor = resto.strip().strip("\"'")
    if not valor or not valor.strip():
        raise ClaveAusente(f"define {VARIABLE} en el entorno o en .env")
    return valor.strip()


def validar_respuesta(cuerpo: bytes) -> None:
    """Lanza si la respuesta no es JSON con el campo `data`."""
    try:
        datos = json.loads(cuerpo)
    except ValueError as error:
        raise RespuestaConErrores("la respuesta no es JSON") from error
    if not isinstance(datos, dict) or "data" not in datos:
        raise RespuestaConErrores(str(datos)[:200])


def temporadas_de(liga_json: dict, liga: str) -> list[tuple[int, int]]:
    """Año de inicio e identificador de cada temporada de una liga, por orden."""
    datos = liga_json["data"]
    if liga in PAISES_API:
        if datos["country"]["name"] != PAISES_API[liga]:
            raise LigaInesperada(f"{liga}: la API devuelve {datos['country']['name']}")
    elif NOMBRES_UEFA[liga] not in str(datos.get("name")):
        raise LigaInesperada(f"{liga}: la API devuelve {datos.get('name')}")
    return sorted((int(str(t["name"])[:4]), int(t["id"])) for t in datos["seasons"])


def _a_mano(correcciones) -> dict[int, dict[tuple[str, str], int]]:
    """Penaltis metidos a mano en partidos que faltaban en esta fuente: (medida, lado) -> valor."""
    tabla: dict[int, dict[tuple[str, str], int]] = {}
    for fila in correcciones:
        if fila["fuente"] == FUENTE and fila["motivo"] == FALTA and fila["medida"] in MEDIDAS_PENALTIS:
            partido = tabla.setdefault(int(fila["id_partido_fuente"]), {})
            partido[(fila["medida"], fila["lado"])] = int(fila["valor"])
    return tabla


def resumen_temporada(temporada_json: dict, correcciones=()) -> dict[str, int]:
    """Partidos terminados de una temporada y cuántos traen árbitro, VAR y eventos.

    Un partido terminado sin eventos que esté completado a mano en `correcciones`
    suma sus penaltis y cuenta en `completados`, no en `con_eventos`.
    """
    a_mano = _a_mano(correcciones)
    cuenta: Counter[str] = Counter()
    for partido in temporada_json["data"].get("fixtures") or []:
        if partido.get("state_id") not in ESTADOS_TERMINADOS:
            cuenta["otros_estados"] += 1
            continue
        papeles = {a.get("type_id") for a in partido.get("referees") or []}
        eventos = partido.get("events") or []
        cuenta["partidos"] += 1
        cuenta["con_arbitro"] += ARBITRO_PRINCIPAL in papeles
        cuenta["con_var"] += ARBITRO_VAR in papeles
        cuenta["con_eventos"] += bool(eventos)
        for evento in eventos:
            categoria = EVENTOS.get(evento.get("type_id"))
            if categoria:
                cuenta[categoria] += 1
        if not eventos and partido.get("id") in a_mano:
            cuenta["completados"] += 1
            for (medida, _lado), valor in a_mano[partido["id"]].items():
                cuenta[medida] += valor
    return {k: int(cuenta[k]) for k in COLUMNAS}


def penaltis_por_fecha(eventos_json: dict, equipos_json: dict, correcciones=()) -> pd.DataFrame:
    """Penaltis marcados y fallados por fecha y lado, en los partidos terminados. Sin nombres.

    Sirve para cotejar con otra fuente sin tener que casar los partidos uno a uno.
    """
    a_mano = _a_mano(correcciones)
    con_equipos = {p["id"]: p for p in equipos_json["data"].get("fixtures") or []}
    medidas = {16: "goles_penalti", 17: "penaltis_fallados"}
    fechas: dict[str, Counter[str]] = {}
    for partido in eventos_json["data"].get("fixtures") or []:
        if partido.get("state_id") not in ESTADOS_TERMINADOS:
            continue
        cuenta = fechas.setdefault(str(partido.get("starting_at"))[:10], Counter())
        cuenta["partidos"] += 1
        eventos = partido.get("events") or []
        pareja = _local_y_visitante(con_equipos.get(partido["id"]) or {})
        for evento in eventos:
            medida = medidas.get(evento.get("type_id"))
            if medida and pareja and evento.get("participant_id") in pareja:
                lado = LADOS[pareja.index(evento["participant_id"])]
                cuenta[f"{medida}_{lado}"] += 1
        if not eventos:
            for (medida, lado), valor in a_mano.get(partido["id"], {}).items():
                cuenta[f"{medida}_{lado}"] += valor
    filas = [{"fecha": f, **{k: int(c[k]) for k in COLUMNAS_FECHAS}} for f, c in sorted(fechas.items())]
    return pd.DataFrame(filas, columns=["fecha", *COLUMNAS_FECHAS])


def _local_y_visitante(partido: dict) -> tuple[int, int] | None:
    """Identificadores del local y del visitante, si el partido trae exactamente uno de cada."""
    lugares: dict[str, list[int]] = {"home": [], "away": []}
    for equipo in partido.get("participants") or []:
        lugar = (equipo.get("meta") or {}).get("location")
        if lugar in lugares:
            lugares[lugar].append(equipo["id"])
    if len(lugares["home"]) == 1 and len(lugares["away"]) == 1:
        return lugares["home"][0], lugares["away"][0]
    return None


COLUMNAS_PARTIDOS_FUENTE = (
    "id_fuente", "fecha", "local", "visitante", "id_local", "id_visitante", "goles_local",
    "goles_visitante", "estado_fuente",
)  # fmt: skip


def partidos_de(equipos_json: dict) -> pd.DataFrame:
    """Partidos de una temporada con los nombres de la fuente, su marcador final y su estado.

    Un partido sin local y visitante no lleva fila, salvo que esté jugado: entonces es un error.
    """
    filas = []
    for partido in equipos_json["data"].get("fixtures") or []:
        pareja = _local_y_visitante(partido)
        if pareja is None:
            if partido.get("state_id") in ESTADOS_TERMINADOS:
                raise RespuestaConErrores(f"partido jugado sin local y visitante: {partido.get('id')}")
            continue
        nombres = {e["id"]: e.get("name") for e in partido.get("participants") or []}
        goles = {
            m.get("participant_id"): (m.get("score") or {}).get("goals")
            for m in partido.get("scores") or []
            if m.get("description") == "CURRENT"
        }
        filas.append(
            (
                int(partido["id"]),
                date.fromisoformat(str(partido.get("starting_at"))[:10]),
                nombres[pareja[0]],
                nombres[pareja[1]],
                pareja[0],
                pareja[1],
                goles.get(pareja[0]),
                goles.get(pareja[1]),
                int(partido.get("state_id") or 0),
            )
        )
    tabla = pd.DataFrame(filas, columns=list(COLUMNAS_PARTIDOS_FUENTE))
    tabla[["goles_local", "goles_visitante"]] = tabla[["goles_local", "goles_visitante"]].astype("Int64")
    return tabla


# Amarilla, roja directa y doble amarilla.
TARJETAS = (19, 20, 21)


def _suyos(eventos: list[dict], equipo: int, tipos: tuple[int, ...], *, sobre_el_campo: bool = False) -> list[dict]:
    """Eventos de un equipo de ciertos tipos, sin las tarjetas anuladas ni las de un entrenador.

    Si se pide, tampoco las de un jugador en el banquillo. Desde 2020/21 Sportmonks anota las
    tarjetas a los entrenadores, y desde 2024/25 no las marca como de banquillo.

    Una tarjeta de banquillo que no dice a qué jugador se muestra tampoco cuenta: desde 2024/25
    llegan así, sin `coach_id`, muchas que no son de jugadores. La tarjeta sin jugador que no es
    de banquillo sí cuenta, porque esa temporada la fuente también deja sin jugador amarillas
    que football-data.co.uk da por buenas (`analisis/002-cotejo-fuentes/`).
    """
    return [
        e
        for e in eventos
        if e.get("type_id") in tipos
        and e.get("participant_id") == equipo
        and not e.get("rescinded")
        and not e.get("coach_id")
        and not (sobre_el_campo and e.get("on_bench"))
        and not (e.get("type_id") in TARJETAS and e.get("on_bench") and not (e.get("player_id") or e.get("player_name")))
    ]


def amarillas_sin_jugador(eventos: list[dict], equipo: int) -> tuple[int, int]:
    """Amarillas de un equipo que no dicen a qué jugador se muestran, y cuántas de ellas son de banquillo.

    Sin las anuladas ni las de un entrenador. Las de banquillo son las que `_suyos` no cuenta.
    """
    suyas = [
        e
        for e in eventos
        if e.get("type_id") == 19
        and e.get("participant_id") == equipo
        and not e.get("rescinded")
        and not e.get("coach_id")
        and not (e.get("player_id") or e.get("player_name"))
    ]
    return len(suyas), sum(1 for e in suyas if e.get("on_bench"))


def _cuenta(eventos: list[dict], equipo: int, tipos: tuple[int, ...]) -> int:
    """Cuántos eventos de esos tipos tiene un equipo, uno por evento."""
    return len(_suyos(eventos, equipo, tipos))


# Un penalti fallado y un gol de penalti del mismo equipo a esta distancia, en minutos, son uno repetido.
MINUTOS_DE_REPETICION = 2


def _instante(evento: dict) -> int | None:
    """Minuto del evento contando el tiempo añadido, o None si la fuente no lo da."""
    if evento.get("minute") is None:
        return None
    return int(evento["minute"]) + int(evento.get("extra_minute") or 0)


def _mismo_penalti(primero: dict, segundo: dict) -> bool:
    """Si dos eventos de penalti del mismo equipo, el primero no posterior al segundo, son un solo penalti."""
    antes, despues = _instante(primero), _instante(segundo)
    if antes is None or despues is None:
        return False
    if primero["type_id"] == segundo["type_id"]:
        return antes == despues and primero["minute"] == segundo["minute"]
    repetido = (primero["type_id"], segundo["type_id"]) == (17, 16) and despues - antes <= MINUTOS_DE_REPETICION
    return repetido and primero.get("period_id") == segundo.get("period_id")


def _penaltis(eventos: list[dict], equipo: int, tipos: tuple[int, ...]) -> int:
    """Penaltis de un equipo en un partido, contando una sola vez el que la fuente anota dos.

    Dos eventos del mismo tipo en el mismo minuto son el mismo penalti. Un penalti fallado (17)
    seguido de un gol de penalti (16) del mismo equipo a dos minutos o menos, en el mismo
    periodo, es un penalti repetido: se señaló uno. Un evento sin minuto cuenta siempre.
    """
    suyos = _suyos(eventos, equipo, tipos)
    con_minuto = sorted(
        (e for e in suyos if _instante(e) is not None), key=lambda e: (_instante(e), -e["type_id"])
    )
    contados: list[dict] = []
    for evento in con_minuto:
        if not any(_mismo_penalti(anterior, evento) for anterior in contados):
            contados.append(evento)
    return len(contados) + len(suyos) - len(con_minuto)


def _expulsiones(eventos: list[dict], equipo: int) -> int:
    """Expulsiones de un equipo sobre el campo: roja directa (20) y doble amarilla (21).

    A un jugador solo se le expulsa una vez por partido: si la fuente lo anota dos veces, cuenta
    una. Las que no dicen de quién son cuentan todas.
    """
    quienes = [e.get("player_id") or e.get("player_name") for e in _suyos(eventos, equipo, (20, 21), sobre_el_campo=True)]
    return len({q for q in quienes if q}) + sum(1 for q in quienes if not q)


def leer(
    eventos_json: dict,
    equipos_json: dict,
    liga: str,
    temporada: int,
    tabla: pd.DataFrame,
    correcciones=(),
    fases_json: dict | None = None,
    despachos=(),
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Partidos y recuentos de una liga y temporada, en el esquema común.

    Con `fases_json` solo entran los partidos de la fase regular; una fase que no esté
    clasificada detiene la lectura.

    Un partido jugado con eventos lleva penaltis, expulsiones y amarillas de los dos equipos,
    también los ceros, y además los goles de penalti, que solo sirven para cotejar con otra
    fuente. Uno sin eventos solo lleva los penaltis si está completado a mano en
    `correcciones`. Uno resuelto en los despachos lleva su fila de partido y ningún recuento:
    lo es el que la fuente marca así y el que da por terminado y está en la lista de `despachos`
    (`datos/despachos.csv`). Los aplazados y cancelados no llevan fila.
    """
    a_mano = _a_mano(correcciones)
    resueltos = resueltos_en_despachos(despachos, FUENTE)
    eventos_de = {p["id"]: p.get("events") or [] for p in eventos_json["data"].get("fixtures") or []}
    arbitro_de = {}
    for partido in equipos_json["data"].get("fixtures") or []:
        nombres = [
            (a.get("referee") or {}).get("name")
            for a in partido.get("referees") or []
            if a.get("type_id") == ARBITRO_PRINCIPAL
        ]
        arbitro_de[partido["id"]] = next((n for n in nombres if n), None)
    fuera_de_liga: set[int] = set()
    if fases_json is not None:
        nombres_de_fase = {f["id"]: f.get("name") for f in fases_json["data"].get("stages") or []}
        for partido in equipos_json["data"].get("fixtures") or []:
            fase = nombres_de_fase.get(partido.get("stage_id"))
            if fase in FASES_FUERA_DE_LIGA:
                fuera_de_liga.add(partido["id"])
            elif fase not in FASES_DE_LIGA:
                raise FaseDesconocida(f"{liga} {temporada}: {fase}")
    partidos, recuentos = [], []
    vistos: dict[str, str] = {}
    for f in partidos_de(equipos_json).itertuples(index=False):
        if f.id_fuente in fuera_de_liga:
            continue
        if f.estado_fuente == ESTADO_ADJUDICADO:
            estado = "despachos"
        elif f.estado_fuente in ESTADOS_TERMINADOS:
            estado = "despachos" if f.id_fuente in resueltos else "jugado"
        else:
            continue
        if pd.isna(f.goles_local) or pd.isna(f.goles_visitante):
            raise RespuestaConErrores(f"partido {f.id_fuente} sin marcador final")
        local = clave_de(f.local, FUENTE, liga, tabla)
        visitante = clave_de(f.visitante, FUENTE, liga, tabla)
        identificador = id_partido(liga, temporada, local, visitante)
        este = f"{f.id_fuente} ({f.fecha}, estado {f.estado_fuente})"
        if identificador in vistos:
            raise RespuestaConErrores(
                f"{liga} {temporada}: partido repetido en la fuente: {vistos[identificador]} y {este}"
            )
        vistos[identificador] = este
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
                "estado": estado,
                "arbitro": arbitro_de.get(f.id_fuente),
                "fuente": FUENTE,
            }
        )
        if estado != "jugado":
            continue
        eventos = eventos_de.get(f.id_fuente, [])
        lados = (("local", local, f.id_local), ("visitante", visitante, f.id_visitante))
        if eventos:
            for _lado, clave, equipo in lados:
                recuentos += [
                    (identificador, clave, "penaltis_favor", _penaltis(eventos, equipo, (16, 17)), FUENTE),
                    (identificador, clave, "expulsiones", _expulsiones(eventos, equipo), FUENTE),
                    (identificador, clave, "amarillas", _cuenta(eventos, equipo, (19,)), FUENTE),
                    (identificador, clave, "goles_penalti", _penaltis(eventos, equipo, (16,)), FUENTE),
                ]
        elif f.id_fuente in a_mano:
            for lado, clave, _equipo in lados:
                suyos = {m: v for (m, su_lado), v in a_mano[f.id_fuente].items() if su_lado == lado}
                recuentos.append((identificador, clave, "penaltis_favor", sum(suyos.values()), FUENTE))
                if "goles_penalti" in suyos:
                    recuentos.append((identificador, clave, "goles_penalti", suyos["goles_penalti"], FUENTE))
    tabla_partidos = pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS))
    tabla_partidos["arbitro"] = tabla_partidos["arbitro"].astype(object)
    tabla_recuentos = pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS))
    validar_partidos(tabla_partidos)
    validar_recuentos(tabla_recuentos)
    return tabla_partidos, tabla_recuentos


# Control europeo. Un club que no es de las cinco ligas recibe como clave su identificador en
# Sportmonks con este prefijo; los de las cinco ligas conservan la suya.
PREFIJO_CLAVE_NUEVA = "sm-"
# Campo neutral: una eliminatoria a partido único, como la final o las rondas de agosto de 2020.
PARTIDO_UNICO = "1/1"
TIPO_FALTAS = 56
PENALTIS_EN_JUEGO = (16, 17)
MEDIDAS_EUROPA = ("penaltis_favor", "expulsiones", "amarillas", "faltas")
COLUMNAS_RESUMEN_EUROPA = (
    "liga", "temporadas", "partidos", "de_grupos", "neutrales", "no_jugados", "de_las_cinco_ligas",
    "otros_clubes", *MEDIDAS_EUROPA,
)  # fmt: skip


class ClaveRepetida(Exception):
    """Un mismo equipo de la fuente lleva a dos claves distintas."""


def identificadores_de(ligas, tabla: pd.DataFrame) -> dict[int, str]:
    """La clave de cada equipo de las cinco ligas, por su identificador en Sportmonks.

    `ligas` da pares de liga y tabla de `partidos_de`. Solo cuentan los partidos jugados o
    resueltos en los despachos, que son los que entran en la ingesta de liga.
    """
    claves: dict[int, str] = {}
    for liga, partidos in ligas:
        cuentan = partidos[partidos["estado_fuente"].isin((*ESTADOS_TERMINADOS, ESTADO_ADJUDICADO))]
        pares = set(zip(cuentan["id_local"], cuentan["local"], strict=True)) | set(
            zip(cuentan["id_visitante"], cuentan["visitante"], strict=True)
        )
        for identificador, nombre in pares:
            suya = clave_de(nombre, FUENTE, liga, tabla)
            if claves.setdefault(int(identificador), suya) != suya:
                raise ClaveRepetida(f"el equipo {identificador} de Sportmonks lleva a dos claves")
    return claves


def faltas_aptas(estadisticas_json: dict, fases_json: dict) -> bool:
    """Si las faltas de una competición y temporada cumplen los criterios de la sección 14.

    El 98 % de los partidos trae las de los dos equipos y la media por partido es verosímil.
    """
    r = resumen_estadisticas(estadisticas_json, fases_json)
    return es_apta(r["con_faltas"], r["partidos"]) and faltas_verosimiles(r["faltas"], r["con_faltas"])


def leer_europa(
    eventos_json: dict,
    equipos_json: dict,
    fases_json: dict,
    competicion: str,
    temporada: int,
    claves: Mapping[int, str],
    estadisticas_json: dict | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Partidos y recuentos de una competición europea y temporada, desde la fase de grupos.

    El esquema es el común más la fase (`grupos` o `eliminatorias`) y si el campo es neutral, que
    aquí es una eliminatoria a partido único. `claves` da la clave de los clubes de las cinco
    ligas por su identificador en Sportmonks; los demás reciben `sm-` y su identificador. El
    árbitro no entra: el control europeo no lo usa.

    Un partido jugado con eventos lleva penaltis, expulsiones y amarillas de los dos equipos,
    también los ceros. Los penaltis son los señalados en juego, prórroga incluida: la tanda, que
    Sportmonks anota con otros tipos de evento, no cuenta. Con `estadisticas_json`, y solo si la
    temporada cumple los criterios de las faltas, cada equipo lleva además las suyas. Una fase
    sin clasificar o un emparejamiento repetido dentro de una fase detienen la lectura.
    """
    fases = {f["id"]: f.get("name") for f in fases_json["data"].get("stages") or []}
    en_bruto = {p["id"]: p for p in equipos_json["data"].get("fixtures") or []}
    eventos_de = {p["id"]: p.get("events") or [] for p in eventos_json["data"].get("fixtures") or []}
    faltas_de: dict[int, dict[str, int]] = {}
    if estadisticas_json is not None and faltas_aptas(estadisticas_json, fases_json):
        for partido in estadisticas_json["data"].get("fixtures") or []:
            faltas_de[partido["id"]] = {
                d.get("location"): int(d["data"]["value"])
                for d in partido.get("statistics") or []
                if d.get("type_id") == TIPO_FALTAS and (d.get("data") or {}).get("value") is not None
            }
    partidos, recuentos = [], []
    vistos: dict[str, str] = {}
    for f in partidos_de(equipos_json).itertuples(index=False):
        if f.estado_fuente in ESTADOS_TERMINADOS:
            estado = "jugado"
        elif f.estado_fuente == ESTADO_ADJUDICADO:
            estado = "despachos"
        else:
            continue
        bruto = en_bruto[f.id_fuente]
        nombre_de_fase = fases.get(bruto.get("stage_id"))
        try:
            fase = ambito_de(nombre_de_fase)
        except FaseDesconocida:
            raise FaseDesconocida(f"{competicion} {temporada}: {nombre_de_fase}") from None
        if fase == "fuera":
            continue
        if pd.isna(f.goles_local) or pd.isna(f.goles_visitante):
            raise RespuestaConErrores(f"partido {f.id_fuente} sin marcador final")
        unico = bruto.get("leg") == PARTIDO_UNICO
        if unico and f.estado_fuente == ESTADO_POR_PENALTIS and f.goles_local != f.goles_visitante:
            raise RespuestaConErrores(
                f"partido {f.id_fuente}: partido único decidido por penaltis sin empate en el marcador"
            )
        local = claves.get(f.id_local, f"{PREFIJO_CLAVE_NUEVA}{f.id_local}")
        visitante = claves.get(f.id_visitante, f"{PREFIJO_CLAVE_NUEVA}{f.id_visitante}")
        identificador = id_partido_europeo(competicion, temporada, fase, local, visitante)
        este = f"{f.id_fuente} ({f.fecha}, estado {f.estado_fuente})"
        if identificador in vistos:
            raise RespuestaConErrores(
                f"{competicion} {temporada}: partido repetido en la fuente: {vistos[identificador]} y {este}"
            )
        vistos[identificador] = este
        partidos.append(
            {
                "id_partido": identificador,
                "liga": competicion,
                "temporada": temporada,
                "fecha": f.fecha,
                "local": local,
                "visitante": visitante,
                "goles_local": int(f.goles_local),
                "goles_visitante": int(f.goles_visitante),
                "estado": estado,
                "arbitro": None,
                "fuente": FUENTE,
                "fase": fase,
                "neutral": fase == "eliminatorias" and unico,
            }
        )
        if estado != "jugado":
            continue
        eventos = eventos_de.get(f.id_fuente, [])
        faltas = faltas_de.get(f.id_fuente, {})
        for lado, suya, equipo in (("home", local, f.id_local), ("away", visitante, f.id_visitante)):
            if eventos:
                recuentos += [
                    (identificador, suya, "penaltis_favor", _penaltis(eventos, equipo, PENALTIS_EN_JUEGO), FUENTE),
                    (identificador, suya, "expulsiones", _expulsiones(eventos, equipo), FUENTE),
                    (identificador, suya, "amarillas", _cuenta(eventos, equipo, (19,)), FUENTE),
                ]
            if lado in faltas:
                recuentos.append((identificador, suya, "faltas", faltas[lado], FUENTE))
    tabla_partidos = pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS_EUROPA))
    tabla_partidos["arbitro"] = tabla_partidos["arbitro"].astype(object)
    tabla_partidos["neutral"] = tabla_partidos["neutral"].astype(bool)
    tabla_recuentos = pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS))
    validar_partidos(tabla_partidos, europa=True)
    validar_recuentos(tabla_recuentos)
    return tabla_partidos, tabla_recuentos


def penaltis_en_juego_con_tanda(eventos_json: dict, fases_json: dict) -> list[int]:
    """Penaltis en juego, marcados o fallados, de cada partido en ámbito decidido por penaltis.

    Sirve para comprobar que la tanda no entra en el recuento: Sportmonks la anota con otros tipos
    de evento y, si la anotara como penaltis en juego, aquí saldrían partidos con cinco o más.
    """
    nombres = {f["id"]: f.get("name") for f in fases_json["data"].get("stages") or []}
    return [
        sum(1 for e in partido.get("events") or [] if e.get("type_id") in PENALTIS_EN_JUEGO)
        for partido in eventos_json["data"].get("fixtures") or []
        if partido.get("state_id") == ESTADO_POR_PENALTIS
        and ambito_de(nombres.get(partido.get("stage_id"))) != "fuera"
    ]


def resumen_de_europa(partidos: pd.DataFrame, recuentos: pd.DataFrame) -> pd.DataFrame:
    """Por competición: temporadas, partidos, clubes y filas de cada medida.

    Solo cuenta filas: no lleva nombres ni suma ninguna medida.
    """
    por_competicion = partidos.groupby("liga").agg(
        temporadas=("temporada", "nunique"),
        partidos=("id_partido", "count"),
        de_grupos=("fase", lambda s: int((s == "grupos").sum())),
        neutrales=("neutral", lambda s: int(s.sum())),
        no_jugados=("estado", lambda s: int((s != "jugado").sum())),
    )
    clubes = pd.concat(
        [
            partidos[["liga", "local"]].set_axis(["liga", "equipo"], axis=1),
            partidos[["liga", "visitante"]].set_axis(["liga", "equipo"], axis=1),
        ]
    ).drop_duplicates()
    nuevo = clubes["equipo"].str.startswith(PREFIJO_CLAVE_NUEVA)
    por_competicion["de_las_cinco_ligas"] = clubes[~nuevo].groupby("liga").size()
    por_competicion["otros_clubes"] = clubes[nuevo].groupby("liga").size()
    con_liga = recuentos.merge(partidos[["id_partido", "liga"]], on="id_partido")
    filas = con_liga.groupby(["liga", "medida"]).size().unstack(fill_value=0)
    tabla = por_competicion.join(filas.reindex(columns=list(MEDIDAS_EUROPA), fill_value=0))
    return tabla.fillna(0).astype(int).reset_index()[list(COLUMNAS_RESUMEN_EUROPA)]


def _valores(datos: list[dict], tipo: int) -> list[int]:
    """Valores de un tipo de estadística entre los datos de un equipo; un dato sin valor no cuenta."""
    valores = [(d.get("data") or {}).get("value") for d in datos if d.get("type_id") == tipo]
    return [int(v) for v in valores if v is not None]


def leer_estadisticas(
    estadisticas_json: dict,
    equipos_json: dict,
    liga: str,
    temporada: int,
    tabla: pd.DataFrame,
    fases_json: dict,
    despachos=(),
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Partidos y recuentos de una liga y temporada según las estadísticas por equipo.

    Solo da recuentos si la temporada cumple los criterios de las faltas (`faltas_aptas`), que es
    la señal de que las estadísticas están completas. La fuente no siempre anota el cero de los
    penaltis y las rojas: un equipo que trae alguna estadística y ninguna de esas lleva un cero,
    y uno sin ninguna estadística no lleva recuentos. Ese cero solo vale si la liga y temporada
    trae algún dato con valor de esa medida; si no trae ninguno, la medida falta y no lleva filas.
    Las faltas no llevan ese cero (`SIN_CERO`): un equipo sin el dato no tiene fila de faltas.
    """
    sin_eventos = {"data": {"fixtures": []}}
    partidos, _ = leer(
        sin_eventos, equipos_json, liga, temporada, tabla, fases_json=fases_json, despachos=despachos
    )
    partidos = partidos.assign(arbitro=None, fuente=FUENTE_ESTADISTICAS)
    partidos["arbitro"] = partidos["arbitro"].astype(object)
    recuentos = []
    if faltas_aptas(estadisticas_json, fases_json):
        fases = {f["id"]: f.get("name") for f in fases_json["data"].get("stages") or []}
        de_la_fuente = {f.id_fuente: f for f in partidos_de(equipos_json).itertuples(index=False)}
        jugados = set(partidos.loc[partidos["estado"] == "jugado", "id_partido"])
        de_cada_equipo = []
        for partido in estadisticas_json["data"].get("fixtures") or []:
            f = de_la_fuente.get(partido["id"])
            if f is None or partido.get("state_id") not in ESTADOS_TERMINADOS:
                continue
            if fases.get(partido.get("stage_id")) in FASES_FUERA_DE_LIGA:
                continue
            local = clave_de(f.local, FUENTE, liga, tabla)
            visitante = clave_de(f.visitante, FUENTE, liga, tabla)
            identificador = id_partido(liga, temporada, local, visitante)
            if identificador not in jugados:
                continue
            for lado, suya in (("home", local), ("away", visitante)):
                suyas = [d for d in partido.get("statistics") or [] if d.get("location") == lado]
                if suyas:
                    de_cada_equipo.append((identificador, suya, suyas))
        presentes = {
            tipo for _, _, suyas in de_cada_equipo for tipo in MEDIDAS_DE_ESTADISTICAS if _valores(suyas, tipo)
        }
        for identificador, suya, suyas in de_cada_equipo:
            for tipo, medida in MEDIDAS_DE_ESTADISTICAS.items():
                valores = _valores(suyas, tipo)
                if tipo not in presentes or (medida in SIN_CERO and not valores):
                    continue
                recuentos.append((identificador, suya, medida, sum(valores), FUENTE_ESTADISTICAS))
    tabla_recuentos = pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS))
    validar_partidos(partidos)
    validar_recuentos(tabla_recuentos)
    return partidos, tabla_recuentos


def partidos_sin_eventos(temporada_json: dict) -> list[int]:
    """Identificadores de los partidos jugados de una temporada que no traen ningún evento."""
    return [
        int(p["id"])
        for p in temporada_json["data"].get("fixtures") or []
        if p.get("state_id") in ESTADOS_TERMINADOS and not p.get("events")
    ]


def ambito_de(fase: str) -> str:
    """Si una fase es de grupos, eliminatoria o queda fuera del control europeo."""
    if fase in FASES_DE_GRUPOS:
        return "grupos"
    if fase in FASES_ELIMINATORIAS:
        return "eliminatorias"
    if fase in FASES_FUERA:
        return "fuera"
    raise FaseDesconocida(str(fase))


def resumen_europeo(eventos_json: dict, fases_json: dict) -> dict[str, int]:
    """Partidos terminados de una competición europea desde la fase de grupos, y sus eventos."""
    nombres = {f["id"]: f.get("name") for f in fases_json["data"].get("stages") or []}
    cuenta: Counter[str] = Counter()
    for partido in eventos_json["data"].get("fixtures") or []:
        if partido.get("state_id") not in ESTADOS_TERMINADOS:
            continue
        if partido.get("stage_id") not in nombres:
            raise FaseDesconocida(f"partido {partido.get('id')} sin fase conocida")
        ambito = ambito_de(nombres[partido["stage_id"]])
        if ambito == "fuera":
            cuenta["fuera_de_ambito"] += 1
            continue
        eventos = partido.get("events") or []
        cuenta["partidos"] += 1
        cuenta["de_grupos"] += ambito == "grupos"
        cuenta["con_eventos"] += bool(eventos)
        for evento in eventos:
            categoria = EVENTOS.get(evento.get("type_id"))
            if categoria in COLUMNAS_EUROPA:
                cuenta[categoria] += 1
    return {k: int(cuenta[k]) for k in COLUMNAS_EUROPA}


def _en_ambito(fase: str) -> bool:
    """Si un partido de esa fase cuenta: fase regular de una liga, o Europa desde la fase de grupos."""
    if fase in FASES_DE_LIGA:
        return True
    if fase in FASES_FUERA_DE_LIGA:
        return False
    return ambito_de(fase) != "fuera"


def resumen_estadisticas(estadisticas_json: dict, fases_json: dict) -> dict[str, int]:
    """Partidos terminados en ámbito, cuántos traen faltas y tiros de los dos equipos, y los totales.

    Las tarjetas y los penaltis solo traen fila cuando no son cero, así que de ellos se da el total.
    """
    nombres = {f["id"]: f.get("name") for f in fases_json["data"].get("stages") or []}
    cuenta: Counter[str] = Counter()
    for partido in estadisticas_json["data"].get("fixtures") or []:
        if partido.get("state_id") not in ESTADOS_TERMINADOS:
            continue
        if not _en_ambito(nombres.get(partido.get("stage_id"))):
            continue
        cuenta["partidos"] += 1
        lados: dict[str, set[str]] = {}
        for dato in partido.get("statistics") or []:
            medida = TIPOS_ESTADISTICA.get(dato.get("type_id"))
            if medida is None:
                continue
            cuenta[medida] += int((dato.get("data") or {}).get("value") or 0)
            lados.setdefault(medida, set()).add(dato.get("location"))
        cuenta["con_faltas"] += lados.get("faltas", set()) >= {"home", "away"}
        cuenta["con_tiros"] += lados.get("tiros", set()) >= {"home", "away"}
    return {k: int(cuenta[k]) for k in COLUMNAS_ESTADISTICAS}


def fases_temporada(eventos_json: dict, fases_json: dict) -> list[dict]:
    """Por fase de una competición: partidos terminados y cuántos traen eventos. Sin nombres de equipo."""
    fases = sorted(fases_json["data"].get("stages") or [], key=lambda f: f.get("sort_order") or 0)
    cuentas: dict[int, Counter[str]] = {f["id"]: Counter() for f in fases}
    for partido in eventos_json["data"].get("fixtures") or []:
        if partido.get("state_id") not in ESTADOS_TERMINADOS:
            continue
        cuenta = cuentas.setdefault(partido.get("stage_id") if partido.get("stage_id") in cuentas else 0, Counter())
        cuenta["partidos"] += 1
        cuenta["con_eventos"] += bool(partido.get("events"))
    filas = [
        {"fase": f.get("name"), "tipo": int(f.get("type_id") or 0), **{k: int(cuentas[f["id"]][k]) for k in ("partidos", "con_eventos")}}
        for f in fases
    ]
    if 0 in cuentas:
        filas.append({"fase": "(sin fase)", "tipo": 0, **{k: int(cuentas[0][k]) for k in ("partidos", "con_eventos")}})
    return filas


def _con_marcador(partido: dict) -> bool:
    """Si el partido trae local, visitante y el marcador final de los dos."""
    pareja = _local_y_visitante(partido)
    finales = {
        m.get("participant_id") for m in partido.get("scores") or [] if m.get("description") == "CURRENT"
    }
    return pareja is not None and set(pareja) <= finales


def estados_temporada(eventos_json: dict, equipos_json: dict) -> dict[int, dict[str, int]]:
    """Por estado del partido: cuántos hay, cuántos traen eventos y cuántos marcador final."""
    con_equipos = {p["id"]: p for p in equipos_json["data"].get("fixtures") or []}
    cuentas: dict[int, Counter[str]] = {}
    for partido in eventos_json["data"].get("fixtures") or []:
        cuenta = cuentas.setdefault(int(partido.get("state_id") or 0), Counter())
        cuenta["partidos"] += 1
        cuenta["con_eventos"] += bool(partido.get("events"))
        cuenta["con_marcador"] += _con_marcador(con_equipos.get(partido["id"]) or {})
    return {e: {k: int(c[k]) for k in COLUMNAS_ESTADOS} for e, c in sorted(cuentas.items())}


def enlace_temporada(eventos_json: dict, equipos_json: dict) -> dict[str, int]:
    """Cuántos partidos terminados y eventos pueden atribuirse a un equipo. Sin nombres."""
    con_equipos = {p["id"]: p for p in equipos_json["data"].get("fixtures") or []}
    cuenta: Counter[str] = Counter()
    for partido in eventos_json["data"].get("fixtures") or []:
        if partido.get("state_id") not in ESTADOS_TERMINADOS:
            continue
        cuenta["partidos"] += 1
        eventos = partido.get("events") or []
        cuenta["eventos"] += len(eventos)
        otro = con_equipos.get(partido["id"]) or {}
        principales = [a for a in otro.get("referees") or [] if a.get("type_id") == ARBITRO_PRINCIPAL]
        cuenta["arbitros"] += len(principales)
        cuenta["arbitros_con_nombre"] += sum(bool((a.get("referee") or {}).get("name")) for a in principales)
        pareja = _local_y_visitante(otro)
        if pareja is None:
            continue
        cuenta["con_equipos"] += 1
        cuenta["con_marcador"] += _con_marcador(otro)
        cuenta["eventos_enlazados"] += sum(e.get("participant_id") in pareja for e in eventos)
    return {k: int(cuenta[k]) for k in COLUMNAS_ENLACE}


def filas_matriz(resumen: pd.DataFrame) -> pd.DataFrame:
    """Filas de `matriz.csv`: árbitro, árbitro de VAR y las medidas que salen de eventos."""
    filas = []
    for r in resumen.itertuples(index=False):
        for medida, con_dato in (("arbitro", r.con_arbitro), ("arbitro_var", r.con_var)):
            filas.append(
                {
                    "fuente": FUENTE,
                    "medida": medida,
                    "liga": r.liga,
                    "temporada": r.temporada,
                    "partidos_jugados": r.esperados,
                    "partidos_con_dato": con_dato,
                    "cobertura": round(con_dato / r.esperados, 4),
                    "apta": es_apta(con_dato, r.esperados),
                }
            )
    de_arbitros = pd.DataFrame(filas, columns=CABECERA_MATRIZ.split(","))
    return pd.concat([de_arbitros, filas_de_eventos(resumen, FUENTE)], ignore_index=True)


def _ruta_liga(liga: str) -> Path:
    return BRUTO / f"league_{liga}.json"


def _ruta_temporada(liga: str, temporada: int) -> Path:
    return BRUTO / f"season_{liga}_{temporada}.json"


def _ruta_equipos(liga: str, temporada: int) -> Path:
    return BRUTO / f"equipos_{liga}_{temporada}.json"


def _ruta_partido(identificador: int) -> Path:
    return BRUTO / f"partido_{identificador}.json"


def _ruta_fases(liga: str, temporada: int) -> Path:
    return BRUTO / f"fases_{liga}_{temporada}.json"


def _ruta_estadisticas(liga: str, temporada: int) -> Path:
    return BRUTO / f"estadisticas_{liga}_{temporada}.json"


def _ruta_tipos(liga: str, temporada: int) -> Path:
    return BRUTO / f"tipos_{liga}_{temporada}.json"


def _relativa(ruta: Path) -> str:
    return ruta.relative_to(RAIZ).as_posix()


def _leer_json(ruta: Path) -> dict:
    return json.loads(ruta_verificada(_relativa(ruta)).read_text(encoding="utf-8"))


def _bajar(url: str, destino: Path, cabeceras: Mapping[str, str], *, de_nuevo: bool = False) -> bool:
    """Baja el fichero si no está ya anotado y verificado. Con `de_nuevo` lo vuelve a pedir:
    si el contenido cambió, `descargar` conserva el anterior con su huella en el nombre."""
    try:
        if de_nuevo:
            raise NoRegistrado(_relativa(destino))
        ruta_verificada(_relativa(destino))
        return False
    except (NoRegistrado, HuellaDistinta):
        descargar(
            url,
            destino,
            fuente=FUENTE,
            licencia=LICENCIA,
            tipo="json",
            cabeceras=cabeceras,
            validar=validar_respuesta,
        )
        return True


def _descargar_ligas(cabeceras: Mapping[str, str]) -> int:
    return sum(
        _bajar(f"{BASE}/leagues/{identificador}?include=seasons;country", _ruta_liga(liga), cabeceras)
        for liga, identificador in {**LIGAS_API, **COMPETICIONES_UEFA}.items()
    )


def _descargar_temporadas(
    cabeceras: Mapping[str, str], liga: str, desde: int, hasta: int, maximo: int, *, que: str = "temporadas",
    de_nuevo: bool = False,
) -> int:
    """Una petición por temporada: sus eventos y árbitros, sus equipos y marcadores o sus fases."""
    includes, ruta = {
        "temporadas": (INCLUDES, _ruta_temporada),
        "equipos": (INCLUDES_EQUIPOS, _ruta_equipos),
        "fases": (INCLUDES_FASES, _ruta_fases),
        "estadisticas": (INCLUDES_ESTADISTICAS, _ruta_estadisticas),
        "tipos": (INCLUDES_TIPOS, _ruta_tipos),
    }[que]
    nuevos = 0
    for temporada, identificador in temporadas_de(_leer_json(_ruta_liga(liga)), liga):
        if not max(desde, TEMPORADA_MIN) <= temporada <= min(hasta, TEMPORADA_MAX):
            continue
        if nuevos >= maximo:
            break
        direccion = f"{BASE}/seasons/{identificador}?include={includes}"
        nuevos += _bajar(direccion, ruta(liga, temporada), cabeceras, de_nuevo=de_nuevo)
    return nuevos


def resumen_desde_bruto() -> pd.DataFrame:
    """Resumen por liga y temporada de los ficheros de temporada anotados en el manifiesto."""
    correcciones = cargar_correcciones()
    filas = []
    for liga in LIGAS:
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                datos = _leer_json(_ruta_temporada(liga, temporada))
            except NoRegistrado:
                continue
            n = equipos_esperados(liga, temporada)
            filas.append(
                {
                    "liga": liga,
                    "temporada": temporada,
                    "esperados": n * (n - 1),
                    **resumen_temporada(datos, correcciones),
                }
            )
    return pd.DataFrame(filas, columns=["liga", "temporada", "esperados", *COLUMNAS])


def _descargar_sueltos(
    cabeceras: Mapping[str, str], liga: str, desde: int, hasta: int, maximo: int
) -> tuple[int, int, int]:
    """Pide uno a uno los partidos jugados sin eventos, por si la petición por temporada los perdió.

    Devuelve cuántos hay sin eventos, cuántos están ya pedidos y cuántos de esos traen eventos.
    """
    sin_eventos = pedidos = con_eventos = nuevos = 0
    for temporada in range(max(desde, TEMPORADA_MIN), min(hasta, TEMPORADA_MAX) + 1):
        try:
            datos = _leer_json(_ruta_temporada(liga, temporada))
        except NoRegistrado:
            continue
        for identificador in partidos_sin_eventos(datos):
            sin_eventos += 1
            ruta = _ruta_partido(identificador)
            if nuevos < maximo:
                nuevos += _bajar(f"{BASE}/fixtures/{identificador}?include=events", ruta, cabeceras)
            try:
                partido = _leer_json(ruta)
            except NoRegistrado:
                continue
            pedidos += 1
            con_eventos += bool(partido["data"].get("events"))
    return sin_eventos, pedidos, con_eventos


def _temporadas_con_los_dos_ficheros():
    """Liga, temporada y los dos JSON de cada temporada que tiene anotados ambos ficheros."""
    for liga in LIGAS:
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                eventos = _leer_json(_ruta_temporada(liga, temporada))
                equipos = _leer_json(_ruta_equipos(liga, temporada))
            except NoRegistrado:
                continue
            yield liga, temporada, eventos, equipos


def fases_desde_bruto() -> pd.DataFrame:
    """Partidos por competición, temporada y fase, de los ficheros anotados."""
    filas = []
    for liga in (*LIGAS_API, *COMPETICIONES_UEFA):
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                eventos = _leer_json(_ruta_temporada(liga, temporada))
                fases = _leer_json(_ruta_fases(liga, temporada))
            except NoRegistrado:
                continue
            filas += [{"liga": liga, "temporada": temporada, **f} for f in fases_temporada(eventos, fases)]
    return pd.DataFrame(filas, columns=["liga", "temporada", "fase", "tipo", "partidos", "con_eventos"])


def europa_desde_bruto() -> pd.DataFrame:
    """Resumen por competición europea y temporada, desde la fase de grupos."""
    filas = []
    for liga in COMPETICIONES_UEFA:
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                eventos = _leer_json(_ruta_temporada(liga, temporada))
                fases = _leer_json(_ruta_fases(liga, temporada))
            except NoRegistrado:
                continue
            filas.append({"liga": liga, "temporada": temporada, **resumen_europeo(eventos, fases)})
    return pd.DataFrame(filas, columns=["liga", "temporada", *COLUMNAS_EUROPA])


def estadisticas_desde_bruto() -> pd.DataFrame:
    """Resumen de las estadísticas por competición y temporada, de los ficheros anotados."""
    filas = []
    for liga in (*LIGAS_API, *COMPETICIONES_UEFA):
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                estadisticas = _leer_json(_ruta_estadisticas(liga, temporada))
                fases = _leer_json(_ruta_fases(liga, temporada))
            except NoRegistrado:
                continue
            filas.append({"liga": liga, "temporada": temporada, **resumen_estadisticas(estadisticas, fases)})
    return pd.DataFrame(filas, columns=["liga", "temporada", *COLUMNAS_ESTADISTICAS])


def amarillas_sin_jugador_desde_bruto() -> pd.DataFrame:
    """Por equipo y partido de liga, las amarillas sin jugador y cuántas son de banquillo; solo donde hay alguna."""
    tabla = cargar_equivalencias()
    filas = []
    for liga, temporada, eventos, equipos in _temporadas_con_los_dos_ficheros():
        fases = _leer_json(_ruta_fases(liga, temporada))
        nombres_de_fase = {f["id"]: f.get("name") for f in fases["data"].get("stages") or []}
        fase_de = {p["id"]: nombres_de_fase.get(p.get("stage_id")) for p in equipos["data"].get("fixtures") or []}
        eventos_de = {p["id"]: p.get("events") or [] for p in eventos["data"].get("fixtures") or []}
        for f in partidos_de(equipos).itertuples(index=False):
            if fase_de.get(f.id_fuente) in FASES_FUERA_DE_LIGA:
                continue
            local, visitante = clave_de(f.local, FUENTE, liga, tabla), clave_de(f.visitante, FUENTE, liga, tabla)
            identificador = id_partido(liga, temporada, local, visitante)
            for clave, equipo in ((local, f.id_local), (visitante, f.id_visitante)):
                sin_jugador, de_banquillo = amarillas_sin_jugador(eventos_de.get(f.id_fuente, []), equipo)
                if sin_jugador:
                    filas.append((identificador, clave, sin_jugador, de_banquillo))
    return pd.DataFrame(filas, columns=["id_partido", "equipo", "sin_jugador", "de_banquillo"])


def penaltis_por_fecha_desde_bruto(liga: str, temporada: int) -> pd.DataFrame:
    """Penaltis por fecha y lado de una liga y temporada, con las correcciones a mano."""
    eventos = _leer_json(_ruta_temporada(liga, temporada))
    equipos = _leer_json(_ruta_equipos(liga, temporada))
    return penaltis_por_fecha(eventos, equipos, cargar_correcciones())


def enlace_desde_bruto() -> pd.DataFrame:
    """Enlace por liga y temporada, donde están anotados los dos ficheros de la temporada."""
    filas = [
        {"liga": liga, "temporada": temporada, **enlace_temporada(eventos, equipos)}
        for liga, temporada, eventos, equipos in _temporadas_con_los_dos_ficheros()
    ]
    return pd.DataFrame(filas, columns=["liga", "temporada", *COLUMNAS_ENLACE])


def estados_desde_bruto() -> pd.DataFrame:
    """Partidos por liga, temporada y estado, con cuántos traen eventos y marcador."""
    filas = [
        {"liga": liga, "temporada": temporada, "estado": estado, **cuenta}
        for liga, temporada, eventos, equipos in _temporadas_con_los_dos_ficheros()
        for estado, cuenta in estados_temporada(eventos, equipos).items()
    ]
    return pd.DataFrame(filas, columns=["liga", "temporada", "estado", *COLUMNAS_ESTADOS])


def matriz_desde_bruto() -> pd.DataFrame:
    resumen = resumen_desde_bruto()
    if resumen.empty:
        return pd.DataFrame(columns=CABECERA_MATRIZ.split(","))
    return filas_matriz(resumen)


def _resumen() -> int:
    resumen = resumen_desde_bruto()
    resumen.to_csv(TEMPORADAS_CSV, index=False, lineterminator="\n")
    print(f"{len(resumen)} filas en {TEMPORADAS_CSV.name}")
    return 0


def votos_de_liga(liga: str) -> pd.DataFrame:
    """Votos de cada nombre de Sportmonks por cada clave, sumando todas las temporadas de una liga.

    La referencia son los partidos ya ingeridos de football-data.co.uk.
    """
    referencia = pd.read_parquet(RAIZ / "datos" / "intermedio" / "football_data" / "partidos.parquet")
    referencia = referencia[referencia["liga"] == liga].copy()
    referencia["fecha"] = pd.to_datetime(referencia["fecha"]).dt.date
    partes = []
    for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
        try:
            de_la_fuente = partidos_de(_leer_json(_ruta_equipos(liga, temporada)))
        except NoRegistrado:
            continue
        jugados = de_la_fuente[
            de_la_fuente["estado_fuente"].isin(ESTADOS_TERMINADOS) & de_la_fuente["goles_local"].notna()
        ]
        partes.append(casar_por_resultados(jugados, referencia[referencia["temporada"] == temporada]))
    if not partes:
        return pd.DataFrame(columns=["nombre", "clave", "votos", "partidos"])
    suma = pd.concat(partes).groupby(["nombre", "clave"], as_index=False)[["votos", "partidos"]].sum()
    return suma.sort_values(["nombre", "votos"], ascending=[True, False]).reset_index(drop=True)


def _nombres() -> int:
    """Propone filas de equivalencia para los nombres de Sportmonks que aún no la tienen."""
    tabla = cargar_equivalencias()
    for liga in LIGAS:
        votos = votos_de_liga(liga)
        sin_clave = set(pendientes(votos["nombre"], FUENTE, liga, tabla))
        seguras, dudosas = propuestas(votos[votos["nombre"].isin(sin_clave)])
        for f in seguras.itertuples(index=False):
            print(f"{f.clave},{liga},{FUENTE},{f.nombre}")
        for f in dudosas.itertuples(index=False):
            print(f"POR DECIDIR {liga}: {f.nombre} -> {f.clave} ({f.votos} votos)", file=sys.stderr)
        resumen = f"{liga}: {len(seguras)} propuestas, {dudosas['nombre'].nunique()} nombres por decidir"
        print(resumen, file=sys.stderr)
    return 0


def _ingerir() -> int:
    """Lleva las cinco ligas al esquema común, las escribe y comprueba el calendario."""
    tabla, correcciones, despachos = cargar_equivalencias(), cargar_correcciones(), cargar_despachos()
    partidos, recuentos = [], []
    for liga, temporada, eventos, equipos in _temporadas_con_los_dos_ficheros():
        fases = _leer_json(_ruta_fases(liga, temporada))
        p, r = leer(eventos, equipos, liga, temporada, tabla, correcciones, fases_json=fases, despachos=despachos)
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


def _europa() -> int:
    """Lleva las competiciones europeas al esquema común, desde la fase de grupos, y las escribe."""
    tabla = cargar_equivalencias()
    de_liga = []
    for liga in LIGAS:
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                de_liga.append((liga, partidos_de(_leer_json(_ruta_equipos(liga, temporada)))))
            except NoRegistrado:
                continue
    claves = identificadores_de(de_liga, tabla)
    partidos, recuentos, tandas = [], [], []
    for competicion in COMPETICIONES_UEFA:
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                eventos = _leer_json(_ruta_temporada(competicion, temporada))
                equipos = _leer_json(_ruta_equipos(competicion, temporada))
                fases = _leer_json(_ruta_fases(competicion, temporada))
            except NoRegistrado:
                continue
            try:
                estadisticas = _leer_json(_ruta_estadisticas(competicion, temporada))
            except NoRegistrado:
                estadisticas = None
            p, r = leer_europa(eventos, equipos, fases, competicion, temporada, claves, estadisticas)
            partidos.append(p)
            recuentos.append(r)
            tandas += penaltis_en_juego_con_tanda(eventos, fases)
    todos_partidos = pd.concat(partidos, ignore_index=True)
    todos_recuentos = pd.concat(recuentos, ignore_index=True)
    validar_partidos(todos_partidos, europa=True)
    validar_recuentos(todos_recuentos)
    INTERMEDIO_EUROPA.mkdir(parents=True, exist_ok=True)
    todos_partidos.to_parquet(INTERMEDIO_EUROPA / "partidos.parquet", index=False)
    todos_recuentos.to_parquet(INTERMEDIO_EUROPA / "recuentos.parquet", index=False)
    print(resumen_de_europa(todos_partidos, todos_recuentos).to_string(index=False))
    print(
        f"Partidos decididos por penaltis: {len(tandas)}; "
        f"el que más penaltis en juego trae: {max(tandas, default=0)}"
    )
    print(f"{len(todos_partidos)} partidos y {len(todos_recuentos)} recuentos en {INTERMEDIO_EUROPA.name}/")
    return 0


def _ingerir_estadisticas() -> int:
    """Lleva al esquema común los penaltis y las rojas de las estadísticas por equipo de las ligas."""
    tabla, despachos = cargar_equivalencias(), cargar_despachos()
    partidos, recuentos = [], []
    for liga in LIGAS:
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                estadisticas = _leer_json(_ruta_estadisticas(liga, temporada))
                equipos = _leer_json(_ruta_equipos(liga, temporada))
                fases = _leer_json(_ruta_fases(liga, temporada))
            except NoRegistrado:
                continue
            p, r = leer_estadisticas(estadisticas, equipos, liga, temporada, tabla, fases, despachos)
            partidos.append(p)
            recuentos.append(r)
    todos_partidos = pd.concat(partidos, ignore_index=True)
    todos_recuentos = pd.concat(recuentos, ignore_index=True)
    validar_partidos(todos_partidos)
    validar_recuentos(todos_recuentos)
    INTERMEDIO_ESTADISTICAS.mkdir(parents=True, exist_ok=True)
    todos_partidos.to_parquet(INTERMEDIO_ESTADISTICAS / "partidos.parquet", index=False)
    todos_recuentos.to_parquet(INTERMEDIO_ESTADISTICAS / "recuentos.parquet", index=False)
    con_liga = todos_recuentos.merge(todos_partidos[["id_partido", "liga", "temporada"]], on="id_partido")
    resumen = con_liga.groupby("liga").agg(temporadas=("temporada", "nunique"), filas=("valor", "size"))
    print(resumen.reset_index().to_string(index=False))
    print(f"{len(todos_partidos)} partidos y {len(todos_recuentos)} recuentos en {INTERMEDIO_ESTADISTICAS.name}/")
    return 0


def _enlace() -> int:
    tablas = (
        (enlace_desde_bruto(), ENLACE_CSV),
        (estados_desde_bruto(), ESTADOS_CSV),
        (fases_desde_bruto(), FASES_CSV),
        (europa_desde_bruto(), EUROPA_CSV),
        (estadisticas_desde_bruto(), ESTADISTICAS_CSV),
    )
    for tabla, destino in tablas:
        tabla.to_csv(destino, index=False, lineterminator="\n")
        print(f"{len(tabla)} filas en {destino.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Sportmonks")
    ordenes = (
        "ligas", "temporadas", "equipos", "fases", "estadisticas", "tipos", "sueltos", "resumen",
        "enlace", "nombres", "ingerir", "europa", "ingerir_estadisticas",
    )  # fmt: skip
    analizador.add_argument("orden", choices=ordenes)
    analizador.add_argument("--liga", choices=(*LIGAS_API, *COMPETICIONES_UEFA))
    analizador.add_argument("--desde", type=int, default=TEMPORADA_MIN)
    analizador.add_argument("--hasta", type=int, default=TEMPORADA_MAX)
    analizador.add_argument("--maximo", type=int, default=30, help="peticiones como mucho")
    analizador.add_argument(
        "--de-nuevo", action="store_true", help="vuelve a pedir lo ya descargado; lo anterior se conserva"
    )
    o = analizador.parse_args(argv)
    if o.orden == "resumen":
        return _resumen()
    if o.orden == "enlace":
        return _enlace()
    if o.orden == "nombres":
        return _nombres()
    if o.orden == "ingerir":
        return _ingerir()
    if o.orden == "europa":
        return _europa()
    if o.orden == "ingerir_estadisticas":
        return _ingerir_estadisticas()
    if o.orden in ("temporadas", "equipos", "fases", "estadisticas", "tipos", "sueltos") and not o.liga:
        analizador.error(f"la orden {o.orden} exige --liga")
    secreto = clave()
    cabeceras = {"Authorization": secreto}
    try:
        if o.orden == "sueltos":
            sin_eventos, pedidos, con_eventos = _descargar_sueltos(cabeceras, o.liga, o.desde, o.hasta, o.maximo)
            print(
                f"{sin_eventos} partidos jugados sin eventos; {pedidos} pedidos uno a uno; "
                f"{con_eventos} traen eventos"
            )
            return 0
        if o.orden == "ligas":
            nuevos = _descargar_ligas(cabeceras)
        else:
            nuevos = _descargar_temporadas(
                cabeceras, o.liga, o.desde, o.hasta, o.maximo, que=o.orden, de_nuevo=o.de_nuevo
            )
    except NoRegistrado as error:
        print(f"Falta descargar antes: {error}", file=sys.stderr)
        return 1
    except (RespuestaConErrores, BarreraDetectada, ContenidoInesperado) as error:
        print(f"La API no dio datos: {str(error).replace(secreto, '***')}", file=sys.stderr)
        return 1
    print(f"{nuevos} ficheros nuevos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
