"""El texto fijado del análisis 011 (fuera de protocolo 3 y exploratorio; plan 6c, anexo C).

Lo escribe el código y empieza por lo que no respalda la sospecha: los contrastes prerregistrados
que cubren esos años, y ninguno rechaza. Cada frase es, letra a letra, la del anexo C del plan:
aquí solo se elige cuál toca y se le ponen las cifras de las tablas. No calcula ninguna cifra, y
se detiene antes de escribir una frase que no sería cierta.
"""

from __future__ import annotations

import decimal
import math
import re
from collections.abc import Mapping

import escalera
import familias
import pandas as pd

terceros = escalera.terceros
FraseFalsa = terceros.FraseFalsa
NO_RECHAZAN = terceros.NO_RECHAZAN

# Los contrastes prerregistrados que cubren los años de las cifras, en el orden en que se citan.
CONTRASTES = (
    "A-penaltis-principal", "A-expulsiones-principal", "B-penaltis-principal",
    "B-expulsiones-principal", "A-amarillas_por_falta-principal",
)  # fmt: skip

ENTRADA = (
    "Exploratorio y fuera de protocolo. No es un contraste y no cambia ninguno: ninguno rechaza "
    "(`RESULTADOS.md`). Este análisis se diseñó el 30 de diciembre de 2026, con todos los "
    "resultados publicados y las celdas del FC Barcelona en el barrido a la vista: no puede "
    "confirmar nada ni dar un hallazgo. Describe qué le pasa a una cifra en bruto cuando pasa "
    "por cada paso del método. Los contrastes prerregistrados que cubren estos años:"
)

CABECERA = (
    "| Contraste | Tipo | Periodo | Efecto en el saldo, por partido | Partidos | Comparables | "
    "Puesto | p corregida | Veredicto |\n|---|---|---|---|---|---|---|---|---|"
)

FILA_DEL_CONTRASTE = (
    "| {id} | {tipo} | {periodo} | {efecto} | {partidos} | {comparables} club-temporadas de "
    "{clubes} clubes | {puesto} de {total} | {p_corregida} | {veredicto} |"
)

CONVENCION = (
    "El efecto es por partido y su signo positivo es el favorable al club; el puesto se cuenta "
    "desde el más favorable."
)

NOTA = (
    "`{id}` no podía rechazar en ningún sentido: decide el valor p por clubes, que con {clubes} "
    "comparables no baja de {suelo}."
)

PUENTE = (
    "Lo que sigue son sumas sobre los partidos de cada cifra: lo que hubo, lo que habría tenido "
    "un equipo medio de su liga y lo que espera el modelo para un equipo de su fuerza. Las sumas "
    "no llevan probabilidad. Las probabilidades que aparecen están copiadas de `RESULTADOS.md` y "
    "de la tabla del barrido, salvo las p corregidas de las tablas de familias, que se calculan "
    "aquí sobre valores p ya publicados, en familias escritas después de verlos."
)

S_SIEMPRE = (
    "**{descripcion}.** En {partidos} partidos: {favor} {nombre_favor} y {contra} "
    "{nombre_contra}; saldo, {saldo}. Un equipo medio de su liga y temporada, en esos mismos "
    "partidos y en el mismo campo, habría tenido {favor_media} y {contra_media}."
)

S_POR_LADO = (
    " El modelo, que cuenta además con la fuerza de los dos equipos, espera {favor_esperado} y "
    "{contra_esperado}; saldo, {saldo_esperado}."
)

S_SALDO = (
    " El modelo, que cuenta además con la fuerza de los dos equipos{exposicion}, espera un saldo "
    "de {saldo_esperado}. De cada lado por separado no se da lo que espera: en esta medida falla "
    "por lado en los partidos muy desiguales y solo se compensa en el saldo "
    "(`analisis/004-elo-y-modelo/README.md`)."
)

S_DIFERENCIA = (
    " La diferencia entre el saldo y lo que espera el modelo es {anomalia}: {efecto} por partido."
)

S_TIROS = (
    " Con los tiros de los dos equipos en el modelo, {efecto_con_tiros} por partido "
    "({partidos_con_tiros} partidos)."
)

S_MENOS = (
    " En la ventana hay {partidos_de_la_ventana} partidos; el modelo solo tiene dato de "
    "{partidos}."
)

