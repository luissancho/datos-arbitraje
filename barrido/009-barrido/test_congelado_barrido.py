"""Las tres etiquetas y las entradas del barrido (plan 6b, tarea 8)."""

import subprocess

import congelado_barrido
import pandas as pd
import pytest
from congelado_barrido import ETIQUETA, anotar, exigir

from arbitraje import congelado
from arbitraje.congelado import NoCongelado

ARBITROS = "exploratorio/008-arbitros"
CARPETA = "barrido/009-barrido"
ETIQUETA_ARBITROS = "metodo-arbitros-v1.0.1"


def _git(raiz, *argumentos) -> str:
    hecho = subprocess.run(["git", "-C", str(raiz), *argumentos], capture_output=True, text=True, check=True)
    return hecho.stdout.strip()


def _commit(raiz, mensaje="cambio"):
    _git(raiz, "add", "-A")
    _git(raiz, "commit", "-q", "-m", mensaje)


def _escribir(raiz, ruta, texto):
    destino = raiz / ruta
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto)


@pytest.fixture
def repo(tmp_path):
    """La fase 4, el 008 y el barrido, cada uno con su etiqueta, en ese orden."""
    _git(tmp_path, "init", "-q")
    for clave, valor in (("user.name", "Prueba"), ("user.email", "prueba@example.org"),
                         ("commit.gpgsign", "false"), ("tag.gpgsign", "false")):  # fmt: skip
        _git(tmp_path, "config", clave, valor)
    _escribir(tmp_path, ".gitignore", "datos/modelo/\ndatos/barrido/\n")
    _escribir(tmp_path, "src/a.py", "A = 1\n")
    _escribir(tmp_path, "PROTOCOLO.md", "Versión 1.6\n")
    _escribir(tmp_path, "PROTOCOLO.sha256", "huella-1.6\n")
    _escribir(tmp_path, "analisis/006-contrastes/README.md", "Lectura fijada.\n")
    _escribir(tmp_path, "analisis/003-tasas-base/tasas.csv", "liga,temporada\nES1,2015\n")
    _escribir(tmp_path, "datos/equivalencias/equipos.csv", "clave,nombre\nES-a,Club A\n")
    _escribir(tmp_path, "datos/sal.txt", "sal-de-prueba\n")
    (tmp_path / "datos" / "modelo").mkdir(parents=True)
    pd.DataFrame({"valor": [1, 2]}).to_parquet(tmp_path / "datos" / "modelo" / "saldos_liga_penaltis_principal.parquet")
    pd.DataFrame({"valor": [3]}).to_parquet(tmp_path / "datos" / "modelo" / "dominio.parquet")
    congelado.anotar(tmp_path)
    _commit(tmp_path, "método")
    _git(tmp_path, "tag", "-a", congelado.ETIQUETA, "-m", "método")
    _escribir(tmp_path, f"{ARBITROS}/metodo.py", "N = 1_000_000\n")
    _escribir(tmp_path, f"{ARBITROS}/README.md", "Sin ejecutar.\n")
    _escribir(tmp_path, "PROTOCOLO.md", "Versión 1.7\n")
    _escribir(tmp_path, "PROTOCOLO.sha256", "huella-1.6\nhuella-1.7\n")
    _commit(tmp_path, "método de árbitros")
    _git(tmp_path, "tag", "-a", ETIQUETA_ARBITROS, "-m", "método de árbitros")
    _escribir(tmp_path, f"{ARBITROS}/colectivo.csv", "liga\nES1\n")
    _escribir(tmp_path, f"{CARPETA}/metodo.py", "Q = 0.05\n")
    _escribir(tmp_path, f"{CARPETA}/README.md", "Sin ejecutar.\n")
    for nombre in ("ya_visto.csv", "calibracion.csv", "nivel.csv", "potencia.csv"):
        _escribir(tmp_path, f"{CARPETA}/{nombre}", "medida\npenaltis\n")
    (tmp_path / "datos" / "barrido").mkdir(parents=True)
    pd.DataFrame({"por_clubes": [True, False]}).to_parquet(tmp_path / "datos" / "barrido" / "decide.parquet")
    anotar(tmp_path)
    _commit(tmp_path, "método del barrido")
    _git(tmp_path, "tag", "-a", ETIQUETA, "-m", "método del barrido")
    return tmp_path


def test_la_etiqueta():
    assert ETIQUETA == "metodo-barrido-v1.0"


def test_con_todo_igual_pasa_y_da_los_tres_commits(repo):
    _escribir(repo, "CLAUDE.md", "estado\n")
    _commit(repo, "estado")
    fase_4, arbitros, barrido = exigir(repo)
    assert _git(repo, "rev-parse", f"{congelado.ETIQUETA}^{{commit}}").startswith(fase_4)
    assert _git(repo, "rev-parse", f"{ETIQUETA_ARBITROS}^{{commit}}").startswith(arbitros)
    assert _git(repo, "rev-parse", f"{ETIQUETA}^{{commit}}").startswith(barrido)


def test_un_cambio_en_la_fase_4_detiene(repo):
    _escribir(repo, "src/a.py", "A = 2\n")
    with pytest.raises(NoCongelado, match="src/a.py"):
        exigir(repo)


def test_una_entrada_de_la_fase_4_cambiada_detiene(repo):
    pd.DataFrame({"valor": [9]}).to_parquet(repo / "datos" / "modelo" / "dominio.parquet")
    with pytest.raises(NoCongelado, match="dominio.parquet"):
        exigir(repo)


def test_un_cambio_en_el_008_detiene(repo):
    _escribir(repo, f"{ARBITROS}/metodo.py", "N = 10\n")
    with pytest.raises(NoCongelado, match=f"{ARBITROS}/metodo.py"):
        exigir(repo)


