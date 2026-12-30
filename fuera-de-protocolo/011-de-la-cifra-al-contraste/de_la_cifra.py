"""Ensayo mudo, ejecución única y reproducción del análisis 011 (fuera de protocolo 3).

Uso:
    python fuera-de-protocolo/011-de-la-cifra-al-contraste/de_la_cifra.py --ensayo
    python fuera-de-protocolo/011-de-la-cifra-al-contraste/de_la_cifra.py
    python fuera-de-protocolo/011-de-la-cifra-al-contraste/de_la_cifra.py --fecha AAAA-MM-DD \\
        --commit XXXXXXX

Sigue siete cifras en bruto del FC Barcelona por los pasos del método. Exploratorio: no es un
contraste, no calcula el valor p de ninguno y no puede confirmar nada. Antes de nada comprueba
que el código y las entradas de los contrastes son los de la etiqueta del método, salvo el
protocolo, y que no hay cambios sin commit ni en `fuera-de-protocolo/`, donde está lo fijado, ni
en las dos anotaciones de la petición. Calcula todo en memoria y solo al final escribe, todo o
nada:

- `escalera.csv`: una fila por hecho, con cada peldaño y lo copiado de la tabla publicada;
- `familias.csv`: la p corregida de cada celda según la familia en que se corrija;
- `clubes.csv`: cuántos clubes tienen alguna ventana igual de extrema;
- `entradas.csv`: la huella de cada tabla leída;
- el texto de «Resultado» del README, entre sus dos marcas.

`--ensayo` hace el mismo cálculo y no escribe nada: solo dice nueve recuentos. `--fecha` y
`--commit` sirven para repetir la ejecución otro día: no debe cambiar ningún fichero.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
import os
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import escalera
import familias
import pandas as pd
import relato

from arbitraje import agregados, ciego, congelado, contiene_vetado, desvelado
from arbitraje.manifiesto import RAIZ

# `escalera` ya ha puesto en el camino la carpeta del 007, de donde salen las piezas comunes.
del_007 = importlib.import_module("cotejo_de_terceros")

CARPETA = Path(__file__).resolve().parent
EN_GIT = "fuera-de-protocolo/011-de-la-cifra-al-contraste"
SALIDAS = ("escalera.csv", "familias.csv", "clubes.csv", "entradas.csv")
MARCAS = ("<!-- escalera:inicio -->", "<!-- escalera:fin -->")
# Donde no puede haber cambios sin commit al ejecutar: lo fijado y las anotaciones de la petición.
VIGILADO = ("fuera-de-protocolo", "DESVIACIONES.md", "docs/hechos-verificados.md")
# Desde la versión 1.7 difieren de `metodo-v1.0`, y solo ellos (Desviación 7).
PROTOCOLO = ("PROTOCOLO.md", "PROTOCOLO.sha256")
# Lo único que dice el ensayo mudo, en este orden.
RECUENTOS = (
    "hechos", "con_celda", "con_contraste", "sin_referencia",
    "con_menos_partidos_que_la_ventana", "con_tiros", "familias", "filas_de_clubes", "entradas",
)  # fmt: skip
# Las medidas que tienen en `datos/modelo` la variante con los tiros de los dos equipos.
CON_TIROS = ("penaltis", "expulsiones")
DEL_BARRIDO = "barrido/009-barrido/celdas.csv"
DEL_BARRIDO_COMO = {"dtype": {"ya_visto": str}, "low_memory": False}
DEL_006 = "analisis/006-contrastes/resultados.csv"
ENTRADAS = del_007.ENTRADAS
SinMarcas = del_007.SinMarcas
TextoVetado = del_007.TextoVetado


def huella_sin_publicado(ruta: Path) -> str:
    """La huella de una tabla CSV sin su columna `publicado`.

    Marcar un hilo cambia esa columna, y solo esa, en las dos tablas publicadas que aquí se
    copian: con esta huella, la reproducción no cambia al marcarlo y sí con cualquier otro cambio.
    """
    with ruta.open(encoding="utf-8", newline="") as fichero:
        filas = list(csv.reader(fichero))
    if not filas or filas[0].count("publicado") != 1:
        raise ValueError(f"{ruta.name} no tiene una columna publicado, y solo una")
    fuera = filas[0].index("publicado")
    resumen = hashlib.sha256()
    for fila in filas:
        if len(fila) != len(filas[0]):
            raise ValueError(f"{ruta.name} tiene una fila con otro número de columnas")
        resto = fila[:fuera] + fila[fuera + 1 :]
        resumen.update(json.dumps(resto, ensure_ascii=False).encode("utf-8") + b"\n")
    return resumen.hexdigest()


def _leer(
    raiz: Path, relativa: str, entradas: list[tuple], *, sin_publicado: bool = False, **opciones
) -> pd.DataFrame:
    """Lee una tabla y anota su huella y sus filas; la huella, sin `publicado` si se pide."""
    ruta = raiz / relativa
    leida = pd.read_parquet(ruta) if ruta.suffix == ".parquet" else pd.read_csv(ruta, **opciones)
    if sin_publicado:
        entradas.append((f"{relativa} (sin publicado)", huella_sin_publicado(ruta), len(leida)))
    else:
        entradas.append((relativa, hashlib.sha256(ruta.read_bytes()).hexdigest(), len(leida)))
    return leida


def _con_resultado(readme: str, texto: str) -> str:
    """El README con `texto` entre sus dos marcas; lo demás, tal cual."""
    inicio, fin = MARCAS
    una_vez = readme.count(inicio) == 1 and readme.count(fin) == 1
    if not una_vez or readme.index(inicio) > readme.index(fin):
        raise SinMarcas(f"el README no lleva una vez y en este orden {inicio} y {fin}")
    antes, _, resto = readme.partition(inicio)
    _, _, despues = resto.partition(fin)
    return f"{antes}{inicio}\n{texto}\n{fin}{despues}"


def cambios_ajenos(estado: str) -> list[str]:
    """De la salida de `git status --porcelain`, las rutas que no son las cuatro tablas de salida.

    El README no es una de ellas, aunque la ejecución escriba en él: lleva lo fijado, y con un
    cambio suyo sin commit no se ejecuta. Por eso se reproduce con las salidas ya en un commit.
    """
    propias = {f"{EN_GIT}/{nombre}" for nombre in SALIDAS}
    rutas = [linea[3:].strip() for linea in estado.splitlines() if linea.strip()]
    return sorted(ruta for ruta in rutas if ruta not in propias)


@dataclass(frozen=True)
class Calculado:
    """El cálculo entero, en memoria: las cuatro tablas, el texto y el README de partida."""

    peldanos: pd.DataFrame
    corregidas: pd.DataFrame
    clubes: pd.DataFrame
    entradas: pd.DataFrame
    texto: str
    readme: str


def _calcular(raiz: Path, carpeta: Path, sal: str) -> Calculado:
    """Lee las doce entradas y lo calcula todo; se detiene antes de devolver algo que no cuadre."""
    entradas: list[tuple] = []
    del_modelo = "datos/modelo/saldos_liga_{}_principal{}.parquet"
    tablas = escalera.Tablas(
        partidos=_leer(raiz, "datos/ciego/partidos.parquet", entradas),
        recuentos=_leer(raiz, "datos/ciego/recuentos.parquet", entradas),
        saldos={
            medida: _leer(raiz, del_modelo.format(medida, ""), entradas)
            for medida in escalera.MEDIDAS
        },
        con_tiros={
            medida: _leer(raiz, del_modelo.format(medida, "_con_tiros"), entradas)
            for medida in CON_TIROS
        },
        # Entera y con «Lo ya visto» como texto: por trozos, un «18» suelto se leería como 18,0.
        celdas=_leer(raiz, DEL_BARRIDO, entradas, sin_publicado=True, **DEL_BARRIDO_COMO),
        resultados=_leer(
            raiz, DEL_006, entradas, sin_publicado=True, dtype=str, keep_default_na=False
        ),
        del_007=_leer(raiz, "fuera-de-protocolo/007-cotejo-de-terceros/celdas.csv", entradas),
        del_010=_leer(raiz, "fuera-de-protocolo/010-cotejo-real-madrid-tv/celdas.csv", entradas),
    )
    readme = (carpeta / "README.md").read_text(encoding="utf-8")
    _con_resultado(readme, "")
    hechos = escalera.cargar_hechos(carpeta / "hechos.csv")
    huella = hashlib.sha256((carpeta / "hechos.csv").read_bytes()).hexdigest()
    entradas.append((f"{EN_GIT}/hechos.csv", huella, len(hechos)))
    club = desvelado.NOMBRE_DEL_CLUB
    peldanos = escalera.calcular(
        hechos, tablas, desvelado.codigo_del_club(sal), desvelado.CLUB_CONTRASTADO, club
    )
    suyas = {
        hecho.hecho: escalera.de_la_celda(hecho, tablas.celdas, club, escalera.LIGA)
        for hecho in hechos
        if hecho.referencia == "celda"
    }
    corregidas, clubes = familias.de_las_celdas(tablas.celdas, suyas)
    descripciones = {hecho.hecho: hecho.descripcion for hecho in hechos}
    texto = relato.texto(peldanos, corregidas, clubes, tablas.resultados, descripciones)
    relato.cuadra_con_resultados(texto, (raiz / "RESULTADOS.md").read_text(encoding="utf-8"))
    calculado = Calculado(
        peldanos, corregidas, clubes, pd.DataFrame(entradas, columns=ENTRADAS), texto, readme
    )
    for una in (calculado.peldanos, calculado.corregidas, calculado.clubes, calculado.entradas):
        escalera.terceros.sin_codigos(una)
    escalera.terceros.sin_codigos(texto)
    if contiene_vetado(texto):
        raise TextoVetado(", ".join(contiene_vetado(texto)))
    return calculado


def ensayo(raiz: Path, carpeta: Path, *, sal: str) -> dict[str, int]:
    """El cálculo entero, en memoria y sin escribir nada: solo devuelve nueve recuentos."""
    calculado = _calcular(raiz, carpeta, sal)
    peldanos = calculado.peldanos
    referencias = peldanos["referencia"]
    con_menos = peldanos["partidos"] < peldanos["partidos_de_la_ventana"]
    cuantos = (
        len(peldanos), (referencias == "celda").sum(), (referencias == "contraste").sum(),
        (referencias == "ninguna").sum(), con_menos.sum(),
        peldanos["efecto_con_tiros"].notna().sum(), len(calculado.corregidas),
        len(calculado.clubes), len(calculado.entradas),
    )  # fmt: skip
    return {nombre: int(valor) for nombre, valor in zip(RECUENTOS, cuantos, strict=True)}


def ejecutar(raiz: Path, carpeta: Path, *, sal: str, fecha: date, commit: str) -> int:
    """La ejecución entera. Lee de `raiz`, escribe en `carpeta` y solo si todo ha salido."""
    calculado = _calcular(raiz, carpeta, sal)
    tablas = {
        "escalera.csv": calculado.peldanos.assign(fecha=fecha.isoformat(), commit=commit),
        "familias.csv": calculado.corregidas,
        "clubes.csv": calculado.clubes,
        "entradas.csv": calculado.entradas,
    }
    nuevo = _con_resultado(calculado.readme, calculado.texto)
    with tempfile.TemporaryDirectory(dir=carpeta) as temporal:
        for nombre, una in tablas.items():
            una.to_csv(Path(temporal) / nombre, index=False, lineterminator="\n")
        (Path(temporal) / "README.md").write_text(nuevo, encoding="utf-8")
        for nombre in (*SALIDAS, "README.md"):
            os.replace(Path(temporal) / nombre, carpeta / nombre)
    return 0


def _git(*argumentos: str) -> str:
    orden = ["git", *argumentos]
    return subprocess.run(orden, cwd=RAIZ, check=True, capture_output=True, text=True).stdout


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="De la cifra al contraste (análisis 011).")
    analizador.add_argument("--ensayo", action="store_true", help="no escribe; solo recuentos")
    hoy = date.today()
    analizador.add_argument(
        "--fecha", type=date.fromisoformat, default=hoy, help="AAAA-MM-DD; por defecto, hoy"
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
        etiqueta, distintas = congelado.ETIQUETA, ", ".join(rutas)
        agregados.decir(f"No se ejecuta: no coincide con la etiqueta {etiqueta}: {distintas}")
        return 1
    ajenos = cambios_ajenos(_git("status", "--porcelain", "--", *VIGILADO))
    if ajenos:
        agregados.decir(f"No se ejecuta: hay cambios sin commit en {', '.join(ajenos)}")
        return 1
    sal = ciego.cargar_sal()
    if argumentos.ensayo:
        for nombre, cuantos in ensayo(RAIZ, CARPETA, sal=sal).items():
            agregados.decir(f"{nombre}: {cuantos}")
        return 0
    commit = argumentos.commit or _git("rev-parse", "--short", "HEAD").strip()
    codigo = ejecutar(RAIZ, CARPETA, sal=sal, fecha=argumentos.fecha, commit=commit)
    agregados.decir("Escritas las cuatro salidas y el resultado del README.")
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
