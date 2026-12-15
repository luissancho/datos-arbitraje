"""La ejecución única del análisis de árbitros (plan 5, precisiones 17 a 22, tarea 10).

Exige antes de nada las dos etiquetas (`congelado_arbitros.exigir`) y la sal sellada. Calcula todo
en memoria, pasa cada salida por la guardia de `seudonimos` y escribe al final, todo o nada:
`RESULTADOS-ARBITROS.md` en la raíz y, en esta carpeta, `colectivo.csv`, `parejas.csv`,
`robustez.csv` y `entradas.csv`. Por el terminal solo salen líneas de avance.

Uso:
    python exploratorio/008-arbitros/ejecucion.py                      # la ejecución única
    python exploratorio/008-arbitros/ejecucion.py --fecha AAAA-MM-DD   # la reproduce
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import congelado_arbitros
import identidad
import lectura
import metodo
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from metodo import MEDIDAS, N_INDIVIDUAL, N, Q, SinParejas
from seudonimos import TABLAS, exigir, prohibidos_de, seudonimos

from arbitraje import agregados, ciego, correccion, desvelado, mecanismo
from arbitraje.congelado import NoCongelado
from arbitraje.esquema import LIGAS
from arbitraje.manifiesto import RAIZ, huella

CARPETA = Path("exploratorio") / "008-arbitros"
RESULTADOS = Path("RESULTADOS-ARBITROS.md")
MARCAS = Path(".superpowers") / "ya_visto_parejas.csv"
REPETICIONES = ("sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas", "con_tiros")
COLUMNAS_ENTRADAS = ["fichero", "sha256", "filas"]
PARTE_II = ("potencia", "nivel", "equilibrio", "suelo")
TIPO = "exploratorio"
SIN_DATOS = "la medida no tiene datos con árbitro en esta liga"
SIN_PAREJAS = f"ninguna pareja llega a {metodo.MIN_COLECTIVO} partidos"


@dataclass(frozen=True)
class Datos:
    """Todo lo que lee la ejecución. `saldos` va por (medida, repetición)."""

    raiz: Path
    saldos: Mapping[tuple[str, str], pd.DataFrame]
    modelo: pd.DataFrame
    partidos: pd.DataFrame
    equipos: pd.DataFrame
    prohibidos: frozenset[str]
    fusiones: Mapping[tuple[str, str], str]
    ya_visto: pd.DataFrame
    parte_ii: Mapping[str, pd.DataFrame]
    leidos: tuple[Path, ...]


def _fichero_de_saldos(medida: str, variante: str, especificacion: str) -> str:
    sufijo = "" if especificacion == "base" else f"_{especificacion}"
    return f"saldos_liga_{medida}_{variante}{sufijo}.parquet"


def repeticiones_del_modelo(modelo: pd.DataFrame) -> dict[tuple[str, str], str]:
    """De (medida, repetición) al fichero de saldos, según `modelo.csv` (precisión 13)."""
    salida = {}
    de_liga = modelo[(modelo["ambito"] == "liga") & modelo["medida"].isin(MEDIDAS)]
    for fila in de_liga.itertuples(index=False):
        if fila.especificacion == "base":
            repeticion = fila.variante
        elif fila.variante == "principal" and fila.especificacion == "con_tiros":
            repeticion = "con_tiros"
        else:
            continue
        salida[(fila.medida, repeticion)] = _fichero_de_saldos(
            fila.medida, fila.variante, fila.especificacion
        )
    return salida


def cargar(raiz: Path = RAIZ, *, parte_ii: bool = True) -> Datos:
    """Lee las entradas. Sin `parte_ii`, no lee las tablas de nivel y potencia (las escribe la
    parte II con este mismo cargador)."""
    leidos: list[Path] = []

    def leer_csv(ruta: Path, **opciones) -> pd.DataFrame:
        leidos.append(ruta)
        return pd.read_csv(ruta, **opciones)

    def leer_parquet(ruta: Path) -> pd.DataFrame:
        leidos.append(ruta)
        return pd.read_parquet(ruta)

    modelo = leer_csv(raiz / "analisis" / "004-elo-y-modelo" / "modelo.csv")
    saldos = {
        clave: leer_parquet(raiz / "datos" / "modelo" / fichero)
        for clave, fichero in repeticiones_del_modelo(modelo).items()
    }
    carpeta = raiz / CARPETA
    equivalencias = raiz / "datos" / "equivalencias"
    con_nombres = [r for r in (equivalencias / "arbitros.csv", equivalencias / "arbitros_a_mano.csv")
                   if r.exists()]
    leidos.extend(con_nombres)
    leidos.append(carpeta / "fusiones.csv")
    return Datos(
        raiz=raiz,
        saldos=saldos,
        modelo=modelo,
        partidos=leer_parquet(raiz / "datos" / "ciego" / "partidos.parquet"),
        equipos=leer_csv(equivalencias / "equipos.csv"),
        prohibidos=prohibidos_de(*con_nombres),
        fusiones=metodo.cargar_fusiones(carpeta / "fusiones.csv"),
        ya_visto=leer_csv(carpeta / "ya_visto.csv", dtype=str, keep_default_na=False),
        parte_ii={
            n: leer_csv(carpeta / f"{n}.csv") if (carpeta / f"{n}.csv").exists()
            else pd.DataFrame(columns=lectura.COLUMNAS_PARTE_II[n])
            for n in PARTE_II
        } if parte_ii else {},
        leidos=tuple(leidos),
    )


# --- Piezas del cálculo -----------------------------------------------------------------------


def periodo(temporadas: pd.Series) -> str:
    """«2005/06–2025/26», o una sola temporada."""
    if temporadas.empty:
        return lectura.VACIO
    a, b = int(temporadas.min()), int(temporadas.max())
    una = f"{a}/{(a + 1) % 100:02d}"
    return una if a == b else f"{una}–{b}/{(b + 1) % 100:02d}"


def _familia(modelo: pd.DataFrame, medida: str) -> tuple[str, float]:
    fila = modelo[(modelo["ambito"] == "liga") & (modelo["medida"] == medida)
                  & (modelo["variante"] == "principal") & (modelo["especificacion"] == "base")]
    return str(fila["familia"].iloc[0]), float(fila["alfa"].iloc[0])


def _colectivo_de(filas: pd.DataFrame, n: int) -> dict:
    """El colectivo de una liga y medida, o su «sin contraste» con el motivo."""
    if filas.empty:
        return {"veredicto": "sin contraste", "motivo": SIN_DATOS, "p": None}
    try:
        return {**metodo.colectivo(filas, n=n), "motivo": ""}
    except SinParejas:
        return {"veredicto": "sin contraste", "motivo": SIN_PAREJAS, "p": None,
                "partidos": filas["id_partido"].nunique()}


def _corregir_colectivo(resultados: dict[tuple[str, str], dict]) -> None:
    """Benjamini-Hochberg entre los contrastes con valor p; veredicto en cada uno."""
    claves = list(resultados)
    corregidos = correccion.benjamini_hochberg([resultados[c]["p"] for c in claves])
    for clave, p_corregida in zip(claves, corregidos, strict=True):
        resultado = resultados[clave]
        resultado["p_corregida"] = p_corregida
        if p_corregida is not None:
            resultado["veredicto"] = "se rechaza" if p_corregida < Q else "no se rechaza"


def _individual_de(filas: pd.DataFrame, liga: str, medida: str, n: int) -> pd.DataFrame:
    tabla = metodo.individual(filas, n=n) if not filas.empty else pd.DataFrame()
    if tabla.empty:
        return tabla
    rangos = filas.groupby(["arbitro", "equipo"])["temporada"].agg(["min", "max"])
    tabla["periodo"] = [
        periodo(pd.Series([rangos.at[(a, e), "min"], rangos.at[(a, e), "max"]]))
        for a, e in zip(tabla["arbitro"], tabla["equipo"], strict=True)
    ]
    return tabla.assign(liga=liga, medida=medida)


def _familia_individual(tablas: list[pd.DataFrame]) -> pd.DataFrame:
    con_filas = [t for t in tablas if not t.empty]
    if not con_filas:
        return pd.DataFrame(columns=["liga", "medida", "arbitro", "equipo", "p", "replica",
                                     "efecto_sin_contraer", "varianza_media"])
    return metodo.corregir(metodo.contraer(pd.concat(con_filas, ignore_index=True)))


def _de_la_liga(datos: Datos, medida: str, repeticion: str, liga: str) -> pd.DataFrame:
    saldos = datos.saldos.get((medida, repeticion))
    if saldos is None:
        saldos = datos.saldos[(medida, "principal")]
    return metodo.de_la_liga(saldos, liga, datos.fusiones)[0]


def _veteranos(datos: Datos) -> set[str]:
    """Los árbitros de La Liga en activo antes del corte de la hipótesis C, con las fusiones."""
    crudos = mecanismo.veteranos(datos.partidos, "ES1")
    return {datos.fusiones.get(("ES1", codigo), codigo) for codigo in crudos}


def _ya_visto(
    datos: Datos, sal: str | None, familia: pd.DataFrame
) -> tuple[tuple[int, int] | None, pd.DataFrame]:
    """Cuántas cifras ya vistas tocan una pareja destacada y cuántas una que no lo está, y la
    marca por pareja (fuera de git). Sin ninguna cifra ya vista, `None` en vez del recuento."""
    marcas, destacadas, otras = [], 0, 0
    vacias = pd.DataFrame(columns=["numero", "liga", "medida", "arbitro", "equipo"])
    if datos.ya_visto.empty:
        return None, vacias
    if sal is None or familia.empty:
        return (0, 0), vacias
    for fila in datos.ya_visto.itertuples(index=False):
        arbitro = ciego.codigo(fila.clave_arbitro, "arbitro", sal)
        arbitro = datos.fusiones.get((fila.liga, arbitro), arbitro)
        tocadas = familia[(familia["liga"] == fila.liga) & (familia["arbitro"] == arbitro)]
        if fila.clave_equipo:
            tocadas = tocadas[tocadas["equipo"] == ciego.codigo(fila.clave_equipo, "equipo", sal)]
        if fila.medida:
            tocadas = tocadas[tocadas["medida"] == fila.medida]
        if tocadas.empty:
            continue
        if tocadas["destacada"].any():
            destacadas += 1
        else:
            otras += 1
        marcas += [(fila.numero, t.liga, t.medida, t.arbitro, t.equipo)
                   for t in tocadas.itertuples(index=False)]
    tabla = pd.DataFrame(marcas, columns=["numero", "liga", "medida", "arbitro", "equipo"])
    return (destacadas, otras), tabla


def _entradas(datos: Datos) -> pd.DataFrame:
    filas = []
    for ruta in sorted(set(datos.leidos)):
        n = pq.read_metadata(ruta).num_rows if ruta.suffix == ".parquet" else max(
            0, sum(1 for _ in ruta.open(encoding="utf-8")) - 1)
        filas.append((ruta.relative_to(datos.raiz).as_posix(), huella(ruta), n))
    return pd.DataFrame(filas, columns=COLUMNAS_ENTRADAS)


def _cobertura(datos: Datos) -> tuple[int, int, tuple[tuple[str, int], ...]]:
    """Partidos con árbitro que entran en alguna medida, los que quedan fuera por no tenerlo y
    las ligas y temporadas en las que falta en más del 2 % (plan 5, tarea 12)."""
    con, sin = set(), set()
    for medida in MEDIDAS:
        saldos = datos.saldos[(medida, "principal")]
        for liga in LIGAS:
            filas, _ = metodo.de_la_liga(saldos, liga, datos.fusiones)
            con |= set(filas["id_partido"])
            suyas = saldos[(saldos["liga"] == liga) & (saldos["temporada"] >= metodo.INICIO.get(liga, 0))]
            vacio = suyas["arbitro"].isna() | (suyas["arbitro"].astype("string").str.strip() == "")
            sin |= set(suyas.loc[vacio, "id_partido"])
    principales = {medida: datos.saldos[(medida, "principal")] for medida in MEDIDAS}
    return len(con), len(sin - con), identidad.huecos(identidad.cobertura(principales, datos.fusiones))


def robustez_de_pareja(pareja: pd.Series, otra: pd.Series | None) -> str:
    """«Se mantiene» si la pareja sigue destacada en la repetición y con el mismo sentido, el
    signo del efecto (precisiones 12 y 13); «cambia» si no."""
    if otra is None or not bool(otra["destacada"]):
        return "cambia"
    mismo = np.sign(float(pareja["efecto_sin_contraer"])) == np.sign(float(otra["efecto_sin_contraer"]))
    return "se mantiene" if mismo else "cambia"


def _detectable(potencia: pd.DataFrame, liga: str, medida: str, escenario: str):
    if potencia is None or potencia.empty:
        return None
    return lectura._al_80(potencia, "colectivo", liga, medida, escenario)


# --- El cálculo entero ------------------------------------------------------------------------


def calcular_con(
    datos: Datos,
    nombres: Mapping[str, str],
    sal: str | None,
    *,
    commit: str,
    fecha: str,
    n: int = N,
    n_individual: int = N_INDIVIDUAL,
    avisar: Callable[[str], None] | None = None,
) -> dict[str, pd.DataFrame | str]:
    """El cálculo con una tabla de nombres de equipo dada; `calcular` la saca de la sal."""
    avisar = avisar or (lambda _: None)
    repeticiones = [r for r in REPETICIONES if any((m, r) in datos.saldos for m in MEDIDAS)]
    pasos = len(MEDIDAS) * len(LIGAS) * (1 + len(repeticiones)) + 1
    hechos = 0

    def paso() -> None:
        nonlocal hechos
        hechos += 1
        avisar(f"paso {hechos} de {pasos}")

    # Principal: colectivo e individual por liga y medida.
    principal: dict[tuple[str, str], dict] = {}
    individuales, codigos_por_liga, filas_de = [], {liga: set() for liga in LIGAS}, {}
    for medida in MEDIDAS:
        for liga in LIGAS:
            filas = _de_la_liga(datos, medida, "principal", liga)
            filas_de[(liga, medida)] = filas
            codigos_por_liga[liga] |= set(filas["arbitro"])
            principal[(liga, medida)] = _colectivo_de(filas, n)
            individuales.append(_individual_de(filas, liga, medida, n_individual))
            paso()
    _corregir_colectivo(principal)
    familia = _familia_individual(individuales)

    # Robustez del colectivo y de las parejas destacadas.
    por_repeticion: dict[str, dict[tuple[str, str], dict]] = {}
    temporadas_de = {("principal", liga, medida): f["temporada"] for (liga, medida), f in filas_de.items()}
    robustez_parejas = []
    destacadas = familia[familia["destacada"]] if not familia.empty else familia
    for repeticion in repeticiones:
        resultados, tablas = {}, []
        for medida in MEDIDAS:
            for liga in LIGAS:
                if (medida, repeticion) in datos.saldos:
                    filas = _de_la_liga(datos, medida, repeticion, liga)
                    temporadas_de[(repeticion, liga, medida)] = filas["temporada"]
                    resultados[(liga, medida)] = _colectivo_de(filas, n)
                    if len(destacadas):
                        tablas.append(_individual_de(filas, liga, medida, n_individual))
                else:
                    resultados[(liga, medida)] = dict(principal[(liga, medida)])
                    if len(destacadas):
                        tablas.append(familia[(familia["liga"] == liga) & (familia["medida"] == medida)]
                                      .drop(columns=["tau2", "efecto", "p_corregida", "destacada"]))
                paso()
        _corregir_colectivo(resultados)
        por_repeticion[repeticion] = resultados
        if len(destacadas):
            otra = _familia_individual(tablas)
            for d in destacadas.itertuples(index=False):
                if (d.medida, repeticion) not in datos.saldos:
                    continue
                suya = otra[(otra["liga"] == d.liga) & (otra["medida"] == d.medida)
                            & (otra["arbitro"] == d.arbitro) & (otra["equipo"] == d.equipo)]
                robustez_parejas.append((d, repeticion, suya.iloc[0] if len(suya) else None))

    # Tablas con seudónimo y nombre de equipo.
    seudonimo = seudonimos(codigos_por_liga)
    potencia = datos.parte_ii.get("potencia")
    filas_colectivo = []
    for repeticion, resultados in [("principal", principal), *por_repeticion.items()]:
        for medida in MEDIDAS:
            for liga in LIGAS:
                if repeticion != "principal" and (medida, repeticion) not in datos.saldos:
                    continue
                r = resultados[(liga, medida)]
                base = principal[(liga, medida)]
                filas_colectivo.append({
                    "id": f"{liga}-{medida}-{repeticion}", "fecha": fecha, "tipo": TIPO,
                    "liga": liga, "medida": medida, "repeticion": repeticion,
                    "periodo": periodo(temporadas_de[(repeticion, liga, medida)]),
                    "partidos": r.get("partidos"), "parejas": r.get("parejas"),
                    "equipos": r.get("equipos"), "arbitros": r.get("arbitros"),
                    "efecto": r.get("efecto"), "p": r.get("p"), "p_corregida": r.get("p_corregida"),
                    "detectable_una": _detectable(potencia, liga, medida, "una") if repeticion == "principal" else None,
                    "detectable_diez": _detectable(potencia, liga, medida, "diez_por_ciento") if repeticion == "principal" else None,
                    "veredicto": r["veredicto"],
                    "robustez": "" if repeticion == "principal" else (
                        "se mantiene" if r["veredicto"] == base["veredicto"] else "cambia"),
                    "motivo": r.get("motivo", ""), "commit": commit, "publicado": "no",
                })
    colectivo = pd.DataFrame(filas_colectivo, columns=list(TABLAS["colectivo"]))
    for columna in ("partidos", "parejas", "equipos", "arbitros"):
        colectivo[columna] = colectivo[columna].astype("Int64")

    veteranos = _veteranos(datos)
    filas_parejas = []
    for f in familia.itertuples(index=False):
        filas_parejas.append({
            "tipo": TIPO, "liga": f.liga, "medida": f.medida,
            "seudonimo": seudonimo[(f.liga, f.arbitro)], "equipo": nombres[f.equipo],
            "partidos": f.partidos, "temporadas": f.periodo,
            "veterano": ("sí" if f.arbitro in veteranos else "no") if f.liga == "ES1" else "",
            "efecto": f.efecto, "efecto_sin_contraer": f.efecto_sin_contraer, "p": f.p,
            "p_corregida": f.p_corregida, "mitad_1": f.mitad_1, "mitad_2": f.mitad_2,
            "replica": bool(f.replica), "destacada": bool(f.destacada), "commit": commit,
        })
    parejas = lectura._orden(pd.DataFrame(filas_parejas, columns=list(TABLAS["parejas"])),
                             "seudonimo", "equipo").reset_index(drop=True)

    filas_robustez = []
    for d, repeticion, otra in robustez_parejas:
        destacada = bool(otra["destacada"]) if otra is not None else False
        filas_robustez.append({
            "tipo": TIPO, "liga": d.liga, "medida": d.medida,
            "seudonimo": seudonimo[(d.liga, d.arbitro)], "equipo": nombres[d.equipo],
            "repeticion": repeticion,
            "partidos": otra["partidos"] if otra is not None else None,
            "efecto": otra["efecto"] if otra is not None else None,
            "p": otra["p"] if otra is not None else None,
            "p_corregida": otra["p_corregida"] if otra is not None else None,
            "replica": bool(otra["replica"]) if otra is not None else False,
            "destacada": destacada,
            "robustez": robustez_de_pareja(pd.Series({"efecto_sin_contraer": d.efecto_sin_contraer}), otra),
            "commit": commit,
        })
    robustez = pd.DataFrame(filas_robustez, columns=list(TABLAS["robustez"]))

    ya_visto, marcas = _ya_visto(datos, sal, familia)
    marcas = pd.DataFrame({
        "numero": marcas["numero"],
        "seudonimo": [seudonimo[(liga, a)] for liga, a in zip(marcas["liga"], marcas["arbitro"], strict=True)],
        "equipo": [nombres[e] for e in marcas["equipo"]],
        "medida": marcas["medida"],
    })
    parte_ii = {
        nombre: datos.parte_ii.get(nombre, pd.DataFrame(columns=lectura.COLUMNAS_PARTE_II[nombre]))
        for nombre in PARTE_II
    }
    texto = lectura.texto(
        colectivo, parejas, robustez, parte_ii["potencia"], parte_ii["nivel"],
        parte_ii["equilibrio"], parte_ii["suelo"], ya_visto, _cobertura(datos),
    )
    paso()
    return {
        "colectivo": colectivo, "parejas": parejas, "robustez": robustez,
        "entradas": _entradas(datos), "texto": texto, "marcas": marcas,
    }


def calcular(
    datos: Datos, sal: str, *, commit: str, fecha: str, n: int = N,
    n_individual: int = N_INDIVIDUAL, avisar: Callable[[str], None] | None = None,
) -> dict[str, pd.DataFrame | str]:
    """El cálculo entero, en memoria, con los nombres de equipo que da la sal."""
    nombres = desvelado.nombres(datos.equipos, sal)
    return calcular_con(datos, nombres, sal, commit=commit, fecha=fecha, n=n,
                        n_individual=n_individual, avisar=avisar)


# --- Escritura --------------------------------------------------------------------------------


def _como_texto(tabla: pd.DataFrame | str, tipo: str | None, prohibidos: frozenset[str]) -> str:
    if tipo in ("entradas", "marcas"):
        tabla = agregados.exigir_agregado(tabla) if tipo == "entradas" else tabla
        return exigir(tabla.to_csv(index=False, lineterminator="\n"), None, prohibidos)
    return exigir(tabla, tipo, prohibidos)


def escribir_todo(
    salidas: Mapping[Path, pd.DataFrame | str],
    tipos: Mapping[Path, str | None],
    prohibidos: frozenset[str],
) -> None:
    """Pasa todo por la guardia y escribe todo o nada: primero en temporales, después renombra."""
    textos = {ruta: _como_texto(tabla, tipos[ruta], prohibidos) for ruta, tabla in salidas.items()}
    temporales: dict[Path, Path] = {}
    try:
        for ruta, contenido in textos.items():
            ruta.parent.mkdir(parents=True, exist_ok=True)
            temporal = ruta.with_name(f".{ruta.name}.tmp")
            temporal.write_text(contenido, encoding="utf-8")
            temporales[ruta] = temporal
    except BaseException:
        for temporal in temporales.values():
            temporal.unlink(missing_ok=True)
        raise
    for ruta, temporal in temporales.items():
        temporal.replace(ruta)


def salidas_de(raiz: Path, calculadas: Mapping[str, pd.DataFrame | str]):
    """Rutas y tipos de cada salida."""
    carpeta = raiz / CARPETA
    rutas = {
        raiz / RESULTADOS: ("texto", None),
        carpeta / "colectivo.csv": ("colectivo", "colectivo"),
        carpeta / "parejas.csv": ("parejas", "parejas"),
        carpeta / "robustez.csv": ("robustez", "robustez"),
        carpeta / "entradas.csv": ("entradas", "entradas"),
        raiz / MARCAS: ("marcas", "marcas"),
    }
    salidas = {ruta: calculadas[clave] for ruta, (clave, _) in rutas.items()}
    tipos = {ruta: tipo for ruta, (_, tipo) in rutas.items()}
    return salidas, tipos


def main(
    argv: list[str] | None = None, raiz: Path = RAIZ, *, n: int = N, n_individual: int = N_INDIVIDUAL
) -> int:
    analizador = argparse.ArgumentParser(description="Ejecución única del análisis de árbitros")
    analizador.add_argument("--fecha", default=date.today().isoformat())
    argumentos = analizador.parse_args(argv)
    try:
        return _ejecutar(raiz, argumentos.fecha, n, n_individual)
    except NoCongelado as error:
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
    except Exception as error:  # noqa: BLE001 - el mensaje podría llevar un código: solo el nombre
        print(type(error).__name__, file=sys.stderr)
    return 1


def _ejecutar(raiz: Path, fecha: str, n: int, n_individual: int) -> int:
    _, commit = congelado_arbitros.exigir(raiz)
    sal = ciego.cargar_sal()
    agregados.decir("código y entradas congelados; empieza el cálculo")
    datos = cargar(raiz)
    calculadas = calcular(datos, sal, commit=commit, fecha=fecha, n=n,
                          n_individual=n_individual, avisar=agregados.decir)
    salidas, tipos = salidas_de(raiz, calculadas)
    escribir_todo(salidas, tipos, datos.prohibidos)
    agregados.decir("escrito RESULTADOS-ARBITROS.md y las tablas del 008")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
