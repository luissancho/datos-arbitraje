"""Congelado del método: el código y las entradas del desvelado son los de la etiqueta.

El protocolo (sección 10) pide congelar el código antes de mirar ningún resultado con nombre. La
etiqueta `metodo-v1.0` fija el código; las entradas, que no se suben (la capa ciega y lo que deja
el modelo), se fijan por su huella en `analisis/006-contrastes/entradas.csv`, que sí va en la
etiqueta. La ejecución de los contrastes empieza por `exigir`: se detiene si algo de `CONGELADO`
difiere de la etiqueta o si alguna entrada tiene otra huella.

Uso:
    python -m arbitraje.congelado anotar      # antes de la etiqueta: anota las huellas
    python -m arbitraje.congelado entradas    # cuántas entradas han cambiado, sin mirar la etiqueta
    python -m arbitraje.congelado comprobar   # lo que hace la ejecución antes de empezar
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from arbitraje import agregados
from arbitraje.manifiesto import RAIZ, huella

ETIQUETA = "metodo-v1.0"
_ENTRADAS = "analisis/006-contrastes/entradas.csv"
ENTRADAS = RAIZ / _ENTRADAS
# Carpetas, fuera de git, de las que lee la ejecución. Cuenta cada `*.parquet` suyo.
CARPETAS = ("datos/ciego", "datos/modelo")
# Rutas que tienen que ser idénticas a la etiqueta.
CONGELADO = (
    "src",
    "tests",
    "analisis",
    "pyproject.toml",
    "PROTOCOLO.md",
    "PROTOCOLO.sha256",
    "datos/sal.sha256",
    "datos/equivalencias",
    "datos/ciego/HUELLAS.csv",
    "datos/correcciones.csv",
    "datos/despachos.csv",
)
# Lo que la ejecución escribe dentro de esas rutas y, por tanto, puede cambiar.
LIBRES = frozenset(
    f"analisis/006-contrastes/{nombre}"
    for nombre in ("README.md", "resultados.csv", "descriptivo_c.csv", "descriptivo_europa.csv", "cotejo_del_club.csv")
)
COLUMNAS = ["fichero", "sha256", "filas"]


class NoCongelado(Exception):
    """El código o las entradas no son los de la etiqueta del método."""


def _git(raiz: Path, *argumentos: str) -> str:
    hecho = subprocess.run(["git", "-C", str(raiz), *argumentos], capture_output=True, text=True, check=False)
    if hecho.returncode != 0:
        raise NoCongelado(f"git {' '.join(argumentos)}: {hecho.stderr.strip()}")
    return hecho.stdout


def _entradas_de(raiz: Path) -> dict[str, Path]:
    """Los ficheros de entrada que hay ahora, por su ruta relativa y en orden."""
    rutas = [ruta for carpeta in CARPETAS for ruta in sorted((raiz / carpeta).glob("*.parquet"))]
    return {ruta.relative_to(raiz).as_posix(): ruta for ruta in rutas}


def anotar(raiz: Path = RAIZ, destino: Path | None = None) -> pd.DataFrame:
    """Anota la huella y las filas de cada entrada. Sin `destino`, en el `entradas.csv` de `raiz`."""
    filas = [(fichero, huella(ruta), pq.read_metadata(ruta).num_rows) for fichero, ruta in _entradas_de(raiz).items()]
    tabla = pd.DataFrame(filas, columns=COLUMNAS)
    agregados.escribir(tabla, destino or raiz / _ENTRADAS)
    return tabla


def cambiadas(raiz: Path = RAIZ, entradas: Path | None = None) -> list[str]:
    """Entradas con otra huella que la anotada, que faltan o que sobran."""
    entradas = entradas or raiz / _ENTRADAS
    if not entradas.exists():
        raise NoCongelado(f"las entradas no están anotadas: falta {_ENTRADAS}")
    anotadas = pd.read_csv(entradas, dtype=str)
    antes = dict(zip(anotadas["fichero"], anotadas["sha256"], strict=True))
    ahora = {fichero: huella(ruta) for fichero, ruta in _entradas_de(raiz).items()}
    return sorted(fichero for fichero in antes.keys() | ahora.keys() if antes.get(fichero) != ahora.get(fichero))


def fuera_de_la_etiqueta(raiz: Path = RAIZ, etiqueta: str = ETIQUETA) -> list[str]:
    """Rutas de `CONGELADO`, menos `LIBRES`, que difieren de la etiqueta o no están versionadas."""
    existe = subprocess.run(
        ["git", "-C", str(raiz), "rev-parse", "--verify", "--quiet", f"refs/tags/{etiqueta}"],
        capture_output=True, check=False,
    )  # fmt: skip
    if existe.returncode != 0:
        raise NoCongelado(f"no existe la etiqueta {etiqueta}")
    distintas = _git(raiz, "diff", "--name-only", "--no-renames", "-z", etiqueta, "--", *CONGELADO)
    sin_versionar = _git(raiz, "ls-files", "--others", "--exclude-standard", "-z", "--", *CONGELADO)
    rutas = {ruta for ruta in (distintas + sin_versionar).split("\0") if ruta}
    return sorted(rutas - LIBRES)


def exigir(raiz: Path = RAIZ, etiqueta: str = ETIQUETA) -> str:
    """Se detiene si el código o las entradas no son los de la etiqueta; devuelve su commit abreviado."""
    rutas = fuera_de_la_etiqueta(raiz, etiqueta) + cambiadas(raiz)
    if rutas:
        raise NoCongelado(f"no coincide con la etiqueta {etiqueta}: {', '.join(rutas)}")
    return _git(raiz, "rev-parse", "--short", f"{etiqueta}^{{commit}}").strip()


def main(argv: list[str] | None = None, raiz: Path = RAIZ) -> int:
    analizador = argparse.ArgumentParser(description="Congelado del método")
    analizador.add_argument("orden", choices=("anotar", "entradas", "comprobar"))
    orden = analizador.parse_args(argv).orden
    if orden == "anotar":
        agregados.decir(f"{len(anotar(raiz))} entradas anotadas en {_ENTRADAS}")
        return 0
    try:
        if orden == "entradas":
            distintas = cambiadas(raiz)
            agregados.decir(f"{len(distintas)} entradas cambiadas")
            for fichero in distintas:
                agregados.decir(f"  {fichero}")
            return 1 if distintas else 0
        commit = exigir(raiz)
    except NoCongelado as error:
        agregados.decir(str(error))
        return 1
    agregados.decir(f"código y entradas idénticos a la etiqueta {ETIQUETA} (commit {commit})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
