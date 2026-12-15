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

from arbitraje import arbitros, correccion

MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")
MIN_COLECTIVO = 5
MIN_INDIVIDUAL = 10
N = 10_000
# Desviación 7 (protocolo v1.7): con 10.000, una pareja aislada no podía superar la corrección.
N_INDIVIDUAL = 1_000_000
SEMILLA = 2026
Q = 0.05
ALFA = 0.05
INICIO = arbitros.INICIO_ARBITRO

CAMPOS_FUSION = ("liga", "codigo", "codigo_al_que_se_une", "motivo")


class FusionInvalida(Exception):
    """`fusiones.csv` no se puede aplicar tal como está."""


class SinParejas(Exception):
    """Ninguna pareja llega al mínimo de partidos: la liga y medida queda sin contraste."""


class NoFinito(ValueError):
    """Un valor no finito en lo que entra en un contraste: se detiene en vez de dar un valor p."""


def exigir_finitos(valores: np.ndarray, que: str) -> np.ndarray:
    """Los valores, si todos son finitos; si no, detiene el cálculo sin decir cuáles."""
    if not np.isfinite(valores).all():
        raise NoFinito(f"{que}: hay valores no finitos")
    return valores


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
        anomalia=exigir_finitos(filas[columna].to_numpy(dtype=float), columna),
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


# --- Análisis individual (precisiones 9 a 12) --------------------------------------------------


def _medias_por_temporada(filas: pd.DataFrame) -> pd.Series:
    """Anomalía media de cada equipo en cada temporada, con todos sus partidos con árbitro."""
    return filas.groupby(["equipo", "temporada"])["anomalia"].mean()


def _centro(filas: pd.DataFrame, mascara: np.ndarray, medias: pd.Series) -> float:
    suyas = filas.loc[mascara, ["equipo", "temporada"]]
    return float(medias.loc[pd.MultiIndex.from_frame(suyas)].mean())


def centro(filas: pd.DataFrame, mascara: np.ndarray) -> float:
    """Lo que vale en promedio, bajo la permutación, la anomalía media de las filas de
    `mascara` (precisión 9): la media de la anomalía media del equipo en cada temporada,
    ponderada por cuántas de esas filas caen en cada una."""
    return _centro(filas, np.asarray(mascara, dtype=bool), _medias_por_temporada(filas))


def _mitades(suyas: pd.DataFrame, medias: pd.Series) -> tuple[float, float]:
    """Media menos centro en cada mitad de los partidos, por fecha (precisión 11)."""
    ordenadas = suyas.sort_values(["fecha", "id_partido"], kind="stable")
    corte = len(ordenadas) // 2
    resultado = []
    for mitad in (ordenadas.iloc[:corte], ordenadas.iloc[corte:]):
        indice = pd.MultiIndex.from_frame(mitad[["equipo", "temporada"]])
        resultado.append(float(mitad["anomalia"].mean() - medias.loc[indice].mean()))
    return resultado[0], resultado[1]


