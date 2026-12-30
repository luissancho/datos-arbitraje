"""De la cifra al contraste (análisis 011, fuera de protocolo 3 y exploratorio).

Qué le pasa a una cifra en bruto del club contrastado cuando pasa por cada paso del método: lo que
hubo, la media de la liga, lo que espera el modelo congelado y lo que ya está publicado de sus
comparables. Son sumas sobre los partidos de cada cifra: no se ajusta ningún modelo, no se saca
ningún conjunto de comparables y no se calcula el valor p de ningún contraste. Lo que aquí se fija
(hechos, lados, medias y comprobaciones) se fijó antes de leer ningún dato.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import tabla

_DEL_007 = str(Path(__file__).resolve().parents[1] / "007-cotejo-de-terceros")
if _DEL_007 not in sys.path:
    sys.path.insert(0, _DEL_007)
import terceros

REFERENCIAS = ("celda", "contraste", "ninguna")
MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")
# Donde el modelo está calibrado también por lado (README del análisis 004).
POR_LADO = ("penaltis",)
COTEJOS = ("007", "010")
LIGA = "ES1"
TOLERANCIA = 1e-6
_CONTRARIO = {"local": "visitante", "visitante": "local"}
HECHOS = [
    "hecho", "tercero", "descripcion", "medida", "desde", "hasta", "corte", "referencia",
    "contraste", "cotejo", "clave_del_cotejo",
]  # fmt: skip


class HechoInvalido(Exception):
    """El fichero de hechos no se puede calcular tal como está escrito."""


@dataclass(frozen=True)
class Hecho:
    """Una cifra de un tercero: su medida, su ventana y con qué publicado se compara."""

    hecho: str
    tercero: str
    descripcion: str
    medida: str
    ventana: terceros.Ventana
    referencia: str
    contraste: str | None
    cotejo: str
    clave_del_cotejo: str


def _ventana(fila: object) -> terceros.Ventana:
    try:
        desde, hasta = int(fila.desde), int(fila.hasta)
        corte = date.fromisoformat(fila.corte) if fila.corte else None
    except ValueError as error:
        raise HechoInvalido(f"{fila.hecho}: {error}") from error
    if hasta < desde:
        raise HechoInvalido(f"{fila.hecho}: la ventana acaba antes de empezar")
    if corte is not None and corte.year not in (hasta, hasta + 1):
        raise HechoInvalido(f"{fila.hecho}: el corte no cae en la última temporada")
    return terceros.Ventana(desde, hasta, corte)


def cargar_hechos(ruta: Path) -> list[Hecho]:
    """Los hechos, en su orden; se detiene si alguno está mal escrito."""
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if list(tabla.columns) != HECHOS:
        raise HechoInvalido(f"las columnas no son {', '.join(HECHOS)}")
    hechos = []
    for fila in tabla.itertuples(index=False):
        if not all((fila.hecho, fila.tercero, fila.descripcion, fila.clave_del_cotejo)):
            raise HechoInvalido(f"{fila.hecho or 'una fila'}: le falta un campo")
        if fila.medida not in MEDIDAS:
            raise HechoInvalido(f"{fila.hecho}: la medida «{fila.medida}» no es del análisis")
        if fila.referencia not in REFERENCIAS:
            raise HechoInvalido(f"{fila.hecho}: la referencia «{fila.referencia}» no existe")
        if (fila.referencia == "contraste") != bool(fila.contraste):
            raise HechoInvalido(f"{fila.hecho}: lleva contraste solo si esa es su referencia")
        if fila.cotejo not in COTEJOS:
            raise HechoInvalido(f"{fila.hecho}: el cotejo «{fila.cotejo}» no existe")
        if fila.corte and fila.referencia != "ninguna":
            raise HechoInvalido(f"{fila.hecho}: una ventana con corte no tiene referencia")
        comunes = (fila.hecho, fila.tercero, fila.descripcion, fila.medida, _ventana(fila))
        contraste = fila.contraste or None
        hechos.append(
            Hecho(*comunes, fila.referencia, contraste, fila.cotejo, fila.clave_del_cotejo)
        )
    nombres = [hecho.hecho for hecho in hechos]
    if len(set(nombres)) != len(nombres):
        raise HechoInvalido("hay hechos repetidos")
    return hechos


class NoCuadra(Exception):
    """Algo que tenía que coincidir con lo ya calculado o publicado no coincide."""


def lados(medida: str) -> tuple[str, str]:
    """De quién es el recuento que favorece al club y de quién el que lo perjudica."""
    saldo = tabla.MEDIDAS[medida].saldo
    if saldo == "propio_menos_rival":
        return ("propio", "rival")
    if saldo == "rival_menos_propio":
        return ("rival", "propio")
    raise ValueError(f"{medida} no tiene saldo")


def _campo(partidos: pd.DataFrame, ids: pd.Series, equipos: pd.Series) -> np.ndarray:
    """Si cada equipo juega en casa o fuera, según la tabla de partidos."""
    if partidos["id_partido"].duplicated().any():
        raise terceros.PartidoRepetido("hay partidos repetidos en la tabla de partidos")
    por_id = partidos.set_index("id_partido")
    en_casa = ids.map(por_id["local"]).to_numpy() == equipos.to_numpy()
    fuera = ids.map(por_id["visitante"]).to_numpy() == equipos.to_numpy()
    if not (en_casa ^ fuera).all():
        raise NoCuadra("un equipo no es ni el local ni el visitante de su partido")
    return np.where(en_casa, "local", "visitante")


def filas_del_hecho(
    hecho: Hecho, partidos: pd.DataFrame, saldos: pd.DataFrame, equipo: str
) -> pd.DataFrame:
    """Las filas del equipo en la tabla del modelo, en los partidos de la ventana, con su campo.

    Lleva en `attrs["partidos_de_la_ventana"]` los partidos jugados de la ventana, tengan o no fila
    en la tabla del modelo.
    """
    suyos = terceros.del_club(partidos, LIGA, hecho.ventana, equipo)
    columnas = ["id_partido", "rival", "anomalia", "esperado_propio", "esperado_rival"]
    del_modelo = saldos.loc[saldos["equipo"] == equipo, columnas]
    del_modelo = del_modelo[del_modelo["id_partido"].isin(suyos["id_partido"])]
    if del_modelo["id_partido"].duplicated().any():
        raise NoCuadra(f"{hecho.hecho}: el modelo trae dos filas de un mismo partido y equipo")
    del_modelo = del_modelo.rename(columns={"rival": "rival_del_modelo"})
    filas = suyos.merge(del_modelo, on="id_partido", how="inner")
    if (filas["rival"] != filas["rival_del_modelo"]).any():
        raise NoCuadra(f"{hecho.hecho}: el rival del modelo no es el del partido")
    filas = filas.drop(columns="rival_del_modelo")
    del_modelo = filas[["anomalia", "esperado_propio", "esperado_rival"]].to_numpy(dtype=float)
    if not np.isfinite(del_modelo).all():
        raise NoCuadra(f"{hecho.hecho}: el modelo trae un valor que no es un número")
    filas = filas.assign(campo=_campo(partidos, filas["id_partido"], filas["equipo"]))
    filas.attrs["partidos_de_la_ventana"] = len(suyos)
    return filas


def medias(
    partidos: pd.DataFrame, recuentos: pd.DataFrame, saldos: pd.DataFrame, medida: str
) -> pd.Series:
    """La media del recuento por liga, temporada y campo, entre las filas de la tabla del modelo."""
    filas = saldos[["id_partido", "liga", "temporada", "equipo"]]
    if filas.duplicated(["id_partido", "equipo"]).any():
        raise NoCuadra("el modelo trae dos filas de un mismo partido y equipo")
    valores = terceros._valores(recuentos, tabla.MEDIDAS[medida].recuento, filas["id_partido"])
    indice = pd.MultiIndex.from_frame(filas[["id_partido", "equipo"]])
    if not indice.isin(valores.index).all():
        raise NoCuadra("a una fila del modelo le falta su recuento")
    con_valor = filas.assign(
        valor=valores.reindex(indice).to_numpy(dtype=float),
        campo=_campo(partidos, filas["id_partido"], filas["equipo"]),
    )
    return con_valor.groupby(["liga", "temporada", "campo"])["valor"].mean()


def _entero(valor: float, de_que: str) -> int:
    if float(valor) != int(valor):
        raise NoCuadra(f"{de_que}: un recuento no es entero")
    return int(valor)


def peldanos(
    hecho: Hecho,
    partidos: pd.DataFrame,
    recuentos: pd.DataFrame,
    saldos: pd.DataFrame,
    equipo: str,
) -> dict[str, object]:
    """Lo que hubo, la media de la liga y lo que espera el modelo, en los partidos del hecho.

    Se detiene si falta un recuento o si el saldo menos lo que espera el modelo no es la suma de
    las anomalías que guardó el modelo.
    """
    filas = filas_del_hecho(hecho, partidos, saldos, equipo)
    de_la_ventana = filas.attrs["partidos_de_la_ventana"]
    if filas.empty:
        raise NoCuadra(f"{hecho.hecho}: ningún partido de la ventana tiene fila del modelo")
    recuento = tabla.MEDIDAS[hecho.medida].recuento
    valores = terceros._valores(recuentos, recuento, filas["id_partido"])
    propio, ajeno = terceros._de_cada_lado(filas, "equipo", "rival")
    if not (propio.isin(valores.index) & ajeno.isin(valores.index)).all():
        raise NoCuadra(f"{hecho.hecho}: a un partido le falta el recuento de un lado")
    por_campo = medias(partidos, recuentos, saldos, hecho.medida)

    def media(campos: pd.Series) -> float:
        claves = pd.MultiIndex.from_arrays([[LIGA] * len(filas), filas["temporada"], campos])
        suyas = por_campo.reindex(claves)
        if suyas.isna().any():
            raise NoCuadra(f"{hecho.hecho}: falta la media de una liga, temporada y campo")
        return float(suyas.sum())

    observado = {"propio": valores.reindex(propio).sum(), "rival": valores.reindex(ajeno).sum()}
    esperado = {"propio": filas["esperado_propio"].sum(), "rival": filas["esperado_rival"].sum()}
    medio = {"propio": media(filas["campo"]), "rival": media(filas["campo"].map(_CONTRARIO))}
    a_favor, en_contra = lados(hecho.medida)
    favor = _entero(observado[a_favor], hecho.hecho)
    contra = _entero(observado[en_contra], hecho.hecho)
    saldo_esperado = float(esperado[a_favor] - esperado[en_contra])
    anomalia = float(filas["anomalia"].sum())
    if not abs((favor - contra) - saldo_esperado - anomalia) <= TOLERANCIA:
        raise NoCuadra(f"{hecho.hecho}: el saldo menos lo esperado no es la anomalía del modelo")
    por_lado = hecho.medida in POR_LADO
    return {
        "partidos_de_la_ventana": de_la_ventana,
        "partidos": len(filas),
        "favor": favor,
        "contra": contra,
        "saldo": favor - contra,
        "favor_media": medio[a_favor],
        "contra_media": medio[en_contra],
        "saldo_media": medio[a_favor] - medio[en_contra],
        "favor_esperado": float(esperado[a_favor]) if por_lado else None,
        "contra_esperado": float(esperado[en_contra]) if por_lado else None,
        "saldo_esperado": saldo_esperado,
        "anomalia": anomalia,
        "efecto": anomalia / len(filas),
    }


@dataclass(frozen=True)
class Tablas:
    """Todo lo que lee el cálculo: la capa ciega, el modelo congelado y las tablas publicadas."""

    partidos: pd.DataFrame
    recuentos: pd.DataFrame
    saldos: Mapping[str, pd.DataFrame]  # por medida, la tabla principal del modelo
    con_tiros: Mapping[str, pd.DataFrame]  # por medida, la variante con tiros; puede faltar
    celdas: pd.DataFrame  # barrido/009-barrido/celdas.csv
    resultados: pd.DataFrame  # analisis/006-contrastes/resultados.csv, leída como texto
    del_007: pd.DataFrame  # celdas.csv del cotejo de terceros
    del_010: pd.DataFrame  # celdas.csv del cotejo con el vídeo de Real Madrid TV


# Lo que se copia de la tabla publicada: de la celda del barrido o de la fila del contraste.
COPIADAS = (
    "comparables", "clubes", "banda", "puesto", "estadistico", "p_decide", "por_clubes", "minimo",
    "podia_destacar", "m", "p_corregida", "veredicto", "ya_visto",
)  # fmt: skip
ESCALERA = [
    "hecho", "tercero", "medida", "desde", "hasta", "corte", "partidos_de_la_ventana",
    "partidos_del_cotejo", "partidos", "favor", "contra", "saldo", "favor_media", "contra_media",
    "saldo_media", "favor_esperado", "contra_esperado", "saldo_esperado", "anomalia", "efecto",
    "partidos_con_tiros", "efecto_con_tiros", "referencia", "contraste", *COPIADAS,
]  # fmt: skip
ENTERAS = ["partidos_con_tiros", "comparables", "clubes", "puesto", "m"]
# Del 007, la magnitud que favorece al club y la que lo perjudica, por medida.
DEL_007 = {
    "penaltis": ("penaltis_favor", "penaltis_contra"),
    "expulsiones": ("expulsiones_rival", "expulsiones_propias"),
}
# Del 010, lo mismo por columnas: sus dos medidas son saldos de lo del rival menos lo propio.
DEL_010 = {"expulsiones": ("del_rival", "propias"), "amarillas_por_falta": ("del_rival", "propias")}


def con_tiros(
    hecho: Hecho, partidos: pd.DataFrame, saldos_con_tiros: pd.DataFrame, equipo: str
) -> dict[str, object]:
    """El efecto con los tiros en el modelo, en los partidos del hecho que tenga esa variante."""
    filas = filas_del_hecho(hecho, partidos, saldos_con_tiros, equipo)
    if filas.empty:
        return {"partidos_con_tiros": 0, "efecto_con_tiros": None}
    efecto = float(filas["anomalia"].sum()) / len(filas)
    return {"partidos_con_tiros": len(filas), "efecto_con_tiros": efecto}


def _la_unica(filas: pd.DataFrame, de_que: str) -> pd.Series:
    if len(filas) != 1:
        raise NoCuadra(f"{de_que}: hay {len(filas)} filas y tenía que haber una")
    return filas.iloc[0]


def de_la_celda(hecho: Hecho, celdas: pd.DataFrame, club: str, liga: str) -> pd.Series:
    """La fila del barrido del club, la medida, la longitud y las temporadas del hecho."""
    ventana = hecho.ventana
    suyas = celdas[
        (celdas["club"] == club)
        & (celdas["liga"] == liga)
        & (celdas["medida"] == hecho.medida)
        & (celdas["ventana"] == ventana.hasta - ventana.desde + 1)
        & (celdas["desde"] == ventana.desde)
        & (celdas["hasta"] == ventana.hasta)
    ]
    return _la_unica(suyas, f"{hecho.hecho}, celda del barrido")


def del_contraste(hecho: Hecho, resultados: pd.DataFrame) -> pd.Series:
    """La fila de la tabla de resultados del contraste del hecho."""
    suyas = resultados[resultados["id"] == hecho.contraste]
    return _la_unica(suyas, f"{hecho.hecho}, contraste {hecho.contraste}")


def _cifra(filas: pd.DataFrame, columna: str, de_que: str) -> int:
    fila = _la_unica(filas, de_que)
    if pd.isna(fila[columna]):
        raise NoCuadra(f"{de_que}: el cotejo no trae {columna}")
    return _entero(fila[columna], de_que)


def del_cotejo(hecho: Hecho, tablas: Tablas, clave: str) -> dict[str, int]:
    """Lo que el cotejo ya publicado contó de cada lado, y en cuántos partidos."""
    de_que = f"{hecho.hecho}, cotejo {hecho.cotejo}"
    if hecho.cotejo == "010":
        if hecho.medida not in DEL_010:
            raise NoCuadra(f"{de_que}: no cotejó {hecho.medida}")
        tabla_ = tablas.del_010
        suya = tabla_[(tabla_["medida"] == hecho.clave_del_cotejo) & (tabla_["clave"] == clave)]
        a_favor, en_contra = DEL_010[hecho.medida]
        return {
            "favor": _cifra(suya, a_favor, de_que),
            "contra": _cifra(suya, en_contra, de_que),
            "partidos": _cifra(suya, "partidos", de_que),
        }
    if hecho.medida not in DEL_007:
        raise NoCuadra(f"{de_que}: no cotejó {hecho.medida}")
    tabla_ = tablas.del_007
    suyas = tabla_[(tabla_["objetivo"] == hecho.clave_del_cotejo) & (tabla_["clave"] == clave)]
    lados_, partidos = {}, set()
    for lado, magnitud in zip(("favor", "contra"), DEL_007[hecho.medida], strict=True):
        de_ese = suyas[suyas["magnitud"] == magnitud]
        lados_[lado] = _cifra(de_ese, "cifra_nuestra", de_que)
        partidos.add(_cifra(de_ese, "partidos", de_que))
    if len(partidos) != 1:
        raise NoCuadra(f"{de_que}: los dos lados no cuentan los mismos partidos")
    return {**lados_, "partidos": partidos.pop()}


def _de_python(valor: object) -> object:
    """Un valor de una tabla, sin tipos de numpy y con `None` donde no hay dato."""
    if pd.isna(valor):
        return None
    return valor.item() if hasattr(valor, "item") else valor


def _copiada(hecho: Hecho, tablas: Tablas, club: str) -> tuple[dict, int | None, float | None]:
    """Lo copiado de la tabla publicada, con los partidos y el efecto que tienen que coincidir."""
    vacia = dict.fromkeys(COPIADAS)
    if hecho.referencia == "celda":
        fila = de_la_celda(hecho, tablas.celdas, club, LIGA)
        copia = {columna: _de_python(fila[columna]) for columna in COPIADAS}
        return copia, int(fila["partidos"]), float(fila["efecto"])
    if hecho.referencia == "contraste":
        fila = del_contraste(hecho, tablas.resultados)
        try:
            copia = {
                **vacia,
                "comparables": int(float(fila["comparables"])),
                "clubes": int(float(fila["clubes"])),
                "banda": float(fila["banda"]),
                "puesto": int(float(fila["puesto"])),
                "estadistico": float(fila["estadistico"]),
                "p_decide": float(fila["p_decide"]),
                "por_clubes": str(fila["optimista"]) == "True",
                "p_corregida": float(fila["p_corregida"]),
                "veredicto": str(fila["veredicto"]),
            }
            return copia, int(float(fila["partidos"])), float(fila["efecto"])
        except ValueError as error:
            raise NoCuadra(f"{hecho.hecho}: al contraste le falta un dato: {error}") from error
    return vacia, None, None


def calcular(
    hechos: list[Hecho], tablas: Tablas, equipo: str, clave: str, club: str
) -> pd.DataFrame:
    """La escalera entera: una fila por hecho, en su orden.

    `equipo` es el código del club en la capa ciega; `clave`, su clave en las equivalencias, que
    es como lo llevan los cotejos; `club`, su nombre en la tabla del barrido. Se detiene si la
    ventana no es la del cotejo, si con los mismos partidos no sale su cifra en bruto, o si los
    partidos y el efecto de la fila publicada no son los que aquí se calculan.
    """
    filas = []
    for hecho in hechos:
        ventana = hecho.ventana
        del_modelo = tablas.saldos[hecho.medida]
        suyo = peldanos(hecho, tablas.partidos, tablas.recuentos, del_modelo, equipo)
        cotejo = del_cotejo(hecho, tablas, clave)
        if suyo["partidos_de_la_ventana"] != cotejo["partidos"]:
            raise NoCuadra(f"{hecho.hecho}: la ventana no tiene los partidos del cotejo")
        en_bruto = {"favor": suyo["favor"], "contra": suyo["contra"], "partidos": suyo["partidos"]}
        if suyo["partidos"] == cotejo["partidos"] and en_bruto != cotejo:
            raise NoCuadra(f"{hecho.hecho}: en bruto no sale la cifra del cotejo")
        tiros = {"partidos_con_tiros": None, "efecto_con_tiros": None}
        if hecho.medida in tablas.con_tiros:
            tiros = con_tiros(hecho, tablas.partidos, tablas.con_tiros[hecho.medida], equipo)
        copia, partidos, efecto = _copiada(hecho, tablas, club)
        if partidos is not None and partidos != suyo["partidos"]:
            raise NoCuadra(f"{hecho.hecho}: lo publicado no cuenta los mismos partidos")
        if efecto is not None and not abs(efecto - suyo["efecto"]) <= TOLERANCIA:
            raise NoCuadra(f"{hecho.hecho}: lo publicado no da el mismo efecto")
        filas.append({
            "hecho": hecho.hecho, "tercero": hecho.tercero, "medida": hecho.medida,
            "desde": ventana.desde, "hasta": ventana.hasta,
            "corte": ventana.corte.isoformat() if ventana.corte else None,
            "partidos_del_cotejo": cotejo["partidos"], **suyo, **tiros,
            "referencia": hecho.referencia, "contraste": hecho.contraste, **copia,
        })  # fmt: skip
    tabla_ = pd.DataFrame(filas, columns=ESCALERA)
    return tabla_.astype({columna: "Int64" for columna in ENTERAS})
