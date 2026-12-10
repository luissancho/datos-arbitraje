"""Esquema común de las tablas de partidos y de recuentos.

Toda fuente se normaliza a estas dos tablas. `partidos` tiene una fila por
partido; `recuentos` tiene una fila por partido, equipo y medida, en formato
largo. Un dato ausente no tiene fila: un cero es una fila con valor 0.
"""

from __future__ import annotations

import pandas as pd

LIGAS: dict[str, str] = {
    "ES1": "La Liga",
    "EN1": "Premier League",
    "DE1": "Bundesliga",
    "IT1": "Serie A",
    "FR1": "Ligue 1",
}

# Todas son del equipo: penaltis señalados a su favor, expulsiones propias,
# amarillas propias, faltas cometidas, tiros propios.
MEDIDAS: tuple[str, ...] = (
    "penaltis_favor",
    "expulsiones",
    "amarillas",
    "faltas",
    "tiros",
    "tiros_puerta",
)

# No son medidas del protocolo: solo sirven para cotejar dos fuentes partido a partido.
MEDIDAS_DE_COTEJO: tuple[str, ...] = ("goles_penalti",)

ESTADOS: tuple[str, ...] = ("jugado", "suspendido", "despachos")

# Una temporada es el año en que empieza: 2005 es la 2005/06.
TEMPORADA_MIN_ELO = 1993
TEMPORADA_MIN = 2000
TEMPORADA_MAX = 2025

COLUMNAS_PARTIDOS: tuple[str, ...] = (
    "id_partido",
    "liga",
    "temporada",
    "fecha",
    "local",
    "visitante",
    "goles_local",
    "goles_visitante",
    "estado",
    "arbitro",
    "fuente",
)
COLUMNAS_RECUENTOS: tuple[str, ...] = ("id_partido", "equipo", "medida", "valor", "fuente")

# Competiciones del control europeo (sección 14 del protocolo). Sus partidos llevan, además de las
# columnas comunes, la fase y si el campo es neutral.
COMPETICIONES_EUROPEAS: dict[str, str] = {
    "UCL": "Liga de Campeones",
    "UEL": "Liga Europa",
    "UECL": "Liga Conferencia",
}
FASES_EUROPEAS: tuple[str, ...] = ("grupos", "eliminatorias")
COLUMNAS_PARTIDOS_EUROPA: tuple[str, ...] = (*COLUMNAS_PARTIDOS, "fase", "neutral")

# Temporadas que se sabe que no se completaron (docs/hechos-verificados.md, sección 5).
TEMPORADAS_INCOMPLETAS: frozenset[tuple[str, int]] = frozenset({("FR1", 2019)})


class EsquemaInvalido(Exception):
    """La tabla no cumple el esquema común."""


def id_partido(liga: str, temporada: int, local: str, visitante: str) -> str:
    """Identificador de un partido de liga.

    No lleva fecha: a doble vuelta cada pareja juega una vez en cada campo, y
    así dos fuentes que discrepen en la fecha siguen casando.
    """
    return f"{liga}-{temporada}-{local}-{visitante}"


def id_partido_europeo(competicion: str, temporada: int, fase: str, local: str, visitante: str) -> str:
    """Identificador de un partido europeo.

    Lleva la fase: dos equipos pueden cruzarse en la fase de grupos y otra vez en las
    eliminatorias, con el mismo local.
    """
    return f"{competicion}-{temporada}-{fase}-{local}-{visitante}"


def equipos_esperados(liga: str, temporada: int) -> int | None:
    """Equipos de la liga esa temporada, según docs/hechos-verificados.md, sección 5.

    Devuelve None antes de 2000/01, donde no hay cifra documentada.
    """
    if liga not in LIGAS:
        raise EsquemaInvalido(f"liga desconocida: {liga}")
    if temporada < TEMPORADA_MIN:
        return None
    if liga == "DE1":
        return 18
    if liga == "IT1":
        return 18 if temporada <= 2003 else 20
    if liga == "FR1":
        return 20 if 2002 <= temporada <= 2022 else 18
    return 20


