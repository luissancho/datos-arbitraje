"""Congelado: huellas de las entradas y código idéntico a la etiqueta del método."""

import hashlib
import subprocess

import pandas as pd
import pytest

from arbitraje import agregados, congelado
from arbitraje.congelado import NoCongelado, anotar, cambiadas, exigir, fuera_de_la_etiqueta

ENTRADAS = "analisis/006-contrastes/entradas.csv"


def _git(raiz, *argumentos) -> str:
    hecho = subprocess.run(["git", "-C", str(raiz), *argumentos], capture_output=True, text=True, check=True)
    return hecho.stdout.strip()


def _commit(raiz, mensaje="cambio"):
    _git(raiz, "add", "-A")
    _git(raiz, "commit", "-q", "-m", mensaje)


def _parquet(ruta, valores=(1, 2, 3)):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"valor": list(valores)}).to_parquet(ruta, index=False)


@pytest.fixture
def repo(tmp_path):
    """Un repositorio con código, una entrada sin versionar, las entradas anotadas y la etiqueta."""
    _git(tmp_path, "init", "-q")
    for clave, valor in (("user.name", "Prueba"), ("user.email", "prueba@example.org"),
                         ("commit.gpgsign", "false"), ("tag.gpgsign", "false")):  # fmt: skip
        _git(tmp_path, "config", clave, valor)
    (tmp_path / ".gitignore").write_text("datos/modelo/\ndatos/ciego/*.parquet\n")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("A = 1\n")
    (tmp_path / "analisis" / "006-contrastes").mkdir(parents=True)
    (tmp_path / "analisis" / "006-contrastes" / "README.md").write_text("Lectura fijada.\n")
    _parquet(tmp_path / "datos" / "modelo" / "saldos.parquet")
    anotar(tmp_path)
    _commit(tmp_path, "método")
    _git(tmp_path, "tag", "-a", congelado.ETIQUETA, "-m", "método")
    return tmp_path


def test_con_solo_la_sal_despues_de_la_etiqueta_pasa(repo):
    (repo / "datos" / "sal.txt").write_text("x")
    _commit(repo, "la sal")
    commit = exigir(repo)
    assert len(commit) >= 7
    # Es el commit de la etiqueta, no el último.
    assert _git(repo, "rev-parse", f"{congelado.ETIQUETA}^{{commit}}").startswith(commit)
    assert not _git(repo, "rev-parse", "HEAD").startswith(commit)


def test_codigo_cambiado_despues_de_la_etiqueta_detiene(repo):
    (repo / "src" / "a.py").write_text("A = 2\n")
    _commit(repo)
    with pytest.raises(NoCongelado, match="src/a.py"):
        exigir(repo)


def test_un_cambio_sin_commit_tambien_detiene(repo):
    (repo / "src" / "a.py").write_text("A = 2\n")
    with pytest.raises(NoCongelado, match="src/a.py"):
        exigir(repo)


def test_un_fichero_nuevo_en_src_detiene(repo):
    (repo / "src" / "b.py").write_text("B = 1\n")
    with pytest.raises(NoCongelado, match="src/b.py"):
        exigir(repo)


def test_un_fichero_borrado_de_src_detiene(repo):
    (repo / "src" / "a.py").unlink()
    assert fuera_de_la_etiqueta(repo) == ["src/a.py"]


def test_un_resultado_escrito_no_detiene(repo):
    carpeta = repo / "analisis" / "006-contrastes"
    (carpeta / "resultados.csv").write_text("bloque\n")
    (carpeta / "README.md").write_text("Lectura fijada.\n\nResultados.\n")
    (repo / "RESULTADOS.md").write_text("tabla\n")
    assert fuera_de_la_etiqueta(repo) == []
    assert exigir(repo)


def test_otro_fichero_nuevo_en_la_carpeta_de_resultados_detiene(repo):
    (repo / "analisis" / "006-contrastes" / "otro.csv").write_text("x\n")
    with pytest.raises(NoCongelado, match="otro.csv"):
        exigir(repo)


def test_sin_etiqueta_detiene(repo):
    _git(repo, "tag", "-d", congelado.ETIQUETA)
    with pytest.raises(NoCongelado, match=congelado.ETIQUETA):
        exigir(repo)


def test_una_entrada_con_otra_huella_detiene(repo):
    _parquet(repo / "datos" / "modelo" / "saldos.parquet", valores=(1, 2, 4))
    with pytest.raises(NoCongelado, match="datos/modelo/saldos.parquet"):
        exigir(repo)


def test_una_entrada_que_falta_o_que_sobra_cuenta_como_cambiada(repo):
    assert cambiadas(repo) == []
    _parquet(repo / "datos" / "ciego" / "partidos.parquet")
    assert cambiadas(repo) == ["datos/ciego/partidos.parquet"]
    (repo / "datos" / "modelo" / "saldos.parquet").unlink()
    assert cambiadas(repo) == ["datos/ciego/partidos.parquet", "datos/modelo/saldos.parquet"]


def test_sin_entradas_anotadas_detiene(repo):
    (repo / ENTRADAS).unlink()
    with pytest.raises(NoCongelado, match="entradas.csv"):
        cambiadas(repo)


def test_anotar_cuenta_filas_y_no_lleva_codigos(tmp_path):
    _parquet(tmp_path / "datos" / "modelo" / "saldos.parquet", valores=range(5))
    _parquet(tmp_path / "datos" / "ciego" / "partidos.parquet")
    (tmp_path / "datos" / "ciego" / "HUELLAS.csv").write_text("no es una entrada\n")
    destino = tmp_path / "entradas.csv"
    tabla = anotar(tmp_path, destino)
    assert list(tabla.columns) == ["fichero", "sha256", "filas"]
    assert list(tabla["fichero"]) == ["datos/ciego/partidos.parquet", "datos/modelo/saldos.parquet"]
    assert list(tabla["filas"]) == [3, 5]
    de_los_bytes = hashlib.sha256((tmp_path / "datos" / "modelo" / "saldos.parquet").read_bytes()).hexdigest()
    assert tabla["sha256"].iloc[1] == de_los_bytes
    agregados.exigir_agregado(tabla)
    pd.testing.assert_frame_equal(pd.read_csv(destino), tabla)


def test_las_ordenes_dicen_si_cuadra_y_no_mas(repo, capsys):
    assert congelado.main(["comprobar"], raiz=repo) == 0
    assert congelado.ETIQUETA in capsys.readouterr().out
    assert congelado.main(["entradas"], raiz=repo) == 0
    _parquet(repo / "datos" / "modelo" / "saldos.parquet", valores=(9,))
    assert congelado.main(["entradas"], raiz=repo) == 1
    assert "datos/modelo/saldos.parquet" in capsys.readouterr().out
    assert congelado.main(["comprobar"], raiz=repo) == 1
    # Anotar de nuevo cuadra las entradas, pero el fichero anotado ya no es el de la etiqueta.
    assert congelado.main(["anotar"], raiz=repo) == 0
    assert cambiadas(repo) == []
    assert fuera_de_la_etiqueta(repo) == [ENTRADAS]