S_CELDA = (
    " Es una celda del barrido: entre sus comparables ({comparables} club-temporadas de {clubes} "
    "clubes) es el {puesto} de {total}, con un valor p sin corregir de {p_decide} y una p "
    "corregida entre las {m} celdas de {p_corregida}: {veredicto}."
)

S_NO_PODIA = (
    " En el barrido esa celda no podía destacarse sola: su valor p no baja de {minimo}, y sola "
    "habría necesitado uno menor que 0,05 dividido entre {m}. Que no se destaque no dice que el "
    "trato sea normal."
)

S_YA_VISTO = " Su ventana estaba en «Lo ya visto» (n.º {ya_visto}): se conocía antes de calcular."

S_CONTRASTE = " Es la ventana del contraste `{contraste}`, que está en la tabla de arriba."

S_NINGUNA = (
    " Su ventana no es la de ningún contraste ni una celda del barrido: no hay ninguna familia "
    "fijada sobre la que corregir un valor p, y no se da ninguno. Sin comparables, esa "
    "diferencia no dice si es mucha o poca para un equipo de su nivel: eso lo miden los "
    "contrastes de sus periodos, en la tabla de arriba."
)

S_SEGUN = "Según entre cuántas celdas se elija, la p corregida de esa celda:"

CABECERA_DE_FAMILIAS = (
    "| Familia | Celdas | Benjamini-Hochberg | Holm | ¿Podía quedar por debajo de 0,05 ella "
    "sola? |\n|---|---|---|---|---|"
)

FILA_DE_FAMILIA = "| {nombre} | {celdas} | {p_bh} | {p_holm} | {podia_sola} |"

S_FAMILIAS = (
    "Con Benjamini-Hochberg queda por debajo de 0,05 en {n_bh} de las {total} familias; con "
    "Holm, en {n_holm}. Solo la última, la rejilla entera, se fijó antes de ver ninguna celda. "
    "Las demás se escriben aquí con las cifras ya a la vista: enseñan cuánto depende el "
    "resultado de la familia, y ninguna da un veredicto. Las celdas de una familia no son "
    "independientes: las ventanas de un club comparten temporadas y las de una temporada tienen "
    "un valor p optimista (`barrido/009-barrido/README.md`), y los penaltis por tiro usan el "
    "mismo recuento que los penaltis. Con Benjamini-Hochberg, varias celdas con valores p bajos "
    "se rebajan unas a otras la p corregida; con Holm también, pero menos. Por eso se dan las "
    "dos."
)

S_CLUBES = (
    "Clubes con alguna ventana de {k} temporadas de {medida} con un valor p igual o menor, sin "
    "contar al FC Barcelona: en La Liga, {con} de {clubes} ({a_favor} con el efecto a favor y "
    "{en_contra} en contra); en las cinco ligas, {con} de {clubes} ({a_favor} y {en_contra}). "
    "Entre los clubes que tienen tantas ventanas de esas como el que más de su liga: {con} de "
    "{clubes} en La Liga y {con} de {clubes} en las cinco. Es un recuento, no una probabilidad: "
    "la medida y la longitud vienen de la cifra del tercero, no de un criterio fijado antes, y "
    "las ventanas de un mismo club comparten temporadas."
)

CIERRE = (
    "Lo que esta escalera no mide. El modelo saca la fuerza de cada equipo de sus resultados: si "
    "el arbitraje hubiera movido resultados, parte estaría ya dentro de lo que espera. No sabe "
    "cuánto pisa el área un equipo ni cuánto tiene el balón: de eso solo tiene los tiros, y en "
    "una variante. Un trato común a todos los clubes dominantes quedaría dentro de los "
    "comparables. No hay dato de expulsiones de antes de 2005/06 ni de penaltis de antes de "
    "2006/07. Y un saldo cerca de lo esperado no indica que el trato sea normal: pasaría "
    "inadvertido un efecto menor que el detectable (`RESULTADOS.md`)."
)

NOMBRES_DE_FAMILIA = {
    "sola": "Sola, como si fuera la única prevista",
    "club_medida_ventana_periodo": (
        "Las ventanas del club de esa medida y longitud dentro del periodo de su hipótesis"
    ),
    "club_medida_ventana": "Las ventanas del club de esa medida y longitud",
    "club_medida": "Las ventanas del club de esa medida",
    "club_principales": "Las ventanas del club de penaltis y de expulsiones",
    "club": "Todas las celdas del club",
    "liga_medida_ventana": "Las ventanas de esa medida y longitud de todos los clubes de su liga",
    "liga": "Todas las celdas de su liga",
    "rejilla": "Toda la rejilla del barrido",
}

