"""Cotejo de las cifras de un vídeo de Real Madrid TV con nuestros recuentos (fuera de protocolo 2).

Recuentos en bruto de dos clubes, sin modelo, sin comparables y sin valor p: no es un contraste.
Lo que aquí se fija (ventanas, magnitudes, lectura y texto) se fijó antes de leer ningún dato.
Las piezas comunes (partidos de un club, valores por partido, guardia de códigos y filas de los
contrastes) son las del cotejo de terceros del 007.
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

_DEL_007 = str(Path(__file__).resolve().parents[1] / "007-cotejo-de-terceros")
if _DEL_007 not in sys.path:
    sys.path.insert(0, _DEL_007)
import terceros

LIGA = "ES1"
CLUBES = {"ES-barcelona": "FC Barcelona", "ES-real-madrid": "Real Madrid"}
# Las 13 temporadas del periodo del vídeo (2001/02–2017/18) de las que hay dato. Vale también
# para los Clásicos, cuyo gráfico no dice hasta cuándo cuenta.
VENTANA = terceros.Ventana(2005, 2017)
# De cada saldo, el recuento del esquema común: lo del rival menos lo propio.
SALDOS = {"saldo_amarillas": "amarillas", "saldo_expulsiones": "expulsiones"}
CLASICOS = "expulsiones_en_clasicos"
CON_RANGO = "saldo_amarillas"
MEDIDAS = (*SALDOS, CLASICOS)

OBJETIVOS = [
    "grafico", "titulo", "periodo", "ambito", "club", "clave", "cifra", "unidad", "rotulo",
    "cotejo", "medida", "motivo",
]  # fmt: skip
CELDAS = [
    "medida", "club", "clave", "liga", "desde", "hasta", "temporadas", "partidos",
    "partidos_con_dato", "propias", "del_rival", "cifra_nuestra", "por_temporada_nuestra",
    "minimo_de_temporada", "maximo_de_temporada", "grafico", "periodo_del_video",
    "ambito_del_video", "temporadas_del_video", "cifra_del_video", "por_temporada_del_video",
    "resto", "temporadas_que_faltan", "resto_por_temporada", "lectura", "fuente_nuestra",
]  # fmt: skip
POR_FUENTE = ["medida", "clave", "fuente", "cifra", "partidos", "partidos_con_dato"]
ENTEROS = [
    "propias", "del_rival", "cifra_nuestra", "minimo_de_temporada", "maximo_de_temporada",
    "temporadas_del_video", "resto", "temporadas_que_faltan",
]  # fmt: skip
DECIMALES = ["por_temporada_nuestra", "por_temporada_del_video", "resto_por_temporada"]


class ObjetivoInvalido(Exception):
    """El fichero de cifras del vídeo no se puede cotejar tal como está escrito."""


class FueraDeMedida(Exception):
    """Alguna temporada de una ventana no entra en su medida: no hay dato de todos sus partidos."""


class VentanaIncompleta(Exception):
    """Un club no juega todas las temporadas de la ventana: las medias por temporada mentirían."""


def cargar_objetivos(ruta: Path) -> pd.DataFrame:
    """Las cifras del vídeo, una fila por cifra; se detiene si alguna está mal escrita."""
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if list(tabla.columns) != OBJETIVOS:
        raise ObjetivoInvalido(f"las columnas no son {', '.join(OBJETIVOS)}")
    for columna in ("grafico", "cifra"):
        try:
            tabla[columna] = tabla[columna].map(int)
        except ValueError as error:
            raise ObjetivoInvalido(f"{columna} lleva algo que no es un entero: {error}") from error
    fallos = []
    for fila in tabla.itertuples(index=False):
        donde = f"gráfico {fila.grafico}, {fila.club}"
        if fila.cotejo not in ("en_parte", "no"):
            fallos.append(f"{donde}: cotejo es «{fila.cotejo}» y solo puede ser en_parte o no")
        elif fila.cotejo == "no" and fila.medida:
            fallos.append(f"{donde}: una cifra que no se coteja no lleva medida")
        elif fila.cotejo == "en_parte" and fila.medida not in MEDIDAS:
            fallos.append(f"{donde}: la medida «{fila.medida}» no existe")
        elif fila.cotejo == "en_parte" and fila.clave not in CLUBES:
            fallos.append(f"{donde}: el club «{fila.clave}» no es uno de los dos del cotejo")
    cuantas = tabla[tabla["cotejo"] == "en_parte"].groupby(["medida", "clave"]).size()
    for medida in MEDIDAS:
        for clave in CLUBES:
            if cuantas.get((medida, clave), 0) != 1:
                fallos.append(f"{medida}, {clave}: cada medida y club lleva una cifra, y solo una")
    if fallos:
        raise ObjetivoInvalido("; ".join(fallos))
    return tabla


def exigir_que_entran(
    tasas: pd.DataFrame, recuento: str, liga: str, ventana: terceros.Ventana
) -> None:
    """Se detiene si alguna temporada de la ventana no entra en el recuento, según las tasas."""
    suyas = tasas[(tasas["medida"] == recuento) & (tasas["liga"] == liga)]
    entran = set(suyas.loc[suyas["entra"].astype(bool), "temporada"].astype(int))
    faltan = [t for t in range(ventana.desde, ventana.hasta + 1) if t not in entran]
    if faltan:
        raise FueraDeMedida(f"{recuento} de {liga} no entra en {', '.join(map(str, faltan))}")


@dataclass(frozen=True)
class Cuenta:
    """Una cifra nuestra con su denominador. Sin cifra si falta el dato de algún partido."""

    cifra: int | None
    propias: int | None
    del_rival: int | None
    partidos: int
    partidos_con_dato: int
    temporadas: int = 0
    por_temporada: tuple[int, ...] = ()


def _suyos(
    partidos: pd.DataFrame, liga: str, ventana: terceros.Ventana, equipo: str, rival: str | None
) -> pd.DataFrame:
    """Los partidos jugados del equipo en la ventana; con `rival`, solo los jugados contra él."""
    suyos = terceros.del_club(partidos, liga, ventana, equipo)
    return suyos if rival is None else suyos[suyos["rival"] == rival].reset_index(drop=True)


def saldo(
    partidos: pd.DataFrame,
    recuentos: pd.DataFrame,
    liga: str,
    ventana: terceros.Ventana,
    equipo: str,
    recuento: str,
) -> Cuenta:
    """Lo del rival menos lo propio en los partidos del club. Hay dato si lo traen los dos."""
    suyos = _suyos(partidos, liga, ventana, equipo, None)
    valores = terceros._valores(recuentos, recuento, suyos["id_partido"])
    propio, ajeno = terceros._de_cada_lado(suyos, "equipo", "rival")
    con_dato = propio.isin(valores.index) & ajeno.isin(valores.index)
    temporadas = int(suyos["temporada"].nunique())
    if not con_dato.all():
        return Cuenta(None, None, None, len(suyos), int(con_dato.sum()), temporadas)
    propias, del_rival = valores.reindex(propio).to_numpy(), valores.reindex(ajeno).to_numpy()
    cada_una = pd.Series(del_rival - propias).groupby(suyos["temporada"].to_numpy()).sum()
    return Cuenta(
        int(del_rival.sum() - propias.sum()), int(propias.sum()), int(del_rival.sum()),
        len(suyos), len(suyos), temporadas, tuple(int(una) for una in cada_una.sort_index()),
    )  # fmt: skip


def en_clasicos(
    partidos: pd.DataFrame,
    recuentos: pd.DataFrame,
    liga: str,
    ventana: terceros.Ventana,
    equipo: str,
    rival: str,
) -> Cuenta:
    """Las expulsiones del club en sus partidos de liga contra el rival."""
    suyos = _suyos(partidos, liga, ventana, equipo, rival)
    valores = terceros._valores(recuentos, "expulsiones", suyos["id_partido"])
    propio, ajeno = terceros._de_cada_lado(suyos, "equipo", "rival")
    con_dato = propio.isin(valores.index) & ajeno.isin(valores.index)
    if not con_dato.all():
        return Cuenta(None, None, None, len(suyos), int(con_dato.sum()))
    propias = int(valores.reindex(propio).sum())
    return Cuenta(propias, propias, None, len(suyos), len(suyos))


def lectura_del_saldo(resto_por_temporada: float, minimo: int, maximo: int) -> str:
    """Si lo que tendría que sumar cada temporada que falta cabe entre las que tenemos."""
    return "dentro_del_rango" if minimo <= resto_por_temporada <= maximo else "fuera_del_rango"


def lectura_de_los_clasicos(nuestra: int, del_video: int) -> str:
    """Nuestros partidos son parte de los del vídeo: nuestra cifra no puede ser mayor."""
    return "cabe" if nuestra <= del_video else "no_cabe"


def _de(medida: str, rival: str) -> tuple[str, str | None]:
    """De una medida: su recuento y, en los Clásicos, contra quién."""
    return ("expulsiones", rival) if medida == CLASICOS else (SALDOS[medida], None)


def _cuenta(tablas: terceros.Tablas, medida: str, equipo: str, rival: str) -> Cuenta:
    recuento, contra = _de(medida, rival)
    if contra is None:
        return saldo(tablas.partidos, tablas.recuentos, LIGA, VENTANA, equipo, recuento)
    return en_clasicos(tablas.partidos, tablas.recuentos, LIGA, VENTANA, equipo, contra)


def _fuente(tablas: terceros.Tablas, medida: str, equipo: str, rival: str) -> str:
    """Las fuentes de las filas del recuento en los partidos de la celda, unidas con `+`."""
    recuento, contra = _de(medida, rival)
    ids = _suyos(tablas.partidos, LIGA, VENTANA, equipo, contra)["id_partido"]
    filas = tablas.recuentos
    suyas = filas[(filas["medida"] == recuento) & filas["id_partido"].isin(ids)]
    return "+".join(sorted(str(fuente) for fuente in suyas["fuente"].dropna().unique()))


def _temporada(inicio: int) -> str:
    return f"{inicio}/{(inicio + 1) % 100:02d}"


def calcular(
    objetivos: pd.DataFrame,
    principal: terceros.Tablas,
    equipo_de: Callable[[str], str],
    fuentes: Mapping[str, terceros.Tablas],
    tasas: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Las seis celdas, con lo nuestro al lado de lo del vídeo, y el mismo recuento por fuente.

    `equipo_de` da el identificador del club en `principal` a partir de su clave; en `fuentes`
    se busca por la clave. Se detiene si alguna temporada no entra en su medida o si un club no
    juega todas las temporadas de la ventana. Una fuente con filas repetidas queda sin cifra.
    """
    for recuento in SALDOS.values():
        exigir_que_entran(tasas, recuento, LIGA, VENTANA)
    largo = VENTANA.hasta - VENTANA.desde + 1
    del_video = objetivos[objetivos["cotejo"] == "en_parte"].set_index(["medida", "clave"])
    celdas, por_fuente = [], []
    for medida in MEDIDAS:
        for clave, club in CLUBES.items():
            rival = next(otra for otra in CLUBES if otra != clave)
            suya = del_video.loc[(medida, clave)]
            video = int(suya["cifra"])
            nuestra = _cuenta(principal, medida, equipo_de(clave), equipo_de(rival))
            if medida != CLASICOS and nuestra.temporadas != largo:
                raise VentanaIncompleta(
                    f"{club} juega {nuestra.temporadas} de {largo} temporadas de la ventana"
                )
            resto = None if nuestra.cifra is None else video - nuestra.cifra
            suyas = faltan = media = media_del_video = resto_medio = minimo = maximo = None
            if medida != CLASICOS:
                suyas = len(terceros._temporadas(suya["periodo"]))
                faltan = suyas - largo
            if nuestra.cifra is None:
                lectura = "sin_dato"
            elif medida == CLASICOS:
                lectura = lectura_de_los_clasicos(nuestra.cifra, video)
            elif medida == CON_RANGO:
                minimo, maximo = min(nuestra.por_temporada), max(nuestra.por_temporada)
                media = round(nuestra.cifra / largo, 2)
                media_del_video = round(video / suyas, 2)
                resto_medio = round(resto / faltan, 2)
                lectura = lectura_del_saldo(resto / faltan, minimo, maximo)
            else:
                lectura = "sin_lectura"
            celdas.append((
                medida, club, clave, LIGA, _temporada(VENTANA.desde), _temporada(VENTANA.hasta),
                largo, nuestra.partidos, nuestra.partidos_con_dato, nuestra.propias,
                nuestra.del_rival, nuestra.cifra, media, minimo, maximo, int(suya["grafico"]),
                suya["periodo"], suya["ambito"], suyas, video, media_del_video, resto, faltan,
                resto_medio, lectura, _fuente(principal, medida, equipo_de(clave), equipo_de(rival)),
            ))  # fmt: skip
            for nombre, tablas in fuentes.items():
                try:
                    con_ella = _cuenta(tablas, medida, clave, rival)
                except (terceros.DatoRepetido, terceros.DatoNoNumerico, terceros.PartidoRepetido):
                    por_fuente.append((medida, clave, nombre, None, None, None))
                    continue
                if con_ella.partidos_con_dato:
                    # Con otros partidos que los de la celda no sería el mismo recuento: sin cifra.
                    los_mismos = con_ella.partidos == nuestra.partidos
                    por_fuente.append((
                        medida, clave, nombre, con_ella.cifra if los_mismos else None,
                        con_ella.partidos, con_ella.partidos_con_dato,
                    ))  # fmt: skip
    tipos = {**dict.fromkeys(ENTEROS, "Int64"), **dict.fromkeys(DECIMALES, "float64")}
    tabla = pd.DataFrame(celdas, columns=CELDAS).astype(tipos)
    enteros = dict.fromkeys(["cifra", "partidos", "partidos_con_dato"], "Int64")
    return tabla, pd.DataFrame(por_fuente, columns=POR_FUENTE).astype(enteros)


