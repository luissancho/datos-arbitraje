"""Análisis a ciegas: equipos, árbitros y partidos pasan a códigos.

Derivación del código, pública para que cualquiera la repita tras el desvelado:
los diez primeros caracteres hexadecimales de HMAC-SHA256, con la sal como
clave y "{tipo}:{clave}" como mensaje, ambos en UTF-8, tras el prefijo `E-`
(equipo), `A-` (árbitro) o `P-` (partido).

La sal vive en la variable `ARBITRAJE_SAL` o en el `.env` de la raíz, fuera de
git. Solo se acepta si su SHA-256 coincide con la huella sellada en
`datos/sal.sha256`. No se imprime ni se incluye en ningún mensaje de error.
Tras el desvelado está publicada en `datos/sal.txt`, y quien no la tenga en el
entorno ni en `.env` la lee de ahí.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import hmac
import os
import sys
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import pandas as pd

from arbitraje.esquema import validar_partidos, validar_recuentos
from arbitraje.manifiesto import RAIZ, huella

VARIABLE = "ARBITRAJE_SAL"
FICHERO_ENV = RAIZ / ".env"
HUELLA_SAL = RAIZ / "datos" / "sal.sha256"
# Donde se publica la sal en el desvelado (`arbitraje.desvelado`); antes no existe.
SAL_PUBLICADA = RAIZ / "datos" / "sal.txt"
ARBITROS = RAIZ / "datos" / "equivalencias" / "arbitros.csv"
ORIGEN = RAIZ / "datos" / "intermedio" / "consolidado"
ORIGEN_EUROPA = RAIZ / "datos" / "intermedio" / "sportmonks_europa"
DESTINO = RAIZ / "datos" / "ciego"
# Recuentos que no entran en lo consolidado (`consolidar.ALTERNATIVAS`); se ciegan aparte.
ALTERNATIVOS = "recuentos_alternativos.parquet"
DE_MISMA_FUENTE = "recuentos_misma_fuente.parquet"

PREFIJOS = {"equipo": "E", "arbitro": "A", "partido": "P"}
LONGITUD = 10
CABECERA_HUELLAS = ("fichero", "sha256", "filas", "fecha_utc")


class SalInvalida(Exception):
    """Falta la sal o no es la sellada."""


class ColisionDeCodigos(Exception):
    """Dos claves distintas dieron el mismo código."""


def codigo(clave: str, tipo: Literal["equipo", "arbitro", "partido"], sal: str) -> str:
    """Código anónimo de una clave."""
    resumen = hmac.new(sal.encode("utf-8"), f"{tipo}:{clave}".encode(), hashlib.sha256)
    return f"{PREFIJOS[tipo]}-{resumen.hexdigest()[:LONGITUD]}"


def _sal_del_fichero(fichero_env: Path | None) -> str | None:
    if fichero_env is None or not fichero_env.is_file():
        return None
    for linea in fichero_env.read_text(encoding="utf-8").splitlines():
        nombre, separador, valor = linea.partition("=")
        if separador and nombre.strip() == VARIABLE:
            return valor.strip().strip("\"'")
    return None


def cargar_sal(
    entorno: Mapping[str, str] | None = None,
    fichero_env: Path | None = None,
    huella_publicada: Path = HUELLA_SAL,
    publicada: Path | None = None,
) -> str:
    """La sal del ciego, solo si coincide con la huella sellada.

    Sin argumentos, lee el entorno del proceso, el `.env` de la raíz y, si no está en ninguno,
    la publicada en `datos/sal.txt`.
    """
    if entorno is None:
        entorno = os.environ
        fichero_env = FICHERO_ENV if fichero_env is None else fichero_env
        publicada = SAL_PUBLICADA if publicada is None else publicada
    sal = entorno.get(VARIABLE) or _sal_del_fichero(fichero_env)
    if (sal is None or not sal.strip()) and publicada is not None and publicada.is_file():
        sal = publicada.read_text(encoding="utf-8")
    if sal is None or not sal.strip():
        raise SalInvalida(f"falta la sal: define {VARIABLE} en el entorno o en .env")
    sal = sal.strip()
    sellada = huella_publicada.read_text(encoding="utf-8").strip()
    if hashlib.sha256(sal.encode("utf-8")).hexdigest() != sellada:
        raise SalInvalida(f"la sal no coincide con la huella sellada en {huella_publicada.name}")
    return sal


def _tabla_de_codigos(claves: set[str], tipo: str, sal: str) -> dict[str, str]:
    tabla = {clave: codigo(clave, tipo, sal) for clave in claves}
    if len(set(tabla.values())) != len(tabla):
        raise ColisionDeCodigos(tipo)
    return tabla


def cegar(
    partidos: pd.DataFrame, recuentos: pd.DataFrame, sal: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sustituye equipos, árbitros e identificadores de partido por sus códigos.

    Liga, temporada, fecha y goles se conservan: el modelo los necesita.
    """
    partidos, recuentos = partidos.copy(), recuentos.copy()
    equipos = _tabla_de_codigos(
        set(partidos["local"]) | set(partidos["visitante"]) | set(recuentos["equipo"]),
        "equipo",
        sal,
    )
    arbitros = _tabla_de_codigos(set(partidos["arbitro"].dropna()), "arbitro", sal)
    ids = _tabla_de_codigos(set(partidos["id_partido"]) | set(recuentos["id_partido"]), "partido", sal)

    partidos["local"] = partidos["local"].map(equipos)
    partidos["visitante"] = partidos["visitante"].map(equipos)
    partidos["arbitro"] = partidos["arbitro"].map(arbitros).astype(object)
    partidos["arbitro"] = partidos["arbitro"].where(partidos["arbitro"].notna(), None)
    partidos["id_partido"] = partidos["id_partido"].map(ids)
    recuentos["equipo"] = recuentos["equipo"].map(equipos)
    recuentos["id_partido"] = recuentos["id_partido"].map(ids)
    return partidos, recuentos