EXPOSICION = {"amarillas_por_falta": " y con las faltas que comete cada uno", "expulsiones": ""}
NOMBRES_DE_LADO = {
    "penaltis": ("penaltis a favor", "penaltis en contra"),
    "expulsiones": ("expulsiones del rival", "expulsiones propias"),
    "amarillas_por_falta": ("amarillas del rival", "amarillas propias"),
}


# Decimales de más con que se quita el ruido de la coma flotante antes de redondear.
HOLGURA = 6


def _numero(valor: object) -> float:
    """El número que el texto tiene que decir; se detiene si falta o no es finito."""
    try:
        numero = float(valor)
    except (TypeError, ValueError) as error:
        raise FraseFalsa("falta un número que el texto tiene que decir") from error
    if not math.isfinite(numero):
        raise FraseFalsa("un número que el texto tiene que decir no es finito")
    return numero


def _entero(valor: object) -> str:
    """Un recuento, sin decimales y con punto en los millares."""
    numero = _numero(valor)
    if numero != int(numero):
        raise FraseFalsa("un recuento no es un número entero")
    return f"{int(numero):,}".replace(",", ".")


def _con_signo(valor: object) -> str:
    """Un recuento con su signo; el cero, sin él."""
    numero = _numero(valor)
    return ("+" if numero > 0 else "-" if numero < 0 else "") + _entero(abs(numero))


def _decimal(valor: object, decimales: int = 1, *, signo: bool = False) -> str:
    """Un decimal con coma y, si se pide, con su signo; el cero, sin él.

    Redondea en decimal y, en los empates, alejándose del cero, después de quitar el ruido de la
    coma flotante: dos sumas que son la misma cifra se escriben igual (fe de erratas del README).
    """
    limpio = decimal.Decimal(repr(round(_numero(valor), decimales + HOLGURA)))
    paso = decimal.Decimal(1).scaleb(-decimales)
    redondeado = limpio.quantize(paso, rounding=decimal.ROUND_HALF_UP)
    escrito = f"{redondeado:,.{decimales}f}"
    if redondeado == 0:
        escrito = escrito.lstrip("-")
    return ("+" if signo and redondeado > 0 else "") + escrito.translate(str.maketrans(",.", ".,"))


def _probabilidad(valor: object) -> str:
    """Una probabilidad con cuatro decimales, o con los que hagan falta junto a 0,05.

    Escrita tiene que quedar al mismo lado de 0,05 que sin redondear: si con cuatro decimales
    cambiaría de lado, se escribe con los que hagan falta para que no cambie.
    """
    numero = _numero(valor)
    for decimales in range(4, 13):
        escrita = _decimal(numero, decimales)
        if (numero < familias.Q) == (float(escrita.replace(",", ".")) < familias.Q):
            return escrita
    raise FraseFalsa("una probabilidad no se puede escribir al mismo lado de 0,05 que su valor")


def _fraccion(valor: object) -> str:
    """Un valor p mínimo, que es uno entre un entero, escrito así."""
    numero = _numero(valor)
    entre = round(1 / numero) if numero > 0 else 0
    if entre < 1 or not math.isclose(1 / entre, numero, rel_tol=1e-9):
        raise FraseFalsa("un valor p mínimo no es uno entre un entero")
    return f"1 entre {_entero(entre)}"


def _cierto(valor: object, de_que: str) -> bool:
    if str(valor) not in ("True", "False"):
        raise FraseFalsa(f"{de_que} no dice ni sí ni no")
    return str(valor) == "True"


def _en_orden(plantilla: str, valores: list[tuple[str, object]]) -> str:
    """Rellena una frase cuyos huecos se repiten: cada hueco toma el valor siguiente de la lista."""
    huecos = re.findall(r"\{(\w+)\}", plantilla)
    if huecos != [nombre for nombre, _ in valores]:
        raise FraseFalsa("los valores no son los de los huecos de la frase")
    pendientes = iter(valor for _, valor in valores)
    return re.sub(r"\{\w+\}", lambda _: str(next(pendientes)), plantilla)


def _medida_de(contraste: str) -> str:
    return contraste.split("-")[1]


