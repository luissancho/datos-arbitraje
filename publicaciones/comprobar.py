"""Comprueba un hilo antes de que Luis lo publique (plan 6, tarea 2).

Mira la cabecera, el largo de cada tuit, que cada cifra esté en las fuentes que el hilo nombra,
el vocabulario, el primer tuit según el bloque y que los commits enlazados estén en
`origin/master`. Dice qué falla y dónde; no calcula nada ni enseña más cifras que las del hilo.

    .venv/bin/python publicaciones/comprobar.py 001        # un hilo
    .venv/bin/python publicaciones/comprobar.py --todos    # todos los de la carpeta
"""

from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

from arbitraje import contiene_vetado

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "publicaciones"
REMOTO = "origin/master"
REPOSITORIO = "https://github.com/luissancho/datos-arbitraje"

CLAVES = ("bloque", "fuentes", "respaldo", "auditoria", "salvedades", "estado", "url")
BLOQUES = ("reglas", "confirmatorio", "secundario", "fuera de protocolo", "exploratorio")
ESTADOS = ("borrador", "aprobado", "publicado")
ARRANQUE = {
    "secundario": "Secundario.",
    "exploratorio": "Exploratorio.",
    "fuera de protocolo": "Fuera de protocolo.",
}
MAXIMO = 280
LARGO_ENLACE = 23

# Atribuir intención está vetado (regla 6); estas frases no están en `VOCABULARIO_VETADO`
# porque solo valen para los hilos.
INTENCION = (
    "quiso", "quisieron", "pretendió", "pretendieron", "a propósito", "deliberadamente",
    "intencionadamente", "a sabiendas", "premeditado", "premeditada", "benefició",
    "beneficiaron", "ayudó", "ayudaron",
)
# «No se rechaza» no quiere decir que no pasara nada.
NULO_MAL_DICHO = ("no ocurrió", "no existió", "no hubo trato", "queda descartado", "está descartado")

MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
    "octubre", "noviembre", "diciembre",
)

ENLACE = re.compile(r"https?://\S+")
DOMINIO = re.compile(r"(?<![\w@/.])(?:[\w-]+\.)+(?:com|org|net|io|dev|app)(?:/\S*)?", re.IGNORECASE)
NUESTRO = re.compile(
    re.escape(REPOSITORIO) + r"/(?:commit|tree|blob)/(?P<sha>[0-9a-f]{7,40})(?:/(?P<ruta>[^\s)»]*))?"
)
NUMERACION = re.compile(r"^(\d+)/\s")
FECHA = re.compile(r"\b(\d{1,2}) de (" + "|".join(MESES) + r")(?: de (\d{4}))?\b", re.IGNORECASE)
TEMPORADA = re.compile(r"(?<!\d)\d{4}/\d{2}(?!\d)")
HORA = re.compile(r"(?<!\d)\d{1,2}:\d{2}(?::\d{2})?(?!\d)")
HEXADECIMAL = re.compile(r"(?<![\w])[0-9a-f]{7,40}(?![\w])")
NUMERO = re.compile(
    r"(?<![\w.,/:\-−])(?P<signo>[-−])?(?P<entero>\d{1,3}(?:\.\d{3})+|\d+)(?:,(?P<dec>\d+))?"
    r"(?P<pct>\s?%)?(?![\w/:]|[.,]\d)"
)


@dataclass
class Hilo:
    cabecera: dict[str, str]
    tuits: list[str]
    texto: str


def leer(texto: str) -> tuple[Hilo, list[str]]:
    """Separa la cabecera, los tuits y el resto; devuelve también lo que está mal formado."""
    fallos = []
    lineas = texto.splitlines()
    cabecera: dict[str, str] = {}
    i = 0
    while i < len(lineas) and lineas[i].strip() != "---":
        linea = lineas[i]
        if ":" in linea and not linea.startswith("#"):
            clave, valor = linea.split(":", 1)
            cabecera[clave.strip()] = valor.strip()
        i += 1
    cuerpo = []
    for linea in lineas[i:]:
        if linea.startswith("## "):
            break
        cuerpo.append(linea)
    bloques = "\n".join(cuerpo).split("\n---\n")
    tuits = [b.strip().strip("-").strip() for b in bloques]
    tuits = [t for t in tuits if t]
    if not tuits:
        fallos.append("el hilo no tiene ningún tuit")
    return Hilo(cabecera, tuits, texto), fallos


def largo(tuit: str) -> int:
    """Caracteres como los cuenta X: cada enlace, 23; los fuera del alfabeto latino, 2."""
    texto = unicodedata.normalize("NFC", tuit)
    enlaces = 0
    for patron in (ENLACE, DOMINIO):
        enlaces += len(patron.findall(texto))
        texto = patron.sub("", texto)
    peso = 0
    for caracter in texto:
        punto = ord(caracter)
        ligero = punto <= 4351 or 8192 <= punto <= 8205 or 8208 <= punto <= 8223 or (
            8242 <= punto <= 8247)
        peso += 1 if ligero else 2
    return peso + enlaces * LARGO_ENLACE


