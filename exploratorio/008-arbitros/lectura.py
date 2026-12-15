"""La lectura fijada del análisis de árbitros y el texto de `RESULTADOS-ARBITROS.md` (plan 5,
precisión 19 y anexo).

Las frases se fijan antes de ver ningún resultado y no se retocan después de la etiqueta. El
texto empieza por «Exploratorio.» y el resumen sigue este orden: lo que no respalda la sospecha
que motiva el trabajo, lo que la respaldaría, lo demás en cualquier sentido y con cualquier club,
y lo que no se puede concluir. Las filas van en el orden de las ligas y de las medidas, nunca por
resultado.

Entradas: las tablas `colectivo`, `parejas` y `robustez` (columnas de `seudonimos.TABLAS`) y las
de la parte II: `potencia` (alcance, liga, medida, escenario, sentido, al_50, al_80), `nivel`
(liga, medida, alcance, tramo, tasa, alguna_destacada), `equilibrio` (liga, medida, partidos,
parejas, efecto, p) y `suelo` (medida, parejas_10, m, n, aislada_posible, en_el_suelo, con una
fila «total»).
"""

from __future__ import annotations

from collections.abc import Sequence

import metodo
import pandas as pd

from arbitraje.desvelado import NOMBRE_DEL_CLUB
from arbitraje.esquema import LIGAS
from arbitraje.lectura import RECUENTO_FAVORABLE