def _fila_del_contraste(contraste: str, fila: pd.Series) -> str:
    try:
        clubes = int(float(fila["clubes"]))
        return FILA_DEL_CONTRASTE.format(
            id=contraste, tipo=fila["tipo"], periodo=fila["periodo"],
            efecto=_decimal(fila["efecto"], 4, signo=True), partidos=_entero(fila["partidos"]),
            comparables=_entero(fila["comparables"]), clubes=clubes,
            puesto=int(float(fila["puesto"])), total=clubes + 1,
            p_corregida=_decimal(fila["p_corregida"], 4), veredicto=fila["veredicto"],
        )  # fmt: skip
    except (TypeError, ValueError) as error:
        raise FraseFalsa(f"a {contraste} le falta un dato: {error}") from error


def _notas(por_id: pd.DataFrame) -> str:
    """Una frase por cada contraste citado en el que decide el valor p por clubes."""
    notas = ""
    for contraste in CONTRASTES:
        if por_id.loc[contraste, "optimista"] != "True":
            continue
        clubes = int(float(por_id.loc[contraste, "clubes"]))
        # Si decide el valor p por clubes, no baja de 1/(clubes + 1): no rechaza si pasa de 0,05.
        if familias.Q * (clubes + 1) >= 1:
            raise FraseFalsa(f"la nota de {contraste} no sería cierta: sí podía rechazar")
        suelo = _decimal(1 / (clubes + 1), 4)
        notas += " " + NOTA.format(id=contraste, clubes=clubes, suelo=suelo)
    return notas


def _cubren(peldanos: pd.DataFrame, por_id: pd.DataFrame) -> None:
    """Se detiene si los contrastes citados de una medida no cubren los años de un hecho suyo."""
    for fila in peldanos.to_dict("records"):
        cubiertos: set[int] = set()
        for contraste in CONTRASTES:
            if _medida_de(contraste) == fila["medida"]:
                cubiertos |= terceros._temporadas(por_id.loc[contraste, "periodo"])
        if not set(range(int(fila["desde"]), int(fila["hasta"]) + 1)) <= cubiertos:
            raise FraseFalsa(f"los contrastes citados no cubren los años de {fila['hecho']}")


def _de_la_celda(fila: dict) -> str:
    """Lo que la tabla del barrido dice de la celda de un hecho, con sus avisos."""
    clubes, celdas = int(fila["clubes"]), int(fila["m"])
    frase = S_CELDA.format(
        comparables=_entero(fila["comparables"]), clubes=clubes, puesto=int(fila["puesto"]),
        total=clubes + 1, p_decide=_probabilidad(fila["p_decide"]), m=_entero(celdas),
        p_corregida=_probabilidad(fila["p_corregida"]), veredicto=fila["veredicto"],
    )  # fmt: skip
    if not _cierto(fila["podia_destacar"], f"{fila['hecho']}: si podía destacarse"):
        ninguna = fila["veredicto"] == "no se destaca"
        if not ninguna or float(fila["minimo"]) < familias.Q / celdas:
            raise FraseFalsa(f"{fila['hecho']}: no podía destacarse y la tabla dice otra cosa")
        frase += S_NO_PODIA.format(minimo=_fraccion(fila["minimo"]), m=_entero(celdas))
    if not pd.isna(fila["ya_visto"]) and str(fila["ya_visto"]).strip():
        frase += S_YA_VISTO.format(ya_visto=str(fila["ya_visto"]).strip())
    return frase


