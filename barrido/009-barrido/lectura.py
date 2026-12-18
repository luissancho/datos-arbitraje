"""La lectura fijada del barrido y el texto de `RESULTADOS-BARRIDO.md` (plan 6b, precisión 20 y
anexo).

Las frases se fijan antes de ver ninguna celda y no se retocan después de la etiqueta. El texto
empieza por «Exploratorio.»; después van los hallazgos con la calibración al lado y el resumen en
este orden: lo que no respalda la sospecha que motiva el trabajo, lo que la respaldaría, lo demás
en cualquier sentido y con cualquier club, y lo que no se puede concluir. Las celdas van en el
orden en que llegan, que es el de la rejilla (liga, club, medida, ventana), nunca por resultado.

Entradas: `celdas` y `robustez`, ya con nombre (columnas de `nombres.TABLAS`), y las tablas de la
parte II: `calibracion` (`calibracion.COLUMNAS_CALIBRACION`, con la fila «total»), `nivel`
(`calibracion.COLUMNAS_NIVEL`) y `potencia` (`potencia.COLUMNAS`).
"""

from __future__ import annotations

from collections.abc import Sequence

import pandas as pd
from metodo import DESTACADA, SIN_CONTRASTE, N, Q, a_la_vez
from nombres import exigir_sin_codigos

from arbitraje.desvelado import NOMBRE_DEL_CLUB
from arbitraje.esquema import LIGAS
from arbitraje.lectura import PUESTO, RECUENTO_FAVORABLE
from arbitraje.tabla import MEDIDAS