def test_las_salidas_del_008_no_detienen(repo):
    _escribir(repo, f"{ARBITROS}/colectivo.csv", "liga\nEN1\n")
    _escribir(repo, f"{ARBITROS}/README.md", "Ejecutado.\n")
    exigir(repo)


@pytest.mark.parametrize("ruta", [f"{CARPETA}/metodo.py", f"{CARPETA}/ya_visto.csv", f"{CARPETA}/entradas.csv"])
def test_un_cambio_en_el_barrido_detiene(repo, ruta):
    _escribir(repo, ruta, "otra cosa\n")
    with pytest.raises(NoCongelado, match=ruta):
        exigir(repo)


def test_un_fichero_nuevo_en_el_barrido_detiene(repo):
    _escribir(repo, f"{CARPETA}/otro.py", "X = 1\n")
    with pytest.raises(NoCongelado, match=f"{CARPETA}/otro.py"):
        exigir(repo)


def test_un_cambio_con_commit_en_el_barrido_detiene(repo):
    _escribir(repo, f"{CARPETA}/metodo.py", "Q = 0.1\n")
    _commit(repo)
    with pytest.raises(NoCongelado, match=f"{CARPETA}/metodo.py"):
        exigir(repo)


def test_las_salidas_del_barrido_no_detienen(repo):
    for nombre in ("celdas.csv", "robustez.csv", "README.md"):
        _escribir(repo, f"{CARPETA}/{nombre}", "escrito por la ejecución\n")
    _escribir(repo, "RESULTADOS-BARRIDO.md", "# Resultados\n")
    exigir(repo)


def test_un_protocolo_sellado_antes_del_barrido_no_detiene(repo):
    # Si la Desviación 8 sella la v1.8 antes de la etiqueta del barrido, difiere de las otras dos.
    _git(repo, "tag", "-d", ETIQUETA)
    _escribir(repo, "PROTOCOLO.md", "Versión 1.8\n")
    _commit(repo, "protocolo 1.8")
    _git(repo, "tag", "-a", ETIQUETA, "-m", "método del barrido")
    exigir(repo)


@pytest.mark.parametrize("fichero", ["PROTOCOLO.md", "PROTOCOLO.sha256"])
def test_un_cambio_del_protocolo_tras_la_etiqueta_del_barrido_detiene(repo, fichero):
    _escribir(repo, fichero, "Versión 1.9\n")
    with pytest.raises(NoCongelado, match=fichero):
        exigir(repo)


@pytest.mark.parametrize("entrada", [
    "datos/barrido/decide.parquet", "datos/modelo/saldos_liga_penaltis_principal.parquet",
])  # fmt: skip
def test_una_entrada_del_barrido_cambiada_detiene(repo, entrada):
    pd.DataFrame({"otra": [0]}).to_parquet(repo / entrada)
    with pytest.raises(NoCongelado, match=entrada):
        exigir(repo)


@pytest.mark.parametrize("entrada", ["analisis/003-tasas-base/tasas.csv", "datos/equivalencias/equipos.csv"])
def test_una_entrada_versionada_cambiada_detiene(repo, entrada):
    _escribir(repo, entrada, "otra\n")
    with pytest.raises(NoCongelado, match=entrada):
        exigir(repo)


def test_una_entrada_que_falta_detiene(repo):
    (repo / "datos" / "barrido" / "decide.parquet").unlink()
    with pytest.raises(NoCongelado, match="decide.parquet"):
        exigir(repo)


def test_sin_la_etiqueta_del_barrido_detiene(repo):
    _git(repo, "tag", "-d", ETIQUETA)
    with pytest.raises(NoCongelado, match=ETIQUETA):
        exigir(repo)


def test_anotar_lleva_todo_lo_que_lee_la_ejecucion(repo):
    tabla = pd.read_csv(repo / CARPETA / "entradas.csv")
    assert list(tabla.columns) == ["fichero", "sha256", "filas"]
    ficheros = set(tabla["fichero"])
    assert {
        "datos/barrido/decide.parquet", f"{CARPETA}/calibracion.csv", f"{CARPETA}/nivel.csv",
        f"{CARPETA}/potencia.csv", f"{CARPETA}/ya_visto.csv", "datos/modelo/dominio.parquet",
        "datos/modelo/saldos_liga_penaltis_principal.parquet", "analisis/003-tasas-base/tasas.csv",
        "datos/equivalencias/equipos.csv", "datos/sal.txt",
    } == ficheros  # fmt: skip
    filas = dict(zip(tabla["fichero"], tabla["filas"], strict=True))
    assert filas["datos/barrido/decide.parquet"] == 2
    assert filas[f"{CARPETA}/calibracion.csv"] == 1


def test_anotar_se_detiene_si_falta_una_entrada(tmp_path):
    with pytest.raises(NoCongelado, match="falta"):
        anotar(tmp_path)


def test_la_orden_comprobar(repo, capsys):
    assert congelado_barrido.main(["comprobar"], raiz=repo) == 0
    salida = capsys.readouterr().out
    assert ETIQUETA in salida and congelado.ETIQUETA in salida and ETIQUETA_ARBITROS in salida
    _escribir(repo, f"{CARPETA}/metodo.py", "Q = 0.1\n")
    assert congelado_barrido.main(["comprobar"], raiz=repo) == 1


def test_la_orden_anotar(repo):
    pd.DataFrame({"por_clubes": [True]}).to_parquet(repo / "datos" / "barrido" / "decide.parquet")
    assert congelado_barrido.main(["anotar"], raiz=repo) == 0
    tabla = pd.read_csv(repo / CARPETA / "entradas.csv")
    assert dict(zip(tabla["fichero"], tabla["filas"], strict=True))["datos/barrido/decide.parquet"] == 1
