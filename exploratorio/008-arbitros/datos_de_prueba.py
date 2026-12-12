"""Tablas de saldos sintéticas para las pruebas del análisis de árbitros (plan 5)."""

from datetime import date, timedelta

import numpy as np
import pandas as pd

COLUMNAS = (
    "id_partido", "liga", "temporada", "fecha", "equipo", "rival", "arbitro",
    "anomalia", "esperado_propio", "esperado_rival", "varianza",
)


def codigo(prefijo: str, n: int) -> str:
    return f"{prefijo}-{n:010d}"


def partido(
    i, liga, temporada, local, visitante, arbitro, anomalia, *, dia=None, varianza=1.0,
    esperado=(0.5, 0.5),
):
    """Las dos filas de un partido, con la anomalía del visitante de signo contrario.

    `esperado` es lo que el modelo espera del recuento del local y del visitante."""
    fecha = date(temporada, 9, 1) + timedelta(days=dia if dia is not None else i)
    comunes = {
        "id_partido": f"p{i}", "liga": liga, "temporada": temporada, "fecha": fecha,
        "arbitro": arbitro, "varianza": varianza,
    }
    del_local, del_visitante = esperado
    return [
        {**comunes, "equipo": local, "rival": visitante, "anomalia": anomalia,
         "esperado_propio": del_local, "esperado_rival": del_visitante},
        {**comunes, "equipo": visitante, "rival": local, "anomalia": -anomalia,
         "esperado_propio": del_visitante, "esperado_rival": del_local},
    ]


def tabla(partidos) -> pd.DataFrame:
    filas = [fila for p in partidos for fila in p]
    return pd.DataFrame(filas, columns=list(COLUMNAS))


E1, E2, E3 = codigo("E", 1), codigo("E", 2), codigo("E", 3)
A1, A2, A3 = codigo("A", 1), codigo("A", 2), codigo("A", 3)


def sinteticos(semilla: int, *, desvio: float = 0.0, temporadas=(2010, 2011, 2012, 2013)):
    """Seis equipos y seis árbitros; cada equipo recibe diez veces por temporada a un rival y un
    árbitro al azar. La anomalía no depende del árbitro, salvo `desvio` en los partidos que A1
    dirige a E1, a favor de E1."""
    rng = np.random.default_rng(semilla)
    equipos = [codigo("E", n) for n in range(1, 7)]
    jueces = [codigo("A", n) for n in range(1, 7)]
    partidos, i = [], 0
    for temporada in temporadas:
        for local in equipos:
            for _ in range(10):
                visitante = rng.choice([e for e in equipos if e != local])
                arbitro = rng.choice(jueces)
                anomalia = rng.normal()
                if arbitro == A1 and E1 in (local, visitante):
                    anomalia += desvio if local == E1 else -desvio
                partidos.append(partido(i, "ES1", temporada, local, visitante, arbitro, anomalia))
                i += 1
    return tabla(partidos).sample(frac=1.0, random_state=semilla).reset_index(drop=True)


def liga_simulable(
    semilla: int, *, temporadas=range(2010, 2016), equipos: int = 6, jueces: int = 6,
    por_temporada: int = 12, sesgo: bool = False,
):
    """Una liga con lo que espera el modelo en cada partido (0,3 el local y 0,2 el visitante) y
    anomalías a cero, para simular. Con `sesgo`, A1 dirige todos los partidos de E1 como
    visitante y ninguno como local: lo esperado de sus partidos difiere del resto."""
    rng = np.random.default_rng(semilla)
    nombres = [codigo("E", n) for n in range(1, equipos + 1)]
    arbitros = [codigo("A", n) for n in range(1, jueces + 1)]
    partidos, i = [], 0
    for temporada in temporadas:
        for local in nombres:
            for _ in range(por_temporada):
                visitante = rng.choice([e for e in nombres if e != local])
                if sesgo and visitante == E1:
                    arbitro = A1
                elif sesgo:
                    arbitro = rng.choice(arbitros[1:])
                else:
                    arbitro = rng.choice(arbitros)
                partidos.append(partido(
                    i, "ES1", temporada, local, visitante, arbitro, 0.0, esperado=(0.3, 0.2),
                ))
                i += 1
    return tabla(partidos)
