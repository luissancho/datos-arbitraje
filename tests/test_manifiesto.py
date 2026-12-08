"""El manifiesto solo crece y solo admite fuentes autorizadas."""

import csv
import hashlib

import pytest

from arbitraje.manifiesto import (
    CABECERA,
    MANIFIESTO,
    FuenteNoAutorizada,
    HuellaDistinta,
    NoRegistrado,
    fuente_autorizada,
    registrar,
    ruta_verificada,
)

LINEA_CABECERA = ",".join(CABECERA)


@pytest.fixture
def repo(tmp_path):
    datos = tmp_path / "datos"
    (datos / "raw" / "prueba").mkdir(parents=True)
    manifiesto = datos / "manifest.csv"
    manifiesto.write_text(LINEA_CABECERA + "\n", encoding="utf-8")
    fuentes = datos / "fuentes.csv"
    fuentes.write_text(
        "fuente,sitio,condiciones_url,fecha_lectura,robots,origen,veredicto,nota\n"
        "prueba,https://ejemplo.test,https://ejemplo.test/t,2026-12-08,permite,propio,permitido,\n"
        "dudosa,https://dudosa.test,,,,propio,pendiente,\n",
        encoding="utf-8",
    )
    fichero = datos / "raw" / "prueba" / "a.csv"
    fichero.write_bytes(b"hola\n")
    return {"raiz": tmp_path, "manifiesto": manifiesto, "fuentes": fuentes, "fichero": fichero}


def _registrar(repo, fuente="prueba", notas=""):
    return registrar(
        repo["fichero"],
        fuente=fuente,
        url="https://ejemplo.test/a.csv",
        licencia="libre",
        notas=notas,
        manifiesto=repo["manifiesto"],
        fuentes=repo["fuentes"],
        raiz=repo["raiz"],
    )


def _filas(repo):
    with repo["manifiesto"].open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_registra_y_es_idempotente(repo):
    _registrar(repo)
    _registrar(repo)
    filas = _filas(repo)
    assert len(filas) == 1
    assert filas[0]["sha256"] == hashlib.sha256(b"hola\n").hexdigest()
    assert filas[0]["bytes"] == "5"
    assert filas[0]["fichero"] == "datos/raw/prueba/a.csv"
    assert filas[0]["fecha_descarga_utc"].endswith("+00:00")


def test_cambio_de_contenido_anade_fila(repo):
    _registrar(repo)
    repo["fichero"].write_bytes(b"adios\n")
    _registrar(repo)
    filas = _filas(repo)
    assert len(filas) == 2
    assert filas[1]["notas"].startswith("sustituye a ")
    assert filas[0]["sha256"] == hashlib.sha256(b"hola\n").hexdigest()


def test_fuente_sin_veredicto_no_registra(repo):
    with pytest.raises(FuenteNoAutorizada):
        _registrar(repo, fuente="dudosa")
    with pytest.raises(FuenteNoAutorizada):
        _registrar(repo, fuente="inexistente")
    assert repo["manifiesto"].read_text(encoding="utf-8").splitlines() == [LINEA_CABECERA]


def test_fichero_alterado_no_se_lee(repo):
    _registrar(repo)
    repo["fichero"].write_bytes(b"otra cosa\n")
    with pytest.raises(HuellaDistinta):
        ruta_verificada("datos/raw/prueba/a.csv", repo["manifiesto"], repo["raiz"])


def test_fichero_sin_registrar_no_se_lee(repo):
    with pytest.raises(NoRegistrado):
        ruta_verificada("datos/raw/prueba/a.csv", repo["manifiesto"], repo["raiz"])


def test_fichero_registrado_se_lee(repo):
    _registrar(repo)
    ruta = ruta_verificada("datos/raw/prueba/a.csv", repo["manifiesto"], repo["raiz"])
    assert ruta == repo["fichero"]


def test_toda_fuente_del_manifiesto_esta_autorizada():
    with MANIFIESTO.open(encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f):
            assert fuente_autorizada(fila["fuente"]), fila["fuente"]


def test_orden_registrar_anota_una_descarga_hecha_a_mano(repo, monkeypatch, capsys):
    from arbitraje import manifiesto as modulo

    monkeypatch.setattr(modulo, "RAIZ", repo["raiz"])
    monkeypatch.setattr(modulo, "MANIFIESTO", repo["manifiesto"])
    monkeypatch.setattr(modulo, "FUENTES", repo["fuentes"])
    orden = ["registrar", str(repo["fichero"]), "--fuente", "prueba",
             "--url", "https://ejemplo.test/ficha", "--licencia", "libre", "--notas", "a mano"]
    assert modulo.main(orden) == 0
    filas = _filas(repo)
    assert len(filas) == 1 and filas[0]["notas"] == "a mano" and filas[0]["bytes"] == "5"
    assert modulo.main([*orden[:3], "dudosa", *orden[4:]]) != 0
    assert len(_filas(repo)) == 1