COLUMNAS_PARTE_II: dict[str, list[str]] = {
    "equilibrio": ["liga", "medida", "partidos", "parejas", "efecto", "p"],
    "nivel": ["liga", "medida", "alcance", "tramo", "parejas", "tasa", "alguna_destacada"],
    "potencia": ["alcance", "liga", "medida", "escenario", "sentido", "al_50", "al_80"],
    "suelo": ["medida", "parejas_10", "m", "n", "aislada_posible", "en_el_suelo"],
}
TITULO = "# Resultados exploratorios: árbitros"
ENTRADA = (
    "Exploratorio. El análisis de árbitros es exploratorio por protocolo (sección 9): ningún "
    "resultado de esta tabla se presenta como confirmación. Los contrastes confirmatorios están "
    "en `RESULTADOS.md`. Los árbitros van con seudónimo, y el seudónimo no impide identificarlos: "
    "este texto está escrito como si llevara su nombre. La fórmula es «desviación estadística en "
    "los partidos que dirigió» y no indica causa ni intención."
)
TITULOS = (
    "Lo que no respalda la sospecha que motiva el trabajo",
    "Lo que la respaldaría",
    "Lo demás, en cualquier sentido y con cualquier club",
    "Lo que no se puede concluir",
)
NINGUNA = "Ninguna."
FRASES: dict[str, str] = {
    "se rechaza": (
        "Se rechaza: en {liga}, el trato a un mismo equipo varía entre árbitros más de lo que "
        "produce el azar. No dice qué árbitros ni qué equipos, ni indica causa ni intención: puede "
        "deberse también a cómo se asignan los árbitros a los partidos o a lo que el modelo no "
        "recoge."
    ),
    "no se rechaza": (
        "No se rechaza: los datos de {liga} son compatibles con que el trato a un mismo equipo no "
        "varíe entre árbitros más de lo que produce el azar, y también con una variación menor que "
        "la detectable."
    ),
    "sin contraste": "Sin contraste: no pudo calcularse, por el motivo que se indica.",
}
DETECTABLE = (
    "Efecto detectable 8 de cada 10 veces: que {recuento} se multipliquen por {una} o más en una "
    "sola pareja, o por {diez} o más en el 10 % de las parejas."
)
DETECTABLE_SIN_UNA = (
    "Efecto detectable 8 de cada 10 veces: que {recuento} se multipliquen por {diez} o más en el "
    "10 % de las parejas, y con una sola pareja, ni multiplicándose por 5."
)
DETECTABLE_SIN_NINGUNO = (
    "Efecto detectable 8 de cada 10 veces: ninguno, ni multiplicándose {recuento} por 5 en el "
    "10 % de las parejas."
)
PAREJAS: dict[str, str] = {
    "destacada": (
        "Desviación estadística en los partidos que dirigió: la pareja supera la corrección entre "
        "todas las parejas y medidas y la réplica en las dos mitades de sus partidos. No indica "
        "causa ni intención."
    ),
    "ninguna destacada": (
        "Ninguna pareja supera la corrección y la réplica. No indica que el trato de cada pareja "
        "sea normal: con {tramo} partidos solo se vería que {recuento} se multiplican por {mas} o "
        "más{donde_mas}, y que bajen, solo si se multiplican por {menos} o menos{donde_menos}."
    ),
    "ninguna destacada sin defecto": (
        "Ninguna pareja supera la corrección y la réplica. No indica que el trato de cada pareja "
        "sea normal: con {tramo} partidos solo se vería que {recuento} se multiplican por {mas} o "
        "más{donde_mas}, y que bajen no se vería."
    ),
    "ninguna destacada sin detectable": (
        "Ninguna pareja supera la corrección y la réplica. No indica que el trato de cada pareja "
        "sea normal: con {tramo} partidos no se vería ni que {recuento} se multiplicaran por 10, ni "
        "que bajaran."
    ),
    "en contra": "En contra del equipo, solo se vería que {recuento} se multiplican por {contra} o "
                 "más{donde_contra}.",
    "en contra sin detectable": (
        "En contra del equipo, no se vería ni que {recuento} se multiplicaran por 10."
    ),
    "las demás": (
        "Las demás parejas, destacadas o no, están en `parejas.csv`. Que una pareja no se destaque "
        "no indica que su trato sea normal."
    ),
}
NOTAS: dict[str, str] = {
    "cobertura": (
        "**Cobertura.** Entran {partidos} partidos con árbitro de las cinco ligas; {sin_arbitro} "
        "quedan fuera por no tenerlo. En la Premier League, desde 2009/10. Es el árbitro de campo: "
        "no hay fuente del árbitro de VAR."
    ),
    "huecos": (
        "Falta el árbitro en más del 2 % de los partidos de estas temporadas, que entran solo con "
        "los que lo tienen: {lista}."
    ),
    "asignacion": (
        "**Asignación de los árbitros.** Con lo que el modelo espera de cada partido, que no "
        "depende del árbitro, el test colectivo da {p_min} como valor p más bajo entre ligas y "
        "medidas: {lectura}."
    ),
    "asignacion_si": (
        "a unos árbitros les tocan con un mismo equipo partidos de otra clase que a otros, y un "
        "colectivo que rechace puede deberse a eso"
    ),
    "asignacion_no": "no se ve que a unos árbitros les toquen partidos de otra clase que a otros",
    "nivel": (
        "**Nivel.** Sin ningún efecto, el test colectivo rechazó entre {min} y {max} de las veces "
        "en la simulación, según la liga y la medida, y una pareja sin efecto quedó por debajo de "
        "0,05 sin corregir entre {min_i} y {max_i} de las veces."
    ),
    "suelo": (
        "**Suelo.** Con {n} permutaciones el valor p de una pareja no baja de {minimo}, y con {m} "
        "pruebas en la familia una pareja solo se destaca si al menos {k} quedan a la vez en ese "
        "valor: una pareja aislada no podía destacarse."
    ),
    "contraccion": (
        "**Contracción.** El efecto de cada pareja se acerca a cero tanto más cuanto menos partidos "
        "tiene. El valor p y la réplica se calculan sin contraer."
    ),
    "contraccion_cero": (
        "En {lista}, la variación entre parejas no supera la del azar y todos los efectos "
        "contraídos son cero."
    ),
    "ya_visto": (
        "**Lo ya visto.** De las cifras sobre árbitros que el autor conocía antes de ver este "
        "resultado (sección 9 de `docs/hechos-verificados.md`), {k_destacadas} tocan una pareja "
        "destacada y {k_otras} una que no lo está: se presentan como comprobación de datos ya "
        "publicados, no como hallazgo. La hipótesis C y `RESULTADOS.md` ya estaban vistos."
    ),
    "ya_visto ninguna": (
        "**Lo ya visto.** El autor no conocía ninguna cifra sobre árbitros concretos antes de ver "
        "este resultado (sección 9 de `docs/hechos-verificados.md`). La hipótesis C y "
        "`RESULTADOS.md` ya estaban vistos."
    ),
}
NO_CONCLUIR = (
    "Que un test colectivo no se rechace o que una pareja no se destaque no indica que el trato "
    "sea normal: el efecto detectable de cada uno va en su lectura."
)
SIN_ROBUSTEZ_DE_PAREJAS = "No hay parejas destacadas que repetir."
CABECERA_COLECTIVO = (
    "| Liga | Medida | Periodo | Partidos | Parejas | Árbitros | Efecto | p | p corregida | Veredicto |"
)
CABECERA_PAREJAS = (
    "| Liga | Medida | Seudónimo | Equipo | Partidos | Temporadas | Efecto | Efecto sin contraer "
    "| p | p corregida | Mitad 1 | Mitad 2 |"
)
CABECERA_REPETICIONES = (
    "| Liga | Medida | Repetición | Efecto | p | p corregida | Veredicto | Robustez |"
)
CABECERA_ROBUSTEZ_PAREJAS = (
    "| Liga | Medida | Seudónimo | Equipo | Repetición | Partidos | Efecto | p | p corregida "
    "| Réplica | Destacada | Robustez |"
)
VACIO = "—"
# El recuento que perjudica al equipo, para el efecto detectable en contra (decisión de Luis en la
# puerta 2 del plan 5): el otro recuento del saldo.
RECUENTO_EN_CONTRA: dict[str, str] = {
    "penaltis": "los penaltis en contra",
    "expulsiones": "las expulsiones propias",
    "amarillas_por_falta": "las amarillas por falta propias",
}
TRAMO_DEL_NULO = ("10-14", "10 a 14")


