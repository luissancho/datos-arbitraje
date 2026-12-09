"""API-Football: cobertura declarada y árbitro por partido.

API con clave y licencia: el bruto no se redistribuye. La clave vive en la
variable `API_FOOTBALL_KEY` o en el `.env` de la raíz, fuera de git; viaja solo
en la cabecera de cada petición y no se imprime ni se anota.

En la fase de viabilidad este módulo solo produce agregados por liga y
temporada. Llevar los partidos al esquema común es trabajo de la tarea 9.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from collections import Counter
from collections.abc import Iterable, Mapping
from pathlib import Path

import pandas as pd

from arbitraje.descarga import descargar
from arbitraje.esquema import LIGAS, TEMPORADA_MAX, TEMPORADA_MIN
from arbitraje.manifiesto import RAIZ, HuellaDistinta, NoRegistrado, ruta_verificada
from arbitraje.viabilidad import CABECERA_MATRIZ, es_apta

FUENTE = "api_football"
LICENCIA = "licencia de API-Football; el bruto no se redistribuye"
VARIABLE = "API_FOOTBALL_KEY"
FICHERO_ENV = RAIZ / ".env"
BASE = "https://v3.football.api-sports.io"
BRUTO = RAIZ / "datos" / "raw" / "api-football"
DECLARADO = RAIZ / "analisis" / "001-viabilidad-fuentes" / "api_football_declarado.csv"

LIGAS_API = {"ES1": 140, "EN1": 39, "DE1": 78, "IT1": 135, "FR1": 61}
PAISES_API = {"ES1": "Spain", "EN1": "England", "DE1": "Germany", "IT1": "Italy", "FR1": "France"}
RONDA_REGULAR = "Regular Season"
# El plan gratuito admite 10 peticiones por minuto: con 7 segundos no se llega a 9.
PAUSA_S = 7.0


class ClaveAusente(Exception):
    """No hay clave de la API en el entorno ni en .env."""


class RespuestaConErrores(Exception):
    """La API respondió con un error en lugar de datos."""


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
    """Lanza si la respuesta no es JSON con datos: la API devuelve errores con estado 200."""
    try:
        datos = json.loads(cuerpo)
    except ValueError as error:
        raise RespuestaConErrores("la respuesta no es JSON") from error
    if not isinstance(datos, dict) or "response" not in datos:
        raise RespuestaConErrores(str(datos)[:200])
    if datos.get("errors"):
        raise RespuestaConErrores(str(datos["errors"])[:200])


def cobertura_declarada(ligas: dict, liga: str) -> list[dict]:
    """Qué dice la API que cubre en cada temporada de una liga."""
    entrada = ligas["response"][0]
    if entrada["country"]["name"] != PAISES_API[liga]:
        raise LigaInesperada(f"{liga}: la API devuelve {entrada['country']['name']}")
    filas = []
    for temporada in sorted(entrada["seasons"], key=lambda s: s["year"]):
        partidos = temporada.get("coverage", {}).get("fixtures", {})
        filas.append(
            {
                "liga": liga,
                "temporada": int(temporada["year"]),
                "eventos": bool(partidos.get("events")),
                "alineaciones": bool(partidos.get("lineups")),
                "estadisticas": bool(partidos.get("statistics_fixtures")),
            }
        )
    return filas


def resumen_temporada(partidos: dict) -> dict[str, int]:
    """Partidos de liga regular terminados, cuántos traen árbitro y cuántos tienen otro estado."""
    jugados = con_arbitro = otros = 0
    for partido in partidos["response"]:
        if not str(partido["league"]["round"]).startswith(RONDA_REGULAR):
            continue
        if partido["fixture"]["status"]["short"] != "FT":
            otros += 1
            continue
        jugados += 1
        if (partido["fixture"].get("referee") or "").strip():
            con_arbitro += 1
    return {"jugados": jugados, "con_arbitro": con_arbitro, "otros_estados": otros}


def filas_matriz(temporadas: list[tuple[str, int, dict]]) -> pd.DataFrame:
    """Filas de `matriz.csv` para la medida "arbitro"."""
    filas = []
    for liga, temporada, partidos in temporadas:
        resumen = resumen_temporada(partidos)
        n, k = resumen["jugados"], resumen["con_arbitro"]
        filas.append(
            {
                "fuente": FUENTE,
                "medida": "arbitro",
                "liga": liga,
                "temporada": temporada,
                "partidos_jugados": n,
                "partidos_con_dato": k,
                "cobertura": round(k / n, 4) if n else 0.0,
                "apta": es_apta(k, n),
            }
        )
    return pd.DataFrame(filas, columns=CABECERA_MATRIZ.split(","))


EVENTOS_CSV = RAIZ / "analisis" / "001-viabilidad-fuentes" / "api_football_eventos.csv"
CATEGORIAS = ("goles_penalti", "penaltis_fallados", "rojas", "segundas_amarillas", "amarillas")
TAMANO_LOTE = 20


def ids_de_partidos(partidos: dict) -> list[int]:
    """Identificadores de los partidos de liga regular terminados de una temporada."""
    return [
        int(p["fixture"]["id"])
        for p in partidos["response"]
        if str(p["league"]["round"]).startswith(RONDA_REGULAR)
        and p["fixture"]["status"]["short"] == "FT"
    ]


def lotes(ids: list[int], tamano: int = TAMANO_LOTE) -> list[list[int]]:
    """Parte la lista en lotes: la API admite hasta 20 partidos por petición."""
    return [ids[i : i + tamano] for i in range(0, len(ids), tamano)]


def clasificar(tipo: str | None, detalle: str | None) -> str | None:
    """Categoría de un evento según su tipo y su detalle, o None si no interesa."""
    tipo, detalle = (tipo or "").lower(), (detalle or "").lower()
    if tipo == "goal":
        if "missed penalty" in detalle:
            return "penaltis_fallados"
        return "goles_penalti" if "penalty" in detalle else None
    if tipo == "card":
        if "second yellow" in detalle:
            return "segundas_amarillas"
        if "red" in detalle:
            return "rojas"
        return "amarillas" if "yellow" in detalle else None
    return None


def vocabulario(respuestas: Iterable[dict]) -> Counter[tuple[str, str]]:
    """Cuántos eventos hay de cada pareja de tipo y detalle. No lleva nombres."""
    cuenta: Counter[tuple[str, str]] = Counter()
    for respuesta in respuestas:
        for partido in respuesta["response"]:
            for evento in partido.get("events") or []:
                cuenta[(str(evento.get("type")), str(evento.get("detail")))] += 1
    return cuenta


def resumen_de_eventos(respuestas: Iterable[dict]) -> dict[str, int]:
    """Partidos, cuántos traen algún evento y recuentos por categoría."""
    cuenta: Counter[str] = Counter()
    for respuesta in respuestas:
        for partido in respuesta["response"]:
            eventos = partido.get("events") or []
            cuenta["partidos"] += 1
            cuenta["con_eventos"] += bool(eventos)
            for evento in eventos:
                categoria = clasificar(evento.get("type"), evento.get("detail"))
                if categoria:
                    cuenta[categoria] += 1
    return {k: int(cuenta[k]) for k in ("partidos", "con_eventos", *CATEGORIAS)}


def _ruta_eventos(liga: str, temporada: int, lote: int, tamano: int = TAMANO_LOTE) -> Path:
    return BRUTO / f"eventos_{liga}_{temporada}_t{tamano}_{lote:03d}.json"


def _ruta_ligas(liga: str) -> Path:
    return BRUTO / f"leagues_{liga}.json"


def _ruta_partidos(liga: str, temporada: int) -> Path:
    return BRUTO / f"fixtures_{liga}_{temporada}.json"


def _relativa(ruta: Path) -> str:
    return ruta.relative_to(RAIZ).as_posix()


def _bajar(url: str, destino: Path, cabeceras: Mapping[str, str]) -> bool:
    try:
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
            pausa=PAUSA_S,
        )
        return True


def _leer_json(ruta: Path) -> dict:
    return json.loads(ruta_verificada(_relativa(ruta)).read_text(encoding="utf-8"))


def _con_clave(tarea) -> int:
    """Ejecuta una tarea de descarga y, si la API devuelve un error, para sin mostrar la clave."""
    secreto = clave()
    try:
        nuevos = tarea({"x-apisports-key": secreto})
    except RespuestaConErrores as error:
        print(f"La API respondió con un error: {str(error).replace(secreto, '***')}", file=sys.stderr)
        return 1
    print(f"{nuevos} ficheros nuevos")
    return 0


def _descargar_ligas(cabeceras: Mapping[str, str]) -> int:
    """Una petición por liga: qué temporadas tiene la API y qué declara cubrir."""
    return sum(
        _bajar(f"{BASE}/leagues?id={identificador}", _ruta_ligas(liga), cabeceras)
        for liga, identificador in LIGAS_API.items()
    )


def _descargar_partidos(cabeceras: Mapping[str, str], desde: int, hasta: int) -> int:
    """Una petición por liga y temporada, solo para las temporadas que la API dice tener."""
    nuevos = 0
    for liga, identificador in LIGAS_API.items():
        for fila in cobertura_declarada(_leer_json(_ruta_ligas(liga)), liga):
            if max(desde, TEMPORADA_MIN) <= fila["temporada"] <= min(hasta, TEMPORADA_MAX):
                nuevos += _bajar(
                    f"{BASE}/fixtures?league={identificador}&season={fila['temporada']}",
                    _ruta_partidos(liga, fila["temporada"]),
                    cabeceras,
                )
    return nuevos


def _descargar_eventos(
    cabeceras: Mapping[str, str], liga: str, desde: int, hasta: int, maximo: int, tamano: int
) -> int:
    """Eventos de los partidos de una liga, por lotes, sin pasar de `maximo` peticiones.

    Con lotes de un partido se usa `id=`, que es lo que admite el plan gratuito.
    """
    nuevos = 0
    for temporada in range(max(desde, TEMPORADA_MIN), min(hasta, TEMPORADA_MAX) + 1):
        try:
            ids = ids_de_partidos(_leer_json(_ruta_partidos(liga, temporada)))
        except NoRegistrado:
            continue
        for numero, lote in enumerate(lotes(ids, tamano), start=1):
            if nuevos >= maximo:
                return nuevos
            parametro = "id" if tamano == 1 else "ids"
            direccion = f"{BASE}/fixtures?{parametro}={'-'.join(str(i) for i in lote)}"
            destino = _ruta_eventos(liga, temporada, numero, tamano)
            nuevos += _bajar(direccion, destino, cabeceras)
    return nuevos


def _eventos_anotados(liga: str, temporada: int) -> list[dict]:
    respuestas = []
    for tamano in (TAMANO_LOTE, 1):
        for numero in range(1, 401):
            try:
                respuestas.append(_leer_json(_ruta_eventos(liga, temporada, numero, tamano)))
            except NoRegistrado:
                break
    return respuestas


def _resumen_eventos() -> int:
    filas, total = [], Counter()
    for liga in LIGAS:
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            respuestas = _eventos_anotados(liga, temporada)
            if respuestas:
                filas.append({"liga": liga, "temporada": temporada, **resumen_de_eventos(respuestas)})
                total.update(vocabulario(respuestas))
    columnas = ["liga", "temporada", "partidos", "con_eventos", *CATEGORIAS]
    pd.DataFrame(filas, columns=columnas).to_csv(EVENTOS_CSV, index=False, lineterminator="\n")
    print(f"{len(filas)} filas en {EVENTOS_CSV.name}")
    for (tipo, detalle), n in sorted(total.items()):
        print(f"{tipo} | {detalle} | {n}")
    return 0


def matriz_desde_bruto() -> pd.DataFrame:
    """Filas de la matriz a partir de los ficheros de partidos anotados en el manifiesto."""
    temporadas = []
    for liga in LIGAS:
        for temporada in range(TEMPORADA_MIN, TEMPORADA_MAX + 1):
            try:
                temporadas.append((liga, temporada, _leer_json(_ruta_partidos(liga, temporada))))
            except NoRegistrado:
                continue
    return filas_matriz(temporadas)


def _resumen() -> int:
    filas = []
    for liga in LIGAS:
        try:
            filas += cobertura_declarada(_leer_json(_ruta_ligas(liga)), liga)
        except NoRegistrado:
            continue
    with DECLARADO.open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(
            f, ["liga", "temporada", "eventos", "alineaciones", "estadisticas"], lineterminator="\n"
        )
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"{len(filas)} filas en {DECLARADO.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="API-Football")
    analizador.add_argument(
        "orden", choices=("ligas", "partidos", "eventos", "resumen", "resumen-eventos")
    )
    analizador.add_argument("--desde", type=int, default=TEMPORADA_MIN)
    analizador.add_argument("--hasta", type=int, default=TEMPORADA_MAX)
    analizador.add_argument("--liga", choices=tuple(LIGAS_API))
    analizador.add_argument("--maximo", type=int, default=20, help="peticiones como mucho")
    analizador.add_argument("--tamano", type=int, default=TAMANO_LOTE, help="partidos por petición")
    o = analizador.parse_args(argv)
    if o.orden == "resumen":
        return _resumen()
    if o.orden == "resumen-eventos":
        return _resumen_eventos()
    try:
        if o.orden == "ligas":
            return _con_clave(_descargar_ligas)
        if o.orden == "eventos":
            if not o.liga:
                analizador.error("la orden eventos exige --liga")
            return _con_clave(
                lambda c: _descargar_eventos(c, o.liga, o.desde, o.hasta, o.maximo, o.tamano)
            )
        return _con_clave(lambda c: _descargar_partidos(c, o.desde, o.hasta))
    except NoRegistrado as error:
        print(f"Falta descargar antes: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