def _parrafo(fila: dict, descripciones: Mapping[str, str]) -> str:
    """El párrafo de un hecho: lo que hubo, la media de la liga, el modelo y su referencia."""
    hecho, medida = fila["hecho"], fila["medida"]
    if hecho not in descripciones or medida not in NOMBRES_DE_LADO:
        raise FraseFalsa(f"{hecho}: falta su descripción o no se sabe escribir su medida")
    a_favor, en_contra = NOMBRES_DE_LADO[medida]
    frase = S_SIEMPRE.format(
        descripcion=descripciones[hecho], partidos=_entero(fila["partidos"]),
        favor=_entero(fila["favor"]), nombre_favor=a_favor, contra=_entero(fila["contra"]),
        nombre_contra=en_contra, saldo=_con_signo(fila["saldo"]),
        favor_media=_decimal(fila["favor_media"]), contra_media=_decimal(fila["contra_media"]),
    )  # fmt: skip
    esperado = _decimal(fila["saldo_esperado"], signo=True)
    if medida in escalera.POR_LADO:
        frase += S_POR_LADO.format(
            favor_esperado=_decimal(fila["favor_esperado"]),
            contra_esperado=_decimal(fila["contra_esperado"]), saldo_esperado=esperado,
        )  # fmt: skip
    elif medida in EXPOSICION:
        frase += S_SALDO.format(exposicion=EXPOSICION[medida], saldo_esperado=esperado)
    else:
        raise FraseFalsa(f"{hecho}: no se sabe con qué cuenta el modelo en {medida}")
    frase += S_DIFERENCIA.format(
        anomalia=_decimal(fila["anomalia"], signo=True),
        efecto=_decimal(fila["efecto"], 4, signo=True),
    )
    if not pd.isna(fila["efecto_con_tiros"]):
        frase += S_TIROS.format(
            efecto_con_tiros=_decimal(fila["efecto_con_tiros"], 4, signo=True),
            partidos_con_tiros=_entero(fila["partidos_con_tiros"]),
        )
    if int(fila["partidos"]) < int(fila["partidos_de_la_ventana"]):
        frase += S_MENOS.format(
            partidos_de_la_ventana=_entero(fila["partidos_de_la_ventana"]),
            partidos=_entero(fila["partidos"]),
        )
    if fila["referencia"] == "celda":
        return frase + _de_la_celda(fila)
    if fila["referencia"] == "contraste":
        if fila["contraste"] not in CONTRASTES:
            raise FraseFalsa(f"{hecho}: su contraste no está en la tabla de arriba")
        return frase + S_CONTRASTE.format(contraste=fila["contraste"])
    if fila["referencia"] == "ninguna":
        return frase + S_NINGUNA
    raise FraseFalsa(f"{hecho}: no se sabe qué es la referencia {fila['referencia']!r}")


def _de_las_familias(fila: dict, corregidas: pd.DataFrame, clubes: pd.DataFrame) -> list[str]:
    """La tabla de las familias de la celda de un hecho y los clubes con alguna ventana igual."""
    hecho = fila["hecho"]
    suyas = corregidas[corregidas["hecho"] == hecho]
    nombres = list(suyas["familia"])
    en_su_orden = [familia for familia in familias.FAMILIAS if familia in nombres]
    if not nombres or nombres != en_su_orden or nombres[-1] != "rejilla":
        raise FraseFalsa(f"{hecho}: sus familias no son las del plan, en su orden y con la rejilla")
    if list(suyas["fijada_antes"]) != [False] * (len(suyas) - 1) + [True]:
        raise FraseFalsa(f"{hecho}: solo la rejilla entera se fijó antes de ver ninguna celda")
    for correccion in ("bh", "holm"):
        debajo = [bool(una) for una in suyas[f"debajo_{correccion}"]]
        if debajo != [float(p) < familias.Q for p in suyas[f"p_{correccion}"]]:
            raise FraseFalsa(f"{hecho}: una familia no dice de qué lado de 0,05 queda")
        if debajo[-1]:
            raise FraseFalsa(f"{hecho}: la rejilla entera queda por debajo de 0,05")
    lineas = [S_SEGUN, "", CABECERA_DE_FAMILIAS]
    for una in suyas.to_dict("records"):
        podia = _cierto(una["podia_sola"], f"{hecho}: si {una['familia']} podía sola")
        lineas.append(FILA_DE_FAMILIA.format(
            nombre=NOMBRES_DE_FAMILIA[una["familia"]], celdas=_entero(una["celdas"]),
            p_bh=_probabilidad(una["p_bh"]), p_holm=_probabilidad(una["p_holm"]),
            podia_sola="sí" if podia else "no",
        ))  # fmt: skip
    recuentos = {
        "n_bh": int(suyas["debajo_bh"].sum()), "n_holm": int(suyas["debajo_holm"].sum()),
        "total": len(suyas),
    }  # fmt: skip
    temporadas = int(fila["hasta"]) - int(fila["desde"]) + 1
    if temporadas < 2:
        raise FraseFalsa(f"{hecho}: la frase de los clubes es de ventanas de varias temporadas")
    de_clubes = clubes[clubes["hecho"] == hecho].set_index(["ambito", "quienes"])
    medida = fila["medida"].replace("_", " ")
    valores: list[tuple[str, object]] = [("k", temporadas), ("medida", medida)]
    for quienes, columnas in (
        ("todos", ("con_alguna", "clubes", "a_favor", "en_contra")),
        ("completos", ("con_alguna", "clubes")),
    ):
        for ambito in ("liga", "cinco_ligas"):
            if (ambito, quienes) not in de_clubes.index or not de_clubes.index.is_unique:
                raise FraseFalsa(f"{hecho}: falta un recuento de clubes ({ambito}, {quienes})")
            suya = de_clubes.loc[(ambito, quienes)]
            valores += [
                ("con" if columna == "con_alguna" else columna, _entero(suya[columna]))
                for columna in columnas
            ]
    return [*lineas, "", S_FAMILIAS.format(**recuentos), "", _en_orden(S_CLUBES, valores)]