class Fuentes:
    """Lo que dicen los ficheros que el hilo nombra: texto de los Markdown y celdas de los CSV."""

    def __init__(self, rutas: list[Path]):
        self.markdown = ""
        self.crudo = ""
        self.celdas: list[Decimal] = []
        for ruta in rutas:
            texto = _normaliza(ruta.read_text(encoding="utf-8"))
            self.crudo += texto + "\n"
            if ruta.suffix == ".csv":
                for fila in csv.reader(texto.splitlines()):
                    for celda in fila:
                        valor = _decimal(celda.strip())
                        if valor is not None:
                            self.celdas.append(valor)
            else:
                self.markdown += texto + "\n"
        self._redondeadas: dict[int, set[Decimal]] = {}

    def _en_celdas(self, valor: Decimal, decimales: int) -> bool:
        if decimales not in self._redondeadas:
            cuanto = Decimal(1).scaleb(-decimales)
            self._redondeadas[decimales] = {
                c.quantize(cuanto, rounding=ROUND_HALF_UP) for c in self.celdas
            }
        return valor in self._redondeadas[decimales]

    def literal(self, texto: str, en: str, estricto: bool = True) -> bool:
        """`texto` en `en`, sin ser parte de otro número. Sin `estricto`, la coma y el punto
        de alrededor cuentan como separadores, que es lo que son en un CSV."""
        antes, despues = (r"(?<!\d)(?<!\d[.,])", r"(?!\d|[.,]\d)") if estricto else (
            r"(?<!\d)", r"(?!\d)")
        return re.search(antes + re.escape(_normaliza(texto)) + despues, en) is not None

    def numero(self, signo: str, entero: str, dec: str | None, pct: bool) -> bool:
        escrito = ("-" if signo else "") + entero + ("," + dec if dec else "")
        variantes = {escrito}
        if dec is None:
            variantes.add(("-" if signo else "") + entero.replace(".", ""))
        else:
            variantes.add(escrito.replace(",", "."))
        if any(self.literal(v, self.markdown) for v in variantes):
            return True
        decimales = len(dec) if dec else 0
        valor = Decimal(("-" if signo else "") + entero.replace(".", "") + "." + (dec or "0"))
        if self._en_celdas(valor, decimales):
            return True
        return pct and self._en_celdas(valor / 100, decimales + 2)


def _normaliza(texto: str) -> str:
    return texto.replace("−", "-")


def _decimal(texto: str) -> Decimal | None:
    if not re.fullmatch(r"-?\d+(\.\d+)?(e-?\d+)?", texto, re.IGNORECASE):
        return None
    try:
        return Decimal(texto)
    except InvalidOperation:
        return None


def cifras(tuit: str, fuentes: Fuentes, es_commit) -> list[str]:
    """Las cifras del tuit que no están en las fuentes, tal como las escribe el tuit."""
    faltan = []
    texto = NUMERACION.sub("", _normaliza(tuit), count=1)
    texto = ENLACE.sub(" ", texto)
    texto = DOMINIO.sub(" ", texto)
    for m in FECHA.finditer(texto):
        mes = MESES.index(m.group(2).lower()) + 1
        iso = (m.group(3) or "") + f"-{mes:02d}-{int(m.group(1)):02d}"
        if iso not in fuentes.crudo:
            faltan.append(m.group(0))
    texto = FECHA.sub(" ", texto)
    for patron in (TEMPORADA, HORA):
        for m in patron.finditer(texto):
            if not fuentes.literal(m.group(0), fuentes.crudo, estricto=False):
                faltan.append(m.group(0))
        texto = patron.sub(" ", texto)
    texto = HEXADECIMAL.sub(lambda m: " " if es_commit(m.group(0)) else m.group(0), texto)
    for m in NUMERO.finditer(texto):
        entero, dec = m.group("entero"), m.group("dec")
        plano = entero.replace(".", "")
        if dec is None and int(plano) <= 10:
            continue
        es_anio = dec is None and len(plano) == 4 and plano[:2] in ("19", "20")
        if es_anio and fuentes.literal(plano, fuentes.crudo, estricto=False):
            continue
        if not fuentes.numero(m.group("signo") or "", entero, dec, bool(m.group("pct"))):
            faltan.append(m.group(0).strip())
    return faltan


def _git(raiz: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(raiz), *args], capture_output=True, text=True, check=False
    )


