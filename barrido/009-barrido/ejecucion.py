"""La ejecución única del barrido (plan 6b, precisiones 4 a 10, 18, 20 y 21, y decisión D7).

Exige antes de nada las tres etiquetas y las entradas (`congelado_barrido.exigir`) y la sal sellada.
Calcula todo en memoria: cada celda de la rejilla con `metodo.celda`, el suelo y una sola
corrección de Benjamini-Hochberg sobre todas las celdas con valor p; comprueba que en cada celda
decide el mismo valor p que dijo `decide.parquet`, que es el que siguió la calibración; repite las
celdas que D7 manda repetir, cada repetición con la familia rehecha con ella en el lugar de la
principal; pone nombre a los clubes con la sal y marca lo ya visto. Escribe al final, todo o nada:
`RESULTADOS-BARRIDO.md` en la raíz y, en esta carpeta, `celdas.csv` y `robustez.csv`. Por el
terminal solo salen líneas de avance, sin cifras.

Repeticiones (D7): las de la sección 4 (`sin_recambio`, `sin_publico`, `sin_completadas` y
`con_estadisticas`) en toda celda cuya ventana tenga una liga y temporada afectada; `con_tiros`, en
las destacadas. Las afectadas por una variante que quita temporadas son las que tiene la principal
y le faltan a la variante; las de `con_estadisticas`, las de `consolidar.ALTERNATIVAS`. Qué
variantes hay de cada medida lo dice `modelo.csv`.

Uso:
    python barrido/009-barrido/ejecucion.py                      # la ejecución única
    python barrido/009-barrido/ejecucion.py --fecha AAAA-MM-DD   # la reproduce
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import congelado_barrido
import lectura
import metodo
import nombres
import pandas as pd
import rejilla
from calibracion import CLAVES_CELDA, COLUMNAS_CALIBRACION, COLUMNAS_NIVEL, N_SIM, _decide
from metodo import COLUMNAS_OPCIONES, PROTOCOLO, SIN_CONTRASTE, Opciones
from potencia import COLUMNAS as COLUMNAS_POTENCIA

from arbitraje import agregados, ciego, desvelado, placebos
from arbitraje.consolidar import ALTERNATIVAS
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS

CARPETA = Path("barrido") / "009-barrido"
RESULTADOS = Path("RESULTADOS-BARRIDO.md")
DECIDE = Path("datos") / "barrido" / "decide.parquet"
PRINCIPAL = "principal"
CON_TIROS = "con_tiros"
SECCION_4 = ("sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas")
REPETICIONES = (*SECCION_4, CON_TIROS)
TIPO = "exploratorio"
PARTE_II = {
    nombre: (*columnas, *COLUMNAS_OPCIONES)
    for nombre, columnas in (("calibracion", COLUMNAS_CALIBRACION), ("nivel", COLUMNAS_NIVEL),
                             ("potencia", COLUMNAS_POTENCIA))
}  # fmt: skip


class Incoherente(Exception):
    """El valor p que decide en una celda no es el que dijo `decide.parquet`, o las tablas de la
    parte II no son las del método que se ejecuta."""


@dataclass(frozen=True)
class Datos:
    """Todo lo que lee la ejecución. `saldos` va por (medida, repetición)."""

    raiz: Path
    medidas: tuple[str, ...]
    saldos: Mapping[tuple[str, str], pd.DataFrame]
    modelo: pd.DataFrame
    tasas: pd.DataFrame
    dominios: pd.DataFrame
    equipos: pd.DataFrame
    ya_visto: pd.DataFrame
    decide: pd.DataFrame | None
    parte_ii: Mapping[str, pd.DataFrame]


def _fichero_de_saldos(medida: str, variante: str, especificacion: str) -> str:
    sufijo = "" if especificacion == "base" else f"_{especificacion}"
    return f"saldos_liga_{medida}_{variante}{sufijo}.parquet"


def repeticiones_del_modelo(modelo: pd.DataFrame) -> dict[tuple[str, str], str]:
    """De (medida, repetición) al fichero de saldos, según `modelo.csv`: la principal y las de D7."""
    salida = {}
    de_liga = modelo[(modelo["ambito"] == "liga") & modelo["medida"].isin(list(MEDIDAS))]
    for fila in de_liga.itertuples(index=False):
        if fila.especificacion == "base" and fila.variante in (PRINCIPAL, *SECCION_4):
            repeticion = fila.variante
        elif fila.variante == PRINCIPAL and fila.especificacion == CON_TIROS:
            repeticion = CON_TIROS
        else:
            continue
        salida[(fila.medida, repeticion)] = _fichero_de_saldos(fila.medida, fila.variante, fila.especificacion)
    return salida


def cargar(raiz: Path = RAIZ, *, medidas: Sequence[str] = tuple(MEDIDAS), parte_ii: bool = True) -> Datos:
    """Lee las entradas de las medidas pedidas, que por defecto son las cinco; se detiene si a alguna
    le falta su ajuste principal en `modelo.csv`."""
    modelo = pd.read_csv(raiz / "analisis" / "004-elo-y-modelo" / "modelo.csv")
    ficheros = repeticiones_del_modelo(modelo)
    faltan = [m for m in medidas if (m, PRINCIPAL) not in ficheros]
    if faltan:
        raise ValueError(f"modelo.csv no tiene el ajuste principal de {', '.join(faltan)}")
    del_modelo = raiz / "datos" / "modelo"
    carpeta = raiz / CARPETA
    decide = raiz / DECIDE
    return Datos(
        raiz=raiz,
        medidas=tuple(medidas),
        saldos={c: pd.read_parquet(del_modelo / f) for c, f in ficheros.items() if c[0] in medidas},
        modelo=modelo,
        tasas=pd.read_csv(raiz / "analisis" / "003-tasas-base" / "tasas.csv"),
        dominios=pd.read_parquet(del_modelo / "dominio.parquet"),
        equipos=pd.read_csv(raiz / "datos" / "equivalencias" / "equipos.csv"),
        ya_visto=nombres.leer_ya_visto(carpeta / "ya_visto.csv"),
        decide=pd.read_parquet(decide) if decide.exists() else None,
        parte_ii={
            nombre: pd.read_csv(carpeta / f"{nombre}.csv") if parte_ii and (carpeta / f"{nombre}.csv").exists()
            else pd.DataFrame(columns=list(columnas))
            for nombre, columnas in PARTE_II.items()
        },
    )


# --- Las celdas -----------------------------------------------------------------------------------


def la_rejilla(datos: Datos) -> pd.DataFrame:
    return rejilla.celdas({m: datos.saldos[(m, PRINCIPAL)] for m in datos.medidas}, datos.tasas)


def _calcular(rejilla_: pd.DataFrame, tablas: Mapping[str, pd.DataFrame], dominios: pd.DataFrame,
              opciones: Opciones) -> pd.DataFrame:  # fmt: skip
    filas = [
        metodo.celda(tablas[c.medida], dominios, c.equipo, int(c.desde), int(c.hasta), opciones=opciones)
        for c in rejilla_.itertuples(index=False)
    ]
    return pd.concat([rejilla_, pd.DataFrame(filas, index=rejilla_.index)], axis=1)


def comprobar_decision(celdas: pd.DataFrame, decide: pd.DataFrame, opciones: Opciones) -> None:
    """Se detiene si en alguna celda no decide el valor p que dijo `decide`, o si falta alguna."""
    por_celda = decide.set_index(CLAVES_CELDA)
    if len(por_celda) != len(celdas):
        raise Incoherente("la decisión no tiene las mismas celdas que la rejilla")
    for fila in celdas.itertuples(index=False):
        clave = tuple(getattr(fila, c) for c in CLAVES_CELDA)
        if clave not in por_celda.index:
            raise Incoherente("a una celda le falta su decisión")
        suya = por_celda.loc[clave]
        sin_contraste = fila.veredicto == SIN_CONTRASTE
        if bool(suya["sin_contraste"]) != sin_contraste:
            raise Incoherente("una celda tiene otro contraste que el decidido")
        if sin_contraste:
            continue
        esperado = _decide(bool(suya["por_clubes"]), int(fila.ventana), opciones) == "clubes"
        if bool(fila.por_clubes) != esperado:
            raise Incoherente("en una celda decide otro valor p que el decidido")


def comprobar_parte_ii(parte_ii: Mapping[str, pd.DataFrame], opciones: Opciones, m: int | None = None,
                       n_sim: int = N_SIM) -> None:  # fmt: skip
    """Se detiene si `calibracion.csv`, `nivel.csv` o `potencia.csv` no se hicieron con `opciones`,
    si la calibración no tiene `n_sim` conjuntos simulados o, dado m, si la fila total de la
    calibración o del nivel no tiene m celdas: así no se publica la calibración de una opción
    candidata, la de la pasada corta que mide el tiempo ni la de otra familia de celdas."""
    for nombre, tabla in parte_ii.items():
        if tabla.empty or not set(COLUMNAS_OPCIONES) <= set(tabla.columns):
            raise Incoherente(f"{nombre}.csv no dice con qué opciones se hizo")
        if not ((pd.to_numeric(tabla["n"]) == opciones.n).all()
                and (tabla["puesto_en_una"].map(lectura._bool) == opciones.puesto_en_una).all()
                and (tabla["sin_icc_en_una"].map(lectura._bool) == opciones.sin_icc_en_una).all()):  # fmt: skip
            raise Incoherente(f"{nombre}.csv se hizo con otras opciones")
        if nombre == "calibracion" and not (pd.to_numeric(tabla["n_sim"]) == n_sim).all():
            raise Incoherente(f"{nombre}.csv no tiene {n_sim} conjuntos simulados")
        if m is not None and nombre in ("calibracion", "nivel"):
            total = tabla[tabla["medida"].astype(str) == "total"]
            if len(total) != 1 or int(total["celdas"].iloc[0]) != m:
                raise Incoherente(f"{nombre}.csv no tiene en total las celdas con valor p")


def principales(datos: Datos, opciones: Opciones = PROTOCOLO, *, comprobar: bool = True,
                avisar: Callable[[str], None] | None = None) -> pd.DataFrame:  # fmt: skip
    """Todas las celdas, con su contraste, su suelo y su corrección, en el orden de la rejilla."""
    rejilla_ = la_rejilla(datos)
    tablas = {m: placebos.por_club_temporada(datos.saldos[(m, PRINCIPAL)]) for m in datos.medidas}
    trozos = []
    for medida in datos.medidas:
        trozos.append(_calcular(rejilla_[rejilla_["medida"] == medida], tablas, datos.dominios, opciones))
        if avisar:
            avisar(f"calculadas las celdas de {medida}")
    celdas = pd.concat(trozos).sort_index().reset_index(drop=True)
    if comprobar:
        if datos.decide is None:
            raise Incoherente(f"falta {DECIDE.as_posix()}")
        comprobar_decision(celdas, datos.decide, opciones)
    return metodo.corregir(metodo.suelo(celdas))


# --- Las repeticiones -----------------------------------------------------------------------------


def _pares(tabla: pd.DataFrame) -> set[tuple[str, int]]:
    return set(zip(tabla["liga"], tabla["temporada"].astype(int), strict=True))


def afectadas(datos: Datos, medida: str, repeticion: str) -> set[tuple[str, int]]:
    """Las ligas y temporadas que cambian con una repetición de la sección 4."""
    if repeticion == "con_estadisticas":
        return {(liga, int(temporada)) for _, liga, temporada in ALTERNATIVAS}
    return _pares(datos.saldos[(medida, PRINCIPAL)]) - _pares(datos.saldos[(medida, repeticion)])


def _se_repite(celdas: pd.DataFrame, datos: Datos, medida: str, repeticion: str) -> pd.Series:
    de_la_medida = celdas["medida"] == medida
    if repeticion == CON_TIROS:
        return de_la_medida & (celdas["veredicto"] == metodo.DESTACADA)
    tocadas = afectadas(datos, medida, repeticion)
    toca = [
        any((liga, t) in tocadas for t in range(int(desde), int(hasta) + 1))
        for liga, desde, hasta in zip(celdas["liga"], celdas["desde"], celdas["hasta"], strict=True)
    ]
    return de_la_medida & pd.Series(toca, index=celdas.index)


def _celda_repetida(tabla: pd.DataFrame, dominios: pd.DataFrame, fila, opciones: Opciones) -> dict:
    quedan = int(((tabla["equipo"] == fila.equipo) & tabla["temporada"].between(fila.desde, fila.hasta)).sum())
    try:
        suya = metodo.celda(tabla, dominios, fila.equipo, int(fila.desde), int(fila.hasta), opciones=opciones)
    except metodo.SinTemporadas as error:
        suya = {"partidos": 0, "comparables": None, "efecto": None, "p_decide": None,
                "veredicto": SIN_CONTRASTE, "motivo": type(error).__name__}  # fmt: skip
    return {**suya, "quedan": quedan}


def _robustez(principal: pd.Series, repetida: pd.Series) -> str:
    """«Se mantiene» si el veredicto y el signo del efecto son los de la principal; «sin contraste»
    si la repetición se queda sin contraste y la principal no (la variante quita todas sus
    temporadas, o sus comparables); «cambia» si no."""
    def signo(valor):
        return None if pd.isna(valor) else (float(valor) > 0) - (float(valor) < 0)

    if repetida["veredicto"] == SIN_CONTRASTE and principal["veredicto"] != SIN_CONTRASTE:
        return "sin contraste"
    mismo = principal["veredicto"] == repetida["veredicto"] and signo(principal["efecto"]) == signo(repetida["efecto"])
    return "se mantiene" if mismo else "cambia"


def repeticiones(datos: Datos, celdas: pd.DataFrame, opciones: Opciones = PROTOCOLO,
                 avisar: Callable[[str], None] | None = None) -> pd.DataFrame:  # fmt: skip
    """Las filas de robustez, en el orden de la rejilla y, dentro de cada celda, de `REPETICIONES`.

    Cada repetición rehace la corrección con la familia principal y sus filas en el lugar de las
    principales; nunca sustituye a la principal.
    """
    trozos = []
    for orden, repeticion in enumerate(REPETICIONES):
        filas, indices = [], []
        for medida in datos.medidas:
            if (medida, repeticion) not in datos.saldos:
                continue
            tabla = placebos.por_club_temporada(datos.saldos[(medida, repeticion)])
            se_repite = _se_repite(celdas, datos, medida, repeticion)
            for indice, fila in celdas[se_repite].iterrows():
                filas.append(_celda_repetida(tabla, datos.dominios, fila, opciones))
                indices.append(indice)
        if not filas:
            continue
        repetidas = pd.DataFrame(filas, index=indices)
        familia = celdas[["p_decide", "efecto", "veredicto"]].copy()
        for columna in ("p_decide", "efecto", "veredicto"):
            familia[columna] = familia[columna].astype(object)
            familia.loc[repetidas.index, columna] = repetidas[columna].astype(object)
        familia.loc[repetidas.index, "veredicto"] = [
            SIN_CONTRASTE if pd.isna(p) else None for p in repetidas["p_decide"]
        ]
        familia["p_decide"] = pd.to_numeric(familia["p_decide"])
        corregida = metodo.corregir(familia).loc[repetidas.index]
        repetidas = repetidas.assign(
            p_corregida=corregida["p_corregida"], veredicto=corregida["veredicto"], repeticion=repeticion,
            _celda=repetidas.index, _orden=orden,
        )  # fmt: skip
        repetidas["robustez"] = [_robustez(celdas.loc[i], r) for i, r in repetidas.iterrows()]
        trozos.append(repetidas)
        if avisar:
            avisar(f"repetida {repeticion}")
    if not trozos:
        return pd.DataFrame(columns=["_celda", "repeticion"])
    return pd.concat(trozos).sort_values(["_celda", "_orden"], kind="stable")


# --- Con nombre -----------------------------------------------------------------------------------


def _con_nombre(celdas: pd.DataFrame, robustez: pd.DataFrame, de_codigo: Mapping[str, str], *,
                commit: str, fecha: str) -> tuple[pd.DataFrame, pd.DataFrame]:  # fmt: skip
    periodos = [lectura.periodo(int(d), int(h)) for d, h in zip(celdas["desde"], celdas["hasta"], strict=True)]
    comunes = {"tipo": TIPO, "fecha": fecha, "commit": commit, "publicado": "no"}
    con_nombre = celdas.assign(club=nombres.nombrar(celdas["equipo"], de_codigo), temporadas=periodos, **comunes)
    tabla_celdas = con_nombre[list(nombres.CELDAS)].reset_index(drop=True)
    if robustez.empty:
        return tabla_celdas, pd.DataFrame(columns=list(nombres.ROBUSTEZ))
    suyas = con_nombre.loc[robustez["_celda"]]
    tabla_robustez = robustez.assign(
        liga=suyas["liga"].to_numpy(), club=suyas["club"].to_numpy(), medida=suyas["medida"].to_numpy(),
        ventana=suyas["ventana"].to_numpy(), temporadas=suyas["temporadas"].to_numpy(), **comunes,
    )  # fmt: skip
    return tabla_celdas, tabla_robustez[list(nombres.ROBUSTEZ)].reset_index(drop=True)


def calcular_con(datos: Datos, de_codigo: Mapping[str, str], sal: str | None, *, commit: str, fecha: str,
                 opciones: Opciones = PROTOCOLO, comprobar: bool = True, n_sim: int = N_SIM,
                 avisar: Callable[[str], None] | None = None) -> dict[str, pd.DataFrame | str]:  # fmt: skip
    """El cálculo entero, en memoria: las dos tablas con nombre y el texto. Sin sal, no marca lo ya
    visto (el ensayo).

    Antes de calcular ninguna celda, comprueba que las tablas de la parte II se hicieron con
    `opciones` y que toda fila de `ya_visto.csv` es una celda de la rejilla."""
    comprobar_parte_ii(datos.parte_ii, opciones, n_sim=n_sim)
    claves = datos.equipos["clave"]
    if sal:
        nombres.marcar_ya_visto(la_rejilla(datos), datos.ya_visto, sal, claves)
    celdas = principales(datos, opciones, comprobar=comprobar, avisar=avisar)
    comprobar_parte_ii(datos.parte_ii, opciones, m=int(pd.to_numeric(celdas["p_decide"]).notna().sum()), n_sim=n_sim)
    robustez = repeticiones(datos, celdas, opciones, avisar=avisar)
    marcas = nombres.marcar_ya_visto(celdas, datos.ya_visto, sal, claves) if sal else pd.Series(None, index=celdas.index)
    celdas = celdas.assign(ya_visto=marcas)
    tabla_celdas, tabla_robustez = _con_nombre(celdas, robustez, de_codigo, commit=commit, fecha=fecha)
    texto = lectura.texto(
        tabla_celdas, tabla_robustez, datos.parte_ii["calibracion"], datos.parte_ii["nivel"],
        datos.parte_ii["potencia"], n=opciones.n,
    )  # fmt: skip
    return {"celdas": tabla_celdas, "robustez": tabla_robustez, "texto": texto}


def calcular(datos: Datos, sal: str, *, commit: str, fecha: str, opciones: Opciones = PROTOCOLO,
             n_sim: int = N_SIM, avisar: Callable[[str], None] | None = None) -> dict[str, pd.DataFrame | str]:  # fmt: skip
    """El cálculo entero, con los nombres de club que da la sal."""
    return calcular_con(datos, desvelado.nombres(datos.equipos, sal), sal, commit=commit, fecha=fecha,
                        opciones=opciones, n_sim=n_sim, avisar=avisar)  # fmt: skip


# --- Escritura ------------------------------------------------------------------------------------


def salidas_de(raiz: Path, calculadas: Mapping[str, pd.DataFrame | str]) -> dict[Path, str]:
    """El contenido de cada salida, ya pasado por la guardia."""
    return {
        raiz / RESULTADOS: nombres.exigir_sin_codigos(calculadas["texto"]),
        raiz / CARPETA / "celdas.csv": nombres.escribir_tabla(calculadas["celdas"], "celdas"),
        raiz / CARPETA / "robustez.csv": nombres.escribir_tabla(calculadas["robustez"], "robustez"),
    }


def escribir_todo(salidas: Mapping[Path, str]) -> None:
    """Escribe todo o nada: primero en temporales, después renombra."""
    temporales: dict[Path, Path] = {}
    try:
        for ruta, contenido in salidas.items():
            ruta.parent.mkdir(parents=True, exist_ok=True)
            temporal = ruta.with_name(f".{ruta.name}.tmp")
            temporales[ruta] = temporal
            temporal.write_text(contenido, encoding="utf-8")
    except BaseException:
        for temporal in temporales.values():
            temporal.unlink(missing_ok=True)
        raise
    for ruta, temporal in temporales.items():
        temporal.replace(ruta)


def ejecutar(raiz: Path, *, sal: str, commit: str, fecha: str, opciones: Opciones = PROTOCOLO,
             medidas: Sequence[str] = tuple(MEDIDAS), n_sim: int = N_SIM,
             avisar: Callable[[str], None] | None = None) -> None:  # fmt: skip
    """Lee, calcula y escribe, sin comprobar las etiquetas: eso lo hace `main`."""
    datos = cargar(raiz, medidas=medidas)
    calculadas = calcular(datos, sal, commit=commit, fecha=fecha, opciones=opciones, n_sim=n_sim, avisar=avisar)
    escribir_todo(salidas_de(raiz, calculadas))


def main(argv: list[str] | None = None, raiz: Path = RAIZ) -> int:
    analizador = argparse.ArgumentParser(description="Ejecución única del barrido")
    analizador.add_argument("--fecha", default=date.today().isoformat())
    argumentos = analizador.parse_args(argv)
    try:
        _, _, commit = congelado_barrido.exigir(raiz)
        sal = ciego.cargar_sal()
        agregados.decir("código y entradas congelados; empieza el cálculo")
        ejecutar(raiz, sal=sal, commit=commit, fecha=argumentos.fecha, avisar=agregados.decir)
    except (congelado_barrido.NoCongelado, nombres.YaVistoMal) as error:
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        return 1
    except Exception as error:  # noqa: BLE001 - el mensaje podría llevar un código: solo el nombre
        print(type(error).__name__, file=sys.stderr)
        return 1
    agregados.decir("escrito RESULTADOS-BARRIDO.md y las tablas del 009")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