def _exigir_columnas(df: pd.DataFrame, columnas: tuple[str, ...]) -> None:
    if list(df.columns) != list(columnas):
        raise EsquemaInvalido(f"columnas {list(df.columns)}; se esperaban {list(columnas)}")


def validar_partidos(df: pd.DataFrame, *, europa: bool = False) -> None:
    """Lanza EsquemaInvalido si la tabla de partidos no cumple el esquema.

    Con `europa`, el de las competiciones europeas: sus columnas y sus competiciones.
    """
    _exigir_columnas(df, COLUMNAS_PARTIDOS_EUROPA if europa else COLUMNAS_PARTIDOS)
    ligas = set(df["liga"]) - set(COMPETICIONES_EUROPEAS if europa else LIGAS)
    if ligas:
        raise EsquemaInvalido(f"ligas desconocidas: {sorted(ligas)}")
    if europa:
        fases = set(df["fase"]) - set(FASES_EUROPEAS)
        if fases:
            raise EsquemaInvalido(f"fases desconocidas: {sorted(map(str, fases))}")
        if not df["neutral"].isin([True, False]).all():
            raise EsquemaInvalido("neutral debe ser cierto o falso")
    estados = set(df["estado"]) - set(ESTADOS)
    if estados:
        raise EsquemaInvalido(f"estados desconocidos: {sorted(estados)}")
    if df["id_partido"].duplicated().any():
        raise EsquemaInvalido(f"{int(df['id_partido'].duplicated().sum())} partidos repetidos")
    if (df["local"] == df["visitante"]).any():
        raise EsquemaInvalido("hay partidos de un equipo contra sí mismo")
    for columna in ("id_partido", "liga", "temporada", "fecha", "local", "visitante", "fuente"):
        if df[columna].isna().any():
            raise EsquemaInvalido(f"hay valores vacíos en {columna}")


def validar_recuentos(df: pd.DataFrame) -> None:
    """Lanza EsquemaInvalido si la tabla de recuentos no cumple el esquema."""
    _exigir_columnas(df, COLUMNAS_RECUENTOS)
    medidas = set(df["medida"]) - set(MEDIDAS) - set(MEDIDAS_DE_COTEJO)
    if medidas:
        raise EsquemaInvalido(f"medidas desconocidas: {sorted(medidas)}")
    if df["valor"].isna().any():
        raise EsquemaInvalido("hay valores nulos: un dato ausente no lleva fila")
    valores = pd.to_numeric(df["valor"], errors="coerce")
    if valores.isna().any() or (valores < 0).any() or (valores % 1 != 0).any():
        raise EsquemaInvalido("los valores deben ser enteros no negativos")
    if df.duplicated(["id_partido", "equipo", "medida", "fuente"]).any():
        raise EsquemaInvalido("hay recuentos repetidos")


def comprobar_calendario(partidos: pd.DataFrame) -> pd.DataFrame:
    """Por liga y temporada: equipos, partidos, partidos esperados y si cuadra.

    El número esperado es n·(n−1). Desde 2000/01, n es el documentado; antes,
    el de los propios datos. La tabla no lleva ningún nombre de equipo.
    """
    filas = []
    for (liga, temporada), grupo in partidos.groupby(["liga", "temporada"], sort=True):
        equipos = len(set(grupo["local"]) | set(grupo["visitante"]))
        documentados = equipos_esperados(liga, int(temporada))
        n = documentados if documentados is not None else equipos
        esperados = n * (n - 1)
        filas.append(
            {
                "liga": liga,
                "temporada": int(temporada),
                "equipos": equipos,
                "partidos": len(grupo),
                "esperados": esperados,
                "completo": equipos == n and len(grupo) == esperados,
            }
        )
    return pd.DataFrame(
        filas, columns=["liga", "temporada", "equipos", "partidos", "esperados", "completo"]
    )
