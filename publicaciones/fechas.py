"""Las horas de servidor que prueban el orden: método, sal y resultados (plan 6, tarea 4).

Las fechas de un commit las pone quien lo hace; las horas de GitHub, el servidor. Por cada
fusión en `master`, y por cada etiqueta publicada y cada hito (la sal y las ejecuciones), dos
horas, en UTC y en la de Madrid:

- `en_master`: la de la primera fusión en `master` que contiene el commit. Para una etiqueta es
  la del contenido de su commit, no la de la etiqueta, que pudo crearse después.
- `primera_subida`: la de la prueba de GitHub más antigua de ese commit. El servidor la crea al
  recibir la subida, y `dev` es pública: el commit era público, como tarde, a esa hora. Queda
  vacía si el commit nunca fue el último de una subida.

Las dos son cotas superiores: dicen cuándo era público, como tarde, no que antes no lo fuera ni
que nadie tuviera el contenido en su ordenador.

    .venv/bin/python publicaciones/fechas.py     # escribe publicaciones/fechas.csv
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from collections.abc import Callable
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "publicaciones" / "fechas.csv"
COLUMNAS = (
    "tipo", "nombre", "titulo", "commit", "fusion", "en_master_utc", "en_master_madrid",
    "primera_subida_utc", "primera_subida_madrid",
)
MADRID = ZoneInfo("Europe/Madrid")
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
    subidas: dict[str, list[str]],
) -> list[dict[str, str]]:
    """Una fila por fusión, por etiqueta y por hito; las dos últimas, con su primera fusión y
    su primera subida (`subidas`: horas de las pruebas de GitHub de cada commit)."""
    ordenadas = sorted(fusiones, key=lambda f: f["mergedAt"])
    salida = [
        {"tipo": "fusion", "nombre": f"#{f['number']}", "titulo": f["title"],
         "commit": f["mergeCommit"]["oid"][:7], "fusion": f"#{f['number']}",
         **_horas("en_master", f["mergedAt"]), **_horas("primera_subida", "")}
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
            subida = min(subidas.get(commit, []), default="")
            salida.append({"tipo": tipo, "nombre": nombre, "titulo": "", "commit": commit[:7],
                           "fusion": fusion, **_horas("en_master", hora),
                           **_horas("primera_subida", subida)})
    return salida


def _horas(prefijo: str, utc: str) -> dict[str, str]:
    """La hora del servidor, en UTC tal cual y en la de Madrid."""
    if not utc:
        return {f"{prefijo}_utc": "", f"{prefijo}_madrid": ""}
    momento = datetime.fromisoformat(utc).astimezone(MADRID)
    return {f"{prefijo}_utc": utc, f"{prefijo}_madrid": momento.strftime("%Y-%m-%d %H:%M")}


def etiquetas_remotas(salida: str) -> dict[str, str]:
    """El commit de cada etiqueta según `git ls-remote --tags origin`; las anotadas, por su ^{}."""
    etiquetas: dict[str, str] = {}
    for linea in salida.splitlines():
        objeto, ref = linea.split("\t")
        nombre = ref.removeprefix("refs/tags/")
        if nombre.endswith("^{}"):
            etiquetas[nombre[:-3]] = objeto
        else:
            etiquetas.setdefault(nombre, objeto)
    return etiquetas


def en_orden(tabla: list[dict[str, str]], nombres: list[str]) -> bool:
    """Si cada nombre llegó a `master` en una fusión anterior a la del siguiente."""
    horas = {f["nombre"]: f["en_master_utc"] for f in tabla}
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
    etiquetas = etiquetas_remotas(_ejecuta("git", "ls-remote", "--tags", "origin"))
    hitos = {_ejecuta("git", "rev-parse", f"{c}^{{commit}}").strip(): d for c, d in HITOS.items()}
    subidas = {}
    for commit in {*etiquetas.values(), *hitos}:
        pruebas = json.loads(_ejecuta("gh", "run", "list", "--commit", commit, "--limit", "100",
                                      "--json", "createdAt"))
        subidas[commit] = [p["createdAt"] for p in pruebas]

    def es_ancestro(commit: str, fusion: str) -> bool:
        orden = ["git", "merge-base", "--is-ancestor", commit, fusion]
        return subprocess.run(orden, cwd=RAIZ, check=False).returncode == 0

    tabla = filas(fusiones, etiquetas, hitos, es_ancestro, subidas)
    escribir(tabla)
    print(f"{SALIDA.relative_to(RAIZ)}: {len(fusiones)} fusiones, {len(etiquetas)} etiquetas, "
          f"{len(hitos)} hitos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
