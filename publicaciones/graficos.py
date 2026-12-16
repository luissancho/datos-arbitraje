"""Gráficos de los hilos, solo con tablas ya publicadas (plan 6, tarea 5, decisión D5).

No calcula ninguna cifra: dibuja valores que están en las tablas y escribe los textos tal como
los da `RESULTADOS.md`. Si una fila esperada falta, un valor no es un número o el Markdown no
casa con el CSV, se detiene. Escribe SVG en `publicaciones/graficos/`; con `--png`, también PNG
con `rsvg-convert`, que es lo que acepta X (los PNG no se versionan).

    .venv/bin/python publicaciones/graficos.py          # los cinco gráficos, en SVG
    .venv/bin/python publicaciones/graficos.py --png    # y en PNG
"""

from __future__ import annotations

import argparse
import csv
import io
import math
import shutil
import subprocess
import sys
from collections.abc import Callable
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "publicaciones" / "graficos"
CSV_006 = "analisis/006-contrastes/resultados.csv"
EUROPA = "analisis/006-contrastes/descriptivo_europa.csv"
COLECTIVO = "exploratorio/008-arbitros/colectivo.csv"
MD = "RESULTADOS.md"
CLUB = "FC Barcelona"  # el club contrastado, tal como lo escribe descriptivo_europa.csv

LIGAS = {"ES1": "La Liga", "EN1": "Premier League", "DE1": "Bundesliga", "IT1": "Serie A",
         "FR1": "Ligue 1"}
HIPOTESIS = ("A", "B", "C")

# Paleta de referencia de la skill dataviz, modo claro: un solo color de serie.
FONDO, TEXTO, TEXTO_2, REJILLA, CERO = "#ffffff", "#191919", "#666666", "#e6e6e6", "#191919"
SERIE, OTROS = "#257de0", "#a3a3a3"
LETRA = "Helvetica, Arial, sans-serif"


class ErrorGrafico(Exception):
    """Falta un valor o no casa con su tabla: no se dibuja nada."""


# --- lectura ---------------------------------------------------------------------------------

def _csv(raiz: Path, ruta: str) -> list[dict[str, str]]:
    texto = (raiz / ruta).read_text(encoding="utf-8")
    return list(csv.DictReader(io.StringIO(texto, newline="")))


def _numero(texto: str, donde: str) -> float:
    try:
        valor = float(texto)
    except ValueError as error:
        raise ErrorGrafico(f"{donde}: «{texto}» no es un número") from error
    if not math.isfinite(valor):
        raise ErrorGrafico(f"{donde}: «{texto}» no es un número finito")
    return valor


def _tablas_md(raiz: Path) -> list[dict[str, str]]:
    """Las filas de las tablas de contrastes de `RESULTADOS.md` (sin la de robustez)."""
    filas = []
    lineas = (raiz / MD).read_text(encoding="utf-8").splitlines()
    cabecera = None
    for i, linea in enumerate(lineas):
        if not linea.startswith("|"):
            cabecera = None
            continue
        celdas = [c.strip() for c in linea.split("|")[1:-1]]
        siguiente = lineas[i + 1] if i + 1 < len(lineas) else ""
        if siguiente.startswith("|---"):
            es_contraste = celdas[0] == "id" and "repetición" not in celdas
            cabecera = celdas if es_contraste else None
            continue
        if cabecera and not linea.startswith("|---") and len(celdas) == len(cabecera):
            filas.append(dict(zip(cabecera, celdas, strict=True)))
    return filas


def _txt(valor: float) -> str:
    """Como escribe `RESULTADOS.md` el efecto: signo, cuatro decimales y coma."""
    return f"{valor:+.4f}".replace(".", ",")


def _efectos(raiz: Path, bloque: str, medidas: tuple[str, ...]) -> list[dict]:
    """Efecto e intervalo de cada contraste principal del bloque, cotejado con el Markdown."""
    tabla = {f["id"]: f for f in _csv(raiz, CSV_006)}
    md = {f["id"]: f for f in _tablas_md(raiz)}
    salida = []
    for medida in medidas:
        for hip in HIPOTESIS:
            ident = f"{hip}-{medida}-principal"
            fila = tabla.get(ident)
            if fila is None or fila["bloque"] != bloque or ident not in md:
                raise ErrorGrafico(f"{ident}: falta en {CSV_006} o en {MD}")
            efecto = _numero(fila["efecto"], ident)
            bajo, alto = _numero(fila["ic_bajo"], ident), _numero(fila["ic_alto"], ident)
            texto, intervalo = md[ident]["efecto"], md[ident]["IC 95 %"]
            if texto != _txt(efecto) or intervalo != f"de {_txt(bajo)} a {_txt(alto)}":
                raise ErrorGrafico(f"{ident}: {MD} y {CSV_006} no casan")
            salida.append({"id": ident, "hipotesis": hip, "medida": medida, "efecto": efecto,
                           "bajo": bajo, "alto": alto, "texto": texto})
    return salida


