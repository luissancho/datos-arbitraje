"""Las dos etiquetas del análisis de árbitros (plan 5, decisión D1, tarea 9).

La ejecución única del 008 exige dos cosas antes de empezar: que el método de la fase 4 y sus
entradas sigan siendo los de `metodo-v1.0`, y que la carpeta `exploratorio/` y el protocolo sean
los de `ETIQUETA` (`metodo-arbitros-v1.0.1` desde la Corrección 1 (árbitros)), salvo lo que
escribe la propia ejecución.

El protocolo es la excepción. La Desviación 7 lo selló en la versión 1.7 después de
`metodo-v1.0`, sin tocar nada congelado: `PROTOCOLO.md` y `PROTOCOLO.sha256` pueden diferir de
`metodo-v1.0` y tienen que ser los de `ETIQUETA`. Todo lo demás de
`arbitraje.congelado.CONGELADO`, y las entradas, siguen siendo los de `metodo-v1.0`.

Uso:
    python exploratorio/008-arbitros/congelado_arbitros.py comprobar
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from arbitraje import agregados, congelado
from arbitraje.congelado import NoCongelado
from arbitraje.manifiesto import RAIZ

ETIQUETA = "metodo-arbitros-v1.0.1"  # Corrección 1 (árbitros), DESVIACIONES.md
PROTOCOLO = ("PROTOCOLO.md", "PROTOCOLO.sha256")
CONGELADO = ("exploratorio", *PROTOCOLO)
# Lo que la ejecución escribe dentro de `exploratorio/`. `RESULTADOS-ARBITROS.md` está fuera.
LIBRES = frozenset(
    f"exploratorio/008-arbitros/{nombre}"
    for nombre in ("README.md", "colectivo.csv", "parejas.csv", "robustez.csv", "entradas.csv")
)


def _git(raiz: Path, *argumentos: str) -> str:
    hecho = subprocess.run(["git", "-C", str(raiz), *argumentos], capture_output=True, text=True,
                           check=False)
    if hecho.returncode != 0:
        raise NoCongelado(f"git {' '.join(argumentos)}: {hecho.stderr.strip()}")
    return hecho.stdout


def fuera_de_la_etiqueta(raiz: Path = RAIZ, etiqueta: str = ETIQUETA) -> list[str]:
    """Rutas de `CONGELADO`, menos `LIBRES`, que difieren de la etiqueta o no están versionadas."""
    existe = subprocess.run(
        ["git", "-C", str(raiz), "rev-parse", "--verify", "--quiet", f"refs/tags/{etiqueta}"],
        capture_output=True, check=False,
    )
    if existe.returncode != 0:
        raise NoCongelado(f"no existe la etiqueta {etiqueta}")
    distintas = _git(raiz, "diff", "--name-only", "--no-renames", "-z", etiqueta, "--", *CONGELADO)
    sin_versionar = _git(raiz, "ls-files", "--others", "--exclude-standard", "-z", "--", *CONGELADO)
    rutas = {ruta for ruta in (distintas + sin_versionar).split("\0") if ruta}
    return sorted(rutas - LIBRES)


def _fase_4(raiz: Path) -> str:
    """Como `arbitraje.congelado.exigir`, salvo el protocolo, que vigila la etiqueta del 008."""
    rutas = [ruta for ruta in congelado.fuera_de_la_etiqueta(raiz) if ruta not in PROTOCOLO]
    rutas += congelado.cambiadas(raiz)
    if rutas:
        raise NoCongelado(f"no coincide con la etiqueta {congelado.ETIQUETA}: {', '.join(rutas)}")
    return _git(raiz, "rev-parse", "--short", f"{congelado.ETIQUETA}^{{commit}}").strip()


def exigir(raiz: Path = RAIZ) -> tuple[str, str]:
    """Se detiene si el método de la fase 4, sus entradas, el del 008 o el protocolo no son los de
    sus etiquetas; devuelve los dos commits abreviados."""
    fase_4 = _fase_4(raiz)
    rutas = fuera_de_la_etiqueta(raiz)
    if rutas:
        raise NoCongelado(f"no coincide con la etiqueta {ETIQUETA}: {', '.join(rutas)}")
    return fase_4, _git(raiz, "rev-parse", "--short", f"{ETIQUETA}^{{commit}}").strip()


def main(argv: list[str] | None = None, raiz: Path = RAIZ) -> int:
    analizador = argparse.ArgumentParser(description="Congelado del análisis de árbitros")
    analizador.add_argument("orden", choices=("comprobar",))
    analizador.parse_args(argv)
    try:
        fase_4, arbitros = exigir(raiz)
    except NoCongelado as error:
        agregados.decir(str(error))
        return 1
    agregados.decir(
        f"método de la fase 4 idéntico a {congelado.ETIQUETA} (commit {fase_4}), salvo el "
        f"protocolo; el de árbitros y el protocolo, a {ETIQUETA} (commit {arbitros})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
