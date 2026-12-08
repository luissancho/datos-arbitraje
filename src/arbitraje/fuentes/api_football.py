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
from collections.abc import Mapping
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
    analizador.add_argument("orden", choices=("ligas", "partidos", "resumen"))
    analizador.add_argument("--desde", type=int, default=TEMPORADA_MIN)
    analizador.add_argument("--hasta", type=int, default=TEMPORADA_MAX)
    opciones = analizador.parse_args(argv)
    if opciones.orden == "resumen":
        return _resumen()
    try:
        if opciones.orden == "ligas":
            return _con_clave(_descargar_ligas)
        return _con_clave(lambda c: _descargar_partidos(c, opciones.desde, opciones.hasta))
    except NoRegistrado as error:
        print(f"Falta descargar antes: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
