"""Tablas hechas a mano para las pruebas del análisis 011. Nada sale de `datos/`.

Tres partidos por liga y temporada, entre tres equipos. El mismo recuento sirve de penaltis a
favor, de expulsiones y de amarillas, y la tabla del modelo se hace con `modelo.saldos`, para que
la anomalía sea la del código congelado.
"""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

from arbitraje import modelo, tabla

# Partido, (año tras el inicio de la temporada, mes, día), local, visitante, recuento del local y
# del visitante, y lo que espera el modelo del local y del visitante.
BASE = (
    ("p1", (0, 9, 1), "X", "Y", 2, 0, 0.6, 0.2),
    ("p2", (1, 2, 3), "Z", "X", 1, 1, 0.3, 0.4),
    ("p3", (1, 2, 4), "Y", "Z", 1, 0, 0.5, 0.5),
)
RECUENTOS = ("penaltis_favor", "expulsiones", "amarillas", "faltas")


def _filas(ligas: tuple[str, ...], temporadas: tuple[int, ...], equipos: dict[str, str]) -> list:
    filas = []
    for liga in ligas:
        for temporada in temporadas:
            for nombre, (mas, mes, dia), local, visitante, *cifras in BASE:
                unico = nombre if (ligas, temporadas) == (("ES1",), (2015,)) else None
                filas.append((
                    unico or f"{liga}-{temporada}-{nombre}", liga, temporada,
                    date(temporada + mas, mes, dia), equipos.get(local, local),
                    equipos.get(visitante, visitante), *cifras,
                ))  # fmt: skip
    return filas


