"""Volcado abierto `dcaribou/transfermarkt-datasets`.

Volcado de terceros: su autor lo publica bajo CC0-1.0, pero los datos salen de
Transfermarkt. Luis aceptó usar volcados de terceros el 8 de diciembre de 2026.
El volcado no se resube y su origen se dice en cada publicación.
"""

from __future__ import annotations

import argparse
import csv
import gzip
from collections import Counter
from pathlib import Path

from arbitraje.descarga import descargar
from arbitraje.manifiesto import RAIZ, HuellaDistinta, NoRegistrado, ruta_verificada

FUENTE = "transfermarkt_datasets"
LICENCIA = "CC0-1.0 declarada por el autor del volcado; datos de origen: Transfermarkt"
BASE = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"
BRUTO = RAIZ / "datos" / "raw" / "transfermarkt-datasets"
TABLAS = ("competitions", "games", "game_events")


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


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Volcado abierto de Transfermarkt")
    analizador.add_argument("orden", choices=("descargar", "esquema"))
    orden = analizador.parse_args(argv).orden
    return {"descargar": _descargar, "esquema": _esquema}[orden]()


if __name__ == "__main__":
    raise SystemExit(main())