def comprobar(ruta: Path, raiz: Path = RAIZ, remoto: str = REMOTO, traer: bool = True) -> list[str]:
    """Todo lo que falla en el hilo de `ruta`; vacío si está limpio."""
    if traer:
        _git(raiz, "fetch", "-q", "origin")
    texto = ruta.read_text(encoding="utf-8")
    hilo, fallos = leer(texto)
    c = hilo.cabecera

    for clave in CLAVES:
        if clave not in c:
            fallos.append(f"cabecera: falta «{clave}»")
        elif clave != "url" and not c[clave]:
            fallos.append(f"cabecera: «{clave}» está vacía")
    if c.get("bloque") and c["bloque"] not in BLOQUES:
        fallos.append(f"cabecera: el bloque «{c['bloque']}» no es uno de {', '.join(BLOQUES)}")
    if c.get("estado") and c["estado"] not in ESTADOS:
        fallos.append(f"cabecera: el estado «{c['estado']}» no es uno de {', '.join(ESTADOS)}")
    if c.get("estado") == "publicado" and not c.get("url"):
        fallos.append("cabecera: un hilo publicado lleva su url")

    rutas = []
    for nombre in (n.strip() for n in c.get("fuentes", "").split(",") if n.strip()):
        if (raiz / nombre).is_file():
            rutas.append(raiz / nombre)
        else:
            fallos.append(f"fuente {nombre}: no existe")
    auditoria = c.get("auditoria", "").split(",")[0].strip()
    if auditoria and not (raiz / auditoria).is_file():
        fallos.append(f"auditoria {auditoria}: no existe")
    fuentes = Fuentes(rutas)

    def en_master(sha: str) -> bool:
        return _git(raiz, "merge-base", "--is-ancestor", sha, remoto).returncode == 0

    def es_commit(sha: str) -> bool:
        return _git(raiz, "rev-parse", "-q", "--verify", f"{sha}^{{commit}}").returncode == 0

    respaldo = HEXADECIMAL.search(c.get("respaldo", ""))
    if c.get("respaldo") and not respaldo:
        fallos.append("respaldo: no nombra ningún commit")
    elif respaldo and not (es_commit(respaldo.group(0)) and en_master(respaldo.group(0))):
        fallos.append(f"respaldo: {respaldo.group(0)} no está en {remoto}")

    for n, tuit in enumerate(hilo.tuits, 1):
        m = NUMERACION.match(tuit)
        if not m or int(m.group(1)) != n:
            fallos.append(f"tuit {n}: no empieza por su numeración «{n}/ »")
        caracteres = largo(tuit)
        if caracteres > MAXIMO:
            fallos.append(f"tuit {n}: {caracteres} caracteres (máximo {MAXIMO})")
        for cifra in cifras(tuit, fuentes, es_commit):
            fallos.append(f"tuit {n}: la cifra «{cifra}» no está en las fuentes")
        for enlace in NUESTRO.finditer(tuit):
            sha, sub = enlace.group("sha"), (enlace.group("ruta") or "").rstrip(".,;:")
            if not (es_commit(sha) and en_master(sha)):
                fallos.append(f"tuit {n}: el enlace a {sha} no está en {remoto}")
            elif sub and _git(raiz, "cat-file", "-e", f"{sha}:{sub}").returncode != 0:
                fallos.append(f"tuit {n}: {sha}/{sub} no existe en ese commit")
        for sha in HEXADECIMAL.findall(NUMERACION.sub("", ENLACE.sub(" ", tuit))):
            if es_commit(sha) and not en_master(sha):
                fallos.append(f"tuit {n}: el commit {sha} no está en {remoto}")

    if hilo.tuits:
        primero = NUMERACION.sub("", hilo.tuits[0], count=1)
        bloque = c.get("bloque", "")
        if bloque in ARRANQUE and not primero.startswith(ARRANQUE[bloque]):
            fallos.append(f"tuit 1: el hilo {bloque} empieza por «{ARRANQUE[bloque]}»")
        minusculas = primero.lower()
        if bloque == "confirmatorio" and not (
            "rechaza" in minusculas and ("ningún" in minusculas or "ninguno" in minusculas)
        ):
            fallos.append("tuit 1: el confirmatorio dice lo primero que ningún contraste rechaza")

    vetadas = contiene_vetado(texto)
    if vetadas:
        fallos.append(f"vocabulario vetado: {', '.join(vetadas)}")
    minusculas = texto.lower()
    for frase in INTENCION:
        if re.search(rf"(?<!\w){re.escape(frase)}(?!\w)", minusculas):
            fallos.append(f"atribuye intención: «{frase}»")
    for frase in NULO_MAL_DICHO:
        if frase in minusculas:
            fallos.append(f"«no se rechaza» escrito como «{frase}»")
    return fallos


def hilos(numeros: list[str]) -> list[Path]:
    rutas = []
    for numero in numeros:
        encontrados = sorted(CARPETA.glob(f"{numero}-*.md"))
        if len(encontrados) != 1:
            raise SystemExit(f"{numero}: hay {len(encontrados)} hilos con ese número")
        rutas.append(encontrados[0])
    return rutas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("numeros", nargs="*", help="número del hilo, p. ej. 001")
    parser.add_argument("--todos", action="store_true", help="todos los hilos de la carpeta")
    args = parser.parse_args(argv)
    if args.todos:
        rutas = sorted(p for p in CARPETA.glob("[0-9][0-9][0-9]-*.md"))
    else:
        rutas = hilos(args.numeros)
    if not rutas:
        parser.error("di qué hilo comprobar")
    malos = 0
    for i, ruta in enumerate(rutas):
        fallos = comprobar(ruta, traer=i == 0)
        if fallos:
            malos += 1
            print(f"{ruta.name}: {len(fallos)} fallos")
            for fallo in fallos:
                print(f"  {fallo}")
        else:
            print(f"{ruta.name}: limpio")
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