def partidos(
    ligas: tuple[str, ...] = ("ES1",),
    temporadas: tuple[int, ...] = (2015,),
    equipos: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Los partidos, todos jugados, con las columnas de `datos/ciego/partidos.parquet`."""
    filas = [
        (unico, liga, temporada, fecha, local, visitante, 1, 0, "jugado", "A-0", "a_mano")
        for unico, liga, temporada, fecha, local, visitante, *_ in _filas(
            ligas, temporadas, equipos or {}
        )
    ]
    columnas = [
        "id_partido", "liga", "temporada", "fecha", "local", "visitante", "goles_local",
        "goles_visitante", "estado", "arbitro", "fuente",
    ]  # fmt: skip
    return pd.DataFrame(filas, columns=columnas)


def _por_equipo(
    ligas: tuple[str, ...], temporadas: tuple[int, ...], equipos: dict[str, str], factores: dict
) -> pd.DataFrame:
    """Una fila por partido y equipo, con su recuento y lo que espera el modelo."""
    filas = []
    for unico, liga, temporada, fecha, local, visitante, v_l, v_v, e_l, e_v in _filas(
        ligas, temporadas, equipos
    ):
        factor = factores.get(liga, 1)
        filas.append((unico, liga, temporada, fecha, local, visitante, "A-0", v_l * factor, e_l))
        filas.append((unico, liga, temporada, fecha, visitante, local, "A-0", v_v * factor, e_v))
    columnas = [
        "id_partido", "liga", "temporada", "fecha", "equipo", "rival", "arbitro", "valor",
        "esperado",
    ]  # fmt: skip
    return pd.DataFrame(filas, columns=columnas)


def recuentos(
    ligas: tuple[str, ...] = ("ES1",),
    temporadas: tuple[int, ...] = (2015,),
    equipos: dict[str, str] | None = None,
    factores: dict[str, int] | None = None,
) -> pd.DataFrame:
    """Los recuentos, con las columnas de `datos/ciego/recuentos.parquet`."""
    base = _por_equipo(ligas, temporadas, equipos or {}, factores or {})
    trozos = [
        base[["id_partido", "equipo", "valor"]].assign(medida=medida, fuente="a_mano")
        for medida in RECUENTOS
    ]
    columnas = ["id_partido", "equipo", "medida", "valor", "fuente"]
    return pd.concat(trozos, ignore_index=True)[columnas]


def saldos(
    medida: str,
    ligas: tuple[str, ...] = ("ES1",),
    temporadas: tuple[int, ...] = (2015,),
    equipos: dict[str, str] | None = None,
    factores: dict[str, int] | None = None,
) -> pd.DataFrame:
    """La tabla del modelo de una medida, hecha con el código congelado."""
    base = _por_equipo(ligas, temporadas, equipos or {}, factores or {})
    esperados = np.asarray(base["esperado"], dtype=float)
    return modelo.saldos(base.drop(columns="esperado"), esperados, tabla.MEDIDAS[medida], 0.0)


CELDAS = [
    "tipo", "liga", "club", "medida", "ventana", "temporadas", "desde", "hasta", "partidos",
    "comparables", "clubes", "banda", "efecto", "ic_bajo", "ic_alto", "estadistico", "p",
    "p_clubes", "icc", "por_clubes", "p_decide", "m", "p_corregida", "puesto", "minimo",
    "podia_destacar", "veredicto", "motivo", "ya_visto", "fecha", "commit", "publicado",
]  # fmt: skip


def celda(
    club: str, liga: str, medida: str, desde: int, hasta: int, p_decide: float | None,
    efecto: float, **otros: object,
) -> dict:  # fmt: skip
    """Una fila de `barrido/009-barrido/celdas.csv`; `m` y la p corregida las pone `celdas`."""
    fila = {
        "tipo": "exploratorio", "liga": liga, "club": club, "medida": medida,
        "ventana": hasta - desde + 1, "temporadas": f"{desde}–{hasta}", "desde": desde,
        "hasta": hasta, "partidos": 2, "comparables": 104, "clubes": 17, "banda": 0.5,
        "efecto": efecto, "ic_bajo": efecto - 0.1, "ic_alto": efecto + 0.1, "estadistico": 2.5,
        "p": p_decide, "p_clubes": 0.5, "icc": 0.01, "por_clubes": False, "p_decide": p_decide,
        "m": None, "p_corregida": None, "puesto": 1, "minimo": 0.0001, "podia_destacar": True,
        "veredicto": "no se destaca", "motivo": None, "ya_visto": None, "fecha": "2026-12-18",
        "commit": "abc1234", "publicado": "no",
    }  # fmt: skip
    return {**fila, **otros}


def celdas(filas: list[dict]) -> pd.DataFrame:
    """La tabla de celdas, con `m` y la p corregida de toda la rejilla como las pone el barrido."""
    from arbitraje import correccion

    tabla_ = pd.DataFrame(filas, columns=CELDAS)
    valores = [None if pd.isna(valor) else float(valor) for valor in tabla_["p_decide"]]
    tabla_["m"] = sum(valor is not None for valor in valores)
    tabla_["p_corregida"] = correccion.benjamini_hochberg(valores)
    return tabla_


CONTRASTES = [
    "id", "tipo", "medida", "periodo", "partidos", "comparables", "clubes", "banda", "efecto",
    "estadistico", "optimista", "p_decide", "p_corregida", "puesto", "veredicto",
]  # fmt: skip


def contraste(identificador: str, partidos: int, efecto: float, **otros: object) -> dict:
    """Una fila de `analisis/006-contrastes/resultados.csv`, que se lee como texto."""
    fila = {
        "id": identificador, "tipo": "confirmatorio", "medida": identificador.split("-")[1],
        "periodo": "2015/16–2015/16",
        "partidos": partidos, "comparables": 110, "clubes": 18, "banda": 0.5, "efecto": efecto,
        "estadistico": 1.75, "optimista": False, "p_decide": 0.0698, "p_corregida": 0.3492,
        "puesto": 2, "veredicto": "no se rechaza",
    }  # fmt: skip
    return {clave: str(valor) for clave, valor in {**fila, **otros}.items()}


def contrastes(filas: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(filas, columns=CONTRASTES)


CABECERA_DE_RESULTADOS = (
    "| id | fecha | tipo | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p "
    "| p corregida | puesto entre placebos | detectable al 80 % | veredicto | commit | publicado |"
)


def _con_coma(valor: str, signo: bool) -> str:
    return f"{float(valor):{'+' if signo else ''}.4f}".replace(".", ",")


def resultados_md(tabla_: pd.DataFrame) -> str:
    """Un `RESULTADOS.md` de prueba con la forma del publicado, una fila por contraste."""
    lineas = ["# Resultados", "", CABECERA_DE_RESULTADOS, "|---|" + "---|" * 16]
    for fila in tabla_.to_dict("records"):
        total = int(fila["clubes"]) + 1
        celdas = [
            fila["id"], "2026-12-11", fila["tipo"], fila["id"][0], fila["medida"], fila["periodo"],
            f"{fila['partidos']} partidos",
            f"{fila['comparables']} club-temporadas de {fila['clubes']} clubes; banda 0,5",
            _con_coma(fila["efecto"], True), "−", "0,5000", _con_coma(fila["p_corregida"], False),
            f"{fila['puesto']} de {total}", "−", fila["veredicto"], "abc1234", "no",
        ]  # fmt: skip
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas) + "\n"