# --- Formato --------------------------------------------------------------------------------------


def _falta(valor: object) -> bool:
    return valor is None or valor == "" or (isinstance(valor, float) and pd.isna(valor))


def _decimal(valor: float, decimales: int, *, signo: bool = False) -> str:
    if _falta(valor):
        return VACIO
    return f"{float(valor):{'+' if signo else ''}.{decimales}f}".replace(".", ",")


def _razon(valor: float) -> str:
    """Una razón de la rejilla, sin ceros de más: 4, 1,75, 0,25."""
    texto = f"{float(valor):.2f}".rstrip("0").rstrip(".")
    return texto.replace(".", ",")


def _entero(valor: int) -> str:
    if _falta(valor):
        return VACIO
    return f"{int(valor):,}".replace(",", ".")


def _medida(medida: str) -> str:
    return medida.replace("_", " ")


def _orden(tabla: pd.DataFrame, *mas: str) -> pd.DataFrame:
    """Filas en el orden de las ligas y de las medidas (y de `mas`), nunca por resultado."""
    if tabla.empty:
        return tabla
    liga = tabla["liga"].map({l: i for i, l in enumerate(LIGAS)})
    medida = tabla["medida"].map({m: i for i, m in enumerate(metodo.MEDIDAS)})
    return (
        tabla.assign(_liga=liga, _medida=medida)
        .sort_values(["_liga", "_medida", *mas], kind="stable")
        .drop(columns=["_liga", "_medida"])
    )


def _lista(elementos: Sequence[str]) -> str:
    return "\n".join(f"- {e}" for e in elementos) if elementos else NINGUNA


def _y(partes: Sequence[str]) -> str:
    return partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1]


def _bool(valor: object) -> bool:
    return str(valor).strip().lower() in {"true", "1", "sí", "si"}


def _destacadas(parejas: pd.DataFrame) -> pd.DataFrame:
    return parejas[parejas["destacada"].map(_bool).astype(bool)]


# --- Resumen --------------------------------------------------------------------------------------


def _principales(colectivo: pd.DataFrame) -> pd.DataFrame:
    return _orden(colectivo[colectivo["repeticion"] == "principal"])