# El texto del resultado, fijado antes de leer ningún dato.
CONFIRMATORIO = "A-expulsiones-principal"
SECUNDARIO = "A-amarillas_por_falta-principal"
CONTRASTES = (CONFIRMATORIO, SECUNDARIO)
ENTRADA = (
    "Esto no es un contraste. Un recuento en bruto no dice si es mucho o poco para un equipo de "
    "ese nivel y estilo: eso lo miden, para el Barcelona y en Liga, los contrastes "
    "prerregistrados, y ninguno rechaza (`RESULTADOS.md`). El confirmatorio que mide expulsiones "
    "en estos años y el secundario que mide amarillas por falta:"
)
CABECERA = (
    "| Contraste | Tipo | Periodo | Efecto, por partido | Partidos | Comparables | Puesto "
    "| p corregida | Veredicto |\n"
    "|---|---|---|---|---|---|---|---|---|"
)
NOTA = (
    "El efecto es por partido y su signo positivo es el favorable al club; el puesto se cuenta "
    "desde el más favorable. El de amarillas por falta es secundario y no podía rechazar en "
    "ningún sentido: en él decide el valor p por clubes, que con {clubes} comparables no baja de "
    "{suelo}. Se lee por el puesto."
)
PUENTE = (
    "Lo que sigue pone nuestros recuentos al lado de las cifras del vídeo. Ninguna se puede "
    "reproducir tal cual: el vídeo cuenta desde 2001/02, y en los Clásicos desde 2000, y "
    "nuestros datos de La Liga empiezan en 2005/06; y en dos de sus gráficos cuenta, o puede "
    "contar, copas que no tenemos. Que las cifras cuadren no las convierte en hallazgo y que no "
    "cuadren no corrige nuestros datos. Ninguna lleva probabilidad: su denominador son los "
    "partidos."
)
CIERRE = (
    "Lo que no se ha cotejado: los minutos en superioridad numérica, porque nuestras tablas no "
    "llevan el minuto de cada expulsión; los goles anulados, que no tenemos; el saldo de "
    "expulsiones de 1984/85 a 2000/01, años de los que no tenemos expulsiones; de los saldos, "
    "las temporadas de 2001/02 a 2004/05 y las copas; y, de los Clásicos, los anteriores a "
    "2005/06, los posteriores a 2017/18 y los de copas y competiciones europeas."
)
TITULOS = {
    "saldo_amarillas": "Saldo de amarillas en Liga",
    "saldo_expulsiones": "Saldo de expulsiones",
    CLASICOS: "Expulsiones en los Clásicos",
}
LECTURAS = {
    "dentro_del_rango": "dentro de lo que va de nuestra temporada más baja a la más alta",
    "fuera_del_rango": "fuera de lo que va de nuestra temporada más baja a la más alta",
}
S_SIN_DATO = (
    "{club}: falta el dato de {faltan} de {partidos} partidos de Liga de {desde} a {hasta}; sin "
    "cifra."
)
S_AMARILLAS = (
    "{club}: amarillas de sus rivales, {del_rival}; propias, {propias}; en {partidos} partidos "
    "de Liga, de {desde} a {hasta}. Saldo: {saldo} en {temporadas} temporadas, {media} por "
    "temporada (la más baja, {minimo}; la más alta, {maximo}). El vídeo da {video} en "
    "{del_video} temporadas, {media_del_video} por temporada. Para llegar a la cifra del vídeo, "
    "las {faltan} temporadas que no tenemos tendrían que sumar {resto}, {resto_medio} por "
    "temporada: {lectura}."
)
S_EXPULSIONES = (
    "{club}: expulsiones de sus rivales, {del_rival}; propias, {propias}; en {partidos} "
    "partidos de Liga, de {desde} a {hasta}. Saldo: {saldo}. El vídeo da {video} en «{ambito}» "
    "de {periodo}, que por su rótulo es más que la Liga. La diferencia, {resto}, tendría que salir de las "
    "{faltan} temporadas de Liga que no tenemos y de las copas de las {del_video}: no se puede "
    "decir si cuadra."
)
S_CLASICOS = (
    "{club}: expulsiones propias, {nuestra}, en los {partidos} Clásicos de Liga de {desde} a "
    "{hasta}. El vídeo da {video} «{periodo}», sin decir hasta cuándo ni en qué competiciones. "
    "Si su recuento llega al menos hasta {hasta}, esos partidos son parte de los suyos y "
    "nuestra cifra no puede ser mayor: "
)
S_CABE = "cabe; la diferencia, {resto}, sería de los Clásicos que no tenemos."
S_NO_CABE = "no cabe, es mayor por {exceso}."
S_FUENTES = "Nuestra cifra sale de {nuestra}. Con cada fuente que trae todos esos partidos: {lista}."
S_NINGUNA = "Nuestra cifra sale de {nuestra}. Ninguna fuente trae todos esos partidos."


