"""Inspección de la forma de un fichero en bruto anotado en el manifiesto.

Sirve para decidir si una fuente vale antes de escribir su adaptador. Solo
muestra nombres de columna, número de filas y ficheros de documentación
pequeños: nunca filas de datos.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from arbitraje.manifiesto import ruta_verificada

TEXTO_MAXIMO = 20_000


def _abrir(ruta: Path):
    try:
        ruta.read_bytes()[:4096].decode("utf-8")
        return ruta.open(encoding="utf-8-sig", newline="")
    except UnicodeDecodeError:
        return ruta.open(encoding="cp1252", newline="")


def cabecera(ruta: Path) -> list[str]:
    """Nombres de las columnas de un CSV."""
    with _abrir(ruta) as f:
        return [c.strip() for c in next(csv.reader(f))]


def contar_filas(ruta: Path) -> int:
    """Filas de datos de un CSV, sin contar la cabecera."""
    with _abrir(ruta) as f:
        return sum(1 for _ in csv.reader(f)) - 1


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Forma de un fichero en bruto anotado")
    analizador.add_argument("orden", choices=("cabecera", "texto"))
    analizador.add_argument("ficheros", nargs="+")
    opciones = analizador.parse_args(argv)
    for fichero in opciones.ficheros:
        ruta = ruta_verificada(fichero)
        if opciones.orden == "cabecera":
            print(f"{fichero}: {contar_filas(ruta)} filas; {', '.join(cabecera(ruta))}")
        elif ruta.stat().st_size > TEXTO_MAXIMO:
            print(f"{fichero}: demasiado grande para mostrarlo", file=sys.stderr)
            return 1
        else:
            print(f"== {fichero}\n{_abrir(ruta).read()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
