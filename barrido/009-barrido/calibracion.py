"""Calibración y nivel del barrido (plan 6b, precisiones 11 a 15).

Se simulan conjuntos de datos con el modelo congelado y sin ningún efecto: cada partido se simula
una vez, con lo que espera el modelo y la familia y la dispersión de `modelo.csv`; en las medidas
con saldo, la fila del rival lleva la anomalía con el signo contrario, y en los penaltis por tiro,
que no tienen saldo, se simula el recuento de cada equipo. La anomalía es lo simulado menos lo
esperado; la varianza esperada no cambia. El Elo, el dominio y los comparables de cada celda
quedan fijos.

Cada conjunto simulado pasa por la rejilla entera y por su corrección, con el mismo valor p que
decide en la ejecución: el de los conjuntos o, donde lo dice `decide`, el de clubes. Para que
quepa, los conjuntos se sacan con una versión vectorizada del procedimiento de
`placebos.conjuntos`: los índices de los 10.000 conjuntos de una celda solo dependen de cuántas
comparables tiene, de su tamaño y de la semilla, así que se sacan una vez, exactamente como los
saca `placebos`, y sirven para todos los conjuntos simulados. El valor p es el mismo que da
`placebos.valor_p` con esos datos.

La simulación usa la semilla 2026 en otra corriente que la de los conjuntos: la del conjunto
simulado `i` de una medida es `SeedSequence(2026, spawn_key=(1, medida, i))`, la misma que dan
los `spawn` sucesivos de `SeedSequence(2026)`. Ni el orden de las celdas ni el de las filas
cambian nada.

Antes de la etiqueta, la correlación intraclase de los comparables de cada celda, sin el club,
dice qué valor p decide (`decidir`). De ella solo sale si decide el de clubes, sí o no.
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd
from metodo import ICC_LIMITE, PROTOCOLO, SEMILLA, N, Opciones, Q
from rejilla import VENTANAS

from arbitraje import correccion, placebos
from arbitraje.tabla import MEDIDAS

N_SIM = 1_000
CORRIENTE = 1
CLAVES_CELDA = ["liga", "equipo", "medida", "ventana", "desde"]
MARGEN_NIVEL = (0.02, 0.10)
MAXIMO_ALGUNA = 0.07
# Conjuntos simulados a la vez: acota la memoria.
TROZO = 25
COLUMNAS_CALIBRACION = ("medida", "ventana", "n_sim", "celdas", "media", "p5", "p95", "alguna")
COLUMNAS_NIVEL = ("medida", "ventana", "decide", "celdas", "tasa", "dentro")
COLUMNAS_DECIDE = ("medida", "ventana", "celdas", "por_clubes", "por_conjuntos", "sin_contraste")


# --- Los conjuntos, vectorizados ------------------------------------------------------------------


@functools.cache
def indices(comparables: int, tamano: int, n: int = N, semilla: int = SEMILLA) -> np.ndarray:
    """Los índices de los `n` conjuntos de `tamano` comparables, en el orden en que los saca
    `placebos.conjuntos`: los mismos `rng.choice` sin reemplazo, uno tras otro."""
    if tamano > comparables:
        raise placebos.SinComparables(f"{comparables} comparables para conjuntos de {tamano}")
    rng = np.random.default_rng(semilla)
    salida = np.empty((n, tamano), dtype=np.int64)
    for i in range(n):
        salida[i] = rng.choice(comparables, size=tamano, replace=False)
    salida.setflags(write=False)
    return salida


def valores_p_conjuntos(
    observados: np.ndarray,
    sumas: np.ndarray,
    varianzas: np.ndarray,
    tamano: int,
    *,
    n: int = N,
    semilla: int = SEMILLA,
) -> np.ndarray:
    """`placebos.valor_p` para muchos conjuntos simulados a la vez.

    `observados` trae el estadístico tipificado de la celda en cada simulación, (S,); `sumas`, la
    suma de las anomalías de cada comparable, (S, comparables); `varianzas`, la de cada una. Las
    sumas de cada conjunto se hacen en el orden en que se sacaron sus comparables, como en
    `placebos.conjuntos`, para que el resultado sea el mismo bit a bit.
    """
    observados = np.abs(np.asarray(observados, dtype=float))
    sumas = np.atleast_2d(np.asarray(sumas, dtype=float))
    varianzas = np.asarray(varianzas, dtype=float)
    elegidas = indices(sumas.shape[1], tamano, n, semilla)
    if tamano == 1:
        # Un conjunto de una es una comparable: basta con contar cuántas veces sale cada una.
        veces = np.bincount(elegidas[:, 0], minlength=sumas.shape[1]).astype(float)
        tipificadas = np.abs(sumas / np.sqrt(varianzas))
        extremos = (tipificadas >= observados[:, None]).astype(float) @ veces
        return (1 + extremos) / (n + 1)
    divisor = np.sqrt(varianzas[elegidas].sum(axis=1))
    total = sumas[:, elegidas[:, 0]]
    for j in range(1, tamano):
        total = total + sumas[:, elegidas[:, j]]
    extremos = (np.abs(total / divisor) >= observados[:, None]).sum(axis=1)
    return (1 + extremos) / (n + 1)


def valores_p_clubes(observados: np.ndarray, sumas: np.ndarray, varianzas: np.ndarray, grupos: np.ndarray) -> np.ndarray:
    """`placebos.p_por_clubes` para muchos conjuntos simulados a la vez. `grupos` dice el club de
    cada comparable, de 0 a clubes − 1."""
    observados = np.abs(np.asarray(observados, dtype=float))
    grupos = np.asarray(grupos)
    clubes = int(grupos.max()) + 1
    pertenece = np.zeros((len(grupos), clubes))
    pertenece[np.arange(len(grupos)), grupos] = 1.0
    por_club = np.atleast_2d(sumas) @ pertenece
    varianza = np.asarray(varianzas, dtype=float) @ pertenece
    tipificados = np.abs(por_club / np.sqrt(varianza))
    return (1 + (tipificados >= observados[:, None]).sum(axis=1)) / (clubes + 1)


def valores_p_puesto(observados: np.ndarray, sumas: np.ndarray, varianzas: np.ndarray) -> np.ndarray:
    """Opción (iii) para muchos conjuntos simulados: `metodo.p_por_puesto`."""
    observados = np.abs(np.asarray(observados, dtype=float))
    tipificadas = np.abs(np.atleast_2d(sumas) / np.sqrt(np.asarray(varianzas, dtype=float)))
    return (1 + (tipificadas >= observados[:, None]).sum(axis=1)) / (tipificadas.shape[1] + 1)


# --- La simulación --------------------------------------------------------------------------------


def generador(medida: str, i: int) -> np.random.Generator:
    """El generador del conjunto simulado `i` de una medida: otra corriente que la de los conjuntos."""
    semilla = np.random.SeedSequence(SEMILLA, spawn_key=(CORRIENTE, list(MEDIDAS).index(medida), i))
    return np.random.default_rng(semilla)


def familia_de(modelo: pd.DataFrame, medida: str) -> tuple[str, float]:
    """Familia y dispersión del ajuste principal de una medida, de `modelo.csv`."""
    suya = modelo[
        (modelo["ambito"] == "liga") & (modelo["medida"] == medida)
        & (modelo["variante"] == "principal") & (modelo["especificacion"] == "base")
    ]  # fmt: skip
    if len(suya) != 1:
        raise ValueError(f"{medida}: {len(suya)} ajustes principales en modelo.csv")
    return str(suya["familia"].iloc[0]), float(suya["alfa"].iloc[0])


def recuentos(mu: np.ndarray, familia: str, alfa: float, rng: np.random.Generator) -> np.ndarray:
    if familia == "poisson" or alfa == 0:
        return rng.poisson(mu)
    return rng.negative_binomial(1 / alfa, 1 / (1 + alfa * mu))


class Simulador:
    """Las anomalías simuladas sin efecto de una tabla de saldos, y sus sumas por club y temporada.

    Solo usa lo que espera el modelo de cada fila; la anomalía real no se lee.
    """

    def __init__(self, saldos: pd.DataFrame, medida: str, familia: str, alfa: float):
        self.medida, self.familia, self.alfa = medida, familia, alfa
        self.con_saldo = MEDIDAS[medida].saldo != "sin_saldo"
        self.signo = 1.0 if MEDIDAS[medida].saldo == "propio_menos_rival" else -1.0
        orden = np.lexsort((saldos["equipo"].to_numpy(), saldos["id_partido"].to_numpy()))
        filas = len(saldos)
        self.propio = saldos["esperado_propio"].to_numpy(float)
        if self.con_saldo:
            partido = saldos["id_partido"].to_numpy()[orden]
            primera = np.r_[True, partido[1:] != partido[:-1]]
            if np.diff(np.r_[np.flatnonzero(primera), filas]).max(initial=0) > 2 or primera.all():
                raise ValueError("cada partido de una medida con saldo tiene que tener sus dos filas")
            self.canonica = orden[primera]
            segunda = orden[~primera]
            if len(segunda) != len(self.canonica):
                raise ValueError("cada partido de una medida con saldo tiene que tener sus dos filas")
            self.otra = segunda
            self.rival = saldos["esperado_rival"].to_numpy(float)
        else:
            self.canonica = orden
        sin_anomalia = saldos.assign(anomalia=0.0)
        self.tabla = placebos.por_club_temporada(sin_anomalia)
        self.grupo = sin_anomalia.groupby(placebos.CLAVES, sort=True).ngroup().to_numpy()
        self.posicion = pd.Series(np.arange(len(self.tabla)), index=pd.MultiIndex.from_frame(self.tabla[placebos.CLAVES]))

    def anomalias(self, i: int) -> np.ndarray:
        """La anomalía simulada de cada fila de los saldos, en su orden, en el conjunto simulado `i`."""
        rng = generador(self.medida, i)
        salida = np.empty(len(self.propio))
        c = self.canonica
        propio = recuentos(self.propio[c], self.familia, self.alfa, rng) - self.propio[c]
        if not self.con_saldo:
            salida[c] = propio
            return salida
        rival = recuentos(self.rival[c], self.familia, self.alfa, rng) - self.rival[c]
        anomalia = self.signo * (propio - rival)
        salida[c] = anomalia
        salida[self.otra] = -anomalia
        return salida

    def sumas(self, simulaciones: Sequence[int]) -> np.ndarray:
        """Suma de las anomalías de cada club y temporada, (simulaciones, club-temporadas), en el
        orden de `placebos.por_club_temporada`. Se suman como allí, con el `groupby` de pandas, que
        compensa el redondeo: así un empate entre la celda y un conjunto se resuelve igual."""
        return np.vstack([
            pd.Series(self.anomalias(i)).groupby(self.grupo, sort=True).sum().to_numpy() for i in simulaciones
        ])


def sustituir(saldos: pd.DataFrame, simulador: Simulador, i: int) -> pd.DataFrame:
    """Los saldos con la anomalía del conjunto simulado `i` en lugar de la real: para el ensayo."""
    return saldos.assign(anomalia=simulador.anomalias(i))


# --- Qué valor p decide en cada celda --------------------------------------------------------------


def decidir(
    rejilla: pd.DataFrame,
    tablas: Mapping[str, pd.DataFrame],
    dominios: pd.DataFrame,
    avisar: Callable[[str], None] | None = None,
) -> pd.DataFrame:
    """Si decide el valor p de clubes en cada celda, por la correlación intraclase de sus comparables.

    `tablas` va de medida a `placebos.por_club_temporada` de sus saldos reales. Solo se calcula la
    correlación de las comparables, que no llevan ninguna temporada del club; el estadístico de la
    celda no se calcula. Sale una fila por celda con `por_clubes` y `sin_contraste`, y nada más.
    """
    filas = []
    for medida, de_la_medida in rejilla.groupby("medida", sort=False):
        tabla = tablas[medida]
        for celda in de_la_medida.itertuples(index=False):
            try:
                elegidas, _ = placebos.comparables(tabla, dominios, celda.equipo, range(celda.desde, celda.hasta + 1))
            except placebos.SinComparables:
                filas.append((*[getattr(celda, c) for c in CLAVES_CELDA], False, True))
                continue
            intraclase = placebos.icc(elegidas)
            filas.append((*[getattr(celda, c) for c in CLAVES_CELDA], not intraclase <= ICC_LIMITE, False))
        if avisar:
            avisar(f"decidido qué valor p decide en {medida}")
    return pd.DataFrame(filas, columns=[*CLAVES_CELDA, "por_clubes", "sin_contraste"])


def recuentos_decide(decide: pd.DataFrame) -> pd.DataFrame:
    """Celdas por medida y ventana según qué valor p decide: un agregado, sin códigos."""
    tabla = decide.assign(
        por_conjuntos=~decide["por_clubes"] & ~decide["sin_contraste"],
        por_clubes=decide["por_clubes"] & ~decide["sin_contraste"],
    )
    resumen = tabla.groupby(["medida", "ventana"], sort=False).agg(
        celdas=("equipo", "size"), por_clubes=("por_clubes", "sum"),
        por_conjuntos=("por_conjuntos", "sum"), sin_contraste=("sin_contraste", "sum"),
    )  # fmt: skip
    return resumen.reset_index()[list(COLUMNAS_DECIDE)]


# --- La calibración --------------------------------------------------------------------------------


@dataclass(frozen=True)
class Preparada:
    """Lo que una celda necesita para su valor p en cualquier conjunto simulado."""

    medida: str
    ventana: int
    propias: np.ndarray
    varianza_propia: float
    comparables: np.ndarray
    varianzas: np.ndarray
    grupos: np.ndarray
    tamano: int
    decide: str


def _decide(por_clubes: bool, tamano: int, opciones: Opciones) -> str:
    if por_clubes and not (tamano == 1 and opciones.sin_icc_en_una):
        return "clubes"
    return "puesto" if tamano == 1 and opciones.puesto_en_una else "conjuntos"


def preparar(
    rejilla: pd.DataFrame,
    simuladores: Mapping[str, Simulador],
    dominios: pd.DataFrame,
    decide: pd.DataFrame,
    opciones: Opciones = PROTOCOLO,
) -> list[Preparada]:
    """Las celdas con valor p, listas para la calibración, en el orden de `rejilla`.

    Las celdas «sin contraste» de `decide` no tienen valor p y no entran. Si `decide` no trae una
    celda de la rejilla, o la trae con otro motivo, se detiene: la calibración tiene que seguir el
    camino de la ejecución.
    """
    por_celda = decide.set_index(CLAVES_CELDA)
    preparadas = []
    for celda in rejilla.itertuples(index=False):
        clave = tuple(getattr(celda, c) for c in CLAVES_CELDA)
        if clave not in por_celda.index:
            raise ValueError("a una celda de la rejilla le falta su decisión")
        suya = por_celda.loc[clave]
        simulador = simuladores[celda.medida]
        tabla = simulador.tabla
        temporadas = range(celda.desde, celda.hasta + 1)
        try:
            elegidas, _ = placebos.comparables(tabla, dominios, celda.equipo, temporadas)
        except placebos.SinComparables:
            if not bool(suya["sin_contraste"]):
                raise ValueError("una celda sin comparables tiene decisión de contraste") from None
            continue
        if bool(suya["sin_contraste"]):
            raise ValueError("una celda con comparables está decidida como sin contraste")
        comparables = simulador.posicion.loc[pd.MultiIndex.from_frame(elegidas[placebos.CLAVES])].to_numpy()
        propias = np.flatnonzero(((tabla["equipo"] == celda.equipo) & tabla["temporada"].isin(temporadas)).to_numpy())
        preparadas.append(Preparada(
            medida=celda.medida,
            ventana=int(celda.ventana),
            propias=propias,
            varianza_propia=float(tabla["varianza"].to_numpy()[propias].sum()),
            comparables=comparables,
            varianzas=tabla["varianza"].to_numpy(float)[comparables],
            grupos=pd.factorize(elegidas["equipo"], sort=True)[0],
            tamano=len(propias),
            decide=_decide(bool(suya["por_clubes"]), len(propias), opciones),
        ))  # fmt: skip
    return preparadas


def valores_p(preparada: Preparada, sumas: np.ndarray, opciones: Opciones = PROTOCOLO) -> np.ndarray:
    """El valor p que decide en una celda, en cada conjunto simulado. `sumas` es (S, club-temporadas)."""
    observados = sumas[:, preparada.propias].sum(axis=1) / np.sqrt(preparada.varianza_propia)
    suyas = sumas[:, preparada.comparables]
    if preparada.decide == "clubes":
        return valores_p_clubes(observados, suyas, preparada.varianzas, preparada.grupos)
    if preparada.decide == "puesto":
        return valores_p_puesto(observados, suyas, preparada.varianzas)
    return valores_p_conjuntos(observados, suyas, preparada.varianzas, preparada.tamano, n=opciones.n)


def calibrar(
    preparadas: Sequence[Preparada],
    simuladores: Mapping[str, Simulador],
    n_sim: int = N_SIM,
    *,
    opciones: Opciones = PROTOCOLO,
    trozo: int = TROZO,
    avisar: Callable[[str], None] | None = None,
) -> np.ndarray:
    """El valor p que decide en cada celda y conjunto simulado: (celdas, n_sim).

    Por medida, las celdas van agrupadas por su combinación de comparables y tamaño: los índices
    de los conjuntos de una combinación se sacan una vez, sirven a todas sus celdas y simulaciones
    y se sueltan antes de la siguiente. Con un millón de conjuntos (opción ii) ocupan decenas de MB
    cada una y no caben todas a la vez. El orden no cambia ningún valor p.
    """
    p = np.empty((len(preparadas), n_sim))
    por_medida: dict[str, dict[tuple | None, list[int]]] = {}
    for posicion, preparada in enumerate(preparadas):
        combinacion = (len(preparada.comparables), preparada.tamano) if preparada.decide == "conjuntos" else None
        por_medida.setdefault(preparada.medida, {}).setdefault(combinacion, []).append(posicion)
    for medida, combinaciones in por_medida.items():
        sumas = simuladores[medida].sumas(range(n_sim))
        for posiciones in combinaciones.values():
            for inicio in range(0, n_sim, trozo):
                tramo = slice(inicio, min(inicio + trozo, n_sim))
                for posicion in posiciones:
                    p[posicion, tramo] = valores_p(preparadas[posicion], sumas[tramo], opciones)
            indices.cache_clear()
        if avisar:
            avisar(f"calibrada {medida}")
    return p


def destacadas(p: np.ndarray, q: float = Q) -> np.ndarray:
    """Qué celdas se destacan en cada conjunto simulado, con la corrección de la ejecución."""
    salida = np.zeros(p.shape, dtype=bool)
    for s in range(p.shape[1]):
        corregidas = np.asarray(correccion.benjamini_hochberg(list(p[:, s])), dtype=float)
        salida[:, s] = corregidas < q
    return salida


def _grupos(preparadas: Sequence[Preparada]) -> pd.DataFrame:
    return pd.DataFrame({
        "medida": [c.medida for c in preparadas],
        "ventana": [c.ventana for c in preparadas],
        "decide": [c.decide for c in preparadas],
    })  # fmt: skip


def _orden(tabla: pd.DataFrame) -> pd.DataFrame:
    claves = pd.DataFrame({
        "medida": tabla["medida"].map(lambda m: len(MEDIDAS) if m == "total" else list(MEDIDAS).index(m)),
        "ventana": tabla["ventana"].map(lambda v: max(VENTANAS) + 1 if v == "total" else int(v)),
    })  # fmt: skip
    return tabla.loc[claves.sort_values(["medida", "ventana"], kind="stable").index].reset_index(drop=True)


def resumir(preparadas: Sequence[Preparada], p: np.ndarray, q: float = Q) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Las tablas `calibracion.csv` y `nivel.csv`.

    Calibración, por medida y ventana y en total: la media de celdas que superan la corrección
    entre los conjuntos simulados, sus percentiles 5 y 95 y la proporción de conjuntos en que se
    destaca alguna. Nivel, por medida y ventana y por el valor p que decide: la proporción de
    celdas con un valor p sin corregir menor que q; y, en total, la proporción de conjuntos en que
    se destaca alguna, que no puede pasar de `MAXIMO_ALGUNA`.
    """
    grupos = _grupos(preparadas)
    marcadas = destacadas(p, q)
    n_sim = p.shape[1]
    filas_cal = []
    claves = [(m, v) for m in MEDIDAS for v in VENTANAS if ((grupos["medida"] == m) & (grupos["ventana"] == v)).any()]
    for medida, ventana in [*claves, ("total", "total")]:
        suyas = np.ones(len(grupos), bool) if medida == "total" else ((grupos["medida"] == medida) & (grupos["ventana"] == ventana)).to_numpy()
        por_sim = marcadas[suyas].sum(axis=0)
        filas_cal.append((
            medida, ventana, n_sim, int(suyas.sum()), float(por_sim.mean()),
            float(np.percentile(por_sim, 5)), float(np.percentile(por_sim, 95)), float((por_sim > 0).mean()),
        ))  # fmt: skip
    filas_nivel = []
    for medida, ventana in claves:
        for decide in ("conjuntos", "puesto", "clubes"):
            suyas = ((grupos["medida"] == medida) & (grupos["ventana"] == ventana) & (grupos["decide"] == decide)).to_numpy()
            if not suyas.any():
                continue
            tasa = float((p[suyas] < q).mean())
            dentro = None if decide == "clubes" else bool(MARGEN_NIVEL[0] <= tasa <= MARGEN_NIVEL[1])
            filas_nivel.append((medida, ventana, decide, int(suyas.sum()), tasa, dentro))
    alguna = float((marcadas.sum(axis=0) > 0).mean())
    filas_nivel.append(("total", "total", "alguna", len(grupos), alguna, alguna <= MAXIMO_ALGUNA))
    calibracion = pd.DataFrame(filas_cal, columns=list(COLUMNAS_CALIBRACION))
    nivel = pd.DataFrame(filas_nivel, columns=list(COLUMNAS_NIVEL))
    return _orden(calibracion), _orden(nivel)