def _signo(valor: object) -> str:
    """Un entero con su signo; el cero, sin él."""
    return f"{int(valor):+d}" if int(valor) else "0"


def _coma(valor: object, decimales: int = 2, *, signo: bool = True) -> str:
    """Un decimal con coma y, si se pide, con su signo; el cero, sin él."""
    escrito = f"{float(valor):.{decimales}f}"
    if float(escrito) == 0:
        escrito = escrito.lstrip("-")
    return ("+" if signo and float(escrito) > 0 else "") + escrito.replace(".", ",")


def _frase(fila: object) -> str:
    """Lo que el texto dice de una celda."""
    comunes = {
        "club": fila.club, "partidos": fila.partidos, "desde": fila.desde, "hasta": fila.hasta,
    }  # fmt: skip
    if fila.lectura == "sin_dato":
        return S_SIN_DATO.format(faltan=fila.partidos - fila.partidos_con_dato, **comunes)
    if fila.medida == CLASICOS:
        plantilla = S_CLASICOS + (S_CABE if fila.lectura == "cabe" else S_NO_CABE)
        return plantilla.format(
            nuestra=fila.cifra_nuestra, video=fila.cifra_del_video, periodo=fila.periodo_del_video,
            resto=fila.resto, exceso=-fila.resto, **comunes,
        )  # fmt: skip
    del_saldo = {
        "del_rival": fila.del_rival, "propias": fila.propias, "saldo": _signo(fila.cifra_nuestra),
        "video": _signo(fila.cifra_del_video), "del_video": fila.temporadas_del_video,
        "faltan": fila.temporadas_que_faltan, "resto": _signo(fila.resto),
    }  # fmt: skip
    if fila.medida == CON_RANGO:
        return S_AMARILLAS.format(
            temporadas=fila.temporadas, media=_coma(fila.por_temporada_nuestra),
            minimo=_signo(fila.minimo_de_temporada), maximo=_signo(fila.maximo_de_temporada),
            media_del_video=_coma(fila.por_temporada_del_video),
            resto_medio=_coma(fila.resto_por_temporada), lectura=LECTURAS[fila.lectura],
            **del_saldo, **comunes,
        )  # fmt: skip
    periodo = fila.periodo_del_video.replace("–", " a ")
    return S_EXPULSIONES.format(
        ambito=fila.ambito_del_video, periodo=periodo, **del_saldo, **comunes
    )


