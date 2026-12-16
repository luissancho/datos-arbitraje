"""Las horas de servidor que prueban el orden: método, sal y resultados (plan 6, tarea 4).

Las fechas de un commit las pone quien lo hace; la hora de una fusión en GitHub la pone el
servidor. Este script lee con `gh` las fusiones en `master` y, para cada etiqueta y cada hito
(la sal y las ejecuciones), la primera fusión que lo contiene. Esa hora es la última a la que
pudo hacerse público: si llegó a `master` sin petición de fusión, lo hizo antes.

    .venv/bin/python publicaciones/fechas.py     # escribe publicaciones/fechas.csv
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from collections.abc import Callable
from itertools import pairwise
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "publicaciones" / "fechas.csv"
COLUMNAS = ("tipo", "nombre", "titulo", "commit", "fusion", "hora_fusion")
HITOS = {
    "a81c829": "la sal (datos/sal.txt)",
    "4a0f7ec": "la ejecución única de los contrastes (006)",
    "d0f5c71": "la ejecución única del cotejo de terceros (007)",
    "1d3fef9": "la ejecución de los árbitros con la Corrección 1 (008)",
}


def filas(
    fusiones: list[dict],
    etiquetas: dict[str, str],
    hitos: dict[str, str],
    es_ancestro: Callable[[str, str], bool],
) -> list[dict[str, str]]:
    """Una fila por fusión, por etiqueta y por hito; las dos últimas, con su primera fusión."""
    ordenadas = sorted(fusiones, key=lambda f: f["mergedAt"])
    salida = [
        {"tipo": "fusion", "nombre": f"#{f['number']}", "titulo": f["title"],
         "commit": f["mergeCommit"]["oid"][:7], "fusion": f"#{f['number']}",
         "hora_fusion": f["mergedAt"]}
        for f in ordenadas
    ]

    def primera(commit: str) -> tuple[str, str]:
        for f in ordenadas:
            if es_ancestro(commit, f["mergeCommit"]["oid"]):
                return f"#{f['number']}", f["mergedAt"]
        return "", ""

    for tipo, nombres in (("etiqueta", etiquetas), ("hito", {d: c for c, d in hitos.items()})):
        for nombre, commit in nombres.items():
            fusion, hora = primera(commit)
            salida.append({"tipo": tipo, "nombre": nombre, "titulo": "", "commit": commit[:7],
                           "fusion": fusion, "hora_fusion": hora})
    return salida


def en_orden(tabla: list[dict[str, str]], nombres: list[str]) -> bool:
    """Si cada nombre llegó a `master` en una fusión anterior a la del siguiente."""
    horas = {f["nombre"]: f["hora_fusion"] for f in tabla}
    valores = [horas.get(n, "") for n in nombres]
    return all(valores) and all(a < b for a, b in pairwise(valores))


def escribir(tabla: list[dict[str, str]], ruta: Path = SALIDA) -> None:
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(tabla)


def _ejecuta(*orden: str) -> str:
    return subprocess.run(orden, cwd=RAIZ, check=True, capture_output=True, text=True).stdout


def main() -> int:
    _ejecuta("git", "fetch", "-q", "--tags", "origin")
    fusiones = json.loads(_ejecuta(
        "gh", "pr", "list", "--state", "merged", "--base", "master", "--limit", "1000",
        "--json", "number,title,mergedAt,mergeCommit",
    ))
    etiquetas = {}
    for linea in _ejecuta("git", "for-each-ref", "refs/tags",
                          "--format=%(refname:short) %(objectname) %(*objectname)").splitlines():
        nombre, objeto, *apuntado = linea.split()
        etiquetas[nombre] = apuntado[0] if apuntado else objeto
    hitos = {_ejecuta("git", "rev-parse", f"{c}^{{commit}}").strip(): d for c, d in HITOS.items()}

    def es_ancestro(commit: str, fusion: str) -> bool:
        orden = ["git", "merge-base", "--is-ancestor", commit, fusion]
        return subprocess.run(orden, cwd=RAIZ, check=False).returncode == 0

    tabla = filas(fusiones, etiquetas, hitos, es_ancestro)
    escribir(tabla)
    print(f"{SALIDA.relative_to(RAIZ)}: {len(fusiones)} fusiones, {len(etiquetas)} etiquetas, "
          f"{len(hitos)} hitos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
