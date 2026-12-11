"""La ejecución única del cotejo de cifras de terceros (plan 4b, fuera de protocolo).

Uso:
    python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py --ensayo
    python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py
    python fuera-de-protocolo/007-cotejo-de-terceros/cotejo_de_terceros.py --fecha AAAA-MM-DD --commit XXXXXXX

Compara las cifras en bruto de `objetivos.csv` con nuestros recuentos. No es un contraste: no hay
modelo, ni comparables, ni valor p. Antes de nada comprueba que el código y las entradas de los
contrastes son los de la etiqueta del método y que en `fuera-de-protocolo/` no hay cambios sin
commit. Calcula todo en memoria y solo al final escribe, todo o nada:

- `celdas.csv`: una fila por cifra de un tercero, con la nuestra, sus partidos y su categoría;
- `por_fuente.csv`: el mismo recuento con cada fuente del esquema común;
- `resumen.csv`: por objetivo, cuántas cifras son iguales, cercanas, distintas o sin veredicto;
- `entradas.csv`: la huella de cada tabla leída;
- el texto de «Resultado» del README, entre sus dos marcas.

Con `--ensayo` hace el mismo cálculo en memoria, texto incluido, y no escribe nada: solo dice
cuántas celdas hay, cuántas tienen cifra, cuántas quedan sin veredicto por cada motivo y cuántas
fuentes ha leído. Se detiene donde se detendría la ejecución.
`--fecha` y `--commit` sirven para repetirla otro día: no debe cambiar ningún fichero.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import tempfile
from datetime import date
from pathlib import Path

import pandas as pd
import terceros

from arbitraje import agregados, ciego, congelado, contiene_vetado, tabla
from arbitraje.manifiesto import RAIZ

CARPETA = Path(__file__).resolve().parent
FUENTES = (
    "football_data",
    "sportmonks",
    "sportmonks_estadisticas",
    "transfermarkt_datasets",
    "kaggle_esd",
)
SALIDAS = ("celdas.csv", "por_fuente.csv", "resumen.csv", "entradas.csv")
MARCAS = ("<!-- cotejo:inicio -->", "<!-- cotejo:fin -->")
ENTRADAS = ["fichero", "sha256", "filas"]


class SinMarcas(Exception):
    """El README no tiene, una vez y en su orden, las dos marcas entre las que va el resultado."""


class TextoVetado(Exception):
    """El texto del resultado lleva vocabulario vetado."""


def _leer(raiz: Path, relativa: str, entradas: list[tuple], **opciones) -> pd.DataFrame:
    """Lee una tabla y anota su huella y sus filas."""
    ruta = raiz / relativa
    leida = pd.read_parquet(ruta) if ruta.suffix == ".parquet" else pd.read_csv(ruta, **opciones)
    entradas.append((relativa, hashlib.sha256(ruta.read_bytes()).hexdigest(), len(leida)))
    return leida


def _tablas(raiz: Path, carpeta: str, entradas: list[tuple]) -> terceros.Tablas:
    return terceros.Tablas(
        _leer(raiz, f"{carpeta}/partidos.parquet", entradas),
        _leer(raiz, f"{carpeta}/recuentos.parquet", entradas),
    )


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
    """De la salida de `git status --porcelain`, las rutas que no son las propias salidas."""
    carpeta = "fuera-de-protocolo/007-cotejo-de-terceros"
    propias = {f"{carpeta}/{nombre}" for nombre in (*SALIDAS, "README.md")}
    rutas = [linea[3:].strip() for linea in estado.splitlines() if linea.strip()]
    return sorted(ruta for ruta in rutas if ruta not in propias)


def ejecutar(
    raiz: Path, carpeta: Path, *, sal: str, fecha: date, commit: str, ensayo: bool = False
) -> int:
    """El cotejo entero. Lee de `raiz`, escribe en `carpeta` y solo si todo ha salido."""
    entradas: list[tuple] = []
    principal = _tablas(raiz, "datos/ciego", entradas)
    fuentes = {
        fuente: _tablas(raiz, f"datos/intermedio/{fuente}", entradas)
        for fuente in FUENTES
        if (raiz / "datos" / "intermedio" / fuente / "partidos.parquet").is_file()
    }
    tasas = _leer(raiz, "analisis/003-tasas-base/tasas.csv", entradas)
    contrastes = _leer(
        raiz, "analisis/006-contrastes/resultados.csv", entradas, dtype=str, keep_default_na=False
    )
    equipos = _leer(raiz, "datos/equivalencias/equipos.csv", entradas)
    entran = {
        "penaltis_favor": tabla.que_entran(tasas, tabla.MEDIDAS["penaltis"]),
        "expulsiones": tabla.que_entran(tasas, tabla.MEDIDAS["expulsiones"]),
    }
    readme = (carpeta / "README.md").read_text(encoding="utf-8")
    _con_resultado(readme, "")
    objetivos = terceros.cargar_objetivos(carpeta / "objetivos.csv", set(equipos["clave"]))
    celdas, por_fuente, resumen = terceros.calcular(
        objetivos, principal, lambda clave: ciego.codigo(clave, "equipo", sal), fuentes, entran
    )
    celdas = celdas.assign(fecha=fecha.isoformat(), commit=commit)
    texto = terceros.texto(celdas, contrastes)
    terceros.cuadra_con_resultados(texto, (raiz / "RESULTADOS.md").read_text(encoding="utf-8"))
    tablas = {
        "celdas.csv": celdas,
        "por_fuente.csv": por_fuente,
        "resumen.csv": resumen,
        "entradas.csv": pd.DataFrame(entradas, columns=ENTRADAS),
    }
    for una in tablas.values():
        terceros.sin_codigos(una)
    terceros.sin_codigos(texto)
    if contiene_vetado(texto):
        raise TextoVetado(", ".join(contiene_vetado(texto)))
    if ensayo:
        sin = celdas[celdas["categoria"] == "sin_veredicto"]
        con_cifra = int(celdas["cifra_nuestra"].notna().sum())
        agregados.decir(f"Celdas: {len(celdas)}; con cifra: {con_cifra}")
        veces = {motivo: int((sin["motivo"] == motivo).sum()) for motivo in terceros.MOTIVOS}
        motivos = ", ".join(f"{motivo}: {cuantas}" for motivo, cuantas in veces.items() if cuantas)
        agregados.decir(f"Sin veredicto: {len(sin)}" + (f" ({motivos})" if motivos else ""))
        faltan = [fuente for fuente in FUENTES if fuente not in fuentes]
        leidas = f"Fuentes leídas: {len(fuentes)} de {len(FUENTES)}"
        agregados.decir(leidas + (f"; faltan: {', '.join(faltan)}" if faltan else ""))
        return 0
    nuevo = _con_resultado(readme, texto)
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
    analizador = argparse.ArgumentParser(description="El cotejo de cifras de terceros.")
    analizador.add_argument("--ensayo", action="store_true", help="no escribe; solo recuentos de celdas")
    analizador.add_argument(
        "--fecha", type=date.fromisoformat, default=date.today(), help="AAAA-MM-DD; por defecto, hoy"
    )
    analizador.add_argument("--commit", default=None, help="por defecto, el commit actual")
    argumentos = analizador.parse_args(argv)
    try:
        congelado.exigir()
    except congelado.NoCongelado as error:
        agregados.decir(f"No se ejecuta: {error}")
        return 1
    ajenos = cambios_ajenos(_git("status", "--porcelain", "--", "fuera-de-protocolo"))
    if ajenos:
        agregados.decir(f"No se ejecuta: hay cambios sin commit en {', '.join(ajenos)}")
        return 1
    commit = argumentos.commit or _git("rev-parse", "--short", "HEAD").strip()
    codigo = ejecutar(
        RAIZ,
        CARPETA,
        sal=ciego.cargar_sal(),
        fecha=argumentos.fecha,
        commit=commit,
        ensayo=argumentos.ensayo,
    )
    if not argumentos.ensayo:
        agregados.decir("Escritas las cuatro salidas y el resultado del README.")
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