def _de_las_fuentes(fila: object, por_fuente: pd.DataFrame) -> str:
    """De dónde sale nuestra cifra y la misma con cada fuente que trae todos sus partidos."""
    if fila.lectura == "sin_dato":
        return ""
    suyas = por_fuente[
        (por_fuente["medida"] == fila.medida)
        & (por_fuente["clave"] == fila.clave)
        & por_fuente["cifra"].notna()
    ]
    if suyas.empty:
        return " " + S_NINGUNA.format(nuestra=fila.fuente_nuestra)
    escribir = str if fila.medida == CLASICOS else _signo
    lista = "; ".join(f"{una.fuente}, {escribir(int(una.cifra))}" for una in suyas.itertuples())
    return " " + S_FUENTES.format(nuestra=fila.fuente_nuestra, lista=lista)


def _puesto(fila: pd.Series) -> str:
    """El puesto del club entre él y sus comparables, como lo escribe `RESULTADOS.md`."""
    return f"{int(float(fila['puesto']))} de {int(float(fila['clubes'])) + 1}"


def _fila_del_contraste(contraste: str, fila: pd.Series) -> str:
    partidos, cuantos, clubes = (int(float(fila[c])) for c in ("partidos", "comparables", "clubes"))
    return (
        f"| {contraste} | {fila['tipo']} | {fila['periodo']} "
        f"| {_coma(fila['efecto'], 4)} | {partidos} | {cuantos} club-temporadas de {clubes} clubes "
        f"| {_puesto(fila)} | {_coma(fila['p_corregida'], 4, signo=False)} | {fila['veredicto']} |"
    )


