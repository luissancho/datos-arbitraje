"""Las dos etiquetas: el método de la fase 4 intacto y el del 008 idéntico al suyo (plan 5, tarea 9)."""

import subprocess

import congelado_arbitros
import pandas as pd
import pytest
from congelado_arbitros import ETIQUETA, exigir

from arbitraje import congelado
from arbitraje.congelado import NoCongelado, anotar

CARPETA = "exploratorio/008-arbitros"


def _git(raiz, *argumentos) -> str:
    hecho = subprocess.run(["git", "-C", str(raiz), *argumentos], capture_output=True, text=True,
                           check=True)
    return hecho.stdout.strip()


def _commit(raiz, mensaje="cambio"):
    _git(raiz, "add", "-A")
    _git(raiz, "commit", "-q", "-m", mensaje)


@pytest.fixture
def repo(tmp_path):
    """Un repositorio con el método de la fase 4 etiquetado y, encima, el del 008 etiquetado."""
    _git(tmp_path, "init", "-q")
    for clave, valor in (("user.name", "Prueba"), ("user.email", "prueba@example.org"),
                         ("commit.gpgsign", "false"), ("tag.gpgsign", "false")):
        _git(tmp_path, "config", clave, valor)
    (tmp_path / ".gitignore").write_text("datos/modelo/\n")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("A = 1\n")
    (tmp_path / "PROTOCOLO.md").write_text("Versión 1.6\n")
    (tmp_path / "PROTOCOLO.sha256").write_text("huella-1.6\n")
    (tmp_path / "analisis" / "006-contrastes").mkdir(parents=True)
    (tmp_path / "analisis" / "006-contrastes" / "README.md").write_text("Lectura fijada.\n")
    (tmp_path / "datos" / "modelo").mkdir(parents=True)
    pd.DataFrame({"valor": [1, 2]}).to_parquet(tmp_path / "datos" / "modelo" / "s.parquet")
    anotar(tmp_path)
    _commit(tmp_path, "método")
    _git(tmp_path, "tag", "-a", congelado.ETIQUETA, "-m", "método")
    (tmp_path / CARPETA).mkdir(parents=True)
    (tmp_path / CARPETA / "metodo.py").write_text("N = 10_000\n")
    (tmp_path / CARPETA / "README.md").write_text("Sin ejecutar.\n")
    (tmp_path / CARPETA / "potencia.csv").write_text("liga\nES1\n")
    # La Desviación 7 sella el protocolo v1.7 después de `metodo-v1.0` y antes del 008.
    (tmp_path / "PROTOCOLO.md").write_text("Versión 1.7\n")
    (tmp_path / "PROTOCOLO.sha256").write_text("huella-1.6\nhuella-1.7\n")
    _commit(tmp_path, "método de árbitros")
    _git(tmp_path, "tag", "-a", ETIQUETA, "-m", "método de árbitros")
    return tmp_path


def test_con_todo_igual_pasa_y_da_los_dos_commits(repo):
    (repo / "CLAUDE.md").write_text("estado\n")
    _commit(repo, "estado")
    fase_4, arbitros = exigir(repo)
    assert _git(repo, "rev-parse", f"{congelado.ETIQUETA}^{{commit}}").startswith(fase_4)
    assert _git(repo, "rev-parse", f"{ETIQUETA}^{{commit}}").startswith(arbitros)
    assert fase_4 != arbitros


def test_un_cambio_en_src_detiene_aunque_el_008_este_igual(repo):
    (repo / "src" / "a.py").write_text("A = 2\n")
    with pytest.raises(NoCongelado, match="src/a.py"):
        exigir(repo)


def test_el_protocolo_sellado_despues_de_la_fase_4_no_detiene(repo):
    assert _git(repo, "diff", "--name-only", congelado.ETIQUETA, "--", "PROTOCOLO.md")
    exigir(repo)


@pytest.mark.parametrize("fichero", ["PROTOCOLO.md", "PROTOCOLO.sha256"])
def test_un_cambio_del_protocolo_tras_la_etiqueta_de_arbitros_detiene(repo, fichero):
    (repo / fichero).write_text("Versión 1.8\n")
    _commit(repo)
    with pytest.raises(NoCongelado, match=fichero):
        exigir(repo)


def test_un_cambio_sin_commit_del_protocolo_detiene(repo):
    (repo / "PROTOCOLO.md").write_text("Versión 1.6\n")
    with pytest.raises(NoCongelado, match="PROTOCOLO.md"):
        exigir(repo)


def test_una_entrada_de_la_fase_4_cambiada_detiene(repo):
    pd.DataFrame({"valor": [1, 3]}).to_parquet(repo / "datos" / "modelo" / "s.parquet")
    with pytest.raises(NoCongelado, match="s.parquet"):
        exigir(repo)


def test_un_cambio_en_el_008_detiene(repo):
    (repo / CARPETA / "metodo.py").write_text("N = 1_000_000\n")
    _commit(repo)
    with pytest.raises(NoCongelado, match="metodo.py"):
        exigir(repo)


def test_un_cambio_sin_commit_en_el_008_detiene(repo):
    (repo / CARPETA / "potencia.csv").write_text("liga\nIT1\n")
    with pytest.raises(NoCongelado, match="potencia.csv"):
        exigir(repo)


def test_un_fichero_nuevo_en_exploratorio_detiene(repo):
    (repo / "exploratorio" / "otro.py").write_text("x = 1\n")
    with pytest.raises(NoCongelado, match="exploratorio/otro.py"):
        exigir(repo)


def test_las_salidas_escritas_no_detienen(repo):
    for nombre in ("colectivo.csv", "parejas.csv", "robustez.csv", "entradas.csv"):
        (repo / CARPETA / nombre).write_text("x\n")
    (repo / CARPETA / "README.md").write_text("Resultado.\n")
    (repo / "RESULTADOS-ARBITROS.md").write_text("# Resultados exploratorios: árbitros\n")
    exigir(repo)


def test_sin_la_etiqueta_de_arbitros_detiene(repo):
    _git(repo, "tag", "-d", ETIQUETA)
    with pytest.raises(NoCongelado, match=ETIQUETA):
        exigir(repo)


def test_la_orden_comprobar(repo, capsys):
    assert congelado_arbitros.main(["comprobar"], raiz=repo) == 0
    assert ETIQUETA in capsys.readouterr().out
    (repo / CARPETA / "metodo.py").write_text("N = 1\n")
    assert congelado_arbitros.main(["comprobar"], raiz=repo) == 1
