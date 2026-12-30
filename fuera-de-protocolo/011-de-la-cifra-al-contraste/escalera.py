"""De la cifra al contraste (análisis 011, fuera de protocolo 3 y exploratorio).

Qué le pasa a una cifra en bruto del club contrastado cuando pasa por cada paso del método: lo que
hubo, la media de la liga, lo que espera el modelo congelado y lo que ya está publicado de sus
comparables. Son sumas sobre los partidos de cada cifra: no se ajusta ningún modelo, no se saca
ningún conjunto de comparables y no se calcula el valor p de ningún contraste. Lo que aquí se fija
(hechos, lados, medias y comprobaciones) se fijó antes de leer ningún dato.
"""

from __future__ import annotations

import sys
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
    if abs((favor - contra) - saldo_esperado - anomalia) > TOLERANCIA:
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