TITULO = "# Resultados exploratorios: barrido"
ENTRADA = (
    "Exploratorio. El barrido es exploratorio por protocolo (sección 8): mira, en todo club de las "
    "cinco ligas, cada medida y toda ventana de 1, 3 y 5 temporadas, si el trato se aparta de lo "
    "esperable para un equipo de su nivel. Ningún hallazgo se presenta como confirmación: es una "
    "hipótesis que habría que confirmar con partidos que no se hayan usado para encontrarla. El "
    "método se fijó antes de ver ninguna celda, pero no es ciego a los nombres: la sal es pública "
    "desde el 11 de diciembre de 2026, y los contrastes A, B y C y el análisis de árbitros ya se "
    "conocían. Los contrastes confirmatorios están en `RESULTADOS.md`."
)
ESCRITO = (
    "Escrito por `barrido/009-barrido/ejecucion.py` el {fecha}, con el commit {commit}. Las tablas "
    "completas están en `barrido/009-barrido/`."
)
HALLAZGOS = (
    "De {m} celdas con valor p, superan la corrección {destacadas}, de {pares} parejas distintas de "
    "club y medida. Sin ningún efecto, en {n_sim} conjuntos simulados superaron la corrección {media} "
    "celdas de media (entre {p5} y {p95} en el 90 % central), y en {proporcion} de los conjuntos se "
    "destacó alguna."
)
TITULOS = (
    "Lo que no respalda la sospecha que motiva el trabajo",
    "Lo que la respaldaría",
    "Lo demás, en cualquier sentido y con cualquier club",
    "Lo que no se puede concluir",
)
NINGUNA = "Ninguna."
DEL_CLUB = "{club}, {medida}: {n} {celdas} con valor p, {sin_destacar} sin destacar."
MISMOS_PARTIDOS = (
    "Las celdas del FC Barcelona usan los mismos partidos que los contrastes A y B de "
    "`RESULTADOS.md`: no son una comprobación independiente y no los sustituyen."
)
_EXPLORATORIO = (
    "Exploratorio: no indica causa ni intención y habría que confirmarlo con otros partidos."
)
DESTACADAS: dict[str, str] = {
    "favorable": (
        "Se destaca: {club}, {medida}, {temporadas}. Trato más favorable que el esperable para un "
        "equipo de su nivel: {efecto} por partido en {partidos} partidos; p corregida {p_corregida} "
        "sobre {m} celdas; puesto {puesto} de {clubes}. " + _EXPLORATORIO
    ),
    "desfavorable": (
        "Se destaca: {club}, {medida}, {temporadas}. Trato menos favorable que el esperable para un "
        "equipo de su nivel: {efecto} por partido en {partidos} partidos; p corregida {p_corregida} "
        "sobre {m} celdas; puesto {puesto} de {clubes}. " + _EXPLORATORIO
    ),
}
# En el resumen, cada destacada en corto; la frase entera va en «Celdas destacadas».
CORTA = "{club}, {medida}, {temporadas}: trato {sentido} que el esperable, {efecto} por partido, p corregida {p_corregida}."
SENTIDO_CORTO = {"favorable": "más favorable", "desfavorable": "menos favorable"}
# Detrás de una destacada que coincide con una cifra ya vista (D4, D6 y sección 12 del protocolo).
YA_VISTO_CELDA: dict[str, str] = {
    "una": (
        "Coincide con la cifra ya vista n.º {numeros} de `ya_visto.csv`: es una comprobación de datos "
        "ya publicados, no un hallazgo."
    ),
    "varias": (
        "Coincide con las cifras ya vistas n.º {numeros} de `ya_visto.csv`: es una comprobación de "
        "datos ya publicados, no un hallazgo."
    ),
}
NULO: dict[str, str] = {
    "inicio": "Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con {ventana} ",
    "favor": "solo se vería que {recuento} se multiplican por {mas} o más{donde}",
    "favor sin detectable": "no se vería ni que {recuento} se multiplicaran por 5",
    "contra": ", y en contra, solo que {contra} se multiplican por {mas_contra} o más{donde}",
    "contra sin detectable": ", y en contra, ni que {contra} se multiplicaran por 5",
    "favor sin rango": (
        "no se vería ni que {recuento} se multiplicaran por 5, salvo en una o dos celdas de alguna liga"
    ),
    "contra sin rango": (
        ", y en contra, ni que {contra} se multiplicaran por 5, salvo en una o dos celdas de alguna liga"
    ),
    "alguna liga": ", y en alguna liga ni eso",
    "alguna liga pocas": ", y en alguna liga ni eso salvo en una o dos celdas",
    "alguna liga las dos": ", y en alguna liga ni eso, o solo en una o dos celdas",
}
# El recuento que perjudica al club: el otro recuento del saldo. Los penaltis por tiro no tienen
# saldo y no tienen recuento en contra.
RECUENTO_EN_CONTRA: dict[str, str] = {
    "penaltis": "los penaltis en contra",
    "expulsiones": "las expulsiones propias",
    "amarillas_por_falta": "las amarillas por falta propias",
    "faltas": "las faltas propias",
}
SIN_CONTRASTE_N = (
    "{n} {celdas} sin contraste, por tener menos comparables que temporadas; su motivo está en "
    "`celdas.csv`."
)
NO_PODIAN = (
    "{n} {celdas} con valor p no {podian} destacarse solas, por su suelo: véanse las notas del suelo y "
    "del valor p por clubes."
)
LAS_DEMAS = (
    "Las demás celdas, destacadas o no, están en `celdas.csv`. Que una celda no se destaque no indica "
    "que el trato sea normal."
)
NOTAS: dict[str, str] = {
    "suelo": (
        "**Suelo.** Con {n} conjuntos el valor p de una celda no baja de {minimo}, y con {m} celdas una "
        "sola se destaca si al menos {a_la_vez} quedan a la vez en ese valor: una celda aislada no "
        "podía destacarse."
    ),
    "suelo sin ninguna": (
        "**Suelo.** Con {n} conjuntos el valor p de una celda no baja de {minimo}, y con {m} celdas no "
        "se destaca ninguna aunque queden todas a la vez en ese valor: una celda aislada no podía "
        "destacarse."
    ),
    "por_clubes": (
        "**Por clubes.** En {n_clubes} {celdas} decide el valor p por clubes, porque las temporadas de un "
        "mismo club se parecen entre sí; con {c_clubes} clubes comparables no baja de "
        "{p_min}: {cuantas} no {podian} destacarse {como}."
    ),
    "calibracion": (
        "**Calibración.** La calibración simula con el modelo, que por construcción acierta: no recoge "
        "lo que el modelo no capta, como el estilo de juego, ni que las temporadas de un mismo club se "
        "parezcan entre sí. Donde se parecen poco, con la correlación entre 0 y 0,2, el valor p de los "
        "conjuntos sigue siendo algo optimista."
    ),
    "solape": (
        "**Solape.** Las ventanas se solapan: una sola temporada extrema puede hacer destacar una celda "
        "de una temporada, varias de tres y varias de cinco del mismo club y medida. Por eso se dan "
        "también las parejas distintas de club y medida."
    ),
    "una_temporada": (
        "**Una temporada y por clubes.** En {n_una} {celdas} de una temporada decide el valor p por "
        "clubes, que compara esa temporada con el total de varias temporadas de cada club comparable: "
        "es una comparación conservadora."
    ),
    "comparables": (
        "**Comparables.** Los partidos del club entran en sus comparables por la fila del rival: el "
        "protocolo solo excluye sus club-temporadas."
    ),
    "intervalo": (
        "**Intervalo.** Con una temporada no hay intervalo; con tres, sale de solo tres temporadas."
    ),
    "puesto": "**Puesto.** " + PUESTO,
    "ya_visto": (
        "**Lo ya visto.** De las cifras de clubes que el autor conocía (secciones 7, 8 y 10 de "
        "`docs/hechos-verificados.md`), {k_destacadas} {coinciden} con una celda destacada y {k_otras} "
        "con una que no lo está: se presentan como comprobación de datos ya publicados, no como "
        "hallazgo. Los contrastes A, B y C y el análisis de árbitros ya estaban vistos."
    ),
    "ya_visto ninguna": (
        "**Lo ya visto.** Ninguna de las cifras de clubes que el autor conocía (secciones 7, 8 y 10 de "
        "`docs/hechos-verificados.md`) coincide con una celda. Los contrastes A, B y C y el análisis de "
        "árbitros ya estaban vistos."
    ),
    "nivel": (
        "**Nivel.** Sin ningún efecto, una celda quedó por debajo de 0,05 sin corregir entre {min} y "
        "{max} de las veces, según la medida y la ventana."
    ),
}
# Las piezas de la nota «Por clubes»: cuántas de esas celdas no podían destacarse, y si no podían ni
# en grupo (su valor p mínimo pasa de 0,05) o solo no podían solas.
POR_CLUBES: dict[str, str] = {
    "la única": "esa celda",
    "todas": "esas celdas",
    "algunas": "{n_no} de esas celdas",
    "ninguno": "en ningún sentido",
    "solas": "solas",
    "entre": "entre {c_min} y {c_max}",
}
ROBUSTEZ = (
    "De {n} repeticiones de robustez, {cambian} {cambian_v} entre destacarse y no destacarse, {signo} "
    "{signo_v} el signo del efecto de una celda destacada y {sin} {sin_v} sin contraste, con su motivo en "
    "`robustez.csv`. Cada repetición rehace la corrección con ella en el lugar de la principal y no la "
    "sustituye; todas están en `robustez.csv`. Las que tocan una celda destacada, antes o después:"
)
CABECERA_ROBUSTEZ = (
    "| liga | club | medida | temporadas | repetición | efecto | p corregida | veredicto | principal |\n"
    "|---|---|---|---|---|---|---|---|---|"
)
VACIO = "—"


