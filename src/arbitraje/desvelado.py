"""Desvelado: publicar la sal, saber qué código lleva el club contrastado y escribir con nombre.

El desvelado es publicar la sal del ciego en un commit (protocolo, sección 10). Con ella cualquiera
repite los códigos y comprueba que el análisis anterior se hizo a ciegas. La sal se escribe en
`datos/sal.txt` sin pasar por el terminal: no se imprime ni entra en ningún mensaje de error.

Después del desvelado hay tres tablas que llevan el nombre de los clubes. Son descriptivas, tienen
las columnas fijadas aquí y no pueden llevar ningún código.

Antes del desvelado puede comprobarse, con la sal del `.env` y sin mostrarla, que todo equipo de
la capa ciega tendrá nombre cuando se publique: la orden `nombres` solo dice recuentos.

Uso:
    python -m arbitraje.desvelado sal       # exige el código congelado y escribe datos/sal.txt
    python -m arbitraje.desvelado nombres   # cuántos equipos de la capa ciega tienen nombre; solo recuentos
"""

from __future__ import annotations

import argparse
import hashlib
from collections.abc import Iterable, Mapping
from pathlib import Path

import pandas as pd

from arbitraje import agregados, ciego, congelado
from arbitraje.manifiesto import RAIZ

# El club de las hipótesis A, B y C, por su clave en `datos/equivalencias/equipos.csv`.
CLUB_CONTRASTADO = "ES-barcelona"
NOMBRE_DEL_CLUB = "FC Barcelona"
SAL_PUBLICADA = ciego.SAL_PUBLICADA
FUENTE_DEL_NOMBRE = "football_data"
TABLAS_CON_NOMBRE: dict[str, tuple[str, ...]] = {
    "descriptivo_c": ("medida", "club", "veteranos", "nuevos", "diferencia"),
    "descriptivo_europa": (
        "hipotesis", "medida", "club", "partidos_liga", "partidos_europa", "diferencia", "tipificada",
    ),
    "cotejo_del_club": ("medida", "fuente_a", "fuente_b", "periodo", "lado", "filas", "suma_a", "suma_b"),
}  # fmt: skip


class YaDesvelado(Exception):
    """La sal ya está publicada: no se escribe dos veces."""


def publicar_sal(destino: Path | None = None, *, sal: str | None = None, huella_publicada: Path | None = None) -> Path:
    """Escribe la sal en `destino`, sin salto de línea, solo si es la sellada. No imprime nada.

    Sin `destino`, en `datos/sal.txt`; sin `sal`, la del entorno o la del `.env`.
    """
    destino = SAL_PUBLICADA if destino is None else destino
    huella_publicada = ciego.HUELLA_SAL if huella_publicada is None else huella_publicada
    if destino.exists():
        raise YaDesvelado(f"{destino.name} ya existe")
    if sal is None:
        sal = ciego.cargar_sal(huella_publicada=huella_publicada)
    sellada = huella_publicada.read_text(encoding="utf-8").strip()
    if hashlib.sha256(sal.encode("utf-8")).hexdigest() != sellada:
        raise ciego.SalInvalida(f"la sal no coincide con la huella sellada en {huella_publicada.name}")
    destino.write_bytes(sal.encode("utf-8"))
    return destino


def codigo_del_club(sal: str) -> str:
    """El código que lleva en la capa ciega el club contrastado."""
    return ciego.codigo(CLUB_CONTRASTADO, "equipo", sal)


def nombres(equivalencias: pd.DataFrame, sal: str) -> dict[str, str]:
    """De código de equipo a nombre, para las tablas con nombre.

    El nombre es el de la fila de football-data.co.uk de su clave y, si no la hay, el de la primera
    fuente por orden alfabético. El del club contrastado es `NOMBRE_DEL_CLUB`.
    """
    por_orden = equivalencias.assign(otra=equivalencias["fuente"] != FUENTE_DEL_NOMBRE)
    primero = por_orden.sort_values(["clave", "otra", "fuente", "nombre"]).drop_duplicates("clave")
    codigos = ciego._tabla_de_codigos(set(primero["clave"]), "equipo", sal)
    tabla = {codigos[clave]: nombre for clave, nombre in zip(primero["clave"], primero["nombre"], strict=True)}
    tabla[codigo_del_club(sal)] = NOMBRE_DEL_CLUB
    return tabla


def sin_nombre(codigos: Iterable[str], tabla: Mapping[str, str]) -> int:
    """Cuántos códigos de equipo distintos no tienen nombre en `tabla`."""
    return len(set(codigos) - set(tabla))


def comprobar_nombres(raiz: Path, sal: str) -> tuple[int, int, int, int]:
    """Recuentos de la comprobación de los nombres, sin ninguna identidad.

    Son cuatro: los equipos de la capa ciega de liga, cuántos de ellos no tendrían nombre en las
    tablas con nombre, las claves de las equivalencias y cuántas de ellas dan un código que no
    está en la capa ciega.
    """
    equivalencias = pd.read_csv(raiz / "datos" / "equivalencias" / "equipos.csv")
    partidos = pd.read_parquet(raiz / "datos" / "ciego" / "partidos.parquet", columns=["local", "visitante"])
    equipos = set(partidos["local"]) | set(partidos["visitante"])
    claves = set(equivalencias["clave"])
    fuera = {ciego.codigo(clave, "equipo", sal) for clave in claves} - equipos
    return len(equipos), sin_nombre(equipos, nombres(equivalencias, sal)), len(claves), len(fuera)


def escribir_con_nombre(tabla: pd.DataFrame, ruta: Path, tipo: str) -> None:
    """Escribe una tabla con nombres de club, si tiene las columnas de su tipo y ningún código."""
    if list(tabla.columns) != list(TABLAS_CON_NOMBRE[tipo]):
        raise agregados.NoEsAgregado(f"las columnas no son las de {tipo}: {', '.join(TABLAS_CON_NOMBRE[tipo])}")
    for columna in tabla.columns:
        if agregados._lleva_codigo(tabla[columna]):
            raise agregados.NoEsAgregado(f"la columna {columna} lleva códigos")
    tabla.to_csv(ruta, index=False, lineterminator="\n")


def _orden_nombres() -> int:
    try:
        sal = ciego.cargar_sal(huella_publicada=ciego.HUELLA_SAL)
    except ciego.SalInvalida as error:
        agregados.decir(f"No se comprueban los nombres: {error}")
        return 1
    equipos, sin, claves, fuera = comprobar_nombres(RAIZ, sal)
    agregados.decir(f"Equipos de la capa ciega de liga: {equipos}; sin nombre en las equivalencias: {sin}")
    agregados.decir(f"Claves de las equivalencias: {claves}; con un código que no está en la capa ciega: {fuera}")
    return 1 if sin else 0


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Desvelado: publica la sal del ciego.")
    analizador.add_argument("orden", choices=("sal", "nombres"))
    if analizador.parse_args(argv).orden == "nombres":
        return _orden_nombres()
    try:
        congelado.exigir()
        ruta = publicar_sal()
    except (congelado.NoCongelado, YaDesvelado, ciego.SalInvalida) as error:
        agregados.decir(f"No se escribe la sal: {error}")
        return 1
    agregados.decir(f"Sal escrita en {ruta.relative_to(RAIZ).as_posix()}; su huella coincide con la sellada")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
