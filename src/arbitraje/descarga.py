"""Descarga educada: respeta robots.txt, espacia las peticiones y no sortea barreras.

Ante una barrera contra robots (verificación humana, 403, 429, página de
desafío) la descarga se detiene con `BarreraDetectada`. No se reintenta ni se
cambia de agente, de red o de cabeceras: esa decisión es de método, no técnica.
"""

from __future__ import annotations

import os
import tempfile
import time
import urllib.error
import urllib.request
import urllib.robotparser
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from arbitraje.manifiesto import (
    FUENTES,
    MANIFIESTO,
    RAIZ,
    FuenteNoAutorizada,
    fuente_autorizada,
    huella,
    registrar,
    sin_robots,
)

AGENTE = "datos-arbitraje/0.1 (+https://github.com/luissancho/datos-arbitraje)"
PAUSA_MINIMA_S = 5.0
ESPERA_MAXIMA_S = 60

ESTADOS_DE_BARRERA = (403, 429, 503)
MARCAS_DE_BARRERA = (
    b"just a moment",
    b"cf-chl",
    b"captcha",
    b"verify you are human",
    b"access denied",
)

# Estado por servidor durante una ejecución: robots.txt ya leído y hora de la
# última petición.
_robots: dict[str, str | None] = {}
_ultima_peticion: dict[str, float] = {}


class BarreraDetectada(Exception):
    """El servidor respondió con una barrera contra robots. No se reintenta."""


class NoPermitidoPorRobots(Exception):
    """El robots.txt del servidor excluye la ruta pedida."""


class ContenidoInesperado(Exception):
    """La respuesta no es el fichero que se esperaba."""


def _es_html(cuerpo: bytes) -> bool:
    inicio = cuerpo[:512].lstrip().lower()
    return inicio.startswith((b"<!doctype html", b"<html"))


def parece_barrera(estado: int, cabeceras: Mapping[str, str], cuerpo: bytes) -> bool:
    """Si la respuesta es una barrera contra robots y no el contenido pedido."""
    if estado in ESTADOS_DE_BARRERA:
        return True
    if any(nombre.lower() == "cf-mitigated" for nombre in cabeceras):
        return True
    if _es_html(cuerpo):
        minusculas = cuerpo.lower()
        return any(marca in minusculas for marca in MARCAS_DE_BARRERA)
    return False


def permitido_por_robots(url: str, robots_txt: str, agente: str = AGENTE) -> bool:
    """Si el texto de un robots.txt deja pedir esa URL a este agente."""
    analizador = urllib.robotparser.RobotFileParser()
    analizador.parse(robots_txt.splitlines())
    return analizador.can_fetch(agente, url)


def _pedir(
    url: str,
    pausa: float,
    abrir: Callable,
    dormir: Callable[[float], None],
    cabeceras: Mapping[str, str] | None = None,
) -> tuple[int, Mapping[str, str], bytes]:
    """Una sola petición, espaciada respecto a la anterior al mismo servidor."""
    servidor = urlsplit(url).netloc
    anterior = _ultima_peticion.get(servidor)
    if anterior is not None:
        falta = pausa - (time.monotonic() - anterior)
        if falta > 0:
            dormir(falta)
    peticion = urllib.request.Request(url, headers={**(cabeceras or {}), "User-Agent": AGENTE})
    try:
        with abrir(peticion, timeout=ESPERA_MAXIMA_S) as respuesta:
            estado, cabeceras, cuerpo = respuesta.status, respuesta.headers, respuesta.read()
    except urllib.error.HTTPError as error:
        estado, cabeceras, cuerpo = error.code, error.headers or {}, error.read()
    finally:
        _ultima_peticion[servidor] = time.monotonic()
    return estado, cabeceras, cuerpo


def _robots_del_servidor(
    url: str, pausa: float, abrir: Callable, dormir: Callable[[float], None]
) -> str | None:
    """Texto del robots.txt del servidor, o None si no tiene. Se pide una vez."""
    partes = urlsplit(url)
    if partes.netloc not in _robots:
        direccion = f"{partes.scheme}://{partes.netloc}/robots.txt"
        estado, cabeceras, cuerpo = _pedir(direccion, pausa, abrir, dormir)
        if estado == 404:
            _robots[partes.netloc] = None
        elif estado == 200 and not parece_barrera(estado, cabeceras, cuerpo):
            _robots[partes.netloc] = cuerpo.decode("utf-8", errors="replace")
        elif parece_barrera(estado, cabeceras, cuerpo):
            raise BarreraDetectada(f"{direccion}: estado {estado}")
        else:
            raise ContenidoInesperado(f"{direccion}: estado {estado}")
    return _robots[partes.netloc]


def descargar(
    url: str,
    destino: Path,
    *,
    fuente: str,
    licencia: str,
    tipo: Literal["csv", "json", "html", "binario"],
    notas: str = "",
    cabeceras: Mapping[str, str] | None = None,
    validar: Callable[[bytes], None] | None = None,
    pausa: float = PAUSA_MINIMA_S,
    abrir: Callable = urllib.request.urlopen,
    dormir: Callable[[float], None] = time.sleep,
    manifiesto: Path = MANIFIESTO,
    fuentes: Path = FUENTES,
    raiz: Path = RAIZ,
) -> dict[str, str]:
    """Descarga una URL a `destino`, la anota en el manifiesto y devuelve su fila.

    Hace un único intento. Si algo no cuadra no deja ningún fichero ni anota nada.
    `cabeceras` solo viajan en la petición del fichero (la clave de una API) y no
    se anotan en ningún sitio. `validar` recibe el cuerpo y lanza si no vale.
    """
    if not fuente_autorizada(fuente, fuentes):
        raise FuenteNoAutorizada(fuente)

    if not sin_robots(fuente, fuentes):
        robots = _robots_del_servidor(url, pausa, abrir, dormir)
        if robots is not None and not permitido_por_robots(url, robots):
            raise NoPermitidoPorRobots(url)

    estado, recibidas, cuerpo = _pedir(url, pausa, abrir, dormir, cabeceras)
    if parece_barrera(estado, recibidas, cuerpo):
        raise BarreraDetectada(f"{url}: estado {estado}")
    if estado != 200:
        raise ContenidoInesperado(f"{url}: estado {estado}")
    if not cuerpo:
        raise ContenidoInesperado(f"{url}: respuesta vacía")
    if tipo != "html" and _es_html(cuerpo):
        raise ContenidoInesperado(f"{url}: llegó HTML y se esperaba {tipo}")
    if validar is not None:
        validar(cuerpo)

    destino.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporal = tempfile.mkstemp(dir=destino.parent, prefix=".descarga-")
    try:
        with os.fdopen(descriptor, "wb") as f:
            f.write(cuerpo)
        if destino.exists():
            anterior = huella(destino)
            if anterior != huella(Path(temporal)):
                destino.rename(destino.with_name(f"{destino.name}.{anterior[:8]}"))
        os.replace(temporal, destino)
    finally:
        if os.path.exists(temporal):
            os.unlink(temporal)

    return registrar(
        destino,
        fuente=fuente,
        url=url,
        licencia=licencia,
        notas=notas,
        manifiesto=manifiesto,
        fuentes=fuentes,
        raiz=raiz,
    )