# --- Formato --------------------------------------------------------------------------------------


def _falta(valor: object) -> bool:
    return valor is None or valor == "" or (isinstance(valor, float) and pd.isna(valor))


def _decimal(valor: float, decimales: int, *, signo: bool = False) -> str:
    if _falta(valor):
        return VACIO
    return f"{float(valor):{'+' if signo else ''}.{decimales}f}".replace(".", ",")


def _cifra(valor: float) -> str:
    """Una cifra sin ceros de más: 4, 1,75, 0,04."""
    texto = f"{float(valor):.2f}".rstrip("0").rstrip(".")
    return texto.replace(".", ",")


def _media(valor: float) -> str:
    """Una media sin redondearla a cero: «menos de 0,01» si es positiva y no llega."""
    return "menos de 0,01" if 0 < float(valor) < 0.005 else _cifra(valor)


def _entero(valor: int) -> str:
    if _falta(valor):
        return VACIO
    return f"{int(valor):,}".replace(",", ".")


def _medida(medida: str) -> str:
    return medida.replace("_", " ")


def _bool(valor: object) -> bool:
    return str(valor).strip().lower() in {"true", "1", "sí", "si"}


def _celdas(n: int) -> str:
    return "celda" if n == 1 else "celdas"


def _verbo(n: int, singular: str, plural: str) -> str:
    return singular if int(n) == 1 else plural