def individual(
    filas: pd.DataFrame, *, n: int = N_INDIVIDUAL, semilla: int = SEMILLA
) -> pd.DataFrame:
    """Una fila por pareja con `MIN_INDIVIDUAL` partidos o más (precisiones 9 y 11).

    Valor p bilateral, (1 + permutadas con |media − centro| ≥ la observada) / (n + 1), con la
    misma permutación que el colectivo.
    """
    exigir_finitos(filas["varianza"].to_numpy(dtype=float), "varianza")
    ind = _indices(filas)
    casillas = ind.n_arbitros * ind.n_equipos
    clave_de_fila = ind.arbitro * ind.n_equipos + ind.equipo
    partidos = np.bincount(clave_de_fila, minlength=casillas)
    elegidas = np.flatnonzero(partidos >= MIN_INDIVIDUAL)
    columnas = [
        "arbitro", "equipo", "partidos", "temporadas", "centro", "efecto_sin_contraer",
        "varianza_media", "p", "mitad_1", "mitad_2", "replica",
    ]
    if len(elegidas) == 0:
        return pd.DataFrame(columns=columnas)
    medias = _medias_por_temporada(filas)
    codigos = np.array(sorted(filas["arbitro"].unique()))
    equipos = np.array(sorted(filas["equipo"].unique()))
    centros = np.array([_centro(filas, clave_de_fila == k, medias) for k in elegidas])

    def medias_de(asignaciones: np.ndarray) -> np.ndarray:
        cuantas = asignaciones.shape[0]
        clave = asignaciones * ind.n_equipos + ind.equipo[None, :]
        desplazada = clave + (np.arange(cuantas) * casillas)[:, None]
        sumas = np.bincount(
            desplazada.ravel(), weights=np.tile(ind.anomalia, cuantas),
            minlength=cuantas * casillas,
        ).reshape(cuantas, casillas)
        return sumas[:, elegidas] / partidos[elegidas]

    observada = medias_de(ind.arbitro[None, :])[0]
    distancia = np.abs(observada - centros)
    margen = 1e-12 * np.maximum(1.0, distancia)
    alcanzan = np.zeros(len(elegidas), dtype=np.int64)
    for bloque in _permutar(ind, n, semilla, 500):
        alcanzan += (np.abs(medias_de(bloque) - centros) >= distancia - margen).sum(axis=0)

    salida = []
    for posicion, k in enumerate(elegidas):
        mascara = clave_de_fila == k
        suyas = filas.loc[mascara]
        mitad_1, mitad_2 = _mitades(suyas, medias)
        salida.append({
            "arbitro": codigos[k // ind.n_equipos],
            "equipo": equipos[k % ind.n_equipos],
            "partidos": int(partidos[k]),
            "temporadas": int(suyas["temporada"].nunique()),
            "centro": float(centros[posicion]),
            "efecto_sin_contraer": float(observada[posicion] - centros[posicion]),
            "varianza_media": float(suyas["varianza"].sum() / partidos[k] ** 2),
            "p": (1 + int(alcanzan[posicion])) / (n + 1),
            "mitad_1": mitad_1,
            "mitad_2": mitad_2,
            "replica": bool(np.sign(mitad_1) == np.sign(mitad_2) and mitad_1 != 0 and mitad_2 != 0),
        })
    return pd.DataFrame(salida, columns=columnas)


def contraer(tabla: pd.DataFrame) -> pd.DataFrame:
    """Contracción de Bayes empírico por liga y medida (precisión 10): añade `tau2` y `efecto`."""
    tabla = tabla.copy()
    grupos = [c for c in ("liga", "medida") if c in tabla.columns]
    d2 = tabla["efecto_sin_contraer"] ** 2
    if grupos:
        media_d2 = d2.groupby([tabla[c] for c in grupos]).transform("mean")
        media_v = tabla.groupby(grupos)["varianza_media"].transform("mean")
    else:
        media_d2 = pd.Series(d2.mean(), index=tabla.index)
        media_v = pd.Series(tabla["varianza_media"].mean(), index=tabla.index)
    tau2 = np.maximum(0.0, media_d2 - media_v)
    tabla["tau2"] = tau2
    peso = np.where(tau2 > 0, tau2 / (tau2 + tabla["varianza_media"]), 0.0)
    tabla["efecto"] = tabla["efecto_sin_contraer"] * peso
    return tabla


def corregir(tabla: pd.DataFrame) -> pd.DataFrame:
    """Benjamini-Hochberg con todas las filas en una sola familia (precisión 12): añade
    `p_corregida` y `destacada` (p corregida menor que `Q`, estricto, y réplica)."""
    tabla = tabla.copy()
    tabla["p_corregida"] = correccion.benjamini_hochberg(tabla["p"].tolist())
    tabla["destacada"] = (tabla["p_corregida"] < Q) & tabla["replica"].astype(bool)
    return tabla
