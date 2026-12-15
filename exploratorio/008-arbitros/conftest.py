"""La capa sintética del plan 4, con el modelo ajustado y lo que el 008 lee a su lado (plan 5)."""

import shutil
from pathlib import Path

import pytest

import sintetico

CARPETA = Path(__file__).resolve().parent
ARBITROS = "clave,liga,fuente,nombre\n" + "".join(
    f"{liga}-arb{i},{liga},football_data,Árbitro {liga} Número {i}\n"
    for liga in ("ES1", "EN1", "DE1", "IT1", "FR1") for i in range(6)
)


@pytest.fixture(scope="session")
def capa_arbitros(tmp_path_factory):
    """La capa sintética ajustada, con `arbitros.csv` y la carpeta del 008 con sus cabeceras."""
    raiz = sintetico.capa_ajustada(tmp_path_factory.mktemp("capa"))
    (raiz / "datos" / "equivalencias" / "arbitros.csv").write_text(ARBITROS, encoding="utf-8")
    carpeta = raiz / "exploratorio" / "008-arbitros"
    carpeta.mkdir(parents=True)
    for nombre in ("fusiones.csv", "ya_visto.csv"):
        shutil.copy(CARPETA / nombre, carpeta / nombre)
    return raiz
