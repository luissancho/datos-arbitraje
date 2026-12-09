"""API-Football: la clave no se filtra, los errores no se guardan y la cobertura va sin nombres."""

import json

import pytest

from arbitraje.fuentes.api_football import (
    ClaveAusente,
    LigaInesperada,
    RespuestaConErrores,
    clave,
    cobertura_declarada,
    filas_matriz,
    resumen_temporada,
    validar_respuesta,
)
from arbitraje.viabilidad import CABECERA_MATRIZ


def _ligas(pais="Spain"):
    cobertura = {"fixtures": {"events": True, "lineups": False, "statistics_fixtures": True,
                              "statistics_players": False}, "standings": True}
    antigua = {"fixtures": {"events": False, "lineups": False, "statistics_fixtures": False,
                            "statistics_players": False}, "standings": True}
    return {"errors": [], "response": [{
        "league": {"id": 140, "name": "La Liga"}, "country": {"name": pais},
        "seasons": [{"year": 2010, "coverage": antigua}, {"year": 2015, "coverage": cobertura}],
    }]}


def _partido(ronda, estado, arbitro):
    return {"fixture": {"id": 1, "referee": arbitro, "status": {"short": estado}},
            "league": {"round": ronda},
            "teams": {"home": {"name": "Alfa"}, "away": {"name": "Beta"}}}


def _temporada():
    return {"errors": [], "response": [
        _partido("Regular Season - 1", "FT", "J. Ruiz, Spain"),
        _partido("Regular Season - 1", "FT", None),
        _partido("Regular Season - 2", "FT", "  "),
        _partido("Regular Season - 2", "AWD", None),
        _partido("Relegation Round", "FT", "J. Ruiz, Spain"),
    ]}


def test_clave_ausente(tmp_path):
    with pytest.raises(ClaveAusente):
        clave({}, tmp_path / "no-existe.env")


def test_clave_del_entorno_y_del_fichero(tmp_path):
    env = tmp_path / ".env"
    env.write_text("ARBITRAJE_SAL=x\nAPI_FOOTBALL_KEY='abc123'\n", encoding="utf-8")
    assert clave({}, env) == "abc123"
    assert clave({"API_FOOTBALL_KEY": " zzz\n"}, env) == "zzz"


def test_respuesta_con_errores_no_vale():
    validar_respuesta(json.dumps({"errors": [], "response": [1]}).encode())
    with pytest.raises(RespuestaConErrores):
        validar_respuesta(json.dumps({"errors": {"plan": "no access"}, "response": []}).encode())
    with pytest.raises(RespuestaConErrores):
        validar_respuesta(json.dumps({"message": "Invalid key"}).encode())
    with pytest.raises(RespuestaConErrores):
        validar_respuesta(b"no es json")


def test_cobertura_declarada():
    filas = cobertura_declarada(_ligas(), "ES1")
    assert filas == [
        {"liga": "ES1", "temporada": 2010, "eventos": False, "alineaciones": False, "estadisticas": False},
        {"liga": "ES1", "temporada": 2015, "eventos": True, "alineaciones": False, "estadisticas": True},
    ]


def test_liga_que_no_es_la_esperada():
    with pytest.raises(LigaInesperada):
        cobertura_declarada(_ligas(pais="Portugal"), "ES1")


def test_resumen_de_temporada_solo_cuenta_la_liga_regular():
    assert resumen_temporada(_temporada()) == {"jugados": 3, "con_arbitro": 1, "otros_estados": 1}


def test_filas_matriz_sin_nombres():
    m = filas_matriz([("ES1", 2015, _temporada())])
    assert ",".join(m.columns) == CABECERA_MATRIZ
    fila = m.iloc[0]
    assert (fila["fuente"], fila["medida"], fila["liga"], int(fila["temporada"])) == (
        "api_football", "arbitro", "ES1", 2015)
    assert int(fila["partidos_jugados"]) == 3 and int(fila["partidos_con_dato"]) == 1
    assert bool(fila["apta"]) is False
    assert "Ruiz" not in m.to_csv() and "Alfa" not in m.to_csv()


