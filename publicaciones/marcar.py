"""Lleva lo publicado a la columna `publicado` de las tablas (plan 6, tarea 3, decisión D1).

El código congelado escribe siempre «no». El registro de lo publicado es `publicados.csv`;
este script pone «sí» en la columna `publicado` de las filas de cada hilo, en el CSV y, si la
tabla tiene su Markdown, también allí. No toca ninguna otra celda ni ninguna otra fila. Todo o
nada: si algo no cuadra, se detiene antes de escribir.

    .venv/bin/python publicaciones/marcar.py --hilo 001 --fecha AAAA-MM-DD --url URL
    .venv/bin/python publicaciones/marcar.py --aplicar     # después de reproducir una ejecución
    .venv/bin/python publicaciones/marcar.py --deshacer    # deja las tablas como las escribió la ejecución
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
from collections.abc import Callable
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = "publicaciones/publicados.csv"
CABECERA = ("hilo", "fecha", "url", "filas")
CSV_006 = "analisis/006-contrastes/resultados.csv"
CSV_008 = "exploratorio/008-arbitros/colectivo.csv"
SI, NO = "sí", "no"

# Qué filas publica cada hilo (precisión 15). Las parejas y la robustez del 008 no tienen
# columna `publicado`; el 000 y el 003 no tienen tabla con ella.
SELECCION: dict[str, list[tuple[str, Callable[[dict[str, str]], bool]]]] = {
    "000": [],
    "001": [(CSV_006, lambda fila: fila["bloque"] == "confirmatorio")],
    "002": [(CSV_006, lambda fila: fila["bloque"] in ("secundario", "europeo"))],
    "003": [],
    "004": [(CSV_008, lambda fila: True)],
}
MARKDOWN = {CSV_006: "RESULTADOS.md"}


class ErrorMarca(Exception):
    """Algo no cuadra: no se escribe nada."""


def _leer(raiz: Path, ruta: str) -> str:
    return (raiz / ruta).read_bytes().decode("utf-8")


def _filas(texto: str, ruta: str) -> tuple[list[str], list[list[str]]]:
    """Las líneas físicas y los registros del CSV; uno por línea y `publicado` al final."""
    lineas = texto.splitlines(keepends=True)
    registros = list(csv.reader(io.StringIO(texto, newline="")))
    if len(registros) != len(lineas):
        raise ErrorMarca(f"{ruta}: algún registro ocupa más de una línea")
    cabecera = registros[0]
    if "id" not in cabecera or cabecera[-1] != "publicado":
        raise ErrorMarca(f"{ruta}: tiene que llevar «id» y la columna publicado al final")
    return lineas, registros


def seleccionar(raiz: Path, hilo: str) -> dict[str, list[str]]:
    """Los ids de las filas que publica `hilo`, por tabla."""
    if hilo not in SELECCION:
        raise ErrorMarca(f"{hilo}: no es un hilo de este plan ({', '.join(SELECCION)})")
    salida = {}
    for ruta, criterio in SELECCION[hilo]:
        _, registros = _filas(_leer(raiz, ruta), ruta)
        cabecera = registros[0]
        ids = [r[cabecera.index("id")] for r in registros[1:] if criterio(dict(zip(cabecera, r)))]
        if not ids:
            raise ErrorMarca(f"{hilo}: ninguna fila de {ruta}")
        salida[ruta] = ids
    return salida


def _marcar_csv(texto: str, ruta: str, ids: set[str], valor: str) -> str:
    lineas, registros = _filas(texto, ruta)
    columna = registros[0].index("id")
    vistos = set()
    for i, registro in enumerate(registros[1:], 1):
        if registro[columna] not in ids:
            continue
        vistos.add(registro[columna])
        linea = lineas[i]
        cuerpo = linea.rstrip("\r\n")
        final = linea[len(cuerpo):]
        if registro[-1] not in (SI, NO) or not cuerpo.endswith("," + registro[-1]):
            raise ErrorMarca(f"{ruta}: la fila {registro[columna]} no acaba en sí o no")
        lineas[i] = cuerpo[: -len(registro[-1])] + valor + final
    faltan = sorted(ids - vistos)
    if faltan:
        raise ErrorMarca(f"{ruta}: no tiene las filas {', '.join(faltan)}")
    return "".join(lineas)


def _marcar_markdown(texto: str, ruta: str, ids: set[str], valor: str) -> str:
    lineas = texto.splitlines(keepends=True)
    vistas: dict[str, int] = {}
    columna = None
    for i, linea in enumerate(lineas):
        if not linea.startswith("|"):
            columna = None
            continue
        partes = linea.rstrip("\r\n").split("|")
        celdas = [c.strip() for c in partes[1:-1]]
        siguiente = lineas[i + 1] if i + 1 < len(lineas) else ""
        if siguiente.startswith(("|---", "| ---")):
            columna = celdas.index("publicado") if "publicado" in celdas else None
            continue
        if columna is None or set(linea.strip()) <= set("|-: ") or celdas[0] not in ids:
            continue
        if celdas[columna] not in (SI, NO):
            raise ErrorMarca(f"{ruta}: la fila {celdas[0]} no dice sí o no en publicado")
        vistas[celdas[0]] = vistas.get(celdas[0], 0) + 1
        partes[columna + 1] = f" {valor} "
        lineas[i] = "|".join(partes) + linea[len(linea.rstrip("\r\n")):]
    faltan = sorted(i for i in ids if vistas.get(i) != 1)
    if faltan:
        raise ErrorMarca(f"{ruta}: no tiene una sola vez las filas {', '.join(faltan)}")
    return "".join(lineas)


def leer_registro(raiz: Path) -> list[dict[str, str]]:
    texto = _leer(raiz, REGISTRO)
    lector = csv.DictReader(io.StringIO(texto, newline=""))
    if tuple(lector.fieldnames or ()) != CABECERA:
        raise ErrorMarca(f"{REGISTRO}: la cabecera tiene que ser {','.join(CABECERA)}")
    return list(lector)


def _filas_de(entrada: dict[str, str]) -> dict[str, list[str]]:
    salida = {}
    for trozo in entrada["filas"].split():
        ruta, _, ids = trozo.partition(":")
        salida[ruta] = [i for i in ids.split(";") if i]
    return salida


def _escribe_filas(filas: dict[str, list[str]]) -> str:
    return " ".join(f"{ruta}:{';'.join(ids)}" for ruta, ids in filas.items())


def _cambios(raiz: Path, registro: list[dict[str, str]], valor: str) -> dict[str, str]:
    """Los ficheros como quedarían, sin escribir nada."""
    por_tabla: dict[str, set[str]] = {}
    for entrada in registro:
        for ruta, ids in _filas_de(entrada).items():
            por_tabla.setdefault(ruta, set()).update(ids)
    nuevos = {}
    for ruta, ids in por_tabla.items():
        if not (raiz / ruta).is_file():
            raise ErrorMarca(f"{ruta}: no existe")
        nuevos[ruta] = _marcar_csv(_leer(raiz, ruta), ruta, ids, valor)
        if ruta in MARKDOWN:
            md = MARKDOWN[ruta]
            nuevos[md] = _marcar_markdown(_leer(raiz, md), md, ids, valor)
    return nuevos


def _escribir(raiz: Path, nuevos: dict[str, str]) -> None:
    for ruta, texto in nuevos.items():
        if _leer(raiz, ruta) != texto:
            (raiz / ruta).write_bytes(texto.encode("utf-8"))


def aplicar(raiz: Path = RAIZ) -> dict[str, str]:
    """Pone «sí» en todas las filas de `publicados.csv`."""
    nuevos = _cambios(raiz, leer_registro(raiz), SI)
    _escribir(raiz, nuevos)
    return nuevos


def deshacer(raiz: Path = RAIZ) -> dict[str, str]:
    """Devuelve a «no» todas las filas de `publicados.csv`; el registro no cambia."""
    nuevos = _cambios(raiz, leer_registro(raiz), NO)
    _escribir(raiz, nuevos)
    return nuevos


def registrar(raiz: Path, hilo: str, fecha: str, url: str) -> dict[str, list[str]]:
    """Anota `hilo` en el registro y marca sus filas; todo o nada."""
    registro = leer_registro(raiz)
    if any(e["hilo"] == hilo for e in registro):
        raise ErrorMarca(f"{hilo}: ya está en {REGISTRO}")
    filas = seleccionar(raiz, hilo)
    entrada = {"hilo": hilo, "fecha": fecha, "url": url, "filas": _escribe_filas(filas)}
    nuevos = _cambios(raiz, [*registro, entrada], SI)
    salida = io.StringIO()
    csv.writer(salida, lineterminator="\n").writerow([entrada[c] for c in CABECERA])
    nuevos[REGISTRO] = _leer(raiz, REGISTRO) + salida.getvalue()
    _escribir(raiz, nuevos)
    return filas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--hilo", help="número del hilo que ha salido, p. ej. 001")
    grupo.add_argument("--aplicar", action="store_true", help="rehace la marca desde el registro")
    grupo.add_argument("--deshacer", action="store_true", help="devuelve las filas a «no»")
    parser.add_argument("--fecha", help="AAAA-MM-DD en que salió el hilo")
    parser.add_argument("--url", help="dirección del primer tuit")
    args = parser.parse_args(argv)
    try:
        if args.hilo:
            if not (args.fecha and args.url):
                parser.error("--hilo pide --fecha y --url")
            filas = registrar(RAIZ, args.hilo, args.fecha, args.url)
            for ruta, ids in filas.items():
                print(f"{args.hilo}: {len(ids)} filas marcadas en {ruta}")
            if not filas:
                print(f"{args.hilo}: registrado, sin filas que marcar")
        else:
            nuevos = aplicar(RAIZ) if args.aplicar else deshacer(RAIZ)
            print(f"{len(nuevos)} ficheros revisados: {', '.join(sorted(nuevos)) or 'ninguno'}")
    except ErrorMarca as error:
        print(f"No se escribe nada: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
