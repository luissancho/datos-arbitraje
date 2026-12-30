"""Tablas hechas a mano para las pruebas del análisis 011. Nada sale de `datos/`.

Tres partidos por liga y temporada, entre tres equipos. El mismo recuento sirve de penaltis a
favor, de expulsiones y de amarillas, y la tabla del modelo se hace con `modelo.saldos`, para que
la anomalía sea la del código congelado.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import escalera
import numpy as np
import pandas as pd

from arbitraje import correccion, desvelado, modelo, tabla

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
    # Las faltas, siete veces el recuento: quien las tome por las amarillas no saca lo mismo.
    trozos = [
        base[["id_partido", "equipo"]].assign(
            valor=base["valor"] * (7 if medida == "faltas" else 1), medida=medida, fuente="a_mano"
        )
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


BARCELONA, LIGA = desvelado.NOMBRE_DEL_CLUB, "ES1"


def filas_de_familias(**de_la_suya: object) -> list[dict]:
    """Las doce celdas del plan; las once con valor p forman la rejilla."""
    suyas = [
        ("penaltis", 2013, 2015, 0.20, 0.1), ("penaltis", 2014, 2016, 0.01, 0.1),
        ("penaltis", 2015, 2017, 0.004, 0.1), ("penaltis", 2018, 2020, 0.50, -0.1),
        ("penaltis", 2016, 2018, 0.30, 0.1), ("penaltis", 2015, 2015, 0.03, 0.1),
        ("expulsiones", 2015, 2017, 0.30, 0.1), ("faltas", 2015, 2017, None, 0.1),
    ]  # fmt: skip
    filas = [celda(BARCELONA, LIGA, *una) for una in suyas]
    filas[2] = {**filas[2], **de_la_suya}
    return [
        *filas,
        celda("Otro", LIGA, "penaltis", 2015, 2017, 0.002, -0.1),
        celda("Otro", LIGA, "penaltis", 2014, 2016, 0.60, 0.1),
        celda("Tercero", "EN1", "penaltis", 2015, 2017, 0.90, 0.1),
        celda("Tercero", "EN1", "faltas", 2015, 2015, 0.40, 0.1),
    ]


README = (
    "# 011\n\nLo fijado.\n\n## Resultado\n\n<!-- escalera:inicio -->\n<!-- escalera:fin -->\n\n"
    "Después.\n"
)
# Lo que cambia en la celda de cada hecho que es una celda, para que el texto diga sus avisos.
DE_LAS_CELDAS = {
    (2015, 2017): {"ya_visto": "1, 18"},
    (2018, 2020): {"por_clubes": True, "minimo": 1 / 18, "podia_destacar": False, "ya_visto": "18"},
}


def raiz_de_prueba(base: Path, sal: str) -> tuple[Path, Path]:
    """Una raíz de mentira con todo lo que lee la ejecución, y la carpeta del análisis.

    Los tres partidos de `BASE` en cada temporada de 2005 a 2025, con X como el club contrastado.
    Las tablas publicadas llevan los partidos, el efecto y las cifras en bruto que salen de ellos,
    y la rejilla lleva además 40 celdas de relleno de otra liga, para que no quede por debajo de
    0,05. Los hechos son los siete de verdad.
    """
    raiz, carpeta = base / "raiz", base / "011"
    codigo, clave = desvelado.codigo_del_club(sal), desvelado.CLUB_CONTRASTADO
    de_siempre = ((LIGA,), tuple(range(2005, 2026)), {"X": codigo})
    los_partidos, los_recuentos = partidos(*de_siempre), recuentos(*de_siempre)
    del_modelo = {medida: saldos(medida, *de_siempre) for medida in escalera.MEDIDAS}
    con_tiros = {
        medida: saldos(medida, *de_siempre, {LIGA: 2}) for medida in ("penaltis", "expulsiones")
    }
    hechos = escalera.cargar_hechos(Path(__file__).with_name("hechos.csv"))
    suyos = {
        hecho.hecho: escalera.peldanos(
            hecho, los_partidos, los_recuentos, del_modelo[hecho.medida], codigo
        )
        for hecho in hechos
    }

    de_celda = {
        (hecho.ventana.desde, hecho.ventana.hasta): suyos[hecho.hecho]
        for hecho in hechos
        if hecho.referencia == "celda"
    }
    filas = []
    for fila in filas_de_familias():
        ventana = (fila["desde"], fila["hasta"])
        if (fila["club"], fila["medida"]) == (BARCELONA, "penaltis") and ventana in de_celda:
            suyo = de_celda[ventana]
            fila = {
                **fila, "partidos": suyo["partidos"], "efecto": suyo["efecto"],
                **DE_LAS_CELDAS[ventana],
            }  # fmt: skip
        filas.append(fila)
    for numero in range(40):
        temporada = 2005 + numero % 20
        filas.append(celda(f"Relleno {numero}", "IT1", "faltas", temporada, temporada, 0.9, 0.1))

    a, b = "2005/06–2017/18", "2018/19–2025/26"
    de_contraste = {hecho.contraste: suyos[hecho.hecho] for hecho in hechos if hecho.contraste}

    def del_hecho(identificador: str, **otros: object) -> dict:
        suyo = de_contraste[identificador]
        return contraste(identificador, suyo["partidos"], suyo["efecto"], **otros)

    secundario = {"tipo": "secundario", "periodo": a, "clubes": 17, "optimista": True}
    resultados = contrastes([
        contraste("A-penaltis-principal", 24, 0.02, periodo="2006/07–2017/18", clubes=17),
        del_hecho("A-expulsiones-principal", periodo=a),
        contraste("B-penaltis-principal", 16, -0.02, periodo=b),
        contraste("B-expulsiones-principal", 16, 0.02, periodo=b),
        del_hecho("A-amarillas_por_falta-principal", **secundario),
        contraste("A-expulsiones-sin_publico", 26, 0.04, tipo="robustez", periodo=a),
    ])  # fmt: skip

    del_007, del_010 = [], []
    for hecho in hechos:
        suyo = suyos[hecho.hecho]
        de_la_ventana = suyo["partidos_de_la_ventana"]
        if hecho.cotejo == "010":
            fila = (hecho.clave_del_cotejo, clave, suyo["favor"], suyo["contra"], de_la_ventana)
            del_010.append(fila)
            continue
        for magnitud, lado in zip(escalera.DEL_007[hecho.medida], ("favor", "contra"), strict=True):
            del_007.append((hecho.clave_del_cotejo, clave, magnitud, suyo[lado], de_la_ventana))
    # Los cotejos de verdad traen más clubes: otro, con otras cifras y otros partidos.
    del_007 += [(objetivo, "ES-otro", magnitud, 99, 5) for objetivo, _, magnitud, *_ in del_007]
    del_010 += [(medida, "ES-otro", 99, 99, 5) for medida, *_ in del_010]

    tablas = {
        "datos/ciego/partidos.parquet": los_partidos,
        "datos/ciego/recuentos.parquet": los_recuentos,
        **{
            f"datos/modelo/saldos_liga_{medida}_principal.parquet": una
            for medida, una in del_modelo.items()
        },
        **{
            f"datos/modelo/saldos_liga_{medida}_principal_con_tiros.parquet": una
            for medida, una in con_tiros.items()
        },
        "barrido/009-barrido/celdas.csv": celdas(filas),
        "analisis/006-contrastes/resultados.csv": resultados.assign(publicado="no"),
        "fuera-de-protocolo/007-cotejo-de-terceros/celdas.csv": pd.DataFrame(
            del_007, columns=["objetivo", "clave", "magnitud", "cifra_nuestra", "partidos"]
        ),
        "fuera-de-protocolo/010-cotejo-real-madrid-tv/celdas.csv": pd.DataFrame(
            del_010, columns=["medida", "clave", "del_rival", "propias", "partidos"]
        ),
    }
    for relativa, una in tablas.items():
        (raiz / relativa).parent.mkdir(parents=True, exist_ok=True)
        if relativa.endswith(".parquet"):
            una.to_parquet(raiz / relativa, index=False)
        else:
            una.to_csv(raiz / relativa, index=False, lineterminator="\n")
    (raiz / "RESULTADOS.md").write_text(resultados_md(resultados), encoding="utf-8")
    carpeta.mkdir(parents=True)
    (carpeta / "README.md").write_text(README, encoding="utf-8")
    de_verdad = Path(__file__).with_name("hechos.csv").read_bytes()
    (carpeta / "hechos.csv").write_bytes(de_verdad)
    return raiz, carpeta
