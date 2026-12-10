"""La ejecución única de los contrastes del protocolo (plan 4, tareas 15 y 27).

Uso: python analisis/006-contrastes/contrastes.py [--fecha AAAA-MM-DD]

Se ejecuta una vez, después de publicar la sal y con el código de la etiqueta `metodo-v1.0`. Antes
de nada comprueba que el código y las entradas son los congelados, y se detiene si no. Después
deriva de la sal el código que lleva el club contrastado, calcula en memoria los contrastes A, B y
C, sus secundarios, el control europeo y sus repeticiones de robustez, y solo al final escribe,
todo o nada:

- `RESULTADOS.md`, en la raíz: la tabla única, con el resumen y la lectura fijada de antemano;
- `resultados.csv`: una fila por contraste y repetición, con todo lo que hay detrás de cada cifra;
- `descriptivo_c.csv`: la diferencia de la hipótesis C de cada club de La Liga con 30 partidos en
  cada grupo, con su nombre;
- `descriptivo_europa.csv`: la diferencia entre liga y Europa de cada club con 30 partidos
  europeos, con su nombre;
- `cotejo_del_club.csv`: las discrepancias entre fuentes en los partidos del club.

Por el terminal solo sale el avance, sin cifras. La columna `commit` es el de la etiqueta del
método y la fecha, la de la ejecución; `--fecha` sirve para repetirla otro día con el mismo texto.
"""

import argparse
from datetime import date
from pathlib import Path

from arbitraje import agregados, ciego, congelado, contrastes, desvelado, placebos
from arbitraje.manifiesto import RAIZ

AQUI = Path(__file__).resolve().parent
# Conjuntos de comparables, permutaciones y remuestreos: los del protocolo.
N = placebos.N
PASOS = 6


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="La ejecución única de los contrastes.")
    analizador.add_argument("--fecha", type=date.fromisoformat, default=date.today(), help="AAAA-MM-DD; por defecto, hoy")
    fecha = analizador.parse_args(argv).fecha.isoformat()
    pasos = iter(range(1, PASOS + 1))

    def avance(que: str) -> None:
        agregados.decir(f"paso {next(pasos)} de {PASOS}: {que}")

    avance("comprobar que el código y las entradas son los congelados")
    commit = congelado.exigir()
    avance("derivar de la sal el código del club")
    sal = ciego.cargar_sal()
    club = desvelado.codigo_del_club(sal)
    avance("leer las entradas")
    datos = contrastes.cargar(RAIZ)
    nombres = desvelado.nombres(datos.equivalencias, sal)
    avance("calcular los contrastes")
    salidas = contrastes.calcular(datos, club, nombres, commit=commit, fecha=fecha, n=N)
    avance("escribir los resultados, todo o nada")
    con_nombre = {AQUI / f"{tipo}.csv": tipo for tipo in desvelado.TABLAS_CON_NOMBRE}
    a_escribir = {
        RAIZ / "RESULTADOS.md": salidas["resultados_md"],
        AQUI / "resultados.csv": salidas["resultados"],
        **{ruta: salidas[tipo] for ruta, tipo in con_nombre.items()},
    }
    contrastes.escribir_todo(a_escribir, con_nombre)
    avance("hecho")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