def test_las_ordenes_piden_solo_lo_que_falta_y_solo_lo_pedido(tmp_path, monkeypatch, capsys):
    from arbitraje.fuentes import api_football as modulo
    from arbitraje.manifiesto import NoRegistrado

    ligas = _ligas()
    ligas["response"][0]["seasons"].append({"year": 1995, "coverage": {}})
    pedidos = []

    def descargar_falso(url, destino, **opciones):
        pedidos.append((url, opciones["cabeceras"]["x-apisports-key"], opciones["tipo"]))
        assert 60 / opciones["pausa"] < 10  # el plan gratuito admite 10 peticiones por minuto
        destino.parent.mkdir(parents=True, exist_ok=True)
        cuerpo = ligas if "/leagues" in url else _temporada()
        opciones["validar"](json.dumps(cuerpo).encode())
        destino.write_text(json.dumps(cuerpo), encoding="utf-8")

    def verificada_falsa(fichero):
        ruta = tmp_path / fichero
        if not ruta.is_file():
            raise NoRegistrado(fichero)
        return ruta

    monkeypatch.setattr(modulo, "RAIZ", tmp_path)
    monkeypatch.setattr(modulo, "BRUTO", tmp_path / "datos" / "raw" / "api-football")
    monkeypatch.setattr(modulo, "LIGAS_API", {"ES1": 140})
    monkeypatch.setattr(modulo, "descargar", descargar_falso)
    monkeypatch.setattr(modulo, "ruta_verificada", verificada_falsa)
    monkeypatch.setenv("API_FOOTBALL_KEY", "clave-de-prueba")

    base = "https://v3.football.api-sports.io"
    assert modulo.main(["ligas"]) == 0
    assert [u for u, _, _ in pedidos] == [f"{base}/leagues?id=140"]
    assert modulo.main(["partidos", "--desde", "2015", "--hasta", "2015"]) == 0
    assert [u for u, _, _ in pedidos][1:] == [f"{base}/fixtures?league=140&season=2015"]
    assert modulo.main(["partidos", "--desde", "1990", "--hasta", "2015"]) == 0
    assert [u for u, _, _ in pedidos][2:] == [f"{base}/fixtures?league=140&season=2010"]
    assert {c for _, c, _ in pedidos} == {"clave-de-prueba"} and {t for _, _, t in pedidos} == {"json"}
    assert modulo.main(["ligas"]) == 0
    assert len(pedidos) == 3
    assert "clave-de-prueba" not in capsys.readouterr().out
    m = modulo.matriz_desde_bruto()
    assert list(m["temporada"]) == [2010, 2015] and set(m["liga"]) == {"ES1"}


def test_partidos_sin_haber_bajado_las_ligas_no_pide_nada(tmp_path, monkeypatch):
    from arbitraje.fuentes import api_football as modulo
    from arbitraje.manifiesto import NoRegistrado

    pedidos = []

    def verificada_falsa(fichero):
        raise NoRegistrado(fichero)

    monkeypatch.setattr(modulo, "RAIZ", tmp_path)
    monkeypatch.setattr(modulo, "BRUTO", tmp_path / "datos" / "raw" / "api-football")
    monkeypatch.setattr(modulo, "descargar", lambda *a, **k: pedidos.append(a))
    monkeypatch.setattr(modulo, "ruta_verificada", verificada_falsa)
    monkeypatch.setenv("API_FOOTBALL_KEY", "clave-de-prueba")
    assert modulo.main(["partidos", "--desde", "2022", "--hasta", "2024"]) != 0
    assert pedidos == []


def _con_eventos(identificador, eventos):
    return {"fixture": {"id": identificador, "status": {"short": "FT"}},
            "league": {"round": "Regular Season - 1"}, "events": eventos}


def _evento(tipo, detalle):
    return {"type": tipo, "detail": detalle, "player": {"name": "Fulano"}, "team": {"name": "Alfa"}}


def test_ids_de_partidos_de_liga_terminados():
    from arbitraje.fuentes.api_football import ids_de_partidos

    temporada = _temporada()
    for n, partido in enumerate(temporada["response"], start=101):
        partido["fixture"]["id"] = n
    assert ids_de_partidos(temporada) == [101, 102, 103]


