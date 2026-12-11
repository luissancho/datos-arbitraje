"""Elo y modelo de lo esperable sobre la capa ciega (plan 3, tarea 13).

Uso: python analisis/004-elo-y-modelo/ajuste.py

Lee `datos/ciego/` y `analisis/003-tasas-base/tasas.csv`. Calcula el Elo de liga y el europeo y,
para cada medida, cada variante de los datos y cada ámbito (las cinco ligas y las competiciones
europeas), monta la tabla, ajusta el modelo de conteo y calcula la anomalía del saldo de cada
equipo en cada partido. En la liga ajusta además las amarillas por falta con las amarillas y las
faltas de la fuente europea (especificación `misma_fuente`), que es la robustez «misma fuente en
los dos lados» del control europeo (protocolo, sección 14): lo hace si la capa ciega trae
`recuentos_misma_fuente.parquet`, y entonces lee también `tasas_misma_fuente.csv`.

Lo que va por club o por partido se escribe en `datos/modelo/`, que no se sube. Aquí solo quedan
agregados, y todo lo que sale al terminal o a esta carpeta pasa por `arbitraje.agregados`:

- `elo.csv`: por liga y temporada, cuántos clubes, y media y desviación típica de su Elo medio;
- `dominio.csv`: por liga y temporada, la desviación típica del dominio;
- `modelo.csv`: por ámbito, medida, variante y especificación, la familia elegida, la dispersión
  y los coeficientes de jugar en casa y de los dos Elo, con su error típico;
- `excluidos.csv`: los partidos que quedan fuera de cada tabla, por motivo;
- `calibracion.csv`: lo observado frente a lo esperado por campo y decil de la diferencia de Elo.

No calcula el estadístico de ningún club ni ningún contraste.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import agregados, ciego, elo, europa, modelo, placebos, variantes
from arbitraje.manifiesto import RAIZ
from arbitraje.tabla import MEDIDAS, TASAS, equipos_con_elo, que_entran, tabla_de_equipos

AQUI = Path(__file__).resolve().parent
CIEGO = RAIZ / "datos" / "ciego"
MODELO = RAIZ / "datos" / "modelo"
DECILES = 10
# La única medida del control europeo cuyos recuentos de liga no salen de la fuente europea.
CON_MISMA_FUENTE = "amarillas_por_falta"


def _especificaciones(ambito: str, medida, variante: str, *, misma: bool = False) -> tuple[str, ...]:
    """Además de la base, las especificaciones de robustez, solo en la variante principal.

    Con `misma`, hay recuentos de liga de la fuente europea y las amarillas por falta de liga se
    ajustan también con ellos.
    """
    if variante != "principal":
        return ("base",)
    if ambito == "europa":
        return ("base", "sin_elo", "solo_grupos")
    if medida.principal:
        return ("base", "con_tiros")
    return ("base", "misma_fuente") if misma and medida.nombre == CON_MISMA_FUENTE else ("base",)


def _fila_del_modelo(ajuste: modelo.Ajuste) -> dict:
    fila = {
        "familia": ajuste.familia,
        "alfa": round(ajuste.alfa, 6),
        "p_dispersion": float(f"{ajuste.p_dispersion:.4g}"),
        "converge": ajuste.converge,
        "n": ajuste.n,
        "grupos": len(ajuste.grupos),
    }
    for variable in ("local", "elo", "elo_rival"):
        fila[f"coef_{variable}"] = round(ajuste.coeficientes.get(variable, np.nan), 5)
        fila[f"error_{variable}"] = round(ajuste.errores.get(variable, np.nan), 5)
    return fila


def _calibracion(tabla: pd.DataFrame, esperados: np.ndarray) -> pd.DataFrame:
    """Observado y esperado por campo y decil de la diferencia de Elo entre el equipo y su rival."""
    datos = pd.DataFrame({
        "campo": tabla["campo"].to_numpy(),
        "decil_elo": pd.qcut(tabla["elo"] - tabla["elo_rival"], DECILES, labels=False).to_numpy() + 1,
        "observado": tabla["valor"].to_numpy(),
        "esperado": esperados,
    })  # fmt: skip
    resumen = datos.groupby(["campo", "decil_elo"], as_index=False).agg(
        n=("observado", "size"), observado=("observado", "sum"), esperado=("esperado", "sum")
    )
    return resumen.assign(esperado=resumen["esperado"].round(2))


def _ajustar_ambito(ambito, partidos, recuentos, alternativos, elos, tasas, medidas, *, misma=None, tasas_misma=None):
    """Ajusta todas las medidas, variantes y especificaciones de un ámbito y guarda sus saldos.

    `misma` son los recuentos de liga de la fuente europea y `tasas_misma`, sus tasas: con ellos
    la especificación `misma_fuente` cambia los recuentos y las temporadas que entran.
    """
    del_modelo, excluidos, calibraciones = [], [], []
    en_europa = ambito == "europa"
    for nombre in medidas:
        medida = MEDIDAS[nombre]
        entran = que_entran(tasas, medida)
        for variante in variantes.aplican(medida, partidos, recuentos, alternativos, europa=en_europa):
            suyos, sus_recuentos = variantes.aplicar(variante, medida, partidos, recuentos, alternativos, europa=en_europa)
            for especificacion in _especificaciones(ambito, medida, variante, misma=misma is not None):
                con_tiros = especificacion == "con_tiros"
                los_recuentos, las_que_entran = sus_recuentos, entran
                if especificacion == "misma_fuente":
                    los_recuentos = variantes.con_misma_fuente(sus_recuentos, misma)
                    las_que_entran = que_entran(tasas_misma, medida)
                tabla, fuera = tabla_de_equipos(suyos, los_recuentos, elos, medida, las_que_entran, con_tiros=con_tiros)
                if especificacion == "solo_grupos":
                    tabla = europa.solo_grupos(tabla)
                ajuste = modelo.ajustar(tabla, con_tiros=con_tiros, sin_elo=especificacion == "sin_elo")
                esperados = modelo.esperado(ajuste, tabla)
                clave = {"ambito": ambito, "medida": nombre, "variante": variante, "especificacion": especificacion}
                sufijo = "" if especificacion == "base" else f"_{especificacion}"
                saldos = modelo.saldos(tabla, esperados, medida, alfa=ajuste.alfa)
                saldos.to_parquet(MODELO / f"saldos_{ambito}_{nombre}_{variante}{sufijo}.parquet", index=False)
                del_modelo.append({**clave, **_fila_del_modelo(ajuste)})
                excluidos.append({**clave, **fuera})
                if variante == "principal" and especificacion == "base":
                    calibraciones.append(_calibracion(tabla, esperados).assign(ambito=ambito, medida=nombre))
                agregados.decir(f"{ambito} · {nombre} · {variante} · {especificacion}: {ajuste.familia}, n = {ajuste.n}")
    return del_modelo, excluidos, calibraciones


def main() -> None:
    MODELO.mkdir(parents=True, exist_ok=True)
    tasas = pd.read_csv(TASAS)
    partidos = pd.read_parquet(CIEGO / "partidos.parquet")
    recuentos = pd.read_parquet(CIEGO / "recuentos.parquet")
    alternativos = pd.read_parquet(CIEGO / "recuentos_alternativos.parquet")
    partidos_europa = pd.read_parquet(CIEGO / "partidos_europa.parquet")
    recuentos_europa = pd.read_parquet(CIEGO / "recuentos_europa.parquet")
    # Los recuentos de liga de la fuente europea, si están, con las temporadas en que entran.
    de_misma_fuente = {}
    if (CIEGO / ciego.DE_MISMA_FUENTE).exists():
        de_misma_fuente = {
            "misma": pd.read_parquet(CIEGO / ciego.DE_MISMA_FUENTE),
            "tasas_misma": pd.read_csv(TASAS.with_name("tasas_misma_fuente.csv")),
        }

    # Las ligas y temporadas con otra fuente tienen que ser la lista cerrada del protocolo.
    variantes.comprobar_recambios(partidos, recuentos)

    elo.exigir_arranque(partidos)
    elo_liga, elo_europa = elo.elo_de_liga(partidos), elo.elo_europeo(partidos_europa)
    elo_liga.to_parquet(MODELO / "elo.parquet", index=False)
    elo_europa.to_parquet(MODELO / "elo_europa.parquet", index=False)
    equipos = equipos_con_elo(partidos, elo_liga)
    dominios = placebos.dominio(equipos)
    dominios.to_parquet(MODELO / "dominio.parquet", index=False)

    del_club = equipos.groupby(["liga", "temporada", "equipo"], as_index=False)["elo"].mean()
    por_temporada = del_club.groupby(["liga", "temporada"], as_index=False)
    agregados.escribir(
        por_temporada.agg(clubes=("elo", "size"), media=("elo", "mean"), desviacion=("elo", "std")).round(2),
        AQUI / "elo.csv",
    )
    agregados.escribir(
        dominios.groupby(["liga", "temporada"], as_index=False)
        .agg(clubes=("dominio", "size"), desviacion=("dominio", "std"))
        .round(2),
        AQUI / "dominio.csv",
    )

    ambitos = (
        ("liga", partidos, recuentos, elo_liga, tuple(MEDIDAS)),
        ("europa", partidos_europa, recuentos_europa, elo_europa, europa.MEDIDAS),
    )
    del_modelo, excluidos, calibraciones = [], [], []
    for ambito, suyos, sus_recuentos, elos, medidas in ambitos:
        aparte = de_misma_fuente if ambito == "liga" else {}
        partes = _ajustar_ambito(ambito, suyos, sus_recuentos, alternativos, elos, tasas, medidas, **aparte)
        del_modelo += partes[0]
        excluidos += partes[1]
        calibraciones += partes[2]

    agregados.escribir(pd.DataFrame(del_modelo), AQUI / "modelo.csv")
    agregados.escribir(pd.DataFrame(excluidos), AQUI / "excluidos.csv")
    calibracion = pd.concat(calibraciones, ignore_index=True)
    columnas = ["ambito", "medida", "campo", "decil_elo", "n", "observado", "esperado"]
    agregados.escribir(calibracion[columnas], AQUI / "calibracion.csv")
    agregados.imprimir(pd.DataFrame(del_modelo).drop(columns=["grupos", "error_local", "error_elo", "error_elo_rival"]))


if __name__ == "__main__":
    main()
