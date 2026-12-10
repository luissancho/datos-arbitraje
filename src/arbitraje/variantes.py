"""Variantes de los datos con las que se repite cada contraste (protocolo, sección 4).

- `sin_recambio`: sin las ligas y temporadas cuyo dato sale de una fuente de recambio. Se ven en
  la columna `fuente` de los recuentos y tienen que ser la lista cerrada de `consolidar.RECAMBIOS`.
- `sin_publico`: sin 2019/20 ni 2020/21.
- `sin_completadas`: sin la liga y temporada completada a mano con un documento primario.
- `con_estadisticas`: con los recuentos alternativos de `consolidar.ALTERNATIVAS` en lugar de los
  principales.

Una variante quita o cambia ligas y temporadas enteras, y con lo que queda se repite todo salvo el
Elo, que solo usa resultados (plan 3, precisión 2).
"""

from __future__ import annotations

import pandas as pd

from arbitraje.consolidar import ELECCION, RECAMBIOS
from arbitraje.tabla import Medida

VARIANTES = ("principal", "sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas")
SIN_PUBLICO = frozenset({2019, 2020})
# Por recuento. No se ve en la columna `fuente`: refleja `datos/correcciones.csv`, cuyo único caso
# son los ocho partidos de la Premier League 2020/21 (plan 3, precisión 11).
COMPLETADAS: dict[str, frozenset[tuple[str, int]]] = {"penaltis_favor": frozenset({("EN1", 2020)})}
# En las competiciones europeas no hay fuente de recambio ni partidos completados a mano.
SOLO_DE_LIGA = frozenset({"sin_recambio", "sin_completadas", "con_estadisticas"})


class RecambioInesperado(Exception):
    """Las ligas y temporadas con otra fuente no son la lista cerrada del protocolo."""


class VarianteNoAplica(Exception):
    """La variante no cambia nada para esa medida."""


def _pares(partidos: pd.DataFrame) -> set[tuple[str, int]]:
    return set(zip(partidos["liga"], partidos["temporada"].astype(int), strict=True))


def _recuentos_de(medida: Medida) -> tuple[str, ...]:
    return tuple(filter(None, (medida.recuento, medida.exposicion)))


def con_recambio(partidos: pd.DataFrame, recuentos: pd.DataFrame, recuento: str) -> set[tuple[str, int]]:
    """Ligas y temporadas con algún recuento que no sale de la fuente principal de la medida."""
    otros = recuentos[(recuentos["medida"] == recuento) & (recuentos["fuente"] != ELECCION[recuento])]
    return _pares(partidos[partidos["id_partido"].isin(set(otros["id_partido"]))])


def comprobar_recambios(partidos: pd.DataFrame, recuentos: pd.DataFrame) -> None:
    """Se detiene si lo que dice la columna `fuente` no coincide con `consolidar.RECAMBIOS`."""
    for recuento in ELECCION:
        vistos = con_recambio(partidos, recuentos, recuento)
        esperados = {(liga, temporada) for medida, liga, temporada in RECAMBIOS if medida == recuento}
        if vistos != esperados:
            raise RecambioInesperado(f"{recuento}: no cuadran {sorted(vistos ^ esperados)}")


def _a_quitar(variante: str, medida: Medida, partidos: pd.DataFrame, recuentos: pd.DataFrame) -> set[tuple[str, int]]:
    presentes = _pares(partidos)
    if variante == "sin_publico":
        return {par for par in presentes if par[1] in SIN_PUBLICO}
    if variante == "sin_recambio":
        return set().union(*(con_recambio(partidos, recuentos, r) for r in _recuentos_de(medida)))
    if variante == "sin_completadas":
        return set().union(*(COMPLETADAS.get(r, frozenset()) for r in _recuentos_de(medida))) & presentes
    raise ValueError(f"variante desconocida: {variante}")


def _sustitutos(medida: Medida, partidos: pd.DataFrame, alternativos: pd.DataFrame) -> pd.DataFrame:
    suyos = alternativos[alternativos["medida"].isin(_recuentos_de(medida))]
    return suyos[suyos["id_partido"].isin(set(partidos["id_partido"]))]


def aplicar(
    variante: str,
    medida: Medida,
    partidos: pd.DataFrame,
    recuentos: pd.DataFrame,
    alternativos: pd.DataFrame,
    *,
    europa: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Partidos y recuentos de una variante. Lanza `VarianteNoAplica` si no cambia nada."""
    if variante == "principal":
        return partidos, recuentos
    if europa and variante in SOLO_DE_LIGA:
        raise VarianteNoAplica(f"{variante} no existe en las competiciones europeas")
    if variante == "con_estadisticas":
        nuevos = _sustitutos(medida, partidos, alternativos)
        if nuevos.empty:
            raise VarianteNoAplica(f"{variante} no cambia nada en {medida.nombre}")
        claves = pd.MultiIndex.from_frame(nuevos[["id_partido", "medida"]])
        viejos = pd.MultiIndex.from_frame(recuentos[["id_partido", "medida"]]).isin(claves)
        return partidos, pd.concat([recuentos[~viejos], nuevos], ignore_index=True)
    fuera = _a_quitar(variante, medida, partidos, recuentos)
    if not fuera:
        raise VarianteNoAplica(f"{variante} no cambia nada en {medida.nombre}")
    claves = pd.Series(list(zip(partidos["liga"], partidos["temporada"].astype(int), strict=True)), index=partidos.index)
    quedan = partidos[~claves.isin(fuera)]
    return quedan, recuentos[recuentos["id_partido"].isin(set(quedan["id_partido"]))]


def con_misma_fuente(recuentos: pd.DataFrame, de_misma_fuente: pd.DataFrame) -> pd.DataFrame:
    """Los recuentos, con las medidas de `de_misma_fuente` sustituidas enteras por las suyas.

    Es la robustez «misma fuente en los dos lados» del control europeo (protocolo, sección 14): un
    partido que no trae la medida en esa fuente se queda sin ella, no con la de la principal.
    """
    resto = recuentos[~recuentos["medida"].isin(set(de_misma_fuente["medida"]))]
    return pd.concat([resto, de_misma_fuente], ignore_index=True)[list(recuentos.columns)]


def aplican(
    medida: Medida,
    partidos: pd.DataFrame,
    recuentos: pd.DataFrame,
    alternativos: pd.DataFrame,
    *,
    europa: bool = False,
) -> tuple[str, ...]:
    """Las variantes que cambian algo para una medida, con `principal` la primera."""
    validas = []
    for variante in VARIANTES:
        try:
            aplicar(variante, medida, partidos, recuentos, alternativos, europa=europa)
        except VarianteNoAplica:
            continue
        validas.append(variante)
    return tuple(validas)
