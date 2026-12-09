"""Sportmonks: la clave va en la cabecera, los errores no se guardan y el resumen no lleva nombres."""

import json

import pytest

from arbitraje.fuentes import sportmonks as modulo
from arbitraje.fuentes.sportmonks import (
    ClaveAusente,
    LigaInesperada,
    RespuestaConErrores,
    clave,
    resumen_temporada,
    temporadas_de,
    validar_respuesta,
)
from arbitraje.manifiesto import NoRegistrado


def _liga(pais="Spain"):
    return {"data": {"id": 564, "name": "La Liga", "country": {"name": pais}, "seasons": [
        {"id": 900, "name": "2015/2016"}, {"id": 700, "name": "2005/2006"},
        {"id": 100, "name": "1999/2000"}]}}


def _partido(estado, arbitros, eventos):
    return {"id": 1, "name": "Alfa vs Beta", "state_id": estado,
            "referees": [{"referee_id": 7, "type_id": t} for t in arbitros],
            "events": [{"type_id": t, "player_name": "Fulano"} for t in eventos]}


def _temporada():
    return {"data": {"id": 700, "name": "2005/2006", "fixtures": [
        _partido(5, [6, 7, 8, 10], [16, 17, 14, 19, 20, 21, 10]),
        _partido(5, [7, 8], [14]),
        _partido(5, [6], []),
        _partido(1, [], []),
    ]}}


def test_clave(tmp_path):
    with pytest.raises(ClaveAusente):
        clave({}, tmp_path / "no-existe.env")
    env = tmp_path / ".env"
    env.write_text("API_FOOTBALL_KEY=otra\nSPORTMONKS_KEY=abc\n", encoding="utf-8")
    assert clave({}, env) == "abc"


def test_respuesta_sin_datos_no_vale():
    validar_respuesta(json.dumps({"data": []}).encode())
    with pytest.raises(RespuestaConErrores):
        validar_respuesta(json.dumps({"message": "No result(s) found"}).encode())
    with pytest.raises(RespuestaConErrores):
        validar_respuesta(b"<html>")


def test_temporadas_de_una_liga():
    assert temporadas_de(_liga(), "ES1") == [(1999, 100), (2005, 700), (2015, 900)]
    with pytest.raises(LigaInesperada):
        temporadas_de(_liga(pais="Brazil"), "ES1")


def test_resumen_de_temporada_sin_nombres():
    r = resumen_temporada(_temporada())
    assert r == {"partidos": 3, "otros_estados": 1, "con_arbitro": 2, "con_var": 1,
                 "con_eventos": 2, "goles_penalti": 1, "penaltis_fallados": 1, "rojas": 1,
                 "segundas_amarillas": 1, "amarillas": 1, "eventos_var": 1}


def test_filas_matriz_con_arbitro_de_var():
    import pandas as pd

    r = pd.DataFrame([{"liga": "ES1", "temporada": 2005, "esperados": 380, **resumen_temporada(_temporada())}])
    m = modulo.filas_matriz(r)
    assert set(m["medida"]) == {
        "arbitro", "arbitro_var", "expulsiones", "penaltis_favor", "penaltis_fallados"}
    var = m[m["medida"] == "arbitro_var"].iloc[0]
    assert (int(var["partidos_jugados"]), int(var["partidos_con_dato"])) == (380, 1)
    assert set(m["fuente"]) == {"sportmonks"} and "Fulano" not in m.to_csv()


def test_las_ordenes_piden_con_la_clave_en_la_cabecera_y_respetan_el_maximo(tmp_path, monkeypatch, capsys):
    pedidos = []

    def descargar_falso(url, destino, **opciones):
        pedidos.append((url, opciones["cabeceras"]["Authorization"]))
        destino.parent.mkdir(parents=True, exist_ok=True)
        cuerpo = _liga() if "/leagues/" in url else _temporada()
        opciones["validar"](json.dumps(cuerpo).encode())
        destino.write_text(json.dumps(cuerpo), encoding="utf-8")

    def verificada_falsa(fichero):
        ruta = tmp_path / fichero
        if not ruta.is_file():
            raise NoRegistrado(fichero)
        return ruta

    monkeypatch.setattr(modulo, "RAIZ", tmp_path)
    monkeypatch.setattr(modulo, "BRUTO", tmp_path / "datos" / "raw" / "sportmonks")
    monkeypatch.setattr(modulo, "LIGAS_API", {"ES1": 564})
    monkeypatch.setattr(modulo, "descargar", descargar_falso)
    monkeypatch.setattr(modulo, "ruta_verificada", verificada_falsa)
    monkeypatch.setenv("SPORTMONKS_KEY", "clave-de-prueba")
    base = "https://api.sportmonks.com/v3/football"

    assert modulo.main(["temporadas", "--liga", "ES1"]) != 0 and pedidos == []
    assert modulo.main(["ligas"]) == 0
    assert pedidos == [(f"{base}/leagues/564?include=seasons;country", "clave-de-prueba")]
    assert modulo.main(["temporadas", "--liga", "ES1", "--maximo", "1"]) == 0
    assert [u for u, _ in pedidos][1:] == [
        f"{base}/seasons/700?include=fixtures.events;fixtures.referees"]
    assert modulo.main(["temporadas", "--liga", "ES1"]) == 0
    assert [u for u, _ in pedidos][2:] == [
        f"{base}/seasons/900?include=fixtures.events;fixtures.referees"]
    assert all("clave-de-prueba" not in u for u, _ in pedidos)
    assert "clave-de-prueba" not in capsys.readouterr().out
    r = modulo.resumen_desde_bruto()
    assert list(r["temporada"]) == [2005, 2015] and list(r["esperados"]) == [380, 380]