def _ventana(k: int) -> str:
    return f"{k} temporada" if int(k) == 1 else f"{k} temporadas"


def _lista(elementos: Sequence[str]) -> str:
    return "\n".join(f"- {e}" for e in elementos) if elementos else NINGUNA


def periodo(desde: int, hasta: int) -> str:
    """Las temporadas de una celda: «2015/16» o «2015/16–2017/18»."""

    def una(t: int) -> str:
        return f"{t}/{(t + 1) % 100:02d}"

    return una(desde) if desde == hasta else f"{una(desde)}–{una(hasta)}"


def _con_p(celdas: pd.DataFrame) -> pd.Series:
    return pd.to_numeric(celdas["p_decide"], errors="coerce").notna()


def _destacadas(celdas: pd.DataFrame) -> pd.DataFrame:
    return celdas[celdas["veredicto"] == DESTACADA]


def _sentido(fila) -> str:
    return "favorable" if float(fila["efecto"]) > 0 else "desfavorable"


def _valores(fila, m: int) -> dict[str, str]:
    return {
        "club": fila["club"], "medida": _medida(fila["medida"]),
        "temporadas": periodo(int(fila["desde"]), int(fila["hasta"])),
        "efecto": _decimal(fila["efecto"], 3, signo=True), "partidos": _entero(fila["partidos"]),
        "p_corregida": _decimal(fila["p_corregida"], 4), "m": _entero(m),
        "puesto": _entero(fila["puesto"]), "clubes": _entero(int(fila["clubes"]) + 1),
    }  # fmt: skip


def _ya_visto(fila) -> str:
    """Lo que va detrás de una destacada que coincide con una cifra ya vista; nada si no coincide."""
    marca = fila.get("ya_visto")
    if _falta(marca):
        return ""
    numeros = [n.strip() for n in str(marca).split(",")]
    juntos = numeros[0] if len(numeros) == 1 else f"{', '.join(numeros[:-1])} y {numeros[-1]}"
    return " " + YA_VISTO_CELDA["una" if len(numeros) == 1 else "varias"].format(numeros=juntos)


def frase_destacada(fila, m: int) -> str:
    return DESTACADAS[_sentido(fila)].format(**_valores(fila, m)) + _ya_visto(fila)


def _corta(fila, m: int) -> str:
    return CORTA.format(**_valores(fila, m), sentido=SENTIDO_CORTO[_sentido(fila)]) + _ya_visto(fila)


# --- Hallazgos y resumen --------------------------------------------------------------------------


def hallazgos(celdas: pd.DataFrame, calibracion: pd.DataFrame) -> str:
    destacadas = _destacadas(celdas)
    total = calibracion[calibracion["medida"].astype(str) == "total"].iloc[0]
    pares = destacadas[["liga", "club", "medida"]].drop_duplicates()
    return HALLAZGOS.format(
        m=_entero(int(_con_p(celdas).sum())), destacadas=_entero(len(destacadas)),
        pares=_entero(len(pares)), n_sim=_entero(total["n_sim"]), media=_media(total["media"]),
        p5=_cifra(total["p5"]), p95=_cifra(total["p95"]),
        proporcion=f"el {_cifra(100 * float(total['alguna']))} %",
    )  # fmt: skip


def _detectable(potencia: pd.DataFrame, medida: str, ventana: int, sentido: str) -> tuple[str | None, str, bool]:
    """La razón por su extremo alto entre ligas (None si ninguna liga tiene rango), lo que va detrás
    de «o más» y si en alguna liga llegan solo una o dos celdas. Las ligas sin celdas con contraste
    no cuentan. Se detiene si a `potencia.csv` le falta la medida y ventana, o si una fila no cuadra."""
    filas = potencia[
        (potencia["medida"] == medida) & (pd.to_numeric(potencia["ventana"], errors="coerce") == ventana)
        & (potencia["sentido"] == sentido)
    ]  # fmt: skip
    filas = filas[pd.to_numeric(filas["celdas"]) > 0]
    if filas.empty:
        raise ValueError(f"potencia.csv no tiene celdas con contraste de {medida}, {ventana}, {sentido}")
    llegan = pd.to_numeric(filas["con_detectable"])
    valores = pd.to_numeric(filas["detectable_max"], errors="coerce")
    if ((llegan >= 3) != valores.notna()).any():
        raise ValueError(f"potencia.csv no cuadra en {medida}, {ventana}, {sentido}")
    ninguna, pocas = bool((llegan == 0).any()), bool(llegan.between(1, 2).any())
    if valores.isna().all():
        return None, "", pocas
    donde = {(False, False): "", (True, False): NULO["alguna liga"], (False, True): NULO["alguna liga pocas"],
             (True, True): NULO["alguna liga las dos"]}[(ninguna, pocas)]  # fmt: skip
    return _cifra(valores.max()), donde, pocas


