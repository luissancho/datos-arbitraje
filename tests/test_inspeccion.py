"""Inspección de ficheros en bruto: solo los anotados, y solo su forma."""

import pytest

from arbitraje import inspeccion
from arbitraje.inspeccion import cabecera, contar_filas, main
from arbitraje.manifiesto import NoRegistrado


def test_cabecera_y_filas(tmp_path):
    ruta = tmp_path / "a.csv"
    ruta.write_text('"id","equipo",goles\n1,Alfa,2\n2,Beta,0\n', encoding="utf-8")
    assert cabecera(ruta) == ["id", "equipo", "goles"]
    assert contar_filas(ruta) == 2


def test_cabecera_en_otra_codificacion(tmp_path):
    ruta = tmp_path / "a.csv"
    ruta.write_bytes("año;niño\n1;2\n".encode("cp1252"))
    assert cabecera(ruta) == ["año;niño"]


def test_la_orden_solo_abre_ficheros_anotados(tmp_path, monkeypatch, capsys):
    def verificada(fichero):
        if fichero != "datos/raw/x/a.csv":
            raise NoRegistrado(fichero)
        return tmp_path / "a.csv"

    (tmp_path / "a.csv").write_text("id,goles\n1,2\n", encoding="utf-8")
    monkeypatch.setattr(inspeccion, "ruta_verificada", verificada)
    assert main(["cabecera", "datos/raw/x/a.csv"]) == 0
    assert "id, goles" in capsys.readouterr().out
    with pytest.raises(NoRegistrado):
        main(["cabecera", "datos/raw/x/otro.csv"])


def test_la_orden_texto_muestra_solo_ficheros_pequenos(tmp_path, monkeypatch, capsys):
    (tmp_path / "leeme.txt").write_text("columna a: cosa\n", encoding="utf-8")
    (tmp_path / "grande.txt").write_text("x" * 30000, encoding="utf-8")
    monkeypatch.setattr(inspeccion, "ruta_verificada", lambda f: tmp_path / f)
    assert main(["texto", "leeme.txt"]) == 0
    assert "columna a: cosa" in capsys.readouterr().out
    assert main(["texto", "grande.txt"]) != 0
