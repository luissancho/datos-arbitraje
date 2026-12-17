"""Las tres etiquetas y las entradas del barrido (plan 6b, decisión D1 y tarea 8).

La ejecución única del 009 exige, antes de empezar:

1. que el método de la fase 4 y sus entradas sigan siendo los de `metodo-v1.0`, salvo el
   protocolo, que se selló después (Desviación 7);
2. que la carpeta `exploratorio/` siga siendo la de `metodo-arbitros-v1.0.1`, salvo lo que escribe
   la ejecución del 008 (`congelado_arbitros.LIBRES`);
3. que la carpeta `barrido/` y el protocolo sean los de `ETIQUETA`, salvo lo que escribe la
   ejecución del 009 (`LIBRES`); `RESULTADOS-BARRIDO.md` está en la raíz, fuera de la carpeta;
4. y que todo lo que lee la ejecución tenga la huella anotada en `entradas.csv`.

`anotar`, antes de la etiqueta, escribe `entradas.csv` con la huella y las filas de cada entrada:
las tablas de saldos de liga y el dominio del 004, las tasas base, las equivalencias, la sal, la
decisión por celda (`datos/barrido/decide.parquet`, fuera de git) y las tablas de la parte II.

Uso:
    python barrido/009-barrido/congelado_barrido.py anotar
    python barrido/009-barrido/congelado_barrido.py comprobar
"""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
from functools import cache
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from arbitraje import agregados, congelado
from arbitraje.congelado import NoCongelado
from arbitraje.manifiesto import RAIZ, huella

ETIQUETA = "metodo-barrido-v1.0"
PROTOCOLO = ("PROTOCOLO.md", "PROTOCOLO.sha256")
CONGELADO = ("barrido", *PROTOCOLO)
CARPETA = "barrido/009-barrido"
# Lo que la ejecución escribe dentro de `barrido/`; el README lo rellena la tarea 21.
LIBRES = frozenset(f"{CARPETA}/{nombre}" for nombre in ("celdas.csv", "robustez.csv", "README.md"))
_ENTRADAS = f"{CARPETA}/entradas.csv"
SALDOS = "datos/modelo/saldos_liga_*.parquet"
FIJAS = (
    "datos/modelo/dominio.parquet",
    "analisis/003-tasas-base/tasas.csv",
    "datos/equivalencias/equipos.csv",
    "datos/sal.txt",
    "datos/barrido/decide.parquet",
    f"{CARPETA}/ya_visto.csv",
    f"{CARPETA}/calibracion.csv",
    f"{CARPETA}/nivel.csv",
    f"{CARPETA}/potencia.csv",
)
COLUMNAS = ("fichero", "sha256", "filas")