def frase_nulo(potencia: pd.DataFrame, medida: str, ventana: int) -> str:
    """La frase de una medida y ventana sin ninguna celda destacada, con el efecto detectable."""
    frase = NULO["inicio"].format(ventana=_ventana(ventana))
    mas, donde, pocas = _detectable(potencia, medida, ventana, "favor")
    recuento = RECUENTO_FAVORABLE[medida]
    if mas is None:
        frase += NULO["favor sin rango" if pocas else "favor sin detectable"].format(recuento=recuento)
    else:
        frase += NULO["favor"].format(recuento=recuento, mas=mas, donde=donde)
    if medida in RECUENTO_EN_CONTRA:
        mas, donde, pocas = _detectable(potencia, medida, ventana, "contra")
        en_contra = RECUENTO_EN_CONTRA[medida]
        if mas is None:
            frase += NULO["contra sin rango" if pocas else "contra sin detectable"].format(contra=en_contra)
        else:
            frase += NULO["contra"].format(contra=en_contra, mas_contra=mas, donde=donde)
    return frase + "."


def resumen(celdas: pd.DataFrame, potencia: pd.DataFrame, club: str = NOMBRE_DEL_CLUB) -> str:
    """Las cuatro listas del resumen, en el orden de la precisión 20."""
    m = int(_con_p(celdas).sum())
    destacadas = _destacadas(celdas)
    del_club = destacadas[destacadas["club"] == club]
    de_otros = destacadas[destacadas["club"] != club]

    no_respalda = []
    for medida in MEDIDAS:
        suyas = celdas[(celdas["club"] == club) & (celdas["medida"] == medida) & _con_p(celdas)]
        n = len(suyas)
        no_respalda.append(DEL_CLUB.format(
            club=club, medida=_medida(medida), n=n, celdas=_celdas(n),
            sin_destacar=n - len(_destacadas(suyas)),
        ))  # fmt: skip
    no_respalda += [_corta(f, m) for _, f in del_club.iterrows() if _sentido(f) == "desfavorable"]
    respaldaria = [_corta(f, m) for _, f in del_club.iterrows() if _sentido(f) == "favorable"]
    lo_demas = [_corta(f, m) for _, f in de_otros.iterrows()]

    no_concluir = []
    sin_contraste = int((celdas["veredicto"] == SIN_CONTRASTE).sum())
    if sin_contraste:
        no_concluir.append(SIN_CONTRASTE_N.format(n=_entero(sin_contraste), celdas=_celdas(sin_contraste)))
    no_podian = int((_con_p(celdas) & ~celdas["podia_destacar"].map(_bool)).sum())
    if no_podian:
        no_concluir.append(NO_PODIAN.format(
            n=_entero(no_podian), celdas=_celdas(no_podian), podian=_verbo(no_podian, "podía", "podían")
        ))  # fmt: skip
    ventanas = pd.to_numeric(celdas["ventana"])
    for medida in MEDIDAS:
        for ventana in sorted(ventanas[celdas["medida"] == medida].unique()):
            del_grupo = (celdas["medida"] == medida) & (ventanas == ventana)
            if del_grupo.any() and not (celdas.loc[del_grupo, "veredicto"] == DESTACADA).any():
                nulo = frase_nulo(potencia, medida, int(ventana))
                no_concluir.append(f"{_medida(medida).capitalize()}. {nulo}")

    bloques = ["## Resumen"]
    listas = (no_respalda, respaldaria, lo_demas, no_concluir)
    for i, (titulo, elementos) in enumerate(zip(TITULOS, listas, strict=True)):
        bloques += [f"### {titulo}", _lista(elementos)]
        if i == 0:
            bloques.append(MISMOS_PARTIDOS)
    return "\n\n".join(bloques)


