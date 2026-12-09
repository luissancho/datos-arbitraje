"""Adaptador de football-data.co.uk: resultados, tiros, faltas, tarjetas y árbitro.

Un CSV por liga y temporada. Los ficheros antiguos traen filas con comas de
más, líneas vacías, fechas con el año en dos cifras y otra codificación: se
leen por nombre de columna y nunca se descarta una línea con un partido.
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import unicodedata
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pandas as pd

from arbitraje.descarga import descargar
from arbitraje.equipos import cargar_equivalencias, clave_de, pendientes
from arbitraje.esquema import (
    COLUMNAS_PARTIDOS,
    COLUMNAS_RECUENTOS,
    LIGAS,
    TEMPORADA_MAX,
    TEMPORADA_MIN_ELO,
    TEMPORADAS_INCOMPLETAS,
    comprobar_calendario,
    id_partido,
    validar_partidos,
    validar_recuentos,
)
from arbitraje.manifiesto import RAIZ, HuellaDistinta, NoRegistrado, ruta_verificada

FUENTE = "football_data"
LICENCIA = "descarga libre; sin licencia declarada"
DIVISIONES = {"ES1": "SP1", "EN1": "E0", "DE1": "D1", "IT1": "I1", "FR1": "F1"}
PAISES = {"ES1": "ES", "EN1": "EN", "DE1": "DE", "IT1": "IT", "FR1": "FR"}
BRUTO = RAIZ / "datos" / "raw" / "football-data"
INTERMEDIO = RAIZ / "datos" / "intermedio" / FUENTE
NOTAS = "https://www.football-data.co.uk/notes.txt"

# Columna del local y del visitante para cada medida del esquema.
MEDIDAS = {
    "tiros": ("HS", "AS"),
    "tiros_puerta": ("HST", "AST"),
    "faltas": ("HF", "AF"),
    "amarillas": ("HY", "AY"),
    "expulsiones": ("HR", "AR"),
}
OBLIGATORIAS = ("Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG")


class ColumnaAusente(Exception):
    """El fichero no trae una columna imprescindible."""


class FilaIncompleta(Exception):
    """Una fila con partido no trae el resultado, o trae un recuento ilegible."""


class FechaFueraDeTemporada(Exception):
    """La fecha del partido no cae dentro de la temporada del fichero."""


def _codigo_temporada(temporada: int) -> str:
    return f"{temporada % 100:02d}{(temporada + 1) % 100:02d}"


def url(liga: str, temporada: int) -> str:
    """Dirección del CSV de una liga y temporada."""
    return f"https://www.football-data.co.uk/mmz4281/{_codigo_temporada(temporada)}/{DIVISIONES[liga]}.csv"


def ruta_bruta(liga: str, temporada: int) -> Path:
    return BRUTO / f"{DIVISIONES[liga]}_{_codigo_temporada(temporada)}.csv"


def proponer_clave(nombre: str, liga: str) -> str:
    """Clave canónica propuesta para un nombre: país y nombre en minúsculas sin signos."""
    plano = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode("ascii")
    plano = re.sub(r"[^a-z0-9 ]", "", plano.lower())
    return f"{PAISES[liga]}-{'-'.join(plano.split())}"


def _filas(ruta: Path) -> Iterator[dict[str, str]]:
    """Filas no vacías del CSV, como diccionario por nombre de columna."""
    contenido = ruta.read_bytes()
    try:
        texto = contenido.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = contenido.decode("cp1252")
    lector = csv.reader(io.StringIO(texto, newline=""))
    cabecera = [nombre.strip() for nombre in next(lector)]
    faltan = [c for c in OBLIGATORIAS if c not in cabecera]
    if faltan:
        raise ColumnaAusente(f"{ruta.name}: faltan {faltan}")
    posiciones: dict[str, int] = {}
    for i, nombre in enumerate(cabecera):
        if nombre:
            posiciones.setdefault(nombre, i)
    for celdas in lector:
        if not any(c.strip() for c in celdas):
            continue
        yield {
            nombre: celdas[i].strip() if i < len(celdas) else ""
            for nombre, i in posiciones.items()
        }


def _fecha(texto: str, temporada: int, origen: str) -> date:
    dia, mes, anno = (int(parte) for parte in texto.split("/"))
    if anno < 100:
        anno += 1900 if anno >= 93 else 2000
    fecha = date(anno, mes, dia)
    if not date(temporada, 7, 1) <= fecha <= date(temporada + 1, 8, 31):
        raise FechaFueraDeTemporada(f"{origen}: {texto} no es de la temporada {temporada}")
    return fecha


def _entero(texto: str, origen: str) -> int:
    try:
        valor = float(texto)
    except ValueError as error:
        raise FilaIncompleta(f"{origen}: {texto!r} no es un número") from error
    if valor < 0 or valor != int(valor):
        raise FilaIncompleta(f"{origen}: {texto!r} no es un recuento")
    return int(valor)


def nombres_de(ruta: Path) -> set[str]:
    """Nombres de equipo que aparecen en un fichero en bruto."""
    nombres: set[str] = set()
    for fila in _filas(ruta):
        nombres.update(n for n in (fila["HomeTeam"], fila["AwayTeam"]) if n)
    return nombres


def leer(
    ruta: Path, liga: str, temporada: int, tabla: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Partidos y recuentos de un fichero, en el esquema común."""
    partidos, recuentos = [], []
    for numero, fila in enumerate(_filas(ruta), start=2):
        origen = f"{ruta.name}, partido {numero - 1}"
        if not fila["HomeTeam"] and not fila["AwayTeam"]:
            continue
        if not fila["FTHG"] or not fila["FTAG"] or not fila["Date"]:
            raise FilaIncompleta(f"{origen}: falta la fecha o el resultado")
        local = clave_de(fila["HomeTeam"], FUENTE, liga, tabla)
        visitante = clave_de(fila["AwayTeam"], FUENTE, liga, tabla)
        identificador = id_partido(liga, temporada, local, visitante)
        partidos.append(
            {
                "id_partido": identificador,
                "liga": liga,
                "temporada": temporada,
                "fecha": _fecha(fila["Date"], temporada, origen),
                "local": local,
                "visitante": visitante,
                "goles_local": _entero(fila["FTHG"], origen),
                "goles_visitante": _entero(fila["FTAG"], origen),
                "estado": "jugado",
                "arbitro": fila.get("Referee") or None,
                "fuente": FUENTE,
            }
        )
        for medida, columnas in MEDIDAS.items():
            for equipo, columna in zip((local, visitante), columnas, strict=True):
                texto = fila.get(columna, "")
                if texto:
                    recuentos.append((identificador, equipo, medida, _entero(texto, origen), FUENTE))
    tabla_partidos = pd.DataFrame(partidos, columns=list(COLUMNAS_PARTIDOS))
    tabla_partidos["arbitro"] = tabla_partidos["arbitro"].astype(object)
    tabla_recuentos = pd.DataFrame(recuentos, columns=list(COLUMNAS_RECUENTOS))
    validar_partidos(tabla_partidos)
    validar_recuentos(tabla_recuentos)
    return tabla_partidos, tabla_recuentos


