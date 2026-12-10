"""Los contrastes del desvelado: la fila de cada uno y sus repeticiones (plan 4, tareas 12 a 15).

Cada contraste del protocolo deja una fila con su denominador, sus comparables, su efecto, su
intervalo, su estadístico y su valor p: los de las hipótesis A y B salen de `placebos`, los de la C
de `mecanismo` y los del control europeo de `europa`. Aquí no se decide nada del método: solo se
ordena lo que esos módulos calculan. Nada de este módulo imprime ni escribe.

Una repetición de robustez es el mismo contraste con otra variante de los datos (protocolo,
sección 4), otra especificación del modelo (sección 6) o una de las del control europeo
(sección 14). Lleva en `periodo` el del contraste principal y, en `temporadas`, las que le quedan
al club.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

import pandas as pd

from arbitraje import europa, mecanismo, modelo, placebos
from arbitraje.tabla import MEDIDAS, Medida, tabla_de_equipos

LIGA = "ES1"
# De repetición a sufijo del fichero de saldos de `datos/modelo/`. `sin_club` no tiene fichero:
# se ajusta al ejecutar, cuando ya se sabe qué código lleva el club.
ARCHIVO: dict[str, str] = {
    "principal": "principal",
    "sin_recambio": "sin_recambio",
    "sin_publico": "sin_publico",
    "sin_completadas": "sin_completadas",
    "con_estadisticas": "con_estadisticas",
    "con_tiros": "principal_con_tiros",
    "sin_elo": "principal_sin_elo",
    "solo_grupos": "principal_solo_grupos",
    "misma_fuente": "principal_misma_fuente",
}
SIN_CLUB = "sin_club"
MISMA_FUENTE = "misma_fuente"
# En el control europeo, la repetición de cada lado, liga y Europa: cada variante se aplica en el
# lado donde existe (plan 4, precisión 9).
LADOS: dict[str, tuple[str, str]] = {
    "principal": ("principal", "principal"),
    "sin_recambio": ("sin_recambio", "principal"),
    "sin_completadas": ("sin_completadas", "principal"),
    "con_estadisticas": ("con_estadisticas", "principal"),
    "sin_publico": ("sin_publico", "sin_publico"),
    "sin_elo": ("principal", "sin_elo"),
    "solo_grupos": ("principal", "solo_grupos"),
    "misma_fuente": ("misma_fuente", "principal"),
}
# Motivos previstos por los que un contraste no puede calcularse (plan 4, decisión l).
SIN_CONTRASTE = (placebos.SinComparables, mecanismo.SinGrupo, europa.SinPartidos)
COLUMNAS = (
    "id", "fecha", "bloque", "tipo", "hipotesis", "medida", "repeticion", "periodo", "temporadas",
    "partidos", "partidos_europa", "veteranos", "nuevos", "sin_arbitro", "comparables", "clubes", "banda",
    "efecto", "ic_bajo", "ic_alto", "estadistico", "p", "p_clubes", "p_sin_tipificar", "dispersion", "icc",
    "optimista", "p_decide", "p_corregida", "puesto", "detectable_min", "detectable_max", "veredicto",
    "robustez", "motivo", "commit", "publicado",
)  # fmt: skip


def periodo(temporadas: Sequence[int]) -> str:
    """El periodo como se escribe: «2005/06–2017/18»."""

    def de_una(temporada: int) -> str:
        return f"{temporada}/{(temporada + 1) % 100:02d}"

    primera, ultima = min(temporadas), max(temporadas)
    return de_una(primera) if primera == ultima else f"{de_una(primera)}–{de_una(ultima)}"


def identificador(hipotesis: str, medida: str, repeticion: str, *, europeo: bool = False) -> str:
    """El identificador de una fila: hipótesis, medida y repetición; en el control europeo, con su prefijo."""
    return ("europa-" if europeo else "") + f"{hipotesis}-{medida}-{repeticion}"


def base(hipotesis: str, medida: str, repeticion: str, temporadas: Sequence[int], *, europeo: bool = False) -> dict:
    """Una fila con lo que se sabe antes de calcular nada; lo demás, vacío."""
    fila = dict.fromkeys(COLUMNAS)
    fila.update(
        id=identificador(hipotesis, medida, repeticion, europeo=europeo),
        hipotesis=hipotesis,
        medida=medida,
        repeticion=repeticion,
        periodo=periodo(temporadas),
    )
    return fila


def repeticiones(ajustes: pd.DataFrame, ambito: str, medida: str) -> tuple[str, ...]:
    """Las repeticiones de robustez de una medida, sin la principal y en el orden de `ARCHIVO`.

    Salen de las filas de `analisis/004-elo-y-modelo/modelo.csv`. En la liga, las variantes y las
    especificaciones de la medida y, en las dos principales, `sin_club`. En el control europeo, las
    variantes de los dos lados, las especificaciones europeas y, si la liga se ajustó con la fuente
    europea, `misma_fuente`, que es una robustez de ese control y no de los contrastes de liga.
    """
    de_la_medida = ajustes[ajustes["medida"] == medida]

    def variantes_de(lado: str) -> set[str]:
        suyas = de_la_medida[(de_la_medida["ambito"] == lado) & (de_la_medida["especificacion"] == "base")]
        return set(suyas["variante"]) - {"principal"}

    def especificaciones_de(lado: str) -> set[str]:
        suyas = de_la_medida[(de_la_medida["ambito"] == lado) & (de_la_medida["variante"] == "principal")]
        return set(suyas["especificacion"]) - {"base"}

    if ambito == "liga":
        suyas = variantes_de("liga") | (especificaciones_de("liga") - {MISMA_FUENTE})
    else:
        suyas = variantes_de("liga") | variantes_de("europa") | especificaciones_de("europa")
        suyas |= especificaciones_de("liga") & {MISMA_FUENTE}
    desconocidas = suyas - set(ARCHIVO)
    if desconocidas:
        raise ValueError(f"repeticiones que no se conocen en {medida}: {', '.join(sorted(desconocidas))}")
    con_fichero = tuple(repeticion for repeticion in ARCHIVO if repeticion in suyas)
    return con_fichero + ((SIN_CLUB,) if ambito == "liga" and MEDIDAS[medida].principal else ())


def fila_de_placebos(
    hipotesis: str,
    medida: str,
    repeticion: str,
    saldos: pd.DataFrame,
    dominios: pd.DataFrame,
    club: str,
    temporadas: Sequence[int],
    *,
    n: int = placebos.N,
) -> dict:
    """La fila de un contraste de las hipótesis A o B: el club frente a sus club-temporadas comparables."""
    suyo = placebos.contraste(placebos.por_club_temporada(saldos), dominios, club, temporadas, n=n)
    fila = base(hipotesis, medida, repeticion, temporadas)
    fila.update(
        temporadas=suyo["temporadas"],
        partidos=suyo["partidos"],
        comparables=suyo["comparables"],
        # `placebos.puesto` cuenta al club entre los clubes; aquí van solo los comparables.
        clubes=suyo["clubes"] - 1,
        banda=suyo["banda"],
        efecto=suyo["efecto"],
        ic_bajo=suyo["ic_bajo"],
        ic_alto=suyo["ic_alto"],
        estadistico=suyo["tipificado"],
        p=suyo["p"],
        p_clubes=suyo["p_clubes"],
        icc=suyo["icc"],
        optimista=suyo["optimista"],
        puesto=suyo["puesto"],
    )
    return fila


def fila_de_mecanismo(
    medida: str,
    repeticion: str,
    saldos: pd.DataFrame,
    partidos: pd.DataFrame,
    club: str,
    temporadas: Sequence[int],
    *,
    n: int = mecanismo.N,
) -> dict:
    """La fila de un contraste de la hipótesis C: veteranos frente a nuevos en los partidos del club.

    `temporadas` es el periodo del contraste principal, para escribirlo; los partidos son los que el
    club tiene en los saldos desde 2018/19.
    """
    suyo = mecanismo.contraste(saldos, partidos, club, liga=LIGA, n=n)
    suyos = saldos[(saldos["equipo"] == club) & (saldos["liga"] == LIGA) & (saldos["temporada"] >= mecanismo.DESDE)]
    fila = base("C", medida, repeticion, temporadas)
    fila.update(
        temporadas=int(suyos["temporada"].nunique()),
        partidos=suyo["veteranos"] + suyo["nuevos"] + suyo["sin_arbitro"],
        veteranos=suyo["veteranos"],
        nuevos=suyo["nuevos"],
        sin_arbitro=suyo["sin_arbitro"],
        efecto=suyo["diferencia"],
        ic_bajo=suyo["ic_bajo"],
        ic_alto=suyo["ic_alto"],
        estadistico=suyo["diferencia"],
        p=suyo["p"],
    )
    return fila


def fila_europea(
    hipotesis: str,
    medida: str,
    repeticion: str,
    saldos_liga: pd.DataFrame,
    saldos_europa: pd.DataFrame,
    club: str,
    temporadas: Sequence[int],
    *,
    clubes: set[str] | None = None,
    n: int = europa.N,
) -> dict:
    """La fila de un contraste del control europeo: la anomalía de liga menos la europea.

    Con menos de 20 comparables, o sin partidos europeos suficientes del club, queda como dato
    descriptivo, sin valor p. Con `clubes`, los que tienen partidos suficientes son esos, el
    contrastado entre ellos si los tiene: son los del contraste principal (decisión b).
    """
    diferencias = europa.diferencias(saldos_liga, saldos_europa, temporadas)
    suyo = europa.contraste(diferencias, club, aptos=clubes)
    bajo, alto = europa.intervalo(saldos_liga, saldos_europa, club, temporadas, n=n)
    de_liga = saldos_liga[(saldos_liga["equipo"] == club) & saldos_liga["temporada"].isin(list(temporadas))]
    fila = base(hipotesis, medida, repeticion, temporadas, europeo=True)
    fila.update(
        temporadas=int(de_liga["temporada"].nunique()),
        partidos=len(de_liga),
        partidos_europa=suyo["partidos_europa"],
        comparables=suyo["comparables"],
        efecto=suyo["diferencia"],
        ic_bajo=bajo,
        ic_alto=alto,
        estadistico=suyo["tipificada"],
        p=suyo["p"],
        p_sin_tipificar=suyo["p_sin_tipificar"],
        dispersion=suyo["dispersion"],
        puesto=suyo["puesto"],
        veredicto="descriptivo" if suyo["descriptivo"] else None,
    )
    return fila


def sin_el_club(
    partidos: pd.DataFrame,
    recuentos: pd.DataFrame,
    elo: pd.DataFrame,
    entran: set[tuple[str, int]],
    medida: Medida,
    club: str,
) -> pd.DataFrame:
    """Los saldos de todos los partidos con el modelo ajustado sin los del club (protocolo, sección 6)."""
    tabla, _ = tabla_de_equipos(partidos, recuentos, elo, medida, entran)
    ajuste = modelo.ajustar(tabla, sin_club=club)
    return modelo.saldos(tabla, modelo.esperado(ajuste, tabla), medida, alfa=ajuste.alfa)


def protegida(calcular: Callable[[], dict], de_partida: dict) -> dict:
    """La fila que da `calcular`; si no puede por un motivo previsto, la de partida «sin contraste».

    El motivo es el nombre de la excepción. Cualquier otro error sale: detiene la ejecución.
    """
    try:
        return calcular()
    except SIN_CONTRASTE as error:
        return {**dict.fromkeys(COLUMNAS), **de_partida, "veredicto": "sin contraste", "motivo": type(error).__name__}