# --- dibujo ----------------------------------------------------------------------------------

class Lienzo:
    def __init__(self, ancho: int, alto: int):
        self.ancho, self.alto, self.partes = ancho, alto, []

    def texto(self, x, y, contenido, tam=16, color=TEXTO, ancla="start", peso="normal", **extra):
        atributos = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in extra.items())
        self.partes.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{tam}" fill="{color}" '
            f'text-anchor="{ancla}" font-weight="{peso}"{atributos}>{escape(contenido)}</text>')

    def linea(self, x1, y1, x2, y2, color=REJILLA, grueso=1):
        self.partes.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                           f'stroke="{color}" stroke-width="{grueso}" stroke-linecap="round"/>')

    def punto(self, x, y, r=6, color=SERIE, titulo="", **datos):
        atributos = "".join(f' data-{k}="{v}"' for k, v in datos.items())
        self.partes.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="{FONDO}" '
            f'stroke-width="2"{atributos}><title>{escape(titulo)}</title></circle>')

    def svg(self, titulo: str) -> str:
        cuerpo = "\n".join(self.partes)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.ancho}" '
                f'height="{self.alto}" viewBox="0 0 {self.ancho} {self.alto}" '
                f'font-family="{LETRA}" role="img" aria-label="{escape(titulo)}">\n'
                f'<rect width="100%" height="100%" fill="{FONDO}"/>\n{cuerpo}\n</svg>\n')


def _marcas(minimo: float, maximo: float, cuantas: int = 5) -> list[float]:
    paso_crudo = (maximo - minimo) / cuantas
    magnitud = 10 ** math.floor(math.log10(paso_crudo))
    paso = next(m * magnitud for m in (1, 2, 2.5, 5, 10) if m * magnitud >= paso_crudo)
    inicio = math.ceil(minimo / paso - 1e-9)
    return [round(k * paso, 10) for k in range(inicio, math.floor(maximo / paso + 1e-9) + 1)]


def _numero_es(valor: float) -> str:
    texto = f"{valor:.10f}".rstrip("0").rstrip(".")
    return texto.replace(".", ",")  # con el guion de RESULTADOS.md, no el signo menos


def _eje(lienzo, x0, x1, y_arriba, y_abajo, minimo, maximo, cero=True):
    """Rejilla vertical, etiquetas abajo y, si toca, la línea del cero; devuelve la escala."""

    def escala(v):
        return x0 + (v - minimo) / (maximo - minimo) * (x1 - x0)

    for marca in _marcas(minimo, maximo):
        x = escala(marca)
        lienzo.linea(x, y_arriba, x, y_abajo)
        lienzo.texto(x, y_abajo + 22, _numero_es(marca), tam=14, color=TEXTO_2, ancla="middle")
    if cero:
        lienzo.linea(escala(0), y_arriba, escala(0), y_abajo, color=CERO, grueso=1.5)
    return escala


def _dominio(valores: list[float], desde_cero: bool = False) -> tuple[float, float]:
    minimo, maximo = min([*valores, 0.0]), max([*valores, 0.0])
    margen = (maximo - minimo) * 0.08 or 1.0
    return (0.0 if desde_cero else minimo - margen), maximo + margen


