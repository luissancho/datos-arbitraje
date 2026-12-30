"""La ejecución única del cotejo con el vídeo de Real Madrid TV (fuera de protocolo 2).

Uso:
    python fuera-de-protocolo/010-cotejo-real-madrid-tv/cotejo_rmtv.py
    python fuera-de-protocolo/010-cotejo-real-madrid-tv/cotejo_rmtv.py --fecha AAAA-MM-DD --commit XXXXXXX

Pone nuestros recuentos de amarillas y expulsiones del FC Barcelona y del Real Madrid al lado de
las cifras de `objetivos.csv`. No es un contraste: no hay modelo, ni comparables, ni valor p.
Antes de nada comprueba que el código y las entradas de los contrastes son los de la etiqueta
del método, salvo el protocolo, y que no hay cambios sin commit ni en `fuera-de-protocolo/`, donde
está lo fijado, ni en las dos anotaciones de la petición. Calcula
todo en memoria y solo al final escribe, todo o nada:

- `celdas.csv`: una fila por medida y club, con lo nuestro, lo del vídeo, el resto y la lectura;
- `por_fuente.csv`: el mismo recuento con cada fuente del esquema común;
- `entradas.csv`: la huella de cada tabla leída;
- el texto de «Resultado» del README, entre sus dos marcas.

`--fecha` y `--commit` sirven para repetirla otro día: no debe cambiar ningún fichero.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import os
import subprocess
import tempfile
from datetime import date
from pathlib import Path

import pandas as pd
import rmtv

from arbitraje import agregados, ciego, congelado, contiene_vetado
from arbitraje.manifiesto import RAIZ

# `rmtv` ya ha puesto en el camino la carpeta del 007, de donde salen las piezas comunes.
del_007 = importlib.import_module("cotejo_de_terceros")

CARPETA = Path(__file__).resolve().parent
EN_GIT = "fuera-de-protocolo/010-cotejo-real-madrid-tv"
SALIDAS = ("celdas.csv", "por_fuente.csv", "entradas.csv")
# Donde no puede haber cambios sin commit al ejecutar: lo fijado y las anotaciones de la petición.
VIGILADO = ("fuera-de-protocolo", "DESVIACIONES.md", "docs/hechos-verificados.md")
# Desde la versión 1.7 difieren de `metodo-v1.0`, y solo ellos (Desviación 7).
PROTOCOLO = ("PROTOCOLO.md", "PROTOCOLO.sha256")
SinMarcas = del_007.SinMarcas
TextoVetado = del_007.TextoVetado


def cambios_ajenos(estado: str) -> list[str]:
    """De la salida de `git status --porcelain`, las rutas que no son las tres tablas de salida.

    El README no es una de ellas, aunque la ejecución escriba en él: lleva lo fijado, y con un
    cambio suyo sin commit no se ejecuta. Por eso se reproduce con las salidas ya en un commit.
    """
    propias = {f"{EN_GIT}/{nombre}" for nombre in SALIDAS}
    rutas = [linea[3:].strip() for linea in estado.splitlines() if linea.strip()]
    return sorted(ruta for ruta in rutas if ruta not in propias)


def ejecutar(raiz: Path, carpeta: Path, *, sal: str, fecha: date, commit: str) -> int:
    """El cotejo entero. Lee de `raiz`, escribe en `carpeta` y solo si todo ha salido."""
    entradas: list[tuple] = []
    principal = del_007._tablas(raiz, "datos/ciego", entradas)
    fuentes = {
        fuente: del_007._tablas(raiz, f"datos/intermedio/{fuente}", entradas)
        for fuente in del_007.FUENTES
        if (raiz / "datos" / "intermedio" / fuente / "partidos.parquet").is_file()
    }
    tasas = del_007._leer(raiz, "analisis/003-tasas-base/tasas.csv", entradas)
    contrastes = del_007._leer(
        raiz, "analisis/006-contrastes/resultados.csv", entradas, dtype=str, keep_default_na=False
    )
    readme = (carpeta / "README.md").read_text(encoding="utf-8")
    del_007._con_resultado(readme, "")
    objetivos = rmtv.cargar_objetivos(carpeta / "objetivos.csv")
    huella = hashlib.sha256((carpeta / "objetivos.csv").read_bytes()).hexdigest()
    entradas.append((f"{EN_GIT}/objetivos.csv", huella, len(objetivos)))
    celdas, por_fuente = rmtv.calcular(
        objetivos, principal, lambda clave: ciego.codigo(clave, "equipo", sal), fuentes, tasas
    )
    texto = rmtv.texto(celdas, por_fuente, contrastes)
    rmtv.cuadra_con_resultados(texto, (raiz / "RESULTADOS.md").read_text(encoding="utf-8"))
    tablas = {
        "celdas.csv": celdas.assign(fecha=fecha.isoformat(), commit=commit),
        "por_fuente.csv": por_fuente,
        "entradas.csv": pd.DataFrame(entradas, columns=del_007.ENTRADAS),
    }
    for una in tablas.values():
        rmtv.terceros.sin_codigos(una)
    rmtv.terceros.sin_codigos(texto)
    if contiene_vetado(texto):
        raise TextoVetado(", ".join(contiene_vetado(texto)))
    nuevo = del_007._con_resultado(readme, texto)
    with tempfile.TemporaryDirectory(dir=carpeta) as temporal:
        for nombre, una in tablas.items():
            una.to_csv(Path(temporal) / nombre, index=False, lineterminator="\n")
        (Path(temporal) / "README.md").write_text(nuevo, encoding="utf-8")
        for nombre in (*SALIDAS, "README.md"):
            os.replace(Path(temporal) / nombre, carpeta / nombre)
    return 0


def _git(*argumentos: str) -> str:
    orden = subprocess.run(["git", *argumentos], cwd=RAIZ, check=True, capture_output=True, text=True)
    return orden.stdout


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="El cotejo con el vídeo de Real Madrid TV.")
    analizador.add_argument(
        "--fecha", type=date.fromisoformat, default=date.today(), help="AAAA-MM-DD; por defecto, hoy"
    )
    analizador.add_argument("--commit", default=None, help="por defecto, el commit actual")
    argumentos = analizador.parse_args(argv)
    try:
        rutas = [ruta for ruta in congelado.fuera_de_la_etiqueta(RAIZ) if ruta not in PROTOCOLO]
        rutas += congelado.cambiadas(RAIZ)
    except congelado.NoCongelado as error:
        agregados.decir(f"No se ejecuta: {error}")
        return 1
    if rutas:
        distintas = ", ".join(rutas)
        agregados.decir(f"No se ejecuta: no coincide con la etiqueta {congelado.ETIQUETA}: {distintas}")
        return 1
    ajenos = cambios_ajenos(_git("status", "--porcelain", "--", *VIGILADO))
    if ajenos:
        agregados.decir(f"No se ejecuta: hay cambios sin commit en {', '.join(ajenos)}")
        return 1
    commit = argumentos.commit or _git("rev-parse", "--short", "HEAD").strip()
    codigo = ejecutar(RAIZ, CARPETA, sal=ciego.cargar_sal(), fecha=argumentos.fecha, commit=commit)
    agregados.decir("Escritas las tres salidas y el resultado del README.")
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
