"""Cotejo de cifras de terceros con nuestros recuentos (plan 4b, fuera de protocolo).

Recuentos en bruto por club y ventana, sin modelo, sin comparables y sin valor p: no es un
contraste. Lo que aquí se fija (ventanas, magnitudes, regla de coincidencia y texto) se fijó
antes de leer ningún dato.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class Ventana:
    """Temporadas de `desde` a `hasta`, por su año de inicio; de la última, hasta `corte`."""

    desde: int
    hasta: int
    corte: date | None = None


VENTANAS: dict[str, Ventana] = {
    "2013_2019_hasta_2020_02_03": Ventana(2013, 2019, date(2020, 2, 3)),
    "2015_2017": Ventana(2015, 2017),
    "2018_2020": Ventana(2018, 2020),
    "2016_2025": Ventana(2016, 2025),
}

# De cada magnitud, la medida del esquema común y de quién es la fila: del club o de su rival.
MAGNITUDES: dict[str, tuple[str, str]] = {
    "expulsiones_propias": ("expulsiones", "equipo"),
    "expulsiones_rival": ("expulsiones", "rival"),
    "penaltis_favor": ("penaltis_favor", "equipo"),
    "penaltis_contra": ("penaltis_favor", "rival"),
}
DE_LIGA = "penaltis_liga"
RACHA = "racha_sin_penalti_en_contra"
APROXIMADOS = frozenset({"video2"})

OBJETIVOS = [
    "objetivo", "tercero", "url", "ventana", "liga", "clave", "etiqueta", "magnitud",
    "cifra", "partidos_esperados", "ya_visto",
]
ENTEROS = ["cifra", "partidos_esperados", "ya_visto"]
CELDA = ["objetivo", "liga", "clave", "magnitud", "ventana"]


class ObjetivoInvalido(Exception):
    """El fichero de cifras de terceros no se puede cotejar tal como está escrito."""


def _entero(valor: str) -> object:
    return pd.NA if valor == "" else int(valor)


def cargar_objetivos(ruta: Path, claves: set[str]) -> pd.DataFrame:
    """Las cifras de terceros, una fila por celda; se detiene si alguna está mal escrita."""
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if list(tabla.columns) != OBJETIVOS:
        raise ObjetivoInvalido(f"las columnas no son {', '.join(OBJETIVOS)}")
    for columna in ENTEROS:
        try:
            tabla[columna] = tabla[columna].map(_entero).astype("Int64")
        except ValueError as error:
            raise ObjetivoInvalido(f"{columna} lleva algo que no es un entero: {error}") from error
    repetidas = tabla[tabla.duplicated(CELDA, keep=False)]
    if not repetidas.empty:
        cuales = repetidas[CELDA].drop_duplicates().values.tolist()
        raise ObjetivoInvalido(f"celdas repetidas: {cuales}")
    fallos = []
    for fila in tabla.itertuples(index=False):
        donde = f"{fila.objetivo}, {fila.etiqueta}, {fila.magnitud}"
        if fila.ventana not in VENTANAS:
            fallos.append(f"{donde}: la ventana {fila.ventana} no existe")
        if fila.magnitud not in (*MAGNITUDES, DE_LIGA, RACHA):
            fallos.append(f"{donde}: la magnitud no existe")
        elif fila.magnitud == DE_LIGA and fila.clave:
            fallos.append(f"{donde}: un total de liga no lleva clave")
        elif fila.magnitud != DE_LIGA and fila.clave not in claves:
            fallos.append(f"{donde}: la clave «{fila.clave}» no está en las equivalencias")
        if pd.isna(fila.cifra) or fila.cifra < 0:
            fallos.append(f"{donde}: falta la cifra o es negativa")
    if fallos:
        raise ObjetivoInvalido("; ".join(fallos))
    return tabla


@dataclass(frozen=True)
class Recuento:
    """Una cifra nuestra con su denominador. Sin cifra si falta el dato de algún partido."""

    cifra: int | None
    partidos: int
    partidos_con_dato: int


class DatoRepetido(Exception):
    """Dos filas del mismo partido, equipo y medida: sumarlas contaría dos veces."""


def _jugados(partidos: pd.DataFrame, liga: str, ventana: Ventana) -> pd.DataFrame:
    """Los partidos jugados de la liga en la ventana, con `fecha` como día."""
    dia = pd.to_datetime(partidos["fecha"]).dt.date
    dentro = (
        (partidos["liga"] == liga)
        & (partidos["estado"] == "jugado")
        & partidos["temporada"].between(ventana.desde, ventana.hasta)
    )
    if ventana.corte is not None:
        dentro &= (partidos["temporada"] < ventana.hasta) | (dia <= ventana.corte)
    return partidos[dentro].assign(fecha=dia[dentro])


def del_club(partidos: pd.DataFrame, liga: str, ventana: Ventana, equipo: str) -> pd.DataFrame:
    """Los partidos jugados del equipo en la ventana, por fecha, cada uno con su rival."""
    jugados = _jugados(partidos, liga, ventana)
    lados = []
    for propio, ajeno in (("local", "visitante"), ("visitante", "local")):
        suyos = jugados[jugados[propio] == equipo]
        comunes = suyos[["id_partido", "temporada", "fecha"]]
        lados.append(comunes.assign(equipo=equipo, rival=suyos[ajeno].to_numpy()))
    todos = pd.concat(lados, ignore_index=True)
    return todos.sort_values(["fecha", "id_partido"], ignore_index=True)


def _valores(recuentos: pd.DataFrame, medida: str, ids: pd.Series) -> pd.Series:
    """El valor de la medida por partido y equipo, en los partidos dados. Sin fila no hay dato."""
    suyas = recuentos[(recuentos["medida"] == medida) & recuentos["id_partido"].isin(ids)]
    suyas = suyas.dropna(subset=["valor"])
    if suyas.duplicated(["id_partido", "equipo"]).any():
        raise DatoRepetido(f"hay filas repetidas de {medida} para un mismo partido y equipo")
    return suyas.set_index(["id_partido", "equipo"])["valor"]


def _de_cada_lado(tabla: pd.DataFrame, uno: str, otro: str) -> tuple[pd.MultiIndex, pd.MultiIndex]:
    return (
        pd.MultiIndex.from_frame(tabla[["id_partido", uno]]),
        pd.MultiIndex.from_frame(tabla[["id_partido", otro]]),
    )


def recuento(
    partidos: pd.DataFrame,
    recuentos: pd.DataFrame,
    liga: str,
    ventana: Ventana,
    equipo: str,
    magnitud: str,
) -> Recuento:
    """La magnitud del club en la ventana. Un partido tiene dato si lo traen sus dos equipos."""
    medida, de_quien = MAGNITUDES[magnitud]
    suyos = del_club(partidos, liga, ventana, equipo)
    valores = _valores(recuentos, medida, suyos["id_partido"])
    propio, ajeno = _de_cada_lado(suyos, "equipo", "rival")
    con_dato = propio.isin(valores.index) & ajeno.isin(valores.index)
    if not con_dato.all():
        return Recuento(None, len(suyos), int(con_dato.sum()))
    filas = propio if de_quien == "equipo" else ajeno
    return Recuento(int(valores.reindex(filas).sum()), len(suyos), len(suyos))


def total_de_liga(
    partidos: pd.DataFrame, recuentos: pd.DataFrame, liga: str, ventana: Ventana
) -> Recuento:
    """Los penaltis señalados en todos los partidos de la liga en la ventana."""
    jugados = _jugados(partidos, liga, ventana)
    valores = _valores(recuentos, "penaltis_favor", jugados["id_partido"])
    local, visitante = _de_cada_lado(jugados, "local", "visitante")
    con_dato = local.isin(valores.index) & visitante.isin(valores.index)
    if not con_dato.all():
        return Recuento(None, len(jugados), int(con_dato.sum()))
    total = valores.reindex(local).sum() + valores.reindex(visitante).sum()
    return Recuento(int(total), len(jugados), len(jugados))


def racha(
    partidos: pd.DataFrame, recuentos: pd.DataFrame, liga: str, ventana: Ventana, equipo: str
) -> Recuento:
    """La racha más larga de partidos seguidos sin penalti en contra que toca la ventana.

    Recorre por fecha todos los partidos del equipo en la liga que traiga `partidos`. Si a alguno
    le falta el dato, no hay cifra. Los partidos del resultado son los de la ventana.
    """
    temporadas = partidos.loc[partidos["liga"] == liga, "temporada"]
    if temporadas.empty:
        return Recuento(0, 0, 0)
    entero = del_club(partidos, liga, Ventana(int(temporadas.min()), int(temporadas.max())), equipo)
    dentro = entero["id_partido"].isin(del_club(partidos, liga, ventana, equipo)["id_partido"])
    dentro = dentro.to_numpy()
    valores = _valores(recuentos, "penaltis_favor", entero["id_partido"])
    propio, ajeno = _de_cada_lado(entero, "equipo", "rival")
    con_dato = propio.isin(valores.index) & ajeno.isin(valores.index)
    en_la_ventana, con_dato_en_la_ventana = int(dentro.sum()), int((dentro & con_dato).sum())
    if not con_dato.all():
        return Recuento(None, en_la_ventana, con_dato_en_la_ventana)
    mejor = actual = 0
    toca = False
    for sin_penalti, suyo in zip(valores.reindex(ajeno).to_numpy() == 0, dentro, strict=True):
        if sin_penalti:
            actual, toca = actual + 1, toca or bool(suyo)
            continue
        mejor = max(mejor, actual) if toca else mejor
        actual, toca = 0, False
    mejor = max(mejor, actual) if toca else mejor
    return Recuento(mejor, en_la_ventana, con_dato_en_la_ventana)


CELDAS = [
    "objetivo", "tercero", "ventana", "liga", "clave", "etiqueta", "magnitud",
    "cifra_tercero", "cifra_nuestra", "diferencia", "partidos", "partidos_con_dato",
    "partidos_esperados", "fuente_nuestra", "categoria", "motivo", "ya_visto",
]
POR_FUENTE = [
    "objetivo", "ventana", "liga", "clave", "magnitud", "fuente", "cifra", "partidos",
    "partidos_con_dato",
]
RESUMEN = [
    "objetivo", "tercero", "celdas", "iguales", "cercanas", "distintas", "sin_veredicto",
    "mayor_diferencia",
]


def categoria(
    cifra_tercero: int,
    nuestra: Recuento,
    partidos_esperados: int | None = None,
    *,
    aproximado: bool = False,
    entra: bool = True,
) -> tuple[str, str]:
    """La categoría de una celda y, si queda sin veredicto, su motivo.

    Con veredicto: `igual`; `distinta` si la menor es al menos un 10 % menor que la mayor, que es
    la regla del cotejo del protocolo; `cercana` en otro caso.
    """
    if not entra:
        return "sin_veredicto", "fuera_de_medida"
    if nuestra.cifra is None:
        return "sin_veredicto", "incompleta"
    if not pd.isna(partidos_esperados) and nuestra.partidos != partidos_esperados:
        return "sin_veredicto", "ventana_distinta"
    if aproximado:
        return "sin_veredicto", "ventana_aproximada"
    menor, mayor = sorted((int(cifra_tercero), nuestra.cifra))
    if menor == mayor:
        return "igual", ""
    return ("distinta" if 10 * menor <= 9 * mayor else "cercana"), ""


@dataclass(frozen=True)
class Tablas:
    """Los partidos y los recuentos de una fuente, o de la capa de los contrastes."""

    partidos: pd.DataFrame
    recuentos: pd.DataFrame


def _medida(magnitud: str) -> str:
    return MAGNITUDES[magnitud][0] if magnitud in MAGNITUDES else "penaltis_favor"


def _nuestro(tablas: Tablas, liga: str, ventana: Ventana, equipo: str, magnitud: str) -> Recuento:
    if magnitud == DE_LIGA:
        return total_de_liga(tablas.partidos, tablas.recuentos, liga, ventana)
    if magnitud == RACHA:
        return racha(tablas.partidos, tablas.recuentos, liga, ventana, equipo)
    return recuento(tablas.partidos, tablas.recuentos, liga, ventana, equipo, magnitud)


def _fuentes(tablas: Tablas, liga: str, ventana: Ventana, equipo: str, magnitud: str) -> str:
    """Las fuentes de las filas de la medida en los partidos de la celda, unidas con `+`."""
    if magnitud == DE_LIGA:
        ids = _jugados(tablas.partidos, liga, ventana)["id_partido"]
    else:
        ids = del_club(tablas.partidos, liga, ventana, equipo)["id_partido"]
    filas = tablas.recuentos
    suyas = filas[(filas["medida"] == _medida(magnitud)) & filas["id_partido"].isin(ids)]
    return "+".join(sorted(suyas["fuente"].unique()))


def _solo(tablas: Tablas, entran: set[tuple[str, int]]) -> Tablas:
    """Las mismas tablas, solo con los partidos de las ligas y temporadas que entran."""
    partidos = tablas.partidos
    pares = pd.MultiIndex.from_frame(partidos[["liga", "temporada"]])
    return Tablas(partidos[pares.isin(list(entran))], tablas.recuentos)


def _resumen(celdas: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for (objetivo, tercero), suyas in celdas.groupby(["objetivo", "tercero"], sort=False):
        cuantas = suyas["categoria"].value_counts()
        con_veredicto = suyas.loc[suyas["categoria"] != "sin_veredicto", "diferencia"]
        mayor = pd.NA if con_veredicto.empty else int(con_veredicto.abs().max())
        filas.append((
            objetivo, tercero, len(suyas), int(cuantas.get("igual", 0)),
            int(cuantas.get("cercana", 0)), int(cuantas.get("distinta", 0)),
            int(cuantas.get("sin_veredicto", 0)), mayor,
        ))
    return pd.DataFrame(filas, columns=RESUMEN).astype({"mayor_diferencia": "Int64"})


def calcular(
    objetivos: pd.DataFrame,
    principal: Tablas,
    equipo_de: Callable[[str], str],
    fuentes: Mapping[str, Tablas],
    entran: Mapping[str, set[tuple[str, int]]],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Las celdas, el mismo recuento con cada fuente y el resumen por objetivo.

    `equipo_de` da el identificador del club en `principal` a partir de su clave; en `fuentes`
    se busca por la clave. `entran` dice, por medida, qué ligas y temporadas entran en ella.
    """
    con_penaltis = _solo(principal, entran["penaltis_favor"])
    celdas, por_fuente = [], []
    for fila in objetivos.itertuples(index=False):
        ventana, medida = VENTANAS[fila.ventana], _medida(fila.magnitud)
        temporadas = range(ventana.desde, ventana.hasta + 1)
        entra = all((fila.liga, temporada) in entran[medida] for temporada in temporadas)
        equipo = equipo_de(fila.clave) if fila.clave else ""
        tablas = con_penaltis if fila.magnitud == RACHA else principal
        nuestra = _nuestro(tablas, fila.liga, ventana, equipo, fila.magnitud)
        clase, motivo = categoria(
            fila.cifra, nuestra, fila.partidos_esperados,
            aproximado=fila.objetivo in APROXIMADOS, entra=entra,
        )
        celdas.append((
            fila.objetivo, fila.tercero, fila.ventana, fila.liga, fila.clave, fila.etiqueta,
            fila.magnitud, fila.cifra, nuestra.cifra,
            None if nuestra.cifra is None else nuestra.cifra - int(fila.cifra),
            nuestra.partidos, nuestra.partidos_con_dato, fila.partidos_esperados,
            _fuentes(tablas, fila.liga, ventana, equipo, fila.magnitud), clase, motivo,
            fila.ya_visto,
        ))
        if fila.magnitud == RACHA:
            continue
        for nombre, suya in fuentes.items():
            con_ella = _nuestro(suya, fila.liga, ventana, fila.clave, fila.magnitud)
            if con_ella.partidos_con_dato:
                por_fuente.append((
                    fila.objetivo, fila.ventana, fila.liga, fila.clave, fila.magnitud, nombre,
                    con_ella.cifra, con_ella.partidos, con_ella.partidos_con_dato,
                ))
    enteros = ["cifra_tercero", "cifra_nuestra", "diferencia", "partidos_esperados", "ya_visto"]
    tabla = pd.DataFrame(celdas, columns=CELDAS).astype(dict.fromkeys(enteros, "Int64"))
    otras = pd.DataFrame(por_fuente, columns=POR_FUENTE).astype({"cifra": "Int64"})
    return tabla, otras, _resumen(tabla)