def _colectivo_corto(fila) -> str:
    texto = f"Test colectivo de {LIGAS[fila['liga']]}, {_medida(fila['medida'])}: {fila['veredicto']}"
    if fila["veredicto"] == "sin contraste":
        return f"{texto} ({fila['motivo']})."
    return f"{texto} (p corregida {_decimal(fila['p_corregida'], 4)})."


def _sentido(fila) -> str:
    return "a favor" if float(fila["efecto_sin_contraer"]) > 0 else "en contra"


def _pareja_corta(fila) -> str:
    return (
        f"{fila['seudonimo']} con {fila['equipo']}, {_medida(fila['medida'])} "
        f"({LIGAS[fila['liga']]}): {_sentido(fila)} del equipo, efecto "
        f"{_decimal(fila['efecto'], 3, signo=True)}, p corregida {_decimal(fila['p_corregida'], 4)}."
    )


def resumen(
    colectivo: pd.DataFrame, parejas: pd.DataFrame, club: str = NOMBRE_DEL_CLUB,
    suelo: pd.DataFrame | None = None,
) -> str:
    """Las cuatro listas del resumen, en el orden de la precisión 19."""
    principales = _principales(colectivo)
    parejas = _orden(parejas, "seudonimo", "equipo")
    destacadas = _destacadas(parejas)
    del_club = destacadas[destacadas["equipo"] == club]
    de_otros = destacadas[destacadas["equipo"] != club]

    no_respalda = [
        _colectivo_corto(f) for _, f in principales.iterrows()
        if f["liga"] == "ES1" and f["veredicto"] == "no se rechaza"
    ]
    for medida in metodo.MEDIDAS:
        suyas = parejas[(parejas["equipo"] == club) & (parejas["medida"] == medida)]
        sin_destacar = len(suyas) - len(_destacadas(suyas))
        cuantas = f"{len(suyas)} pareja" + ("" if len(suyas) == 1 else "s")
        no_respalda.append(
            f"Parejas, {_medida(medida)}: {cuantas} del {club}, {sin_destacar} sin destacar."
        )
    no_respalda += [_pareja_corta(f) for _, f in del_club.iterrows() if _sentido(f) == "en contra"]

    respaldaria = [_pareja_corta(f) for _, f in del_club.iterrows() if _sentido(f) == "a favor"]

    lo_demas = [_colectivo_corto(f) for _, f in principales.iterrows() if f["veredicto"] == "se rechaza"]
    lo_demas += [
        _colectivo_corto(f) for _, f in principales.iterrows()
        if f["liga"] != "ES1" and f["veredicto"] == "no se rechaza"
    ]
    lo_demas += [_pareja_corta(f) for _, f in de_otros.iterrows()]

    no_concluir = [
        _colectivo_corto(f) for _, f in principales.iterrows() if f["veredicto"] == "sin contraste"
    ]
    total = _total_del_suelo(suelo)
    if total is not None and not _bool(total["aislada_posible"]):
        no_concluir.append(
            f"Con {_entero(total['n'])} permutaciones una pareja aislada no podía destacarse: "
            "véase la nota del suelo."
        )
    no_concluir.append(NO_CONCLUIR)

    bloques = ["## Resumen"]
    for titulo, elementos in zip(TITULOS, (no_respalda, respaldaria, lo_demas, no_concluir), strict=True):
        bloques += [f"### {titulo}", _lista(elementos)]
    return "\n\n".join(bloques)


# --- Notas y tablas -------------------------------------------------------------------------------


def _total_del_suelo(suelo: pd.DataFrame | None):
    if suelo is None or suelo.empty:
        return None
    total = suelo[suelo["medida"] == "total"]
    return None if total.empty else total.iloc[0]


def _al_80(potencia: pd.DataFrame, alcance: str, liga: str, medida: str, escenario: str,
           sentido: str = "") -> float | None:
    filas = potencia[
        (potencia["alcance"] == alcance) & (potencia["liga"] == liga)
        & (potencia["medida"] == medida) & (potencia["escenario"] == escenario)
        & (potencia["sentido"].fillna("") == sentido)
    ]
    if filas.empty or _falta(filas["al_80"].iloc[0]):
        return None
    return float(filas["al_80"].iloc[0])