@cache
def _arbitros():
    """`congelado_arbitros` del 008, cargado por su ruta: su nombre no está en `sys.path`."""
    ruta = RAIZ / "exploratorio" / "008-arbitros" / "congelado_arbitros.py"
    spec = importlib.util.spec_from_file_location("congelado_arbitros_del_008", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _git(raiz: Path, *argumentos: str) -> str:
    hecho = subprocess.run(["git", "-C", str(raiz), *argumentos], capture_output=True, text=True, check=False)
    if hecho.returncode != 0:
        raise NoCongelado(f"git {' '.join(argumentos)}: {hecho.stderr.strip()}")
    return hecho.stdout


def _corto(raiz: Path, etiqueta: str) -> str:
    return _git(raiz, "rev-parse", "--short", f"{etiqueta}^{{commit}}").strip()


def _existe(raiz: Path, etiqueta: str) -> None:
    hecho = subprocess.run(
        ["git", "-C", str(raiz), "rev-parse", "--verify", "--quiet", f"refs/tags/{etiqueta}"],
        capture_output=True, check=False,
    )  # fmt: skip
    if hecho.returncode != 0:
        raise NoCongelado(f"no existe la etiqueta {etiqueta}")


def _distintas(raiz: Path, etiqueta: str, rutas: tuple[str, ...]) -> set[str]:
    """Rutas bajo `rutas` que difieren de la etiqueta o no están versionadas."""
    _existe(raiz, etiqueta)
    distintas = _git(raiz, "diff", "--name-only", "--no-renames", "-z", etiqueta, "--", *rutas)
    sin_versionar = _git(raiz, "ls-files", "--others", "--exclude-standard", "-z", "--", *rutas)
    return {ruta for ruta in (distintas + sin_versionar).split("\0") if ruta}


def _detener(etiqueta: str, rutas) -> None:
    if rutas:
        raise NoCongelado(f"no coincide con la etiqueta {etiqueta}: {', '.join(sorted(rutas))}")


# --- Entradas -------------------------------------------------------------------------------------


def _entradas_de(raiz: Path) -> dict[str, Path]:
    """Lo que lee la ejecución, por su ruta relativa y en orden. Una entrada fija que falta va
    también, para que se note."""
    saldos = sorted(raiz.glob(SALDOS))
    rutas = {ruta.relative_to(raiz).as_posix(): ruta for ruta in saldos}
    rutas.update({fichero: raiz / fichero for fichero in FIJAS})
    return dict(sorted(rutas.items()))


def _filas(ruta: Path) -> int:
    if ruta.suffix == ".parquet":
        return pq.read_metadata(ruta).num_rows
    if ruta.suffix == ".csv":
        return len(pd.read_csv(ruta, dtype=str))
    return len(ruta.read_text(encoding="utf-8").splitlines())


def anotar(raiz: Path = RAIZ) -> pd.DataFrame:
    """Escribe `entradas.csv` con la huella y las filas de cada entrada; se detiene si falta alguna."""
    entradas = _entradas_de(raiz)
    faltan = [fichero for fichero, ruta in entradas.items() if not ruta.exists()]
    if faltan:
        raise NoCongelado(f"falta alguna entrada: {', '.join(faltan)}")
    filas = [(fichero, huella(ruta), _filas(ruta)) for fichero, ruta in entradas.items()]
    tabla = pd.DataFrame(filas, columns=list(COLUMNAS))
    agregados.escribir(tabla, raiz / _ENTRADAS)
    return tabla


def cambiadas(raiz: Path = RAIZ) -> list[str]:
    """Entradas con otra huella que la anotada, que faltan o que sobran."""
    ruta = raiz / _ENTRADAS
    if not ruta.exists():
        raise NoCongelado(f"las entradas no están anotadas: falta {_ENTRADAS}")
    anotadas = pd.read_csv(ruta, dtype=str)
    if tuple(anotadas.columns) != COLUMNAS:
        raise NoCongelado(f"{_ENTRADAS} no tiene las columnas {', '.join(COLUMNAS)}")
    antes = dict(zip(anotadas["fichero"], anotadas["sha256"], strict=True))
    ahora = {fichero: huella(r) for fichero, r in _entradas_de(raiz).items() if r.exists()}
    return sorted(fichero for fichero in antes.keys() | ahora.keys() | set(FIJAS) if antes.get(fichero) != ahora.get(fichero))


# --- Las tres etiquetas ---------------------------------------------------------------------------


def exigir(raiz: Path = RAIZ) -> tuple[str, str, str]:
    """Se detiene si algo no es lo de su etiqueta o alguna entrada cambió; devuelve los tres
    commits abreviados: fase 4, árbitros y barrido."""
    fase_4 = [ruta for ruta in congelado.fuera_de_la_etiqueta(raiz) if ruta not in PROTOCOLO]
    _detener(congelado.ETIQUETA, fase_4 + congelado.cambiadas(raiz))
    arbitros = _arbitros()
    exploratorio = _distintas(raiz, arbitros.ETIQUETA, ("exploratorio",)) - arbitros.LIBRES
    _detener(arbitros.ETIQUETA, exploratorio)
    _detener(ETIQUETA, (_distintas(raiz, ETIQUETA, CONGELADO) - LIBRES) | set(cambiadas(raiz)))
    return _corto(raiz, congelado.ETIQUETA), _corto(raiz, arbitros.ETIQUETA), _corto(raiz, ETIQUETA)


def main(argv: list[str] | None = None, raiz: Path = RAIZ) -> int:
    analizador = argparse.ArgumentParser(description="Congelado del barrido")
    analizador.add_argument("orden", choices=("anotar", "comprobar"))
    orden = analizador.parse_args(argv).orden
    try:
        if orden == "anotar":
            tabla = anotar(raiz)
            agregados.decir(f"{len(tabla)} entradas anotadas en {_ENTRADAS}")
            return 0
        fase_4, arbitros, barrido = exigir(raiz)
    except NoCongelado as error:
        agregados.decir(str(error))
        return 1
    agregados.decir(
        f"método de la fase 4 idéntico a {congelado.ETIQUETA} (commit {fase_4}), salvo el protocolo; "
        f"el de árbitros, a {_arbitros().ETIQUETA} (commit {arbitros}); el del barrido, el protocolo "
        f"y las entradas, a {ETIQUETA} (commit {barrido})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
