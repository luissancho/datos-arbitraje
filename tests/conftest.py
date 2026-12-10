"""Lo que comparten las pruebas de la ejecución de los contrastes y de su ensayo."""

import pytest

import sintetico


@pytest.fixture(scope="session")
def capa_ajustada(tmp_path_factory):
    """La capa sintética con el Elo y el modelo ajustados: se hace una vez para toda la batería."""
    return sintetico.capa_ajustada(tmp_path_factory.mktemp("capa"))