def frase_detectable(potencia: pd.DataFrame, liga: str, medida: str) -> str:
    """El efecto detectable del colectivo de una liga y medida, para un nulo."""
    recuento = RECUENTO_FAVORABLE[medida]
    una = _al_80(potencia, "colectivo", liga, medida, "una")
    diez = _al_80(potencia, "colectivo", liga, medida, "diez_por_ciento")
    if diez is None:
        return DETECTABLE_SIN_NINGUNO.format(recuento=recuento)
    if una is None:
        return DETECTABLE_SIN_UNA.format(recuento=recuento, diez=_razon(diez))
    return DETECTABLE.format(recuento=recuento, una=_razon(una), diez=_razon(diez))


def _rango(valores: Sequence[float | None]) -> tuple[str, str] | None:
    """Las razones de las ligas, «a» o «a a b», y lo que va detrás de «o más» u «o menos»:
    «, según la liga» si cambian y «, y en alguna liga ni eso» si a alguna le falta (Corrección 1
    (árbitros)); None si ninguna liga la tiene."""
    con = sorted(v for v in valores if v is not None)
    if not con:
        return None
    cifra, detras = _razon(con[0]), ""
    if con[0] != con[-1]:
        cifra, detras = f"{_razon(con[0])} a {_razon(con[-1])}", ", según la liga"
    if len(con) < len(valores):
        detras += ", y en alguna liga ni eso"
    return cifra, detras


def frase_ninguna_destacada(potencia: pd.DataFrame, medida: str) -> str:
    """La frase del nulo del análisis individual en una medida, con el tramo más corto."""
    tramo, tramo_texto = TRAMO_DEL_NULO
    recuento = RECUENTO_FAVORABLE[medida]
    mas = _rango([_al_80(potencia, "individual", liga, medida, tramo, "mas") for liga in LIGAS])
    menos = _rango([_al_80(potencia, "individual", liga, medida, tramo, "menos") for liga in LIGAS])
    contra = _rango([_al_80(potencia, "individual", liga, medida, tramo, "contra") for liga in LIGAS])
    if mas is None:
        frase = PAREJAS["ninguna destacada sin detectable"].format(tramo=tramo_texto, recuento=recuento)
    elif menos is None:
        frase = PAREJAS["ninguna destacada sin defecto"].format(
            tramo=tramo_texto, recuento=recuento, mas=mas[0], donde_mas=mas[1]
        )
    else:
        frase = PAREJAS["ninguna destacada"].format(
            tramo=tramo_texto, recuento=recuento, mas=mas[0], donde_mas=mas[1], menos=menos[0],
            donde_menos=menos[1],
        )
    en_contra = RECUENTO_EN_CONTRA[medida]
    if contra is None:
        return f"{frase} {PAREJAS['en contra sin detectable'].format(recuento=en_contra)}"
    return f"{frase} {PAREJAS['en contra'].format(recuento=en_contra, contra=contra[0], donde_contra=contra[1])}"


def _nota_asignacion(equilibrio: pd.DataFrame) -> str:
    p_min = float(pd.to_numeric(equilibrio["p"]).min())
    lectura = NOTAS["asignacion_si"] if p_min < metodo.ALFA else NOTAS["asignacion_no"]
    return NOTAS["asignacion"].format(p_min=_decimal(p_min, 4), lectura=lectura)


def _nota_nivel(nivel: pd.DataFrame) -> str:
    colectivo = pd.to_numeric(nivel.loc[nivel["alcance"] == "colectivo", "tasa"]).dropna()
    individual = pd.to_numeric(nivel.loc[nivel["alcance"] == "individual", "tasa"]).dropna()
    return NOTAS["nivel"].format(
        min=_decimal(colectivo.min(), 4), max=_decimal(colectivo.max(), 4),
        min_i=_decimal(individual.min(), 4), max_i=_decimal(individual.max(), 4),
    )


