"""La capa sintética del barrido, que se escribe una vez para toda la batería (plan 6b)."""

import pytest
from datos_de_prueba import capa as escribir_capa


@pytest.fixture(scope="session")
def capa(tmp_path_factory):
    """La raíz de un repositorio de prueba con lo que lee el barrido."""
    return escribir_capa(tmp_path_factory.mktemp("capa"))
