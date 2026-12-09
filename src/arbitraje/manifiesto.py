"""Manifiesto de descargas y registro de fuentes.

El manifiesto (`datos/manifest.csv`) solo crece: cada descarga añade una fila
con su fecha y su huella, y ninguna fila se reescribe ni se borra. Solo se
anota una descarga si su fuente tiene en `datos/fuentes.csv` un veredicto que
permite usarla, y solo se lee un fichero en bruto si figura en el manifiesto
y su huella coincide.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from datetime import UTC, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
MANIFIESTO = RAIZ / "datos" / "manifest.csv"
FUENTES = RAIZ / "datos" / "fuentes.csv"

CABECERA: tuple[str, ...] = (
    "fuente",
    "url",
    "fichero",
    "fecha_descarga_utc",
    "sha256",
    "bytes",
    "licencia",
    "notas",
)

VEREDICTOS_QUE_PERMITEN: tuple[str, ...] = (
    "permitido",
    "permitido con condiciones",
    "permiso concedido",
)


class FuenteNoAutorizada(Exception):
    """La fuente no tiene en `datos/fuentes.csv` un veredicto que permita usarla."""


class NoRegistrado(Exception):
    """El fichero no figura en el manifiesto."""


class HuellaDistinta(Exception):
    """El fichero no existe o su contenido no coincide con la última huella anotada."""


def huella(ruta: Path) -> str:
    """SHA-256 del contenido del fichero, en hexadecimal."""
    resumen = hashlib.sha256()
    with ruta.open("rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def _leer(ruta: Path) -> list[dict[str, str]]:
    with ruta.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fuente_autorizada(fuente: str, fuentes: Path = FUENTES) -> bool:
    """Si la fuente tiene un veredicto que permite descargar de ella."""
    return any(
        fila["fuente"] == fuente and fila["veredicto"] in VEREDICTOS_QUE_PERMITEN
        for fila in _leer(fuentes)
    )


def sin_robots(fuente: str, fuentes: Path = FUENTES) -> bool:
    """Si el registro dice que a esa fuente no le aplica robots.txt (API o fichero bajo licencia)."""
    return any(f["fuente"] == fuente and f["robots"] == "no aplica" for f in _leer(fuentes))


def _relativo(ruta: Path, raiz: Path) -> str:
    return ruta.resolve().relative_to(raiz.resolve()).as_posix()


def registrar(
    ruta: Path,
    *,
    fuente: str,
    url: str,
    licencia: str,
    notas: str = "",
    manifiesto: Path = MANIFIESTO,
    fuentes: Path = FUENTES,
    raiz: Path = RAIZ,
) -> dict[str, str]:
    """Anota una descarga en el manifiesto y devuelve su fila.

    Repetir la llamada con el mismo contenido no añade nada. Si el contenido
    cambió, se añade una fila nueva que dice a cuál sustituye.
    """
    if not fuente_autorizada(fuente, fuentes):
        raise FuenteNoAutorizada(fuente)

    fichero = _relativo(ruta, raiz)
    actual = huella(ruta)
    anteriores = [f for f in _leer(manifiesto) if f["fichero"] == fichero]
    if anteriores:
        ultima = anteriores[-1]
        if ultima["sha256"] == actual:
            return ultima
        sustituye = f"sustituye a {ultima['sha256'][:8]}"
        notas = f"{sustituye}; {notas}" if notas else sustituye

    fila = {
        "fuente": fuente,
        "url": url,
        "fichero": fichero,
        "fecha_descarga_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "sha256": actual,
        "bytes": str(ruta.stat().st_size),
        "licencia": licencia,
        "notas": notas,
    }
    previo = manifiesto.read_bytes()
    with manifiesto.open("a", encoding="utf-8", newline="") as f:
        if previo and not previo.endswith(b"\n"):
            f.write("\n")
        csv.DictWriter(f, fieldnames=CABECERA, lineterminator="\n").writerow(fila)
    return fila


def ruta_verificada(fichero: str, manifiesto: Path = MANIFIESTO, raiz: Path = RAIZ) -> Path:
    """Ruta de un fichero en bruto, solo si está anotado y su huella coincide."""
    filas = [f for f in _leer(manifiesto) if f["fichero"] == fichero]
    if not filas:
        raise NoRegistrado(fichero)
    ruta = raiz / fichero
    if not ruta.is_file() or huella(ruta) != filas[-1]["sha256"]:
        raise HuellaDistinta(fichero)
    return ruta


def main(argv: list[str] | None = None) -> int:
    """`registrar`: anota en el manifiesto un fichero descargado a mano."""
    analizador = argparse.ArgumentParser(description="Manifiesto de descargas")
    analizador.add_argument("orden", choices=("registrar",))
    analizador.add_argument("fichero", type=Path)
    analizador.add_argument("--fuente", required=True)
    analizador.add_argument("--url", required=True)
    analizador.add_argument("--licencia", required=True)
    analizador.add_argument("--notas", default="")
    o = analizador.parse_args(argv)
    try:
        fila = registrar(
            o.fichero,
            fuente=o.fuente,
            url=o.url,
            licencia=o.licencia,
            notas=o.notas,
            manifiesto=MANIFIESTO,
            fuentes=FUENTES,
            raiz=RAIZ,
        )
    except FuenteNoAutorizada:
        print(f"La fuente {o.fuente} no tiene un veredicto que permita usarla", file=sys.stderr)
        return 1
    print(f"{fila['fichero']}: {fila['bytes']} bytes, sha256 {fila['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