def _nota_suelo(suelo: pd.DataFrame) -> str | None:
    total = _total_del_suelo(suelo)
    if total is None or _bool(total["aislada_posible"]):
        return None
    n = int(total["n"])
    return NOTAS["suelo"].format(
        n=_entero(n), minimo=f"1/{_entero(n + 1)}", m=_entero(total["m"]),
        k=_entero(total["en_el_suelo"]),
    )


def _nota_contraccion(parejas: pd.DataFrame) -> str:
    nota = NOTAS["contraccion"]
    ceros = []
    for (liga, medida), suyas in _orden(parejas).groupby(["liga", "medida"], sort=False):
        if len(suyas) and (pd.to_numeric(suyas["efecto"]) == 0).all():
            ceros.append(f"{LIGAS[liga]} ({_medida(medida)})")
    if ceros:
        nota += " " + NOTAS["contraccion_cero"].format(lista=_y(ceros))
    return nota


def _tabla_colectivo(principales: pd.DataFrame) -> str:
    filas = [CABECERA_COLECTIVO, "|" + "---|" * 10]
    for _, f in principales.iterrows():
        filas.append(
            f"| {LIGAS[f['liga']]} | {_medida(f['medida'])} | {f['periodo']} | "
            f"{_entero(f['partidos']) if not _falta(f['partidos']) else VACIO} | "
            f"{_entero(f['parejas']) if not _falta(f['parejas']) else VACIO} | "
            f"{_entero(f['arbitros']) if not _falta(f['arbitros']) else VACIO} | "
            f"{_decimal(f['efecto'], 3)} | {_decimal(f['p'], 4)} | "
            f"{_decimal(f['p_corregida'], 4)} | {f['veredicto']} |"
        )
    return "\n".join(filas)


def _lectura_colectivo(principales: pd.DataFrame, potencia: pd.DataFrame) -> str:
    lineas = []
    for _, f in principales.iterrows():
        liga = LIGAS[f["liga"]]
        frase = FRASES[f["veredicto"]].format(liga=liga)
        if f["veredicto"] == "no se rechaza":
            frase += " " + frase_detectable(potencia, f["liga"], f["medida"])
        if f["veredicto"] == "sin contraste":
            frase += f" Motivo: {f['motivo']}."
        lineas.append(f"- {liga}, {_medida(f['medida'])}: {frase}")
    return "\n".join(lineas)


def _tabla_parejas(destacadas: pd.DataFrame) -> str:
    filas = [CABECERA_PAREJAS, "|" + "---|" * 12]
    for _, f in destacadas.iterrows():
        filas.append(
            f"| {LIGAS[f['liga']]} | {_medida(f['medida'])} | {f['seudonimo']} | {f['equipo']} | "
            f"{_entero(f['partidos'])} | {f['temporadas']} | {_decimal(f['efecto'], 3, signo=True)} | "
            f"{_decimal(f['efecto_sin_contraer'], 3, signo=True)} | {_decimal(f['p'], 4)} | "
            f"{_decimal(f['p_corregida'], 4)} | {_decimal(f['mitad_1'], 3, signo=True)} | "
            f"{_decimal(f['mitad_2'], 3, signo=True)} |"
        )
    return "\n".join(filas)


def _tabla_repeticiones(repeticiones: pd.DataFrame) -> str:
    filas = [CABECERA_REPETICIONES, "|" + "---|" * 8]
    for _, f in repeticiones.iterrows():
        filas.append(
            f"| {LIGAS[f['liga']]} | {_medida(f['medida'])} | {f['repeticion']} | "
            f"{_decimal(f['efecto'], 3)} | {_decimal(f['p'], 4)} | {_decimal(f['p_corregida'], 4)} | "
            f"{f['veredicto']} | {f['robustez']} |"
        )
    return "\n".join(filas)