def _bosque(filas: list[dict], titulo: str, subtitulo: str, medidas: tuple[str, ...]):
    """Un panel por medida, una fila por hipótesis: efecto, intervalo y la línea del cero."""
    ancho, cabeza, panel, pie = 1600, 130, 230, 70
    lienzo = Lienzo(ancho, cabeza + panel * len(medidas) + pie)
    lienzo.texto(60, 55, titulo, tam=30, peso="bold")
    lienzo.texto(60, 92, subtitulo, tam=18, color=TEXTO_2)
    info = {"dominios": [], "ceros": 0, "marcas": 0}
    x0, x1 = 300, ancho - 260
    for p, medida in enumerate(medidas):
        propias = [f for f in filas if f["medida"] == medida]
        minimo, maximo = _dominio([v for f in propias for v in (f["bajo"], f["alto"])])
        info["dominios"].append((minimo, maximo))
        y_arriba = cabeza + p * panel + 20
        y_abajo = y_arriba + panel - 70
        lienzo.texto(60, y_arriba + 4, medida.replace("_", " "), tam=20, peso="bold")
        escala = _eje(lienzo, x0, x1, y_arriba + 14, y_abajo, minimo, maximo)
        info["ceros"] += 1
        for k, f in enumerate(propias):
            y = y_arriba + 40 + k * ((y_abajo - y_arriba - 40) / len(propias))
            lienzo.texto(120, y + 6, f"Hipótesis {f['hipotesis']}", tam=17)
            lienzo.linea(escala(f["bajo"]), y, escala(f["alto"]), y, color=SERIE, grueso=2)
            lienzo.punto(escala(f["efecto"]), y, titulo=f"{f['id']}: {f['texto']}")
            lienzo.texto(escala(f["alto"]) + 14, y + 6, f["texto"], tam=16, color=TEXTO)
            info["marcas"] += 1
    y_pie = lienzo.alto - 30
    lienzo.texto(60, y_pie, "Efecto por partido e intervalo del 95 %. Signo positivo: favorable "
                 "al club; en C, con árbitros veteranos frente a nuevos. Fuente: RESULTADOS.md y "
                 "analisis/006-contrastes/resultados.csv.",
                 tam=15, color=TEXTO_2)
    return lienzo.svg(titulo), info


def efecto_confirmatorio(raiz: Path):
    medidas = ("penaltis", "expulsiones")
    filas = _efectos(raiz, "confirmatorio", medidas)
    return _bosque(filas, "Contrastes confirmatorios: efecto e intervalo",
                   "Seis contrastes; la línea negra es el cero.", medidas)


def efecto_secundario(raiz: Path):
    medidas = ("amarillas_por_falta", "faltas", "penaltis_por_tiro")
    filas = _efectos(raiz, "secundario", medidas)
    return _bosque(filas, "Secundario. Secundarias de liga: efecto e intervalo",
                   "Nueve contrastes; la línea negra es el cero. Cada medida, en su escala.",
                   medidas)


def _envolver(texto: str, ancho: int) -> list[str]:
    lineas, actual = [], ""
    for palabra in texto.split():
        if actual and len(actual) + 1 + len(palabra) > ancho:
            lineas.append(actual)
            actual = palabra
        else:
            actual = f"{actual} {palabra}".strip()
    return [*lineas, actual]


def filas_confirmatorias(raiz: Path):
    """Las seis filas confirmatorias de `RESULTADOS.md`, completas, una por columna."""
    filas = [f for f in _tablas_md(raiz) if f.get("tipo") == "confirmatorio"]
    if len(filas) != 6:
        raise ErrorGrafico(f"{MD}: hay {len(filas)} filas confirmatorias, no 6")
    # Sin «publicado»: la imagen va en el hilo y diría «no» de lo que se está publicando.
    campos = [c for c in filas[0] if c not in ("id", "publicado")]
    ancho_etiqueta, ancho_col, x0 = 230, 300, 40
    lineas_por_campo = [
        max(len(_envolver(f[c], 30)) for f in filas) for c in campos
    ]
    alto_linea, cabeza = 22, 150
    alto = cabeza + sum(n * alto_linea + 14 for n in lineas_por_campo) + 70
    ancho = x0 * 2 + ancho_etiqueta + ancho_col * 6
    lienzo = Lienzo(ancho, alto)
    titulo = "Contrastes confirmatorios: las seis filas de RESULTADOS.md"
    lienzo.texto(x0, 55, titulo, tam=30, peso="bold")
    for j, f in enumerate(filas):
        x = x0 + ancho_etiqueta + j * ancho_col
        lienzo.texto(x, cabeza - 20, f["id"], tam=16, peso="bold")
    lienzo.linea(x0, cabeza - 8, ancho - x0, cabeza - 8, color=TEXTO_2)
    y = cabeza + 16
    for campo, n in zip(campos, lineas_por_campo, strict=True):
        lienzo.texto(x0, y, campo, tam=15, color=TEXTO_2)
        for j, f in enumerate(filas):
            x = x0 + ancho_etiqueta + j * ancho_col
            peso = "bold" if campo in ("veredicto", "efecto") else "normal"
            for k, trozo in enumerate(_envolver(f[campo], 30)):
                lienzo.texto(x, y + k * alto_linea, trozo, tam=15, peso=peso)
        y += n * alto_linea + 14
        lienzo.linea(x0, y - 18, ancho - x0, y - 18)
    lienzo.texto(x0, alto - 25, "Fuente: RESULTADOS.md.", tam=15, color=TEXTO_2)
    return lienzo.svg(titulo), {"filas": len(filas)}


