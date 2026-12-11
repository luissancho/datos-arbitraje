"""Comprobaciones del análisis 004 sobre sus propios agregados (plan 3, tarea 13, paso 3).

Uso: python analisis/004-elo-y-modelo/resumen.py

Lee `elo.csv`, `modelo.csv` y `calibracion.csv`, que escribe `ajuste.py` en esta carpeta, y deja
las cifras que cita el README:

- `resumen_elo.csv`: por liga, entre qué valores se mueven la media y la desviación típica del
  Elo de sus clubes a lo largo de las temporadas;
- `resumen_modelo.csv`: por ámbito y medida, cuántos ajustes hay, cuántos son de Poisson, en
  cuántos no convergió la binomial negativa, entre qué valores queda el coeficiente de jugar en
  casa y en cuántos tiene el signo que se espera; el ajuste de la misma fuente va en su fila;
- `calibracion_saldo.csv`: por ámbito, medida, campo y decil de la diferencia de Elo, la anomalía
  media del saldo por partido, que es lo que usa el contraste, con su error;
- `resumen_calibracion.csv`: por ámbito y medida, lo observado frente a lo esperado en las celdas
  de campo y decil de la diferencia de Elo, en cada recuento y en el saldo.

El rival de un equipo que juega en un campo y cae en un decil está en el otro campo y en el decil
opuesto, así que la anomalía del saldo de una celda sale de ella y de su celda espejo. Las dos
reúnen los mismos partidos, salvo los que caen justo en el corte entre dos deciles.

No lee nada por club ni por partido.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from arbitraje import agregados
from arbitraje.tabla import MEDIDAS

AQUI = Path(__file__).resolve().parent
# Signo que se espera del coeficiente de jugar en casa: más penaltis a favor y menos expulsiones
# propias. De las demás medidas el plan no espera ninguno.
SIGNO_ESPERADO = {"penaltis": 1, "expulsiones": -1}
# El ajuste con los recuentos de la fuente europea se resume en su propia fila: usa otras temporadas
# y otra fuente, y sumarlo a los de su medida cambiaría una fila que ya estaba publicada.
MISMA_FUENTE = "misma_fuente"
# Una celda queda fuera si se aleja de lo esperado más de dos raíces de lo esperado, que es la
# desviación típica de un recuento de Poisson.
DESVIACIONES = 2
DECILES = 10
CELDA = ["ambito", "medida", "campo", "decil_elo"]
ESPEJO = {"local": "visitante", "visitante": "local", "neutral": "neutral"}
SIGNO_DEL_SALDO = {"propio_menos_rival": 1.0, "rival_menos_propio": -1.0, "sin_saldo": 1.0}


def del_elo(elo: pd.DataFrame) -> pd.DataFrame:
    """Por liga, el recorrido de la media y de la desviación típica del Elo entre temporadas."""
    return elo.groupby("liga", as_index=False).agg(
        temporadas=("temporada", "size"),
        media_minima=("media", "min"),
        media_maxima=("media", "max"),
        desviacion_minima=("desviacion", "min"),
        desviacion_maxima=("desviacion", "max"),
    )


def del_modelo(modelo: pd.DataFrame) -> pd.DataFrame:
    """Por ámbito y medida, las familias elegidas y el coeficiente de jugar en casa.

    El ajuste de la misma fuente va aparte, con el nombre de su medida seguido de `_misma_fuente`.
    """
    filas = []
    aparte = modelo["especificacion"] == MISMA_FUENTE
    grupo = modelo["medida"].where(~aparte, modelo["medida"] + f"_{MISMA_FUENTE}")
    de_cada = modelo.assign(medida=grupo, de=modelo["medida"])
    for (ambito, medida), suyos in de_cada.groupby(["ambito", "medida"], sort=False):
        signo = SIGNO_ESPERADO.get(suyos["de"].iloc[0])
        con_signo = pd.NA if signo is None else int((np.sign(suyos["coef_local"]) == signo).sum())
        filas.append({
            "ambito": ambito,
            "medida": medida,
            "ajustes": len(suyos),
            "poisson": int((suyos["familia"] == "poisson").sum()),
            "sin_converger": int((~suyos["converge"].astype(bool)).sum()),
            "coef_local_min": suyos["coef_local"].min(),
            "coef_local_max": suyos["coef_local"].max(),
            "con_signo_esperado": con_signo,
        })  # fmt: skip
    return pd.DataFrame(filas).astype({"con_signo_esperado": "Int64"})


def de_la_calibracion(calibracion: pd.DataFrame) -> pd.DataFrame:
    """Por ámbito y medida, cuánto se aparta lo observado de lo esperado en sus celdas."""
    desvio = calibracion["observado"] - calibracion["esperado"]
    datos = calibracion.assign(
        relativo=100 * desvio.abs() / calibracion["esperado"],
        pearson=desvio**2 / calibracion["esperado"],
        fuera=desvio.abs() > DESVIACIONES * np.sqrt(calibracion["esperado"]),
    )
    resumen = datos.groupby(["ambito", "medida"], as_index=False, sort=False).agg(
        celdas=("n", "size"),
        observado=("observado", "sum"),
        esperado=("esperado", "sum"),
        desvio_maximo=("relativo", "max"),
        pearson=("pearson", "sum"),
        celdas_fuera=("fuera", "sum"),
    )
    return resumen.round({"esperado": 2, "desvio_maximo": 1, "pearson": 1})


def del_saldo(calibracion: pd.DataFrame) -> pd.DataFrame:
    """Por celda, la anomalía media del saldo por partido y su error.

    La anomalía de un recuento es lo observado menos lo esperado; la del saldo, la diferencia
    entre la de la celda y la de su celda espejo, en el sentido de la medida. En una medida sin
    saldo es la del recuento propio. El error es el de recuentos de Poisson, la raíz de lo
    esperado en las dos celdas: se queda corto donde el modelo es binomial negativo.
    """
    propia = calibracion.assign(desvio=calibracion["observado"] - calibracion["esperado"])
    espejo = propia.assign(
        campo=propia["campo"].map(ESPEJO), decil_elo=DECILES + 1 - propia["decil_elo"]
    )[[*CELDA, "desvio", "esperado"]]
    espejo = espejo.rename(columns={"desvio": "desvio_rival", "esperado": "esperado_rival"})
    datos = propia.merge(espejo, on=CELDA, how="left")
    sentido = datos["medida"].map(lambda medida: MEDIDAS[medida].saldo)
    con_rival = sentido != "sin_saldo"
    total = sentido.map(SIGNO_DEL_SALDO) * (
        datos["desvio"] - datos["desvio_rival"].where(con_rival, 0.0)
    )
    varianza = datos["esperado"] + datos["esperado_rival"].where(con_rival, 0.0)
    datos["anomalia"] = total / datos["n"]
    datos["error"] = np.sqrt(varianza) / datos["n"]
    return datos[[*CELDA, "n", "anomalia", "error"]]


def resumen_del_saldo(saldo: pd.DataFrame) -> pd.DataFrame:
    """Por ámbito y medida, la mayor anomalía media del saldo y las celdas que se salen."""
    datos = saldo.assign(
        absoluta=saldo["anomalia"].abs(),
        fuera=saldo["anomalia"].abs() > DESVIACIONES * saldo["error"],
    )
    return datos.groupby(["ambito", "medida"], as_index=False, sort=False).agg(
        saldo_maximo=("absoluta", "max"), saldo_fuera=("fuera", "sum")
    )


def main() -> None:
    calibracion = pd.read_csv(AQUI / "calibracion.csv")
    saldo = del_saldo(calibracion)
    de_los_saldos = resumen_del_saldo(saldo).round({"saldo_maximo": 5})
    resumenes = {
        "resumen_elo.csv": del_elo(pd.read_csv(AQUI / "elo.csv")),
        "resumen_modelo.csv": del_modelo(pd.read_csv(AQUI / "modelo.csv")),
        "calibracion_saldo.csv": saldo.round({"anomalia": 5, "error": 5}),
        "resumen_calibracion.csv": de_la_calibracion(calibracion).merge(
            de_los_saldos, on=["ambito", "medida"]
        ),
    }
    for nombre, tabla in resumenes.items():
        agregados.escribir(tabla, AQUI / nombre)
        agregados.decir(nombre)
        agregados.imprimir(tabla)


if __name__ == "__main__":
    main()