# --- Notas ----------------------------------------------------------------------------------------


def _nota_suelo(celdas: pd.DataFrame, n: int) -> str | None:
    m = int(_con_p(celdas).sum())
    minimo = 1 / (n + 1)
    if m == 0 or minimo < Q / m:
        return None
    j = a_la_vez(m, minimo)
    valores = {"n": _entero(n), "minimo": f"1/{_entero(n + 1)}", "m": _entero(m)}
    if j is None:
        return NOTAS["suelo sin ninguna"].format(**valores)
    return NOTAS["suelo"].format(**valores, a_la_vez=_entero(j))


def _nota_por_clubes(celdas: pd.DataFrame) -> str | None:
    suyas = celdas[_con_p(celdas) & celdas["por_clubes"].map(_bool)]
    if suyas.empty:
        return None
    clubes = pd.to_numeric(suyas["clubes"])
    no_podian = ~suyas["podia_destacar"].map(_bool)
    n_no = int(no_podian.sum())
    if n_no == 0:
        return None
    # Ni en grupo: el valor p mínimo de cada una de esas celdas, 1/(clubes + 1), no baja de q, y la
    # regla es estricta (con 19 clubes, 1/20 es 0,05).
    ni_en_grupo = 1 / (float(clubes[no_podian].max()) + 1) >= Q
    if n_no == len(suyas):
        cuantas = POR_CLUBES["la única" if n_no == 1 else "todas"]
    else:
        cuantas = POR_CLUBES["algunas"].format(n_no=_entero(n_no))
    return NOTAS["por_clubes"].format(
        n_clubes=_entero(len(suyas)), celdas=_celdas(len(suyas)), c_clubes=_rango_de_clubes(clubes), p_min=_decimal(1 / (clubes.max() + 1), 4), cuantas=cuantas,
        como=POR_CLUBES["ninguno" if ni_en_grupo else "solas"], podian=_verbo(n_no, "podía", "podían"),
    )  # fmt: skip


def _rango_de_clubes(clubes: pd.Series) -> str:
    """«entre 17 y 40», o «19» si todas esas celdas tienen los mismos clubes comparables."""
    if clubes.min() == clubes.max():
        return _entero(clubes.min())
    return POR_CLUBES["entre"].format(c_min=_entero(clubes.min()), c_max=_entero(clubes.max()))


def _nota_una_temporada(celdas: pd.DataFrame) -> str | None:
    una = celdas[_con_p(celdas) & celdas["por_clubes"].map(_bool) & (pd.to_numeric(celdas["ventana"]) == 1)]
    if una.empty:
        return None
    return NOTAS["una_temporada"].format(n_una=_entero(len(una)), celdas=_celdas(len(una)))


def _cifras(marcas: pd.Series) -> int:
    return sum(len(str(m).split(", ")) for m in marcas if not _falta(m))


def _nota_ya_visto(celdas: pd.DataFrame) -> str:
    destacada = celdas["veredicto"] == DESTACADA
    k_destacadas, k_otras = _cifras(celdas.loc[destacada, "ya_visto"]), _cifras(celdas.loc[~destacada, "ya_visto"])
    if k_destacadas + k_otras == 0:
        return NOTAS["ya_visto ninguna"]
    return NOTAS["ya_visto"].format(
        k_destacadas=_entero(k_destacadas), k_otras=_entero(k_otras),
        coinciden="coincide" if k_destacadas == 1 else "coinciden",
    )  # fmt: skip


def _nota_nivel(nivel: pd.DataFrame) -> str:
    tasas = pd.to_numeric(nivel.loc[nivel["decide"].isin(["conjuntos", "puesto"]), "tasa"]).dropna()
    return NOTAS["nivel"].format(min=_decimal(tasas.min(), 4), max=_decimal(tasas.max(), 4))