def _tabla_robustez_parejas(robustez: pd.DataFrame) -> str:
    filas = [CABECERA_ROBUSTEZ_PAREJAS, "|" + "---|" * 12]
    for _, f in robustez.iterrows():
        filas.append(
            f"| {LIGAS[f['liga']]} | {_medida(f['medida'])} | {f['seudonimo']} | {f['equipo']} | "
            f"{f['repeticion']} | {_entero(f['partidos'])} | {_decimal(f['efecto'], 3, signo=True)} | "
            f"{_decimal(f['p'], 4)} | {_decimal(f['p_corregida'], 4)} | "
            f"{'sí' if _bool(f['replica']) else 'no'} | {'sí' if _bool(f['destacada']) else 'no'} | "
            f"{f['robustez']} |"
        )
    return "\n".join(filas)


def _temporada(temporada: int) -> str:
    return f"{temporada}/{(temporada + 1) % 100:02d}"


def _nota_cobertura(cobertura) -> str:
    """La nota de cobertura y, si las hay, las ligas y temporadas con más del 2 % sin árbitro."""
    partidos, sin_arbitro, *resto = cobertura
    nota = NOTAS["cobertura"].format(partidos=_entero(partidos), sin_arbitro=_entero(sin_arbitro))
    huecos = resto[0] if resto else ()
    if not huecos:
        return nota
    por_liga: dict[str, list[int]] = {}
    for liga, temporada in huecos:
        por_liga.setdefault(liga, []).append(temporada)
    lista = "; ".join(
        f"{LIGAS[liga]}, {_y([_temporada(t) for t in temporadas])}" for liga, temporadas in por_liga.items()
    )
    return f"{nota} {NOTAS['huecos'].format(lista=lista)}"


def texto(
    colectivo: pd.DataFrame,
    parejas: pd.DataFrame,
    robustez: pd.DataFrame,
    potencia: pd.DataFrame,
    nivel: pd.DataFrame,
    equilibrio: pd.DataFrame,
    suelo: pd.DataFrame,
    ya_visto: tuple[int, int] | None,
    cobertura: tuple[int, int] | tuple[int, int, Sequence[tuple[str, int]]],
    club: str = NOMBRE_DEL_CLUB,
) -> str:
    """El texto entero de `RESULTADOS-ARBITROS.md`."""
    principales = _principales(colectivo)
    repeticiones = _orden(colectivo[colectivo["repeticion"] != "principal"], "repeticion")
    parejas_ordenadas = _orden(parejas, "seudonimo", "equipo")
    destacadas = _destacadas(parejas_ordenadas)
    fecha = colectivo["fecha"].iloc[0] if len(colectivo) else VACIO
    commit = colectivo["commit"].iloc[0] if len(colectivo) else VACIO

    bloques = [
        TITULO,
        ENTRADA,
        (f"Escrito por `exploratorio/008-arbitros/ejecucion.py` el {fecha}, con el commit {commit}. "
        "Las tablas completas están en `exploratorio/008-arbitros/`."),
        resumen(colectivo, parejas, club, suelo),
        "## Test colectivo",
        "\n".join([
            "- " + _nota_cobertura(cobertura),
            "- " + _nota_asignacion(equilibrio),
            "- " + _nota_nivel(nivel),
        ]),
        _tabla_colectivo(principales),
        _lectura_colectivo(principales, potencia),
        "## Parejas",
    ]
    notas = [_nota_suelo(suelo), _nota_contraccion(parejas),
             NOTAS["ya_visto ninguna"] if ya_visto is None
             else NOTAS["ya_visto"].format(k_destacadas=ya_visto[0], k_otras=ya_visto[1])]
    bloques.append("\n".join(f"- {n}" for n in notas if n))
    if len(destacadas):
        bloques += [_tabla_parejas(destacadas), PAREJAS["destacada"]]
    else:
        bloques.append("\n".join(
            f"- {_medida(medida).capitalize()}: {frase_ninguna_destacada(potencia, medida)}"
            for medida in metodo.MEDIDAS
        ))
    bloques += [PAREJAS["las demás"], "## Robustez"]
    bloques.append(_tabla_repeticiones(repeticiones) if len(repeticiones) else NINGUNA)
    robustez = _orden(robustez, "seudonimo", "equipo", "repeticion")
    bloques.append(_tabla_robustez_parejas(robustez) if len(robustez) else SIN_ROBUSTEZ_DE_PAREJAS)
    return "\n\n".join(bloques) + "\n"