def texto(
    peldanos: pd.DataFrame,
    corregidas: pd.DataFrame,
    clubes: pd.DataFrame,
    contrastes: pd.DataFrame,
    descripciones: Mapping[str, str],
) -> str:
    """El texto del resultado: primero los contrastes que no rechazan, después cada hecho.

    `peldanos` es la tabla de `escalera.calcular`; `corregidas` y `clubes`, las de
    `familias.de_las_celdas`; `contrastes`, la tabla de resultados del análisis 006, leída como
    texto; `descripciones`, la de cada hecho. Se detiene si alguna fila de los resultados rechaza,
    si falta alguno de los contrastes que cita o no cubren los años de un hecho, si una nota no
    sería cierta, o si la rejilla entera queda por debajo de 0,05, porque el texto sería falso.
    """
    otros = sorted(set(contrastes["veredicto"]) - NO_RECHAZAN)
    if otros:
        raise FraseFalsa(f"la tabla de resultados trae veredictos que no son no rechazar: {otros}")
    if not contrastes["id"].is_unique:
        raise FraseFalsa("la tabla de resultados repite un contraste")
    por_id = contrastes.set_index("id")
    faltan = [contraste for contraste in CONTRASTES if contraste not in por_id.index]
    if faltan:
        raise FraseFalsa(f"faltan contrastes que el texto cita: {', '.join(faltan)}")
    _cubren(peldanos, por_id)
    lineas = [ENTRADA, "", CABECERA]
    lineas += [_fila_del_contraste(contraste, por_id.loc[contraste]) for contraste in CONTRASTES]
    lineas += ["", CONVENCION + _notas(por_id), "", PUENTE]
    for fila in peldanos.to_dict("records"):
        lineas += ["", _parrafo(fila, descripciones)]
        if fila["referencia"] == "celda":
            lineas += ["", *_de_las_familias(fila, corregidas, clubes)]
    return "\n".join([*lineas, "", CIERRE])


PUBLICADAS = (
    "tipo", "periodo", "n", "comparables", "efecto", "puesto entre placebos", "p corregida",
    "veredicto",
)  # fmt: skip


def cuadra_con_resultados(texto: str, resultados_md: str) -> None:
    """Se detiene si una fila de contrastes del texto no dice lo que dice `RESULTADOS.md`.

    Como la comprobación del 010, con los cinco contrastes de este texto: cada uno tiene que tener
    en la tabla publicada una fila, y solo una, y coincidir con ella en tipo, periodo, efecto,
    partidos, comparables, puesto, probabilidad corregida y veredicto. Las columnas se buscan por
    su nombre en la cabecera de esa tabla, no por su posición.
    """
    publicadas = resultados_md.splitlines()
    for contraste in CONTRASTES:
        marca = f"| {contraste} |"
        nuestras = [linea for linea in texto.splitlines() if linea.startswith(marca)]
        suyas = [numero for numero, linea in enumerate(publicadas) if linea.startswith(marca)]
        if len(nuestras) != 1 or len(suyas) != 1:
            raise FraseFalsa(f"{contraste} no tiene una fila, y solo una, aquí y en RESULTADOS.md")
        cabeceras = [linea for linea in publicadas[: suyas[0]] if linea.startswith("| id |")]
        nombres = terceros._de_la_fila(cabeceras[-1]) if cabeceras else []
        valores = terceros._de_la_fila(publicadas[suyas[0]])
        if len(nombres) != len(valores) or any(nombres.count(una) != 1 for una in PUBLICADAS):
            raise FraseFalsa(f"{contraste}: RESULTADOS.md no tiene las columnas que se citan")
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
            raise FraseFalsa(f"{contraste} no dice lo mismo que RESULTADOS.md en: {distintas}")