def _enjambre(puntos: list[tuple[float, float]], paso: float = 14) -> list[float]:
    """Desplazamiento vertical de cada punto (x, radio) para que ninguno tape a otro;
    el primero va en el centro. Solo es colocación: no cambia ningún valor."""
    colocados: list[tuple[float, float, float]] = []
    salida = []
    for x, r in puntos:
        k = 0
        while True:
            carril = (k + 1) // 2 * (1 if k % 2 else -1) * paso
            if all((x - x2) ** 2 + (carril - y2) ** 2 >= (r + r2 + 1) ** 2
                   for x2, y2, r2 in colocados):
                break
            k += 1
        colocados.append((x, carril, r))
        salida.append(carril)
    return salida


def europa(raiz: Path):
    """Cada club comparable y el club, por hipótesis y medida, en la diferencia tipificada."""
    tabla = _csv(raiz, EUROPA)
    paneles = [(h, m) for h in ("A", "B") for m in ("penaltis", "expulsiones",
                                                     "amarillas_por_falta")]
    ancho, cabeza, alto_panel, pie = 1600, 140, 190, 80
    lienzo = Lienzo(ancho, cabeza + alto_panel * len(paneles) + pie)
    titulo = "Secundario. Control europeo: el club entre sus comparables"
    lienzo.texto(60, 55, titulo, tam=30, peso="bold")
    lienzo.texto(60, 92, f"Un punto por club; en azul, {CLUB}. Diferencia tipificada entre liga "
                 "y Europa; la línea negra es el cero.", tam=18, color=TEXTO_2)
    todos = [_numero(f["tipificada"], f"{EUROPA}: {f['club']}") for f in tabla]
    minimo, maximo = _dominio(todos)
    limite = max(abs(minimo), abs(maximo))
    info = {"paneles": 0, "marcas": 0, "dominios": [], "ceros": 0, "posiciones": []}
    x0, x1 = 360, ancho - 80
    for p, (hip, medida) in enumerate(paneles):
        propias = [f for f in tabla if f["hipotesis"] == hip and f["medida"] == medida]
        clubes = [f for f in propias if f["club"] == CLUB]
        if len(clubes) != 1:
            raise ErrorGrafico(f"{EUROPA}: {hip} {medida} no tiene una fila de {CLUB}")
        y = cabeza + p * alto_panel + 85
        lienzo.texto(60, y + 6, f"{hip} · {medida.replace('_', ' ')}", tam=18, peso="bold")
        lienzo.texto(60, y + 30, f"el club y {len(propias) - 1} comparables", tam=15,
                     color=TEXTO_2)
        escala = _eje(lienzo, x0, x1, y - 60, y + 50, -limite, limite)
        info["dominios"].append((-limite, limite))
        info["ceros"] += 1
        orden = clubes + sorted((f for f in propias if f["club"] != CLUB),
                                key=lambda f: _numero(f["tipificada"], f"{EUROPA}: {f['club']}"))
        xs = [escala(_numero(f["tipificada"], f"{EUROPA}: {f['club']}")) for f in orden]
        radios = [9 if f["club"] == CLUB else 6 for f in orden]
        carriles = _enjambre(list(zip(xs, radios, strict=True)))
        posiciones = []
        for f, x, r, dy in reversed(list(zip(orden, xs, radios, carriles, strict=True))):
            es_club = f["club"] == CLUB
            lienzo.punto(x, y + dy, r=r, color=SERIE if es_club else OTROS,
                         titulo=f"{f['club']}: {f['tipificada']}", club="si" if es_club else "no")
            posiciones.append((x, y + dy, r))
            info["marcas"] += 1
        arriba = min(carriles)
        lienzo.texto(xs[0], y + arriba - 16, CLUB, tam=15, ancla="middle", peso="bold")
        info["posiciones"].append(posiciones)
        info["paneles"] += 1
    lienzo.texto(60, lienzo.alto - 30, "Signo positivo: favorable al club. A · amarillas por "
                 "falta es descriptivo. Fuente: analisis/006-contrastes/descriptivo_europa.csv.",
                 tam=15, color=TEXTO_2)
    return lienzo.svg(titulo), info