def notas(celdas: pd.DataFrame, nivel: pd.DataFrame, n: int) -> str:
    lista = [
        _nota_suelo(celdas, n), _nota_por_clubes(celdas), NOTAS["calibracion"], NOTAS["solape"],
        _nota_una_temporada(celdas), NOTAS["comparables"], NOTAS["intervalo"], NOTAS["puesto"],
        _nota_ya_visto(celdas), _nota_nivel(nivel),
    ]  # fmt: skip
    return "\n".join(f"- {nota}" for nota in lista if nota)


# --- Robustez -------------------------------------------------------------------------------------


def _signo(valor: object) -> int | None:
    if _falta(valor):
        return None
    return (float(valor) > 0) - (float(valor) < 0)


def robustez_texto(celdas: pd.DataFrame, robustez: pd.DataFrame) -> str:
    """Cuántas repeticiones pasan de destacarse a no destacarse o al revés, cuántas cambian el signo
    de una celda destacada y cuántas quedan sin contraste; y la tabla de las que tocan una celda
    destacada, antes o después. Cada repetición se casa con su celda por la liga, el club, la medida
    y las temporadas."""
    principal = {
        (f["liga"], f["club"], f["medida"], periodo(int(f["desde"]), int(f["hasta"]))): f
        for _, f in celdas.iterrows()
    }  # fmt: skip
    cambian, signo, sin, filas = 0, 0, 0, []
    for _, r in robustez.iterrows():
        suya = principal.get((r["liga"], r["club"], r["medida"], r["temporadas"]))
        if suya is None:
            raise ValueError("una repetición no tiene su celda principal")
        destacada, era = r["veredicto"] == DESTACADA, suya["veredicto"] == DESTACADA
        queda_sin = r["veredicto"] == SIN_CONTRASTE and suya["veredicto"] != SIN_CONTRASTE
        s_rep, s_pri = _signo(r["efecto"]), _signo(suya["efecto"])
        cambia_signo = era and s_rep is not None and s_pri is not None and s_rep != s_pri
        cambian += not queda_sin and destacada != era
        signo += cambia_signo
        sin += queda_sin
        if (era or destacada) and (r["veredicto"] != suya["veredicto"] or cambia_signo):
            filas.append(
                f"| {LIGAS[r['liga']]} | {r['club']} | {_medida(r['medida'])} | {r['temporadas']} | "
                f"{r['repeticion']} | {_decimal(r['efecto'], 3, signo=True)} | "
                f"{_decimal(r['p_corregida'], 4)} | {r['veredicto']} | "
                f"{suya['veredicto']}, {_decimal(suya['efecto'], 3, signo=True)} |"
            )
    cabeza = ROBUSTEZ.format(
        n=_entero(len(robustez)), cambian=_entero(cambian), signo=_entero(signo), sin=_entero(sin),
        cambian_v=_verbo(cambian, "cambia", "cambian"), signo_v=_verbo(signo, "cambia", "cambian"),
        sin_v=_verbo(sin, "queda", "quedan"),
    )
    cuerpo = "\n".join([CABECERA_ROBUSTEZ, *filas]) if filas else NINGUNA
    return f"{cabeza}\n\n{cuerpo}"


# --- El texto entero ------------------------------------------------------------------------------


def texto(
    celdas: pd.DataFrame,
    robustez: pd.DataFrame,
    calibracion: pd.DataFrame,
    nivel: pd.DataFrame,
    potencia: pd.DataFrame,
    n: int = N,
    club: str = NOMBRE_DEL_CLUB,
) -> str:
    """El texto entero de `RESULTADOS-BARRIDO.md`. Se detiene si lleva un código de la capa ciega."""
    m = int(_con_p(celdas).sum())
    destacadas = _destacadas(celdas)
    fecha = celdas["fecha"].iloc[0] if len(celdas) else VACIO
    commit = celdas["commit"].iloc[0] if len(celdas) else VACIO
    bloques = [
        TITULO,
        ENTRADA,
        ESCRITO.format(fecha=fecha, commit=commit),
        hallazgos(celdas, calibracion),
        resumen(celdas, potencia, club),
        "## Notas",
        notas(celdas, nivel, n),
        "## Celdas destacadas",
        "\n\n".join(frase_destacada(f, m) for _, f in destacadas.iterrows()) if len(destacadas) else NINGUNA,
        LAS_DEMAS,
        "## Robustez",
        robustez_texto(celdas, robustez),
    ]
    return exigir_sin_codigos("\n\n".join(bloques) + "\n")