def test_lotes_de_veinte():
    from arbitraje.fuentes.api_football import lotes

    assert [len(x) for x in lotes(list(range(45)))] == [20, 20, 5]
    assert lotes([]) == []


def test_clasificar_evento():
    from arbitraje.fuentes.api_football import clasificar

    assert clasificar("Goal", "Penalty") == "goles_penalti"
    assert clasificar("Goal", "Missed Penalty") == "penaltis_fallados"
    assert clasificar("Goal", "Normal Goal") is None
    assert clasificar("Card", "Red Card") == "rojas"
    assert clasificar("Card", "Second Yellow card") == "segundas_amarillas"
    assert clasificar("Card", "Yellow Card") == "amarillas"
    assert clasificar("Var", "Penalty confirmed") is None
    assert clasificar(None, None) is None


def test_resumen_de_eventos_sin_nombres():
    from arbitraje.fuentes.api_football import resumen_de_eventos, vocabulario

    lote = {"errors": [], "response": [
        _con_eventos(1, [_evento("Goal", "Penalty"), _evento("Goal", "Missed Penalty"),
                         _evento("Card", "Red Card"), _evento("Card", "Yellow Card")]),
        _con_eventos(2, []),
        _con_eventos(3, [_evento("Goal", "Normal Goal"), _evento("Var", "Penalty cancelled")]),
    ]}
    assert resumen_de_eventos([lote]) == {
        "partidos": 3, "con_eventos": 2, "goles_penalti": 1, "penaltis_fallados": 1,
        "rojas": 1, "segundas_amarillas": 0, "amarillas": 1}
    v = vocabulario([lote])
    assert v[("Goal", "Penalty")] == 1 and v[("Var", "Penalty cancelled")] == 1
    assert "Fulano" not in str(v) and "Alfa" not in str(v)


def test_la_orden_eventos_pide_lotes_de_veinte_y_respeta_el_maximo(tmp_path, monkeypatch):
    from arbitraje.fuentes import api_football as modulo
    from arbitraje.manifiesto import NoRegistrado

    temporada = {"errors": [], "response": [
        {"fixture": {"id": n, "referee": "X", "status": {"short": "FT"}},
         "league": {"round": "Regular Season - 1"}} for n in range(1, 46)]}
    bruto = tmp_path / "datos" / "raw" / "api-football"
    bruto.mkdir(parents=True)
    (bruto / "fixtures_ES1_2024.json").write_text(json.dumps(temporada), encoding="utf-8")
    pedidos = []

    def descargar_falso(url, destino, **opciones):
        pedidos.append(url)
        destino.write_text(json.dumps({"errors": [], "response": []}), encoding="utf-8")

    def verificada_falsa(fichero):
        ruta = tmp_path / fichero
        if not ruta.is_file():
            raise NoRegistrado(fichero)
        return ruta

    monkeypatch.setattr(modulo, "RAIZ", tmp_path)
    monkeypatch.setattr(modulo, "BRUTO", bruto)
    monkeypatch.setattr(modulo, "descargar", descargar_falso)
    monkeypatch.setattr(modulo, "ruta_verificada", verificada_falsa)
    monkeypatch.setenv("API_FOOTBALL_KEY", "clave-de-prueba")
    orden = ["eventos", "--liga", "ES1", "--desde", "2024", "--hasta", "2024"]
    assert modulo.main([*orden, "--maximo", "2"]) == 0
    assert len(pedidos) == 2
    assert pedidos[0] == "https://v3.football.api-sports.io/fixtures?ids=" + "-".join(
        str(n) for n in range(1, 21))
    assert modulo.main([*orden, "--maximo", "5"]) == 0
    assert len(pedidos) == 3 and pedidos[2].endswith("ids=41-42-43-44-45")
    assert modulo.main([*orden, "--maximo", "2", "--tamano", "1"]) == 0
    assert pedidos[3:] == ["https://v3.football.api-sports.io/fixtures?id=1",
                           "https://v3.football.api-sports.io/fixtures?id=2"]
    assert modulo.main([*orden, "--maximo", "1", "--tamano", "1"]) == 0
    assert pedidos[5:] == ["https://v3.football.api-sports.io/fixtures?id=3"]
    assert len(modulo._eventos_anotados("ES1", 2024)) == 6