def colectivo(raiz: Path):
    """El efecto de los 15 colectivos principales; 1 es lo que daría el azar."""
    tabla = [f for f in _csv(raiz, COLECTIVO) if f["repeticion"] == "principal"]
    medidas = ("penaltis", "expulsiones", "amarillas_por_falta")
    if len(tabla) != len(LIGAS) * len(medidas):
        raise ErrorGrafico(f"{COLECTIVO}: hay {len(tabla)} colectivos principales, no 15")
    valores = [_numero(f["efecto"], f"{COLECTIVO}: {f['id']}") for f in tabla]
    minimo, maximo = _dominio([*valores, 1.0], desde_cero=True)
    ancho, cabeza, alto_panel, pie = 1600, 130, 260, 70
    lienzo = Lienzo(ancho, cabeza + alto_panel * len(medidas) + pie)
    titulo = "Exploratorio. Árbitros: el test colectivo de cada liga"
    lienzo.texto(60, 55, titulo, tam=30, peso="bold")
    lienzo.texto(60, 92, "Dispersión observada entre la media de las permutadas: vale uno si es "
                 "la del azar. El eje empieza en cero.", tam=18, color=TEXTO_2)
    info = {"marcas": 0, "dominios": [], "referencia": 1}
    x0, x1 = 300, ancho - 260
    for p, medida in enumerate(medidas):
        y_arriba = cabeza + p * alto_panel + 20
        y_abajo = y_arriba + alto_panel - 70
        lienzo.texto(60, y_arriba + 4, medida.replace("_", " "), tam=20, peso="bold")
        escala = _eje(lienzo, x0, x1, y_arriba + 14, y_abajo, minimo, maximo, cero=False)
        lienzo.linea(escala(1), y_arriba + 14, escala(1), y_abajo, color=CERO, grueso=1.5)
        info["dominios"].append((minimo, maximo))
        for k, codigo in enumerate(LIGAS):
            fila = next((f for f in tabla if f["liga"] == codigo and f["medida"] == medida), None)
            if fila is None:
                raise ErrorGrafico(f"{COLECTIVO}: falta {codigo}-{medida}-principal")
            y = y_arriba + 40 + k * ((y_abajo - y_arriba - 40) / len(LIGAS))
            valor = _numero(fila["efecto"], fila["id"])
            lienzo.texto(120, y + 6, LIGAS[codigo], tam=17)
            lienzo.linea(escala(0), y, escala(valor), y, color=REJILLA, grueso=2)
            lienzo.punto(escala(valor), y, titulo=f"{fila['id']}: {fila['efecto']}")
            if fila["veredicto"] != "no se rechaza":
                lienzo.texto(escala(valor) + 16, y + 6, fila["veredicto"], tam=16, peso="bold")
            info["marcas"] += 1
    lienzo.texto(60, lienzo.alto - 30, "Exploratorio. Fuente: exploratorio/008-arbitros/"
                 "colectivo.csv.", tam=15, color=TEXTO_2)
    return lienzo.svg(titulo), info


GRAFICOS: dict[str, tuple[list[str], Callable[[Path], tuple[str, dict]]]] = {
    "001-filas": ([MD], filas_confirmatorias),
    "001-efecto": ([CSV_006, MD], efecto_confirmatorio),
    "002-efecto": ([CSV_006, MD], efecto_secundario),
    "002-europa": ([EUROPA], europa),
    "004-colectivo": ([COLECTIVO], colectivo),
}


def dibujar(nombre: str, raiz: Path = RAIZ) -> tuple[str, dict]:
    _, funcion = GRAFICOS[nombre]
    return funcion(raiz)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--png", action="store_true", help="también PNG, con rsvg-convert")
    args = parser.parse_args(argv)
    dibujos = {}
    try:
        for nombre in GRAFICOS:
            dibujos[nombre] = dibujar(nombre)[0]
    except ErrorGrafico as error:
        print(f"No se dibuja nada: {error}", file=sys.stderr)
        return 1
    SALIDA.mkdir(exist_ok=True)
    conversor = shutil.which("rsvg-convert")
    if args.png and not conversor:
        print("Falta rsvg-convert: solo SVG", file=sys.stderr)
    for nombre, svg in dibujos.items():
        ruta = SALIDA / f"{nombre}.svg"
        ruta.write_text(svg, encoding="utf-8")
        if args.png and conversor:
            subprocess.run([conversor, "-o", str(ruta.with_suffix(".png")), str(ruta)], check=True)
        print(ruta.relative_to(RAIZ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