def cegar_recuentos(recuentos: pd.DataFrame, sal: str) -> pd.DataFrame:
    """Cifra una tabla suelta de recuentos.

    Un código sale solo de la clave y de la sal, así que coincide con el de las tablas principales.
    """
    recuentos = recuentos.copy()
    equipos = _tabla_de_codigos(set(recuentos["equipo"]), "equipo", sal)
    ids = _tabla_de_codigos(set(recuentos["id_partido"]), "partido", sal)
    recuentos["equipo"] = recuentos["equipo"].map(equipos)
    recuentos["id_partido"] = recuentos["id_partido"].map(ids)
    return recuentos


def _anotar_huella(huellas: Path, ruta: Path, filas: int) -> None:
    nuevo = not huellas.exists()
    with huellas.open("a", encoding="utf-8", newline="") as f:
        escritor = csv.writer(f, lineterminator="\n")
        if nuevo:
            escritor.writerow(CABECERA_HUELLAS)
        try:
            nombre = ruta.resolve().relative_to(RAIZ.resolve()).as_posix()
        except ValueError:
            nombre = ruta.name
        escritor.writerow(
            [nombre, huella(ruta), filas, datetime.now(UTC).isoformat(timespec="seconds")]
        )


def ejecutar(
    origen: Path, destino: Path, sal: str, *, con_arbitro: bool, europa: bool = False
) -> None:
    """Ciega las tablas de `origen` y las escribe en `destino` con sus huellas.

    Con `europa`, las de las competiciones europeas, que se escriben como `partidos_europa` y
    `recuentos_europa`. Un club lleva el mismo código en su liga y en Europa.
    """
    partidos = pd.read_parquet(origen / "partidos.parquet")
    recuentos = pd.read_parquet(origen / "recuentos.parquet")
    validar_partidos(partidos, europa=europa)
    validar_recuentos(recuentos)
    if not con_arbitro:
        partidos["arbitro"] = None
    partidos, recuentos = cegar(partidos, recuentos, sal)
    destino.mkdir(parents=True, exist_ok=True)
    sufijo = "_europa" if europa else ""
    tablas = ((f"partidos{sufijo}.parquet", partidos), (f"recuentos{sufijo}.parquet", recuentos))
    for nombre, tabla in tablas:
        tabla.to_parquet(destino / nombre, index=False)
        _anotar_huella(destino / "HUELLAS.csv", destino / nombre, len(tabla))
    # Los recuentos que van aparte, si están: los de la misma fuente y los alternativos.
    for aparte in (DE_MISMA_FUENTE, ALTERNATIVOS):
        if europa or not (origen / aparte).exists():
            continue
        sueltos = pd.read_parquet(origen / aparte)
        if len(sueltos):
            validar_recuentos(sueltos)
        cegar_recuentos(sueltos, sal).to_parquet(destino / aparte, index=False)
        _anotar_huella(destino / "HUELLAS.csv", destino / aparte, len(sueltos))


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Ciega las tablas normalizadas.")
    analizador.add_argument("--origen", type=Path)
    analizador.add_argument("--europa", action="store_true", help="las competiciones europeas")
    analizador.add_argument("--destino", type=Path, default=DESTINO)
    opciones = analizador.parse_args(argv)
    try:
        sal = cargar_sal()
    except SalInvalida as error:
        print(f"No se ciega nada: {error}", file=sys.stderr)
        return 2
    origen = opciones.origen or (ORIGEN_EUROPA if opciones.europa else ORIGEN)
    ejecutar(origen, opciones.destino, sal, con_arbitro=ARBITROS.exists(), europa=opciones.europa)
    print(f"Tablas cegadas en {opciones.destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
