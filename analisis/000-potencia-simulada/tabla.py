"""Genera la tabla de potencia del README de esta carpeta.

Uso, desde la raíz del repositorio:

    python analisis/000-potencia-simulada/tabla.py

No usa ningún dato del proyecto: solo las tasas publicadas que se listan
abajo, tomadas de docs/hechos-verificados.md, sección 6.
"""

from arbitraje.potencia import efecto_minimo_detectable

# Tasas por partido, sumando los dos equipos, tal como se publicaron.
TASAS_POR_PARTIDO = {
    "Expulsiones, liga con menos (0,13)": 0.13,
    "Penaltis, liga con menos (0,23)": 0.23,
    "Penaltis, La Liga (0,30)": 0.30,
    "Penaltis, liga con más (0,45)": 0.45,
    "Expulsiones, máximo citado (0,49)": 0.49,
}

PARTIDOS_POR_TEMPORADA = 38

ESCENARIOS = {
    "Hipótesis A, 17 temporadas": 17 * PARTIDOS_POR_TEMPORADA,
    "Hipótesis A recortada, 13 temporadas (expulsiones)": 13 * PARTIDOS_POR_TEMPORADA,
    "Hipótesis A recortada, 12 temporadas (penaltis)": 12 * PARTIDOS_POR_TEMPORADA,
    "Hipótesis B, 8 temporadas": 8 * PARTIDOS_POR_TEMPORADA,
    "Control europeo, 150 partidos": 150,
    "Control europeo, 100 partidos": 100,
    "Un árbitro con un equipo, 40 partidos": 40,
    "Un árbitro con un equipo, 20 partidos": 20,
    "Un árbitro con un equipo, 15 partidos": 15,
    "Un árbitro con un equipo, 10 partidos (mínimo del protocolo)": 10,
}


def _celda(tasa_por_partido: float, n_partidos: int) -> str:
    tasa_equipo = tasa_por_partido / 2
    esperados = tasa_equipo * n_partidos
    razon = efecto_minimo_detectable(tasa_equipo, n_partidos)
    aumento = (razon - 1) * 100
    return f"+{aumento:.0f} % ({esperados:.0f} esperados)"


def generar() -> str:
    cabecera = "| Escenario | Partidos | " + " | ".join(TASAS_POR_PARTIDO) + " |"
    separador = "|---|---|" + "---|" * len(TASAS_POR_PARTIDO)
    filas = [cabecera, separador]
    for nombre, n in ESCENARIOS.items():
        celdas = [_celda(t, n) for t in TASAS_POR_PARTIDO.values()]
        filas.append(f"| {nombre} | {n} | " + " | ".join(celdas) + " |")
    return "\n".join(filas)


if __name__ == "__main__":
    print(generar())