def texto(celdas: pd.DataFrame, por_fuente: pd.DataFrame, contrastes: pd.DataFrame) -> str:
    """El texto del resultado: primero los contrastes que no rechazan, después cada medida.

    `contrastes` es la tabla de resultados del análisis 006, leída como texto. Se detiene si le
    falta alguno de los dos contrastes que cita, si alguna de sus filas rechaza, si los citados
    no cubren los años de las cifras o no son un confirmatorio y un secundario, o si la nota del
    secundario no sería cierta, porque la entrada sería falsa.
    """
    otros = sorted(set(contrastes["veredicto"]) - terceros.NO_RECHAZAN)
    if otros:
        raise terceros.FraseFalsa(
            f"la tabla de resultados trae veredictos que no son no rechazar: {otros}"
        )
    por_id = contrastes.set_index("id")
    faltan = [contraste for contraste in CONTRASTES if contraste not in por_id.index]
    if faltan:
        raise terceros.FaltaContraste(", ".join(faltan))
    pedidas = set(range(VENTANA.desde, VENTANA.hasta + 1))
    for contraste in CONTRASTES:
        if not pedidas <= terceros._temporadas(por_id.loc[contraste, "periodo"]):
            raise terceros.FraseFalsa(f"{contraste} no cubre los años de las cifras")
    tipos = (por_id.loc[CONFIRMATORIO, "tipo"], por_id.loc[SECUNDARIO, "tipo"])
    if tipos != ("confirmatorio", "secundario"):
        raise terceros.FraseFalsa(f"los contrastes citados son de tipo {tipos}")
    clubes = int(float(por_id.loc[SECUNDARIO, "clubes"]))
    # Si decide el valor p por clubes, no baja de 1/(clubes + 1): no rechaza si eso pasa de 0,05.
    if por_id.loc[SECUNDARIO, "optimista"] != "True" or 0.05 * (clubes + 1) >= 1:
        raise terceros.FraseFalsa(f"la nota de {SECUNDARIO} no sería cierta: sí podía rechazar")
    nota = NOTA.format(clubes=clubes, suelo=_coma(1 / (clubes + 1), 4, signo=False))
    lineas = [ENTRADA, "", CABECERA]
    lineas += [_fila_del_contraste(una, por_id.loc[una]) for una in CONTRASTES]
    lineas += ["", nota, "", PUENTE, ""]
    for medida, suyas in celdas.groupby("medida", sort=False):
        grafico = int(suyas["grafico"].iloc[0])
        lineas += [f"**{TITULOS[medida]} (gráfico {grafico} del vídeo).**", ""]
        lineas += [
            f"- {_frase(fila)}{_de_las_fuentes(fila, por_fuente)}"
            for fila in suyas.itertuples(index=False)
        ]
        lineas.append("")
    return "\n".join([*lineas, CIERRE])


