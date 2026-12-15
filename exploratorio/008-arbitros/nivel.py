"""Nivel, potencia, suelo y equilibrio de la asignación (plan 5, precisiones 14 y 15).

Todo se calcula antes de la etiqueta y sin mirar ningún resultado: los recuentos se simulan con
lo que espera el modelo congelado del análisis 004, con su familia y su dispersión, y con los
árbitros reales en sus partidos reales. Lo que sale de aquí son tasas y razones por liga, medida
y tramo, nunca filas por árbitro o por pareja.

Las permutaciones solo dependen de los partidos y de la semilla, no de las anomalías: el `Motor`
las genera una vez, igual que `metodo`, y las aplica a la vez a todas las simulaciones.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from types import SimpleNamespace
from typing import Literal

import metodo
import numpy as np
import pandas as pd
from metodo import ALFA, MIN_COLECTIVO, MIN_INDIVIDUAL, SEMILLA, Q, SinParejas
from scipy import sparse

from arbitraje import potencia_real
from arbitraje.tabla import MEDIDAS

N_SIM = 200
N_PERM = 1_000
PEDIDAS = (0.5, 0.8)
MAX_PAREJAS = 20
REJILLA_COLECTIVO = tuple(np.round(np.arange(1.25, 5.0 + 1e-9, 0.25), 2))
REJILLA_MAS = tuple(np.round(np.arange(1.25, 10.0 + 1e-9, 0.25), 2))
REJILLA_MENOS = tuple(np.round(np.arange(0.8, 0.1 - 1e-9, -0.05), 2))
TRAMOS = (("10-14", 10, 14), ("15-24", 15, 24), ("25+", 25, None))
MARGEN = 1e-12


# --- Simulación ---------------------------------------------------------------------------------


def _recuentos(mu: np.ndarray, familia: str, alfa: float, rng, n_sim: int) -> np.ndarray:
    ajuste = SimpleNamespace(familia="poisson" if alfa == 0 else familia, alfa=alfa)
    return potencia_real._recuentos(mu, ajuste, rng, n_sim)


def _simular(
    filas: pd.DataFrame,
    medida: str,
    familia: str,
    alfa: float,
    rng: np.random.Generator,
    n_sim: int,
    con_efecto: np.ndarray | None = None,
    razon: float = 1.0,
    a_favor: bool = True,
) -> np.ndarray:
    """Anomalías simuladas, (n_sim, filas). Un solo sorteo por partido; la otra fila del
    partido, si está, lleva la anomalía con el signo contrario."""
    saldo = MEDIDAS[medida].saldo
    if saldo == "sin_saldo":
        raise ValueError("el análisis de árbitros solo usa medidas con saldo")
    n = len(filas)
    efecto = np.zeros(n, dtype=bool) if con_efecto is None else np.asarray(con_efecto, dtype=bool)
    orden = np.lexsort((filas["equipo"].to_numpy(), filas["id_partido"].to_numpy()))
    partido = filas["id_partido"].to_numpy()[orden]
    primera = np.r_[True, partido[1:] != partido[:-1]]
    canonica = orden[primera]
    otra = np.full(len(canonica), -1)
    segunda = np.flatnonzero(~primera)
    otra[np.searchsorted(np.flatnonzero(primera), segunda, side="right") - 1] = orden[segunda]
    mu_propio = filas["esperado_propio"].to_numpy(dtype=float)[canonica]
    mu_rival = filas["esperado_rival"].to_numpy(dtype=float)[canonica]
    a_favor_propio = saldo == "propio_menos_rival"
    por_propio = np.ones(len(canonica))
    por_rival = np.ones(len(canonica))
    # El efecto multiplica lo esperado del recuento que favorece al equipo de la fila (su propio
    # recuento si el saldo es propio menos rival, el del rival si es rival menos propio) o, con
    # `a_favor` falso, el que lo perjudica: el otro de los dos.
    al_propio = a_favor_propio if a_favor else not a_favor_propio
    (por_propio if al_propio else por_rival)[efecto[canonica]] *= razon
    con_otra = otra >= 0
    del_otro = np.zeros(len(canonica), dtype=bool)
    del_otro[con_otra] = efecto[otra[con_otra]]
    (por_rival if al_propio else por_propio)[del_otro] *= razon
    propio = _recuentos(mu_propio * por_propio, familia, alfa, rng, n_sim) - mu_propio
    rival = _recuentos(mu_rival * por_rival, familia, alfa, rng, n_sim) - mu_rival
    anomalia = (propio - rival) if a_favor_propio else (rival - propio)
    salida = np.empty((n_sim, n))
    salida[:, canonica] = anomalia
    salida[:, otra[con_otra]] = -anomalia[:, con_otra]
    return salida


def simular_liga(
    filas: pd.DataFrame,
    medida: str,
    familia: str,
    alfa: float,
    rng: np.random.Generator,
    *,
    con_efecto: np.ndarray | pd.Series | None = None,
    razon: float = 1.0,
) -> pd.DataFrame:
    """Las filas con la anomalía simulada una vez (precisión 14).

    `con_efecto` marca las filas en que el recuento que favorece a su equipo se multiplica por
    `razon`; la anomalía se mide frente a lo esperado sin efecto.
    """
    mascara = None if con_efecto is None else np.asarray(con_efecto, dtype=bool)
    simuladas = _simular(filas, medida, familia, alfa, rng, 1, mascara, razon)
    return filas.assign(anomalia=simuladas[0])


# --- El motor: las mismas permutaciones para muchas simulaciones --------------------------------


@dataclass(frozen=True)
class Evaluacion:
    """Lo que da el motor para cada simulación (filas) y pareja de 10 o más (columnas)."""

    p_colectivo: np.ndarray
    p_individual: np.ndarray
    p_aproximado: np.ndarray
    replica: np.ndarray


def _indicadora(filas: np.ndarray, columnas: np.ndarray, valores, forma) -> sparse.csr_matrix:
    return sparse.csr_matrix((valores, (filas, columnas)), shape=forma)


class Motor:
    """Las permutaciones de una liga y medida, listas para aplicarlas a muchas anomalías.

    Da los mismos valores p que `metodo.colectivo` y `metodo.individual` con la misma semilla.
    """

    def __init__(self, filas: pd.DataFrame, n_perm: int = N_PERM, semilla: int = SEMILLA,
                 bloque: int = 100):
        self.filas = filas.reset_index(drop=True)
        ind = metodo._indices(self.filas)
        self.n_perm = n_perm
        casillas = ind.n_arbitros * ind.n_equipos
        clave = ind.arbitro * ind.n_equipos + ind.equipo
        partidos = np.bincount(clave, minlength=casillas)
        elegidas = np.flatnonzero(partidos >= MIN_COLECTIVO)
        if len(elegidas) == 0:
            raise SinParejas(f"ninguna pareja llega a {MIN_COLECTIVO} partidos")
        columna = np.full(casillas, -1, dtype=np.int64)
        columna[elegidas] = np.arange(len(elegidas))
        self._n = len(self.filas)
        self._p = len(elegidas)
        self._partidos = partidos[elegidas].astype(float)
        self._equipo_de = elegidas % ind.n_equipos
        self._diez = self._partidos >= MIN_INDIVIDUAL
        self.partidos_por_pareja = partidos[elegidas][self._diez].astype(int)
        self._observada = columna[clave]
        self._permutadas = [
            columna[b * ind.n_equipos + ind.equipo[None, :]].astype(np.int32)
            for b in metodo._permutar(ind, n_perm, semilla, bloque)
        ]
        filas_idx = np.arange(self._n)
        self._equipos = _indicadora(
            filas_idx, ind.equipo, np.ones(self._n), (self._n, ind.n_equipos)
        )
        self._por_equipo = np.bincount(ind.equipo, minlength=ind.n_equipos).astype(float)
        n_bloques = int(ind.bloque.max()) + 1
        self._bloques = _indicadora(filas_idx, ind.bloque, np.ones(self._n), (self._n, n_bloques))
        self._por_bloque = np.bincount(ind.bloque, minlength=n_bloques).astype(float)
        # Las parejas de 10 o más: sus filas, el peso de cada bloque en su centro y en la varianza
        # de su media bajo la permutación, y sus dos mitades por fecha.
        diez = np.flatnonzero(self._diez)
        self._q = len(diez)
        centro, varianza, mitades = [], [], ([], [])
        medias_mitad = ([], [])
        fechas = self.filas[["fecha", "id_partido"]]
        for q, p in enumerate(diez):
            suyas = np.flatnonzero(self._observada == p)
            n_p = len(suyas)
            k = np.bincount(ind.bloque[suyas], minlength=n_bloques)
            usados = np.flatnonzero(k)
            for b in usados:
                centro.append((q, b, k[b] / n_p))
                n_b = self._por_bloque[b]
                if n_b > 1:
                    varianza.append((q, b, k[b] * (n_b - k[b]) / (n_b - 1) / n_p**2))
            ordenadas = suyas[np.lexsort((fechas["id_partido"].to_numpy()[suyas],
                                          pd.to_datetime(fechas["fecha"]).to_numpy()[suyas]))]
            corte = n_p // 2
            for lado, trozo in enumerate((ordenadas[:corte], ordenadas[corte:])):
                for fila in trozo:
                    medias_mitad[lado].append((fila, q, 1.0 / len(trozo)))
                kb = np.bincount(ind.bloque[trozo], minlength=n_bloques)
                for b in np.flatnonzero(kb):
                    mitades[lado].append((q, b, kb[b] / len(trozo)))

        def matriz(tripletas, forma):
            if not tripletas:
                return sparse.csr_matrix(forma)
            a, b, v = (np.array(x) for x in zip(*tripletas, strict=True))
            return _indicadora(a, b, v, forma)

        self._centro = matriz(centro, (self._q, n_bloques))
        self._varianza = matriz(varianza, (self._q, n_bloques))
        self._mitad = tuple(matriz(medias_mitad[lado], (self._n, self._q)) for lado in (0, 1))
        self._centro_mitad = tuple(matriz(mitades[lado], (self._q, n_bloques)) for lado in (0, 1))

    def _sumas(self, anomalias: np.ndarray, columnas: np.ndarray) -> np.ndarray:
        """Suma de las anomalías de cada pareja, (n_sim, permutaciones, parejas)."""
        cuantas = columnas.shape[0]
        validas = columnas >= 0
        filas_idx = np.broadcast_to(np.arange(self._n), columnas.shape)[validas]
        destino = (np.arange(cuantas)[:, None] * self._p + columnas)[validas]
        matriz = _indicadora(filas_idx, destino, np.ones(len(destino)), (self._n, cuantas * self._p))
        return np.asarray(matriz.T @ anomalias.T).T.reshape(len(anomalias), cuantas, self._p)

    def evaluar(self, anomalias: np.ndarray) -> Evaluacion:
        """Valores p y réplica de cada simulación: `anomalias` es (n_sim, filas)."""
        anomalias = metodo.exigir_finitos(np.atleast_2d(np.asarray(anomalias, dtype=float)), "anomalia")
        n_sim = len(anomalias)
        media_equipo = np.asarray(self._equipos.T @ anomalias.T).T / self._por_equipo
        referencia = media_equipo[:, self._equipo_de][:, None, :]
        media_bloque = np.asarray(self._bloques.T @ anomalias.T).T / self._por_bloque
        centro = np.asarray(self._centro @ media_bloque.T).T

        def de(columnas):
            medias = self._sumas(anomalias, columnas) / self._partidos
            dispersion = ((medias - referencia) ** 2).mean(axis=2)
            return dispersion, medias[:, :, self._diez]

        disp_obs, medias_obs = de(self._observada[None, :])
        disp_obs, medias_obs = disp_obs[:, 0], medias_obs[:, 0, :]
        distancia = np.abs(medias_obs - centro)
        alcanzan_c = np.zeros(n_sim, dtype=np.int64)
        alcanzan_i = np.zeros((n_sim, self._q), dtype=np.int64)
        for columnas in self._permutadas:
            disp, medias = de(columnas)
            alcanzan_c += (disp >= (disp_obs - MARGEN * np.maximum(1.0, np.abs(disp_obs)))[:, None]).sum(axis=1)
            limite = (distancia - MARGEN * np.maximum(1.0, distancia))[:, None, :]
            alcanzan_i += (np.abs(medias - centro[:, None, :]) >= limite).sum(axis=1)
        cuadrados = np.asarray(self._bloques.T @ (anomalias**2).T).T / self._por_bloque
        varianza_bloque = np.maximum(cuadrados - media_bloque**2, 0.0)
        desviacion = np.sqrt(np.asarray(self._varianza @ varianza_bloque.T).T)
        mitades = [
            np.asarray(self._mitad[lado].T @ anomalias.T).T
            - np.asarray(self._centro_mitad[lado] @ media_bloque.T).T
            for lado in (0, 1)
        ]
        replica = (np.sign(mitades[0]) == np.sign(mitades[1])) & (mitades[0] != 0) & (mitades[1] != 0)
        return Evaluacion(
            p_colectivo=(1 + alcanzan_c) / (self.n_perm + 1),
            p_individual=(1 + alcanzan_i) / (self.n_perm + 1),
            p_aproximado=_cola_normal(distancia, desviacion),
            replica=replica,
        )


def _cola_normal(distancia: np.ndarray, desviacion: np.ndarray) -> np.ndarray:
    """Valor p bilateral de la aproximación normal; uno si la permutación no cambia nada."""
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(desviacion > 0, distancia / desviacion, 0.0)
    p = np.vectorize(math.erfc)(z / math.sqrt(2)) if np.ndim(z) else math.erfc(z / math.sqrt(2))
    return np.where(desviacion > 0, p, 1.0)


def p_aproximado(filas: pd.DataFrame, mascara: np.ndarray) -> float:
    """Valor p bilateral de una pareja con la aproximación normal (precisión 14).

    La media y la varianza de su anomalía media bajo la permutación son exactas: en cada bloque
    de equipo y temporada la pareja recibe, sin reemplazo, tantas filas como tiene en él.
    """
    mascara = np.asarray(mascara, dtype=bool)
    bloque, _ = pd.factorize(pd.MultiIndex.from_arrays([filas["equipo"], filas["temporada"]]))
    anomalia = filas["anomalia"].to_numpy(dtype=float)
    n_p = int(mascara.sum())
    media = anomalia[mascara].mean()
    centro = varianza = 0.0
    for b in np.unique(bloque[mascara]):
        del_bloque = anomalia[bloque == b]
        n_b, k = len(del_bloque), int((mascara & (bloque == b)).sum())
        centro += k * del_bloque.mean() / n_p
        if n_b > 1:
            varianza += k * (n_b - k) / (n_b - 1) * del_bloque.var() / n_p**2
    return float(_cola_normal(np.array(abs(media - centro)), np.array(math.sqrt(varianza))))


# --- Nivel y potencia ---------------------------------------------------------------------------


def _anomalias(motor: Motor, medida, familia, alfa, n_sim, semilla, con_efecto=None, razon=1.0):
    rng = np.random.default_rng(semilla)
    return _simular(motor.filas, medida, familia, alfa, rng, n_sim, con_efecto, razon)


def tasa_colectivo(
    filas: pd.DataFrame, medida: str, familia: str, alfa: float, *, n_sim: int = N_SIM,
    n_perm: int = N_PERM, semilla: int = SEMILLA, motor: Motor | None = None,
) -> float:
    """Proporción de conjuntos simulados sin efecto en que el colectivo da p < 0,05."""
    motor = motor or Motor(filas, n_perm, semilla)
    evaluacion = motor.evaluar(_anomalias(motor, medida, familia, alfa, n_sim, semilla))
    return float((evaluacion.p_colectivo < ALFA).mean())


def potencia_colectivo(
    motor: Motor, medida: str, familia: str, alfa: float, *, con_efecto: np.ndarray,
    razon: float, umbral: float, n_sim: int = N_SIM, semilla: int = SEMILLA,
) -> float:
    """Proporción de conjuntos simulados con efecto en que el colectivo da p < `umbral`."""
    anomalias = _anomalias(motor, medida, familia, alfa, n_sim, semilla, con_efecto, razon)
    return float((motor.evaluar(anomalias).p_colectivo < umbral).mean())


def _primera(
    potencia_de, rejilla: Sequence[float], pedidas: Sequence[float]
) -> tuple[float | None, ...]:
    """Para cada potencia pedida, la primera razón de la rejilla que la alcanza (precisión 14),
    recorriéndola en orden y sin suponer que la potencia crece; None si ninguna la alcanza."""
    primeras: list[float | None] = [None] * len(pedidas)
    for razon in rejilla:
        potencia = potencia_de(razon)
        for i, pedida in enumerate(pedidas):
            if primeras[i] is None and potencia >= pedida:
                primeras[i] = float(razon)
        if all(p is not None for p in primeras):
            break
    return tuple(primeras)


def _con_efecto(filas: pd.DataFrame, elegidas: pd.DataFrame) -> np.ndarray:
    claves = set(zip(elegidas["arbitro"], elegidas["equipo"], strict=True))
    return np.array([(a, e) in claves for a, e in zip(filas["arbitro"], filas["equipo"], strict=True)])


def detectable_colectivo(
    filas: pd.DataFrame, medida: str, familia: str, alfa: float, *,
    escenario: Literal["una", "diez_por_ciento"], umbral: float, n_sim: int = N_SIM,
    n_perm: int = N_PERM, semilla: int = SEMILLA, motor: Motor | None = None,
) -> tuple[float | None, float | None]:
    """La menor razón de la rejilla de 1,25 a 5 que el colectivo detecta el 50 % y el 80 % de
    las veces, con el efecto en una sola pareja de 5 partidos o más o en el 10 % de ellas,
    elegidas al azar con la semilla."""
    motor = motor or Motor(filas, n_perm, semilla)
    candidatas = metodo.parejas(motor.filas, MIN_COLECTIVO)
    cuantas = 1 if escenario == "una" else max(1, int(Fraction(len(candidatas), 10) + Fraction(1, 2)))
    rng = np.random.default_rng(semilla)
    elegidas = candidatas.iloc[np.sort(rng.choice(len(candidatas), cuantas, replace=False))]
    con_efecto = _con_efecto(motor.filas, elegidas)
    hechas: dict[float, float] = {}

    def potencia_de(razon: float) -> float:
        if razon not in hechas:
            hechas[razon] = potencia_colectivo(
                motor, medida, familia, alfa, con_efecto=con_efecto, razon=razon,
                umbral=umbral, n_sim=n_sim, semilla=semilla,
            )
        return hechas[razon]

    return _primera(potencia_de, REJILLA_COLECTIVO, PEDIDAS)


def _tramo(partidos: int) -> str:
    for nombre, desde, hasta in TRAMOS:
        if partidos >= desde and (hasta is None or partidos <= hasta):
            return nombre
    raise ValueError("una pareja de menos de 10 partidos no tiene tramo")


def tasas_individual(
    filas: pd.DataFrame, medida: str, familia: str, alfa: float, *, m: int,
    n_sim: int = N_SIM, n_perm: int = N_PERM, semilla: int = SEMILLA,
    motor: Motor | None = None,
) -> pd.DataFrame:
    """Por tramo de partidos, sin efecto: la proporción de parejas con p < 0,05 sin corregir (con
    las permutaciones) y la de conjuntos en que alguna pareja se destacaría: p < 0,05/m con la
    aproximación normal, la prueba más estricta de Benjamini-Hochberg, y réplica."""
    motor = motor or Motor(filas, n_perm, semilla)
    evaluacion = motor.evaluar(_anomalias(motor, medida, familia, alfa, n_sim, semilla))
    tramos = np.array([_tramo(int(p)) for p in motor.partidos_por_pareja])
    destacaria = (evaluacion.p_aproximado < Q / m) & evaluacion.replica
    salida = []
    for nombre, _, _ in TRAMOS:
        suyas = tramos == nombre
        salida.append({
            "tramo": nombre,
            "parejas": int(suyas.sum()),
            "tasa": float((evaluacion.p_individual[:, suyas] < ALFA).mean()) if suyas.any() else np.nan,
            "alguna_destacada": float(destacaria[:, suyas].any(axis=1).mean()) if suyas.any() else np.nan,
        })
    return pd.DataFrame(salida, columns=["tramo", "parejas", "tasa", "alguna_destacada"])


def _potencia_individual(
    preparadas, medida, familia, alfa, razon, m, n_sim, semilla, a_favor: bool = True
) -> float:
    """Proporción de parejas y simulaciones en que la pareja se destacaría."""
    exitos = 0
    for del_equipo, mascara, motor, q in preparadas:
        rng = np.random.default_rng(semilla)
        anomalias = _simular(del_equipo, medida, familia, alfa, rng, n_sim, mascara, razon,
                             a_favor=a_favor)
        evaluacion = motor.evaluar(anomalias)
        exitos += int(((evaluacion.p_aproximado[:, q] < Q / m) & evaluacion.replica[:, q]).sum())
    return exitos / (len(preparadas) * n_sim)


def detectable_individual(
    filas: pd.DataFrame, medida: str, familia: str, alfa: float, *, tramo: str,
    sentido: Literal["mas", "menos", "contra"], m: int, n_sim: int = N_SIM, semilla: int = SEMILLA,
) -> tuple[float | None, float | None]:
    """La menor razón (o la mayor, en defecto) que destaca una pareja del tramo el 50 % y el
    80 % de las veces: p < 0,05/m con la aproximación normal y réplica. Hasta 20 parejas reales
    del tramo, elegidas por su código con la semilla; solo se simulan los partidos de su equipo,
    que son los únicos que entran en su valor p."""
    tabla = metodo.parejas(filas, MIN_INDIVIDUAL)
    tabla = tabla[[_tramo(int(p)) == tramo for p in tabla["partidos"]]].reset_index(drop=True)
    if tabla.empty:
        return (None, None)
    rng = np.random.default_rng(semilla)
    elegidas = tabla.iloc[np.sort(rng.choice(len(tabla), min(MAX_PAREJAS, len(tabla)), replace=False))]
    preparadas = []
    for fila in elegidas.itertuples(index=False):
        del_equipo = filas[filas["equipo"] == fila.equipo].reset_index(drop=True)
        mascara = (del_equipo["arbitro"] == fila.arbitro).to_numpy()
        de_su_equipo = metodo.parejas(del_equipo, MIN_INDIVIDUAL)
        q = int(np.flatnonzero((de_su_equipo["arbitro"] == fila.arbitro).to_numpy())[0])
        preparadas.append((del_equipo, mascara, Motor(del_equipo, n_perm=0, semilla=semilla), q))
    # «mas» y «menos» multiplican el recuento que favorece al equipo; «contra», por las mismas
    # razones que «mas», el que lo perjudica (decisión de Luis en la puerta 2).
    rejilla = REJILLA_MENOS if sentido == "menos" else REJILLA_MAS
    a_favor = sentido != "contra"
    hechas: dict[float, float] = {}

    def potencia_de(razon: float) -> float:
        if razon not in hechas:
            hechas[razon] = _potencia_individual(
                preparadas, medida, familia, alfa, razon, m, n_sim, semilla, a_favor
            )
        return hechas[razon]

    return _primera(potencia_de, rejilla, PEDIDAS)


# --- Suelo y equilibrio -------------------------------------------------------------------------


def aislada_posible(m: int, n: int, q: float = Q) -> bool:
    """Si una pareja aislada puede superar Benjamini-Hochberg con m pruebas y n permutaciones:
    1/(n + 1) ≤ q/m."""
    return Fraction(1, n + 1) <= Fraction(str(q)) / m


def en_el_suelo(m: int, n: int, q: float = Q) -> int:
    """El menor k con k·q/m ≥ 1/(n + 1): cuántas parejas tienen que quedar a la vez en el valor
    p mínimo para que se destaque alguna."""
    return math.ceil(Fraction(m, n + 1) / Fraction(str(q)))


def equilibrio(
    filas: pd.DataFrame, medida: str, *, n: int = metodo.N, semilla: int = SEMILLA
) -> dict:
    """El test colectivo sobre lo que el modelo espera del saldo en cada partido (precisión 15),
    que depende del Elo, del campo y de la temporada, no del árbitro."""
    saldo = MEDIDAS[medida].saldo
    diferencia = filas["esperado_propio"] - filas["esperado_rival"]
    esperado = diferencia if saldo == "propio_menos_rival" else -diferencia
    return metodo.colectivo(filas.assign(esperado_saldo=esperado), n=n, semilla=semilla,
                            columna="esperado_saldo")