def _todas() -> list[tuple[str, int]]:
    return [(liga, t) for liga in LIGAS for t in range(TEMPORADA_MIN_ELO, TEMPORADA_MAX + 1)]


def bajar(objetivos: list[tuple[str, Path]], *, descargar=descargar, verificada=ruta_verificada) -> int:
    """Descarga los ficheros que no estén ya anotados e intactos. Devuelve cuántos."""
    nuevos = 0
    for direccion, destino in objetivos:
        try:
            verificada(destino.relative_to(RAIZ).as_posix())
            continue
        except (NoRegistrado, HuellaDistinta):
            pass
        descargar(direccion, destino, fuente=FUENTE, licencia=LICENCIA, tipo="csv")
        nuevos += 1
    return nuevos


def ingerir(
    ficheros: list[tuple[Path, str, int]], tabla: pd.DataFrame, destino: Path
) -> pd.DataFrame:
    """Lleva los ficheros al esquema común, los escribe y devuelve el calendario."""
    partidos, recuentos = [], []
    for ruta, liga, temporada in ficheros:
        p, r = leer(ruta, liga, temporada, tabla)
        partidos.append(p)
        recuentos.append(r)
    todos_partidos = pd.concat(partidos, ignore_index=True)
    todos_recuentos = pd.concat(recuentos, ignore_index=True)
    validar_partidos(todos_partidos)
    validar_recuentos(todos_recuentos)
    destino.mkdir(parents=True, exist_ok=True)
    todos_partidos.to_parquet(destino / "partidos.parquet", index=False)
    todos_recuentos.to_parquet(destino / "recuentos.parquet", index=False)
    return comprobar_calendario(todos_partidos)


def _verificado(liga: str, temporada: int) -> Path:
    return ruta_verificada(ruta_bruta(liga, temporada).relative_to(RAIZ).as_posix())


def _descargar() -> int:
    objetivos = [(url(liga, t), ruta_bruta(liga, t)) for liga, t in _todas()]
    objetivos.append((NOTAS, BRUTO / "notes.txt"))
    print(f"{bajar(objetivos)} ficheros nuevos de {len(objetivos)}")
    return 0


def _nombres() -> int:
    """Propone filas de equivalencia para los nombres que aún no la tienen."""
    tabla = cargar_equivalencias()
    for liga in LIGAS:
        nombres: set[str] = set()
        for t in range(TEMPORADA_MIN_ELO, TEMPORADA_MAX + 1):
            nombres |= nombres_de(_verificado(liga, t))
        for nombre in pendientes(nombres, FUENTE, liga, tabla):
            print(f"{proponer_clave(nombre, liga)},{liga},{FUENTE},{nombre}")
    return 0


def _ingerir() -> int:
    ficheros = [(_verificado(liga, t), liga, t) for liga, t in _todas()]
    calendario = ingerir(ficheros, cargar_equivalencias(), INTERMEDIO)
    print(calendario.to_string(index=False))
    raros = [
        (f.liga, f.temporada)
        for f in calendario.itertuples()
        if not f.completo and (f.liga, f.temporada) not in TEMPORADAS_INCOMPLETAS
    ]
    if raros:
        print(f"Calendarios que no cuadran: {raros}", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="football-data.co.uk")
    analizador.add_argument("orden", choices=("descargar", "nombres", "ingerir"))
    orden = analizador.parse_args(argv).orden
    return {"descargar": _descargar, "nombres": _nombres, "ingerir": _ingerir}[orden]()


if __name__ == "__main__":
    raise SystemExit(main())
