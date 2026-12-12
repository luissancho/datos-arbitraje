"""Método del análisis de árbitros (protocolo, sección 9; plan 5, precisiones 1 a 13).

Funciones puras sobre las tablas de saldos congeladas del análisis 004: una fila por equipo y
partido, con la anomalía del saldo, lo que espera el modelo, su varianza y el código del árbitro.
No ajusta ningún modelo ni lee ningún fichero salvo `fusiones.csv`.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import arbitros

MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")
MIN_COLECTIVO = 5
MIN_INDIVIDUAL = 10
N = 10_000
N_INDIVIDUAL = 10_000
SEMILLA = 2026
Q = 0.05
ALFA = 0.05
INICIO = arbitros.INICIO_ARBITRO

CAMPOS_FUSION = ("liga", "codigo", "codigo_al_que_se_une", "motivo")


class FusionInvalida(Exception):
    """`fusiones.csv` no se puede aplicar tal como está."""


class SinParejas(Exception):
    """Ninguna pareja llega al mínimo de partidos: la liga y medida queda sin contraste."""


def cargar_fusiones(ruta: Path) -> dict[tuple[str, str], str]:
    """De (liga, código) al código al que se une, según `fusiones.csv` (decisión D3).

    Se detiene si falta un campo, si un código se une a sí mismo, si aparece dos veces o si la
    fusión se encadena (el código al que se une se une a su vez a otro).
    """
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if tuple(tabla.columns) != CAMPOS_FUSION:
        raise FusionInvalida(f"cabecera distinta de {','.join(CAMPOS_FUSION)}")
    fusiones: dict[tuple[str, str], str] = {}
    for numero, fila in enumerate(tabla.itertuples(index=False), start=2):
        if any(not str(valor).strip() for valor in fila):
            raise FusionInvalida(f"línea {numero}: falta un campo")
        clave = (fila.liga, fila.codigo)
        if fila.codigo == fila.codigo_al_que_se_une:
            raise FusionInvalida(f"línea {numero}: un código no se une a sí mismo")
        if clave in fusiones:
            raise FusionInvalida(f"línea {numero}: el código ya se une a otro")
        fusiones[clave] = fila.codigo_al_que_se_une
    for (liga, _), destino in fusiones.items():
        if (liga, destino) in fusiones:
            raise FusionInvalida("una fusión se encadena con otra")
    return fusiones


def de_la_liga(
    saldos: pd.DataFrame, liga: str, fusiones: Mapping[tuple[str, str], str]
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Las filas de la liga que entran (precisión 1), con las fusiones aplicadas.

    Devuelve también los recuentos: `filas` (las que entran, dos por partido), y los partidos
    que quedan fuera, `antes_del_inicio` (en la Premier League, antes de 2009/10) y
    `sin_arbitro`.
    """
    de_la_liga_entera = saldos[saldos["liga"] == liga]
    antes = de_la_liga_entera["temporada"] < INICIO.get(liga, 0)
    suyas = de_la_liga_entera[~antes]
    sin_arbitro = suyas["arbitro"].isna() | (suyas["arbitro"].astype("string").str.strip() == "")
    filas = suyas[~sin_arbitro].copy()
    propias = {codigo: destino for (de, codigo), destino in fusiones.items() if de == liga}
    filas["arbitro"] = filas["arbitro"].map(lambda codigo: propias.get(codigo, codigo))
    filas = filas.reset_index(drop=True)
    cuenta = {
        "filas": len(filas),
        "antes_del_inicio": de_la_liga_entera.loc[antes, "id_partido"].nunique(),
        "sin_arbitro": suyas.loc[sin_arbitro, "id_partido"].nunique(),
    }
    return filas, cuenta


def parejas(filas: pd.DataFrame, minimo: int) -> pd.DataFrame:
    """Parejas de árbitro y equipo con `minimo` partidos o más (precisión 4).

    `temporadas` es cuántas temporadas distintas reúne la pareja; `suma` y `varianza`, las de
    las anomalías y de sus varianzas esperadas; `media`, la anomalía media.
    """
    grupos = filas.groupby(["arbitro", "equipo"], sort=True)
    tabla = grupos.agg(
        partidos=("anomalia", "size"),
        temporadas=("temporada", "nunique"),
        suma=("anomalia", "sum"),
        varianza=("varianza", "sum"),
    ).reset_index()
    tabla["media"] = tabla["suma"] / tabla["partidos"]
    return tabla[tabla["partidos"] >= minimo].reset_index(drop=True)


# --- Permutación y test colectivo (precisiones 5 a 7) ------------------------------------------


@dataclass(frozen=True)
class _Indices:
    """Las filas en números: árbitro, equipo y bloque (equipo y temporada) de cada una.

    `orden` pone las filas en un orden canónico (equipo, temporada, partido), que no depende de
    cómo lleguen; las permutaciones se generan en ese orden y se devuelven en el de entrada.
    """

    arbitro: np.ndarray
    equipo: np.ndarray
    bloque: np.ndarray
    anomalia: np.ndarray
    n_arbitros: int
    n_equipos: int
    orden: np.ndarray