PUBLICADAS = (
    "tipo", "periodo", "n", "comparables", "efecto", "puesto entre placebos", "p corregida",
    "veredicto",
)  # fmt: skip


def cuadra_con_resultados(texto: str, resultados_md: str) -> None:
    """Se detiene si una fila de contrastes del texto no dice lo que dice `RESULTADOS.md`.

    Como la comprobación del 007, con los contrastes y las columnas de este texto: cada uno
    tiene que tener en la tabla publicada una fila, y solo una, y coincidir con ella en tipo,
    periodo, efecto, partidos, comparables, puesto, probabilidad corregida y veredicto.
    Las columnas se buscan por su nombre en la cabecera de esa tabla, no por su posición.
    """
    publicadas = resultados_md.splitlines()
    for contraste in CONTRASTES:
        marca = f"| {contraste} |"
        nuestras = [linea for linea in texto.splitlines() if linea.startswith(marca)]
        suyas = [numero for numero, linea in enumerate(publicadas) if linea.startswith(marca)]
        if len(nuestras) != 1 or len(suyas) != 1:
            raise terceros.FraseFalsa(
                f"{contraste} no tiene una fila, y solo una, aquí y en RESULTADOS.md"
            )
        cabeceras = [linea for linea in publicadas[: suyas[0]] if linea.startswith("| id |")]
        nombres = terceros._de_la_fila(cabeceras[-1]) if cabeceras else []
        valores = terceros._de_la_fila(publicadas[suyas[0]])
        if len(nombres) != len(valores) or any(nombres.count(una) != 1 for una in PUBLICADAS):
            raise terceros.FraseFalsa(
                f"{contraste}: la tabla de RESULTADOS.md no tiene las columnas que se citan"
            )
        publicado = dict(zip(nombres, valores, strict=True))
        _, tipo, periodo, efecto, partidos, comparables, puesto, p_corregida, veredicto = (
            terceros._de_la_fila(nuestras[0])
        )
        distintas = [
            columna
            for columna, cuadra in (
                ("tipo", publicado["tipo"] == tipo),
                ("periodo", publicado["periodo"] == periodo),
                ("efecto", publicado["efecto"] == efecto),
                ("n", publicado["n"].startswith(f"{partidos} partidos")),
                ("comparables", publicado["comparables"].startswith(f"{comparables};")),
                ("puesto", f"{publicado['puesto entre placebos']};".startswith(f"{puesto};")),
                ("p corregida", publicado["p corregida"] == p_corregida),
                ("veredicto", publicado["veredicto"] == veredicto),
            )
            if not cuadra
        ]
        if distintas:
            raise terceros.FraseFalsa(f"{contraste}: RESULTADOS.md no dice lo mismo en {distintas}")
