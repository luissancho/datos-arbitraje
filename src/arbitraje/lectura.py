"""Lectura fijada de antemano y texto de `RESULTADOS.md` (plan 4, tarea 14).

Todo lo que `RESULTADOS.md` dice de un contraste está escrito aquí antes del desvelado: la frase de
cada veredicto, la cifra de efecto detectable que acompaña a un resultado nulo, las notas de cada
bloque y el orden en que se cuenta. Al ejecutar solo se rellenan los huecos, con las filas de
`contrastes.veredictos` y con las tablas del análisis 005. Nada de este módulo imprime ni escribe.

El resumen empieza por lo que no respalda la sospecha que motiva el trabajo (regla 7): primero los
contrastes que no rechazan o que rechazan con efecto desfavorable, después los que rechazan con
efecto favorable y, al final, lo que no se puede concluir. Las filas van siempre en el orden del
protocolo, nunca por resultado.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import pandas as pd

from arbitraje import contrastes, correccion
from arbitraje.tabla import MEDIDAS

CABECERA = (
    "| id | fecha | tipo | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p | p corregida "
    "| puesto entre placebos | detectable al 80 % | veredicto | commit | publicado |"
)
CABECERA_ROBUSTEZ = (
    "| id | repetición | bloque | fecha | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p "
    "| p corregida | puesto entre placebos | veredicto | robustez | commit | publicado |"
)
# Cómo se nombra el bloque de un contraste allí donde van juntos los de varios: en el resumen y en
# la tabla de robustez. El protocolo no deja mezclar confirmatorio y secundario sin decirlo
# (secciones 5 y 11), ni presentar el control europeo en lugar de los confirmatorios (sección 14).
DE_CADA_BLOQUE: dict[str, str] = {
    "confirmatorio": "confirmatorio",
    "secundario": "secundario",
    "europeo": "secundario, control europeo",
}
TITULO = "# Tabla única de resultados"
ENTRADA = (
    "Aquí figura cada contraste, salga como salga. Los confirmatorios son los prerregistrados en `PROTOCOLO.md`; "
    "los exploratorios se marcan como tales y nunca se presentan como confirmación."
)
SIN_RESULTADOS = "Todavía no hay resultados: el desvelado no se ha hecho."
SIGNO = (
    "El efecto se da por partido y su signo positivo es el favorable al club: en A y B, frente a lo esperable; "
    "en C, con árbitros veteranos frente a nuevos; en el control europeo, en la liga frente a Europa."
)
PUESTO = (
    "El puesto se cuenta desde el más favorable: el puesto 1 es el del estadístico más alto entre el club y "
    "sus comparables."
)

# La potencia con que se lee un resultado nulo y el mayor efecto que simuló el análisis 005.
POTENCIA = 0.8
RECUENTO_FAVORABLE: dict[str, str] = {
    "penaltis": "los penaltis a favor",
    "expulsiones": "las expulsiones del rival",
    "amarillas_por_falta": "las amarillas por falta del rival",
    "faltas": "las faltas del rival",
    "penaltis_por_tiro": "los penaltis a favor por tiro",
}

_SIN_CAUSA = "No indica causa ni intención."
_LIGA_Y_EUROPA = (
    "Una diferencia entre liga y Europa no indica causa ni intención: puede deberse a criterios arbitrales "
    "distintos, al tipo de rival o a la forma de competir en las eliminatorias."
)
# La frase de cada veredicto, por ámbito: A y B, C, el control europeo y lo que vale para todos.
FRASES: dict[tuple[str, str], str] = {
    ("AB", "se rechaza, favorable"): (
        f"Se rechaza la hipótesis nula con efecto favorable: trato más favorable que el esperable. {_SIN_CAUSA}"
    ),
    ("AB", "se rechaza, desfavorable"): (
        f"Se rechaza la hipótesis nula con efecto desfavorable: trato menos favorable que el esperable. {_SIN_CAUSA}"
    ),
    ("AB", "no se rechaza"): (
        "No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable."
    ),
    ("C", "se rechaza, favorable"): (
        f"Se rechaza: el trato es más favorable con árbitros veteranos que con árbitros nuevos. {_SIN_CAUSA}"
    ),
    ("C", "se rechaza, desfavorable"): (
        f"Se rechaza: el trato es menos favorable con árbitros veteranos que con árbitros nuevos. {_SIN_CAUSA}"
    ),
    ("C", "no se rechaza"): (
        "No se rechaza: los datos son compatibles con que no haya diferencia y también con una menor que la "
        "detectable. Un resultado nulo en C dice muy poco."
    ),
    ("europa", "se rechaza, favorable"): (
        f"Se rechaza: el trato es más favorable en la liga que en Europa. {_LIGA_Y_EUROPA}"
    ),
    ("europa", "se rechaza, desfavorable"): (
        f"Se rechaza: el trato es menos favorable en la liga que en Europa. {_LIGA_Y_EUROPA}"
    ),
    ("europa", "no se rechaza"): "No se rechaza. Un resultado nulo no indica que no haya diferencia.",
    ("todos", "descriptivo"): (
        "Dato descriptivo, sin valor p: no hay comparables suficientes o el club no tiene partidos europeos suficientes."
    ),
    ("todos", "sin contraste"): "Sin contraste: no pudo calcularse, por el motivo que se indica.",
}

DETECTABLE = "Efecto detectable 8 de cada 10 veces: que {recuento} se multipliquen por {maximo} o más."
DETECTABLE_SIN_MAXIMO = (
    "Efecto detectable 8 de cada 10 veces: que {recuento} se multipliquen por {minimo} o más, "
    "y en algún club ni multiplicándose por 3."
)
SIN_DETECTABLE = "Sin cifra de efecto detectable."
# En las faltas de A y de B la cifra de efecto detectable es optimista (nota `faltas`).
CIFRA_OPTIMISTA = "Esa cifra es optimista: véase la nota de faltas."

_RECHAZO_EUROPEO = "solo se rechaza alguno si el club es el más extremo de todos en {extremos} o más"
NINGUN_RECHAZO_EUROPEO = "no puede rechazarse ninguno"
SIN_VALOR_P_EUROPEO = (
    "Control europeo. Ningún contraste tiene valor p: todos quedan como dato descriptivo, por falta de "
    "comparables o de partidos europeos."
)
NOTAS: dict[str, str] = {
    "periodo_a": (
        "Quedan sin analizar los primeros años de los pagos: ninguna fuente autorizada da las expulsiones de "
        "La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07."
    ),
    "direccion": (
        "El efecto detectable se simuló solo a favor del club y en un solo recuento; en C, solo en los partidos "
        "con árbitro veterano, y en el control europeo, solo en los de liga."
    ),
    "nivel": (
        "Nivel. Sin ningún efecto, los contrastes de penaltis y expulsiones de A y B rechazaron entre {tasa_min} "
        "y {tasa_max} de las veces en la simulación, según el club: el nivel del contraste de un club concreto "
        "puede no ser 0,05, y un valor p cercano a 0,05 se lee con ese margen."
    ),
    "rival": (
        "Los partidos del club entran en sus comparables por la fila del rival: el protocolo solo excluye sus "
        "club-temporadas."
    ),
    "c": (
        "Hipótesis C. Solo detectaría que los penaltis a favor se multiplican por {penaltis} o más y las "
        "expulsiones del rival por {expulsiones} o más. Un resultado nulo dice muy poco."
    ),
    "faltas": (
        "Faltas. Sin ningún efecto, su contraste rechazó {tasa_a} de las veces en A y {tasa_b} en B en la "
        "simulación, muy por debajo de 0,05: la varianza de sus anomalías de temporada es {dispersion} veces la "
        "que espera el modelo. El valor p sale de los comparables reales y no depende de esa varianza; lo que "
        "queda sin valor es la cifra de efecto detectable, que es optimista. Un resultado nulo en faltas no se "
        "lee con ella."
    ),
    "europeo": (
        "Control europeo. Con entre {comparables_min} y {comparables_max} clubes comparables, el valor p no baja "
        f"de {{nivel}}; con la corrección entre los {{contrastes}} contrastes que tienen valor p, {_RECHAZO_EUROPEO}. "
        "La tasa de rechazos simulada sin efecto, de {tasa_min} a {tasa_max}, no mide el nivel del contraste, "
        "porque el umbral sale de esos pocos clubes. Se lee por el puesto y por el efecto. Van además el valor p "
        "sin tipificar y la dispersión de los comparables."
    ),
    "persistencia": (
        "Ni B ni C rechazan. Es lo que el protocolo fijó como indicio de que no hay persistencia, dentro de lo "
        "que los datos permiten detectar: en B pasaría inadvertido un efecto menor que el detectable, y C solo "
        "vería efectos mucho mayores."
    ),
}

# El resumen: tres listas, siempre en este orden, y las repeticiones que cambian.
TITULOS = (
    "Contrastes que no rechazan o que rechazan con efecto desfavorable",
    "Contrastes que rechazan con efecto favorable",
    "Lo que no se puede concluir",
)
TITULO_CAMBIAN = "Repeticiones de robustez cuya conclusión cambia (el veredicto o el signo del efecto)"
NINGUNO, NINGUNA = "Ninguno.", "Ninguna."
INTRODUCCIONES: dict[str, str] = {
    "confirmatorio": (
        "Los seis contrastes primarios del protocolo: penaltis y expulsiones en las hipótesis A, B y C. "
        "El valor p se corrige con Holm entre los seis."
    ),
    "secundario": (
        "Las secundarias de liga se corrigen entre sí con Benjamini-Hochberg; el control europeo, aparte, "
        "con Benjamini-Hochberg entre sus contrastes con valor p. Nada de este bloque es confirmatorio."
    ),
    "robustez": (
        "Cada repetición es su contraste con otra variante de los datos u otra especificación del modelo. "
        "Su valor p corregido sale de rehacer la familia con ella en el lugar de su principal. La columna "
        "de robustez dice si el veredicto y el signo del efecto del principal se mantienen."
    ),
}
SUBTITULOS = ("Secundarias de liga", "Control europeo")
LECTURA = "Lectura de cada contraste:"
SIN_TIPIFICAR = "Valor p sin tipificar y dispersión de los comparables:"
OPTIMISTA = "optimista; decide el de clubes"
PERMUTACIONES = "permutaciones dentro de cada temporada"
VACIO, NO_PUBLICADO = "—", "no"
# Lo que se escribe tal cual además de las frases y las notas; lo vigila la prueba del vocabulario.
TEXTOS_FIJOS: tuple[str, ...] = (
    TITULO, ENTRADA, SIN_RESULTADOS, SIGNO, PUESTO, DETECTABLE_SIN_MAXIMO, SIN_DETECTABLE, CIFRA_OPTIMISTA,
    NINGUN_RECHAZO_EUROPEO, SIN_VALOR_P_EUROPEO, *TITULOS, TITULO_CAMBIAN, NINGUNO, NINGUNA,
    *INTRODUCCIONES.values(), *SUBTITULOS, LECTURA, SIN_TIPIFICAR, OPTIMISTA, PERMUTACIONES,
    *RECUENTO_FAVORABLE.values(), *DE_CADA_BLOQUE.values(),
)  # fmt: skip

_BLOQUES = tuple(contrastes.FAMILIAS)


def _falta(valor: object) -> bool:
    return bool(pd.isna(valor))


def _decimal(valor: float, decimales: int, *, signo: bool = False) -> str:
    """Un número con coma decimal; con `signo`, también el de los positivos."""
    return f"{float(valor):{'+' if signo else ''}.{decimales}f}".replace(".", ",")


def _entero(valor: float) -> str:
    return str(int(valor))


def _ordenadas(filas: pd.DataFrame) -> list[dict]:
    """Las filas en el orden del protocolo, nunca por resultado."""
    return contrastes.ordenar(filas).to_dict("records")


def _ambito(fila: dict) -> str:
    if fila["bloque"] == "europeo":
        return "europa"
    return "C" if fila["hipotesis"] == "C" else "AB"


def _contraste_de(fila: Mapping) -> str:
    """El nombre del contraste en las tablas del análisis 005."""
    return f"europa {fila['hipotesis']}" if fila["bloque"] == "europeo" else fila["hipotesis"]


def detectable(potencia: pd.DataFrame, contraste: str, medida: str) -> tuple[float | None, float | None]:
    """El menor y el mayor efecto detectable 8 de cada 10 veces entre los clubes simulados.

    Salen de la fila de `potencia.csv` con potencia 0,8. Falta el mayor si algún club no llegó ni
    con el mayor efecto simulado, y los dos si no hay fila o ninguno llegó.
    """
    suya = potencia[
        (potencia["contraste"] == contraste) & (potencia["medida"] == medida) & (potencia["potencia"] == POTENCIA)
    ]
    if suya.empty:
        return None, None
    if len(suya) > 1:
        raise ValueError(f"más de una fila de potencia para {contraste} y {medida}")
    minimo, maximo = (None if _falta(v) else float(v) for v in suya.iloc[0][["detectable_min", "detectable_max"]])
    return minimo, maximo


def detectable_de(fila: Mapping, potencia: pd.DataFrame) -> tuple[float | None, float | None]:
    """El efecto detectable del contraste de una fila, por su bloque, su hipótesis y su medida."""
    return detectable(potencia, _contraste_de(fila), fila["medida"])


def frase_detectable(medida: str, minimo: float | None, maximo: float | None) -> str:
    """La frase del efecto detectable, por su extremo alto: el del club al que más le cuesta."""
    if minimo is None:
        return SIN_DETECTABLE
    recuento = RECUENTO_FAVORABLE[medida]
    if maximo is None:
        return DETECTABLE_SIN_MAXIMO.format(recuento=recuento, minimo=_decimal(minimo, 2))
    return DETECTABLE.format(recuento=recuento, maximo=_decimal(maximo, 2))


def _tasa(falsos: pd.DataFrame, contraste: str, medida: str) -> float:
    suya = falsos[(falsos["contraste"] == contraste) & (falsos["medida"] == medida)]
    if len(suya) != 1:
        raise ValueError(f"sin tasa de rechazos sin efecto, o con más de una, para {contraste} y {medida}")
    return float(suya["tasa"].iloc[0])


def _nota_c(potencia: pd.DataFrame) -> str:
    """La nota de C, con el efecto detectable de sus dos primarios por su extremo alto (precisión 15)."""
    maximos = {medida: detectable(potencia, "C", medida)[1] for medida, suya in MEDIDAS.items() if suya.principal}
    if any(maximo is None for maximo in maximos.values()):
        raise ValueError("sin efecto detectable para los contrastes primarios de la hipótesis C")
    return NOTAS["c"].format(**{medida: _decimal(maximo, 2) for medida, maximo in maximos.items()})


def _nota_nivel(por_club: pd.DataFrame) -> str:
    """La nota del nivel: el rango entre clubes de la tasa sin efecto en los cuatro primarios de A y de B."""
    primarias = [medida for medida, suya in MEDIDAS.items() if suya.principal]
    suyas = por_club[por_club["contraste"].isin(["A", "B"]) & por_club["medida"].isin(primarias)]
    if len(suyas) != 2 * len(primarias) or suyas[["tasa_min", "tasa_max"]].isna().any().any():
        raise ValueError("sin la tasa por club de los cuatro contrastes primarios de A y de B")
    return NOTAS["nivel"].format(
        tasa_min=_decimal(suyas["tasa_min"].min(), 4), tasa_max=_decimal(suyas["tasa_max"].max(), 4)
    )


def _nota_faltas(falsos: pd.DataFrame, causa: pd.DataFrame) -> str:
    dispersiones = set(causa.loc[causa["medida"] == "faltas", "dispersion"].astype(float))
    if len(dispersiones) != 1:
        raise ValueError("sin dispersión de las faltas, o con más de una")
    return NOTAS["faltas"].format(
        tasa_a=_decimal(_tasa(falsos, "A", "faltas"), 4),
        tasa_b=_decimal(_tasa(falsos, "B", "faltas"), 4),
        dispersion=_decimal(dispersiones.pop(), 3),
    )


def _nota_europea(europeas: Sequence[dict], falsos: pd.DataFrame) -> str:
    """La nota del control europeo, con las cifras de sus contrastes principales con valor p."""
    con_p = [fila for fila in europeas if fila["veredicto"] not in contrastes.SIN_VALOR_P]
    if not con_p:
        return SIN_VALOR_P_EUROPEO
    comparables = [int(fila["comparables"]) for fila in con_p]
    tasas = [_tasa(falsos, _contraste_de(fila), fila["medida"]) for fila in con_p]
    extremos = correccion.extremos_necesarios(comparables)
    nota = NOTAS["europeo"] if extremos is not None else NOTAS["europeo"].replace(_RECHAZO_EUROPEO, NINGUN_RECHAZO_EUROPEO)
    return nota.format(
        comparables_min=min(comparables),
        comparables_max=max(comparables),
        nivel=_decimal(1 / (max(comparables) + 1), 4),
        contrastes=len(con_p),
        extremos=extremos,
        tasa_min=_decimal(min(tasas), 4),
        tasa_max=_decimal(max(tasas), 4),
    )


def _ni_b_ni_c(confirmatorias: Sequence[dict]) -> bool:
    """Si los cuatro contrastes primarios de B y de C se calcularon y ninguno rechaza."""
    suyos = [fila["veredicto"] for fila in confirmatorias if fila["hipotesis"] in ("B", "C")]
    return len(suyos) == 4 and all(veredicto == "no se rechaza" for veredicto in suyos)


def _celda_n(fila: dict) -> str:
    de_cada = {
        "AB": ("{} partidos en {} temporadas", ("partidos", "temporadas")),
        "C": ("{} con veteranos, {} con nuevos, {} sin árbitro", ("veteranos", "nuevos", "sin_arbitro")),
        "europa": ("{} de liga en {} temporadas y {} europeos", ("partidos", "temporadas", "partidos_europa")),
    }
    texto, columnas = de_cada[_ambito(fila)]
    if any(_falta(fila[columna]) for columna in columnas):
        return VACIO
    return texto.format(*(_entero(fila[columna]) for columna in columnas))


def _celda_comparables(fila: dict) -> str:
    ambito = _ambito(fila)
    if ambito == "C":
        return VACIO if _falta(fila["p"]) else PERMUTACIONES
    if _falta(fila["comparables"]):
        return VACIO
    if ambito == "europa":
        return f"{_entero(fila['comparables'])} clubes"
    return (
        f"{_entero(fila['comparables'])} club-temporadas de {_entero(fila['clubes'])} clubes; "
        f"banda {_decimal(fila['banda'], 1)}"
    )


def _celda_intervalo(fila: dict) -> str:
    if _falta(fila["ic_bajo"]) or _falta(fila["ic_alto"]):
        return VACIO
    return f"de {_decimal(fila['ic_bajo'], 4, signo=True)} a {_decimal(fila['ic_alto'], 4, signo=True)}"


def _celda_p(fila: dict) -> str:
    if _falta(fila["p"]):
        return VACIO
    es_optimista = not _falta(fila["optimista"]) and bool(fila["optimista"])
    return _decimal(fila["p"], 4) + (f" ({OPTIMISTA})" if es_optimista else "")


def _celda_puesto(fila: dict) -> str:
    ambito = _ambito(fila)
    if ambito == "C" or _falta(fila["puesto"]):
        return VACIO
    if ambito == "europa":
        return f"{_entero(fila['puesto'])} de {int(fila['comparables']) + 1}"
    return f"{_entero(fila['puesto'])} de {int(fila['clubes']) + 1}; p por clubes {_decimal(fila['p_clubes'], 4)}"


def _celda_detectable(fila: dict, potencia: pd.DataFrame) -> str:
    minimo, maximo = detectable_de(fila, potencia)
    if minimo is None:
        return VACIO
    if maximo is None:
        return f"desde {_decimal(minimo, 2)}; algún club, ni con 3"
    return f"de {_decimal(minimo, 2)} a {_decimal(maximo, 2)}"


def _celda_veredicto(fila: dict) -> str:
    if fila["veredicto"] == "sin contraste" and not _falta(fila["motivo"]):
        return f"sin contraste ({fila['motivo']})"
    return fila["veredicto"]


def _celdas(fila: dict, potencia: pd.DataFrame) -> dict[str, str]:
    """Las celdas de una fila, por el nombre de su columna en la cabecera."""

    def o_vacio(columna: str, sin_valor: str = VACIO) -> str:
        return sin_valor if _falta(fila[columna]) else str(fila[columna])

    return {
        "id": fila["id"],
        "repetición": fila["repeticion"],
        "bloque": DE_CADA_BLOQUE[fila["bloque"]],
        "fecha": o_vacio("fecha"),
        "tipo": fila["tipo"],
        "hipótesis": fila["hipotesis"] + (" (control europeo)" if fila["bloque"] == "europeo" else ""),
        "medida": fila["medida"].replace("_", " "),
        "periodo": fila["periodo"],
        "n": _celda_n(fila),
        "comparables": _celda_comparables(fila),
        "efecto": VACIO if _falta(fila["efecto"]) else _decimal(fila["efecto"], 4, signo=True),
        "IC 95 %": _celda_intervalo(fila),
        "p": _celda_p(fila),
        "p corregida": VACIO if _falta(fila["p_corregida"]) else _decimal(fila["p_corregida"], 4),
        "puesto entre placebos": _celda_puesto(fila),
        "detectable al 80 %": _celda_detectable(fila, potencia),
        "veredicto": _celda_veredicto(fila),
        "robustez": o_vacio("robustez"),
        "commit": o_vacio("commit"),
        "publicado": o_vacio("publicado", NO_PUBLICADO),
    }


def _columnas(cabecera: str) -> list[str]:
    return [columna.strip() for columna in cabecera.strip("|").split("|")]


def _tabla(filas: Sequence[dict], potencia: pd.DataFrame, cabecera: str = CABECERA) -> str:
    columnas = _columnas(cabecera)
    lineas = [cabecera, "|" + "---|" * len(columnas)]
    for fila in filas:
        celdas = _celdas(fila, potencia)
        lineas.append("| " + " | ".join(celdas[columna] for columna in columnas) + " |")
    return "\n".join(lineas)


def _lectura_de(fila: dict, potencia: pd.DataFrame) -> str:
    """La frase fijada del veredicto de una fila; si no rechaza, con su efecto detectable."""
    veredicto = fila["veredicto"]
    ambito = "todos" if veredicto in contrastes.SIN_VALOR_P else _ambito(fila)
    frases = [FRASES[(ambito, veredicto)]]
    if veredicto == "no se rechaza":
        minimo, maximo = detectable_de(fila, potencia)
        frases.append(frase_detectable(fila["medida"], minimo, maximo))
        if fila["medida"] == "faltas" and ambito == "AB" and minimo is not None:
            frases.append(CIFRA_OPTIMISTA)
    return f"- `{fila['id']}`: {' '.join(frases)}"


def _lista(elementos: Sequence[str], si_vacia: str = NINGUNO) -> str:
    return "\n".join(elementos) if elementos else si_vacia


def _notas(notas: Sequence[str]) -> str:
    return "\n".join(f"- {nota}" for nota in notas)


def _con_lectura(filas: Sequence[dict], potencia: pd.DataFrame) -> list[str]:
    return [_tabla(filas, potencia), LECTURA, _lista([_lectura_de(fila, potencia) for fila in filas])]


def resumen(filas: pd.DataFrame) -> str:
    """Las tres listas del resumen y las repeticiones cuya conclusión cambia.

    Primero los contrastes principales que no rechazan o que rechazan con efecto desfavorable;
    después los que rechazan con efecto favorable; al final, lo que no se puede concluir: los datos
    descriptivos, lo que no pudo calcularse y los nulos de la hipótesis C y del control europeo. Un
    nulo de C o del control europeo va en la primera lista y en la tercera. Cada elemento dice de
    qué bloque es: las listas reúnen confirmatorios, secundarios y control europeo.
    """
    todas = _ordenadas(filas)
    principales = [fila for fila in todas if fila["repeticion"] == "principal"]

    def elemento(fila: dict) -> str:
        return f"- `{fila['id']}` ({DE_CADA_BLOQUE[fila['bloque']]}): {_celda_veredicto(fila)}"

    def sin_conclusion(fila: dict) -> bool:
        poco_potente = _ambito(fila) in ("C", "europa") and fila["veredicto"] == "no se rechaza"
        return fila["veredicto"] in contrastes.SIN_VALOR_P or poco_potente

    listas = (
        [f for f in principales if f["veredicto"] in ("no se rechaza", "se rechaza, desfavorable")],
        [f for f in principales if f["veredicto"] == "se rechaza, favorable"],
        [f for f in principales if sin_conclusion(f)],
    )
    partes = []
    for titulo, suyas in zip(TITULOS, listas, strict=True):
        partes += [f"**{titulo}**", _lista([elemento(fila) for fila in suyas])]
    cambian = [fila for fila in todas if fila["repeticion"] != "principal" and fila["robustez"] == "cambia"]
    partes += [f"**{TITULO_CAMBIAN}**", _lista([elemento(fila) for fila in cambian], NINGUNA)]
    return "\n\n".join(partes)


def _separador(cabecera: str) -> str:
    return "|" + "---|" * len(_columnas(cabecera))


def sin_resultados() -> str:
    """El texto de `RESULTADOS.md` hasta el desvelado: la cabecera y ninguna fila."""
    return "\n\n".join([TITULO, ENTRADA, f"{CABECERA}\n{_separador(CABECERA)}", SIN_RESULTADOS]) + "\n"


def resultados_md(
    filas: pd.DataFrame, potencia: pd.DataFrame, falsos: pd.DataFrame, causa: pd.DataFrame, por_club: pd.DataFrame
) -> str:
    """El texto de `RESULTADOS.md`: resumen, confirmatorio, secundario y robustez, sin mezclarse.

    `filas` son las de `contrastes.veredictos`; `potencia`, `falsos`, `causa` y `por_club`, las
    tablas `potencia.csv`, `falsos_positivos.csv`, `causa.csv` y `por_club.csv` del análisis 005.
    """
    todas = _ordenadas(filas)
    principales = [fila for fila in todas if fila["repeticion"] == "principal"]
    confirmatorias, secundarias, europeas = ([f for f in principales if f["bloque"] == b] for b in _BLOQUES)
    repeticiones = [fila for fila in todas if fila["repeticion"] != "principal"]

    notas_confirmatorias = [
        NOTAS["periodo_a"], NOTAS["direccion"], NOTAS["rival"], _nota_nivel(por_club), _nota_c(potencia),
    ]  # fmt: skip
    if _ni_b_ni_c(confirmatorias):
        notas_confirmatorias.append(NOTAS["persistencia"])
    sin_tipificar = [
        f"- `{fila['id']}`: valor p sin tipificar {_decimal(fila['p_sin_tipificar'], 4)}; dispersión de los "
        f"comparables {VACIO if _falta(fila['dispersion']) else _decimal(fila['dispersion'], 3)}"
        for fila in europeas
        if not _falta(fila["p_sin_tipificar"])
    ]
    partes = [
        TITULO,
        ENTRADA,
        "## Resumen",
        resumen(filas),
        "## Confirmatorio",
        INTRODUCCIONES["confirmatorio"],
        SIGNO,
        PUESTO,
        _notas(notas_confirmatorias),
        *_con_lectura(confirmatorias, potencia),
        "## Secundario",
        INTRODUCCIONES["secundario"],
        f"### {SUBTITULOS[0]}",
        _notas([_nota_faltas(falsos, causa)]),
        *_con_lectura(secundarias, potencia),
        f"### {SUBTITULOS[1]}",
        _notas([_nota_europea(europeas, falsos)]),
        *_con_lectura(europeas, potencia),
        SIN_TIPIFICAR,
        _lista(sin_tipificar),
        "## Robustez",
        INTRODUCCIONES["robustez"],
        _tabla(repeticiones, potencia, CABECERA_ROBUSTEZ) if repeticiones else NINGUNA,
    ]
    return "\n\n".join(partes) + "\n"