def _indices(filas: pd.DataFrame, columna: str = "anomalia") -> _Indices:
    arbitro, _ = pd.factorize(filas["arbitro"], sort=True)
    equipo, equipos = pd.factorize(filas["equipo"], sort=True)
    bloque, _ = pd.factorize(
        pd.MultiIndex.from_arrays([filas["equipo"], filas["temporada"]]), sort=True
    )
    orden = np.lexsort((filas["id_partido"].to_numpy(), bloque))
    return _Indices(
        arbitro=arbitro.astype(np.int64),
        equipo=equipo.astype(np.int64),
        bloque=bloque.astype(np.int64),
        anomalia=filas[columna].to_numpy(dtype=float),
        n_arbitros=int(arbitro.max()) + 1 if len(arbitro) else 0,
        n_equipos=len(equipos),
        orden=orden,
    )


def _permutar(ind: _Indices, n: int, semilla: int, bloque: int) -> Iterator[np.ndarray]:
    rng = np.random.default_rng(semilla)
    filas = len(ind.arbitro)
    bloque_canonico = ind.bloque[ind.orden]
    arbitro_canonico = ind.arbitro[ind.orden]
    hechas = 0
    while hechas < n:
        cuantas = min(bloque, n - hechas)
        claves = bloque_canonico[None, :] + rng.random((cuantas, filas))
        barajado = np.argsort(claves, axis=1, kind="stable")
        salida = np.empty((cuantas, filas), dtype=np.int64)
        salida[:, ind.orden] = arbitro_canonico[barajado]
        yield salida
        hechas += cuantas


def permutaciones(
    filas: pd.DataFrame, n: int, semilla: int, bloque: int = 500
) -> Iterator[np.ndarray]:
    """Bloques de hasta `bloque` permutaciones (precisión 6).

    Cada permutación es, para cada fila, el índice de su árbitro (en el orden de los códigos)
    tras barajar los árbitros entre las filas de un mismo equipo y temporada. Cada equipo se
    baraja por separado: las dos filas de un partido pueden recibir árbitros distintos. Conserva
    cuántos partidos dirige cada árbitro a cada equipo en cada temporada.
    """
    yield from _permutar(_indices(filas), n, semilla, bloque)


def _dispersiones(ind: _Indices, asignaciones: np.ndarray, minimo: int) -> np.ndarray:
    """La dispersión de la precisión 5 para cada fila de `asignaciones` (forma (b, filas))."""
    casillas = ind.n_arbitros * ind.n_equipos
    clave = asignaciones * ind.n_equipos + ind.equipo[None, :]
    cuantas = asignaciones.shape[0]
    desplazada = clave + (np.arange(cuantas) * casillas)[:, None]
    sumas = np.bincount(
        desplazada.ravel(), weights=np.tile(ind.anomalia, cuantas), minlength=cuantas * casillas
    ).reshape(cuantas, casillas)
    partidos = np.bincount(ind.arbitro * ind.n_equipos + ind.equipo, minlength=casillas)
    entran = partidos >= minimo
    if not entran.any():
        raise SinParejas(f"ninguna pareja llega a {minimo} partidos")
    media_equipo = np.bincount(ind.equipo, weights=ind.anomalia, minlength=ind.n_equipos)
    media_equipo = media_equipo / np.bincount(ind.equipo, minlength=ind.n_equipos)
    equipo_de = np.arange(casillas) % ind.n_equipos
    medias = sumas[:, entran] / partidos[entran]
    return ((medias - media_equipo[equipo_de[entran]]) ** 2).mean(axis=1)


def dispersion(
    filas: pd.DataFrame, arbitro: np.ndarray | None = None, minimo: int = MIN_COLECTIVO
) -> float:
    """Media, entre las parejas con `minimo` partidos o más, de (media de la pareja − media del
    equipo)² (precisión 5). Con `arbitro`, la de esa asignación de árbitros a las filas."""
    ind = _indices(filas)
    asignacion = ind.arbitro if arbitro is None else np.asarray(arbitro, dtype=np.int64)
    return float(_dispersiones(ind, asignacion[None, :], minimo)[0])


def _iguales_o_mayores(permutadas: np.ndarray, observada: float) -> int:
    """Cuántas permutadas igualan o superan la observada, con margen para el redondeo."""
    margen = 1e-12 * max(1.0, abs(observada))
    return int((permutadas >= observada - margen).sum())


def colectivo(
    filas: pd.DataFrame, *, n: int = N, semilla: int = SEMILLA, columna: str = "anomalia"
) -> dict:
    """El test colectivo de una liga y medida (precisiones 5 a 7).

    Valor p de una cola, (1 + permutadas ≥ observada) / (n + 1); efecto, la observada entre la
    media de las permutadas. `columna` permite aplicarlo a lo que espera el modelo (precisión 15).
    """
    ind = _indices(filas, columna)
    observada = float(_dispersiones(ind, ind.arbitro[None, :], MIN_COLECTIVO)[0])
    permutadas = np.concatenate(
        [_dispersiones(ind, b, MIN_COLECTIVO) for b in _permutar(ind, n, semilla, 500)]
    )
    media = float(permutadas.mean())
    partidos = np.bincount(ind.arbitro * ind.n_equipos + ind.equipo)
    return {
        "partidos": int(filas["id_partido"].nunique()),
        "parejas": int((partidos >= MIN_COLECTIVO).sum()),
        "equipos": ind.n_equipos,
        "arbitros": ind.n_arbitros,
        "temporadas": int(filas["temporada"].nunique()),
        "dispersion": observada,
        "efecto": observada / media if media > 0 else float("nan"),
        "p": (1 + _iguales_o_mayores(permutadas, observada)) / (n + 1),
    }
