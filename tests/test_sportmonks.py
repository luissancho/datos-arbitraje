"""Sportmonks: la clave va en la cabecera, los errores no se guardan y el resumen no lleva nombres."""

import json

import pandas as pd
import pytest

from arbitraje.esquema import COLUMNAS_PARTIDOS_EUROPA
from arbitraje.fuentes import sportmonks as modulo
from arbitraje.fuentes.sportmonks import (
    ClaveAusente,
    ClaveRepetida,
    FaseDesconocida,
    LigaInesperada,
    RespuestaConErrores,
    ambito_de,
    clave,
    enlace_temporada,
    estados_temporada,
    fases_temporada,
    identificadores_de,
    leer,
    leer_estadisticas,
    leer_europa,
    partidos_de,
    partidos_sin_eventos,
    penaltis_en_juego_con_tanda,
    penaltis_por_fecha,
    resumen_de_europa,
    resumen_estadisticas,
    resumen_europeo,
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
                 "segundas_amarillas": 1, "amarillas": 1, "eventos_var": 1, "completados": 0}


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
    monkeypatch.setattr(modulo, "COMPETICIONES_UEFA", {})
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
    assert modulo.main(["equipos", "--liga", "ES1", "--maximo", "1"]) == 0
    assert [u for u, _ in pedidos][3:] == [
        f"{base}/seasons/700?include=fixtures.participants;fixtures.scores;fixtures.referees.referee"]
    assert (tmp_path / "datos/raw/sportmonks/equipos_ES1_2005.json").is_file()
    assert all("clave-de-prueba" not in u for u, _ in pedidos)
    e = modulo.enlace_desde_bruto()
    assert list(e["temporada"]) == [2005] and list(e["partidos"]) == [3]
    assert modulo.main(["sueltos", "--liga", "ES1", "--desde", "2005", "--hasta", "2005"]) == 0
    assert [u for u, _ in pedidos][4:] == [f"{base}/fixtures/1?include=events"]
    assert (tmp_path / "datos/raw/sportmonks/partido_1.json").is_file()
    assert "1 partidos jugados sin eventos; 1 pedidos uno a uno; 0 traen eventos" in capsys.readouterr().out
    s = modulo.estados_desde_bruto()
    assert list(s.columns) == ["liga", "temporada", "estado", "partidos", "con_eventos", "con_marcador"]
    assert s.values.tolist() == [["ES1", 2005, 1, 1, 0, 0], ["ES1", 2005, 5, 3, 2, 0]]


def _eventos_con_equipo():
    return {"data": {"id": 700, "fixtures": [
        {"id": 1, "state_id": 5, "events": [
            {"type_id": 16, "participant_id": 11}, {"type_id": 19, "participant_id": 12},
            {"type_id": 19, "participant_id": 99}]},
        {"id": 2, "state_id": 5, "events": [{"type_id": 19, "participant_id": 11}]},
        {"id": 3, "state_id": 5, "events": []},
        {"id": 4, "state_id": 1, "events": [{"type_id": 19, "participant_id": 11}]},
    ]}}


def _equipos():
    def equipo(identificador, nombre, lugar):
        return {"id": identificador, "name": nombre, "meta": {"location": lugar}}

    def marcador(identificador, lugar, goles):
        return {"participant_id": identificador, "description": "CURRENT",
                "score": {"goals": goles, "participant": lugar}}

    return {"data": {"id": 700, "fixtures": [
        {"id": 1, "state_id": 5,
         "participants": [equipo(11, "Alfa", "home"), equipo(12, "Beta", "away")],
         "scores": [marcador(11, "home", 2), marcador(12, "away", 0),
                    {"participant_id": 11, "description": "1ST_HALF", "score": {"goals": 1}}],
         "referees": [{"referee_id": 7, "type_id": 6, "referee": {"id": 7, "name": "Mengano"}},
                      {"referee_id": 9, "type_id": 7, "referee": {"id": 9, "name": "Zutano"}}]},
        {"id": 2, "state_id": 5, "participants": [equipo(11, "Alfa", "home")], "scores": [],
         "referees": [{"referee_id": 8, "type_id": 6}]},
        {"id": 4, "state_id": 1,
         "participants": [equipo(11, "Alfa", "home"), equipo(12, "Beta", "away")],
         "scores": [], "referees": []},
    ]}}


def test_enlace_de_eventos_con_equipos():
    r = enlace_temporada(_eventos_con_equipo(), _equipos())
    assert r == {"partidos": 3, "con_equipos": 1, "con_marcador": 1, "eventos": 4,
                 "eventos_enlazados": 2, "arbitros": 2, "arbitros_con_nombre": 1}
    assert "Alfa" not in str(r) and "Mengano" not in str(r)


def test_estados_de_los_partidos_de_una_temporada():
    assert estados_temporada(_eventos_con_equipo(), _equipos()) == {
        1: {"partidos": 1, "con_eventos": 1, "con_marcador": 0},
        5: {"partidos": 3, "con_eventos": 2, "con_marcador": 1},
    }


def test_un_partido_acabado_en_la_prorroga_o_en_penaltis_cuenta_como_terminado():
    # La documentación de Sportmonks da por acabados los estados 5 (FT), 7 (AET) y 8 (FT_PEN).
    temporada = {"data": {"fixtures": [
        _partido(5, [6], [16]), _partido(7, [6], [17]), _partido(8, [], []), _partido(17, [6], [16]),
        _partido(10, [], [])]}}
    r = resumen_temporada(temporada)
    assert (r["partidos"], r["otros_estados"]) == (3, 2)
    assert (r["goles_penalti"], r["penaltis_fallados"], r["con_arbitro"]) == (1, 1, 2)
    assert enlace_temporada(temporada, {"data": {"fixtures": []}})["partidos"] == 3


def test_partidos_jugados_sin_eventos():
    assert partidos_sin_eventos(_eventos_con_equipo()) == [3]


def _a_mano(identificador, **valores):
    """Las cuatro filas de penaltis de un partido completado a mano."""
    return [
        {"fuente": "sportmonks", "id_partido_fuente": str(identificador), "lado": lado,
         "medida": medida, "valor": str(valores.get(f"{medida}_{lado}", 0)),
         "motivo": "falta en la fuente"}
        for lado in ("local", "visitante")
        for medida in ("goles_penalti", "penaltis_fallados")
    ]


def test_un_partido_completado_a_mano_cuenta_sus_penaltis():
    # El 3 está jugado y sin eventos; el 1 ya trae eventos y su corrección no se aplica.
    correcciones = (_a_mano(3, goles_penalti_local=1, penaltis_fallados_visitante=2)
                    + _a_mano(1, goles_penalti_local=5)
                    + [{**_a_mano(3)[0], "fuente": "api_football", "valor": "9"}])
    r = resumen_temporada(_eventos_con_equipo(), correcciones)
    assert (r["partidos"], r["con_eventos"], r["completados"]) == (3, 2, 1)
    assert (r["goles_penalti"], r["penaltis_fallados"]) == (1 + 1, 0 + 2)


def test_penaltis_por_fecha_y_lado():
    eventos = {"data": {"fixtures": [
        {"id": 1, "state_id": 5, "starting_at": "2021-01-01 20:00:00", "events": [
            {"type_id": 16, "participant_id": 11}, {"type_id": 17, "participant_id": 12},
            {"type_id": 19, "participant_id": 12}]},
        {"id": 2, "state_id": 5, "starting_at": "2021-01-01 15:00:00", "events": []},
        {"id": 3, "state_id": 5, "starting_at": "2021-01-02 15:00:00", "events": [
            {"type_id": 16, "participant_id": 21}]},
        {"id": 4, "state_id": 10, "starting_at": "2021-01-02 15:00:00", "events": []},
    ]}}

    def partido(identificador, local, visitante):
        return {"id": identificador, "participants": [
            {"id": local, "name": "Alfa", "meta": {"location": "home"}},
            {"id": visitante, "name": "Beta", "meta": {"location": "away"}}]}

    equipos = {"data": {"fixtures": [partido(1, 11, 12), partido(2, 13, 14), partido(3, 22, 21)]}}
    r = penaltis_por_fecha(eventos, equipos, _a_mano(2, goles_penalti_visitante=1))
    assert list(r.columns) == [
        "fecha", "partidos", "goles_penalti_local", "goles_penalti_visitante",
        "penaltis_fallados_local", "penaltis_fallados_visitante"]
    assert r.values.tolist() == [["2021-01-01", 2, 1, 1, 0, 1], ["2021-01-02", 1, 0, 1, 0, 0]]
    assert "Alfa" not in r.to_csv()


def _competicion(nombre="UEFA Champions League"):
    return {"data": {"id": 2, "name": nombre, "country": {"name": "Europe"}, "seasons": [
        {"id": 900, "name": "2015/2016"}, {"id": 700, "name": "2005/2006"}]}}


def test_temporadas_de_una_competicion_europea():
    assert temporadas_de(_competicion(), "UCL") == [(2005, 700), (2015, 900)]
    with pytest.raises(LigaInesperada):
        temporadas_de(_competicion("Copa del Rey"), "UCL")
    with pytest.raises(LigaInesperada):
        temporadas_de(_competicion("UEFA Europa League"), "UECL")


def test_las_competiciones_europeas_se_piden_con_sus_fases(tmp_path, monkeypatch, capsys):
    pedidos = []

    def descargar_falso(url, destino, **opciones):
        pedidos.append(url)
        destino.parent.mkdir(parents=True, exist_ok=True)
        cuerpo = _competicion() if "/leagues/" in url else _temporada()
        destino.write_text(json.dumps(cuerpo), encoding="utf-8")

    def verificada_falsa(fichero):
        ruta = tmp_path / fichero
        if not ruta.is_file():
            raise NoRegistrado(fichero)
        return ruta

    monkeypatch.setattr(modulo, "RAIZ", tmp_path)
    monkeypatch.setattr(modulo, "BRUTO", tmp_path / "datos" / "raw" / "sportmonks")
    monkeypatch.setattr(modulo, "LIGAS_API", {})
    monkeypatch.setattr(modulo, "COMPETICIONES_UEFA", {"UCL": 2})
    monkeypatch.setattr(modulo, "descargar", descargar_falso)
    monkeypatch.setattr(modulo, "ruta_verificada", verificada_falsa)
    monkeypatch.setenv("SPORTMONKS_KEY", "clave-de-prueba")
    base = "https://api.sportmonks.com/v3/football"

    assert modulo.main(["ligas"]) == 0
    assert modulo.main(["temporadas", "--liga", "UCL", "--maximo", "1"]) == 0
    assert modulo.main(["fases", "--liga", "UCL", "--maximo", "1"]) == 0
    assert pedidos == [
        f"{base}/leagues/2?include=seasons;country",
        f"{base}/seasons/700?include=fixtures.events;fixtures.referees",
        f"{base}/seasons/700?include=stages",
    ]
    assert (tmp_path / "datos/raw/sportmonks/fases_UCL_2005.json").is_file()
    assert modulo.main(["estadisticas", "--liga", "UCL", "--maximo", "1"]) == 0
    assert modulo.main(["tipos", "--liga", "UCL", "--maximo", "1"]) == 0
    assert pedidos[3:] == [
        f"{base}/seasons/700?include=fixtures.statistics&filters=fixtureStatisticTypes:42,47,56,83,84,85,86",
        f"{base}/seasons/700?include=fixtures.statistics.type",
    ]
    assert (tmp_path / "datos/raw/sportmonks/estadisticas_UCL_2005.json").is_file()
    assert (tmp_path / "datos/raw/sportmonks/tipos_UCL_2005.json").is_file()
    assert "clave-de-prueba" not in capsys.readouterr().out


def test_partidos_por_fase_de_una_competicion():
    def partido(identificador, estado, fase, eventos):
        return {"id": identificador, "state_id": estado, "stage_id": fase,
                "events": [{"type_id": 19}] * eventos}

    eventos = {"data": {"fixtures": [
        partido(1, 5, 10, 2), partido(2, 5, 10, 0), partido(3, 5, 20, 1), partido(4, 10, 20, 0),
        partido(5, 5, 99, 1)]}}
    fases = {"data": {"stages": [
        {"id": 20, "name": "Final", "type_id": 224, "sort_order": 2},
        {"id": 10, "name": "Group Stage", "type_id": 223, "sort_order": 1},
        {"id": 30, "name": "Preliminary Round", "type_id": 225, "sort_order": 0}]}}
    assert fases_temporada(eventos, fases) == [
        {"fase": "Preliminary Round", "tipo": 225, "partidos": 0, "con_eventos": 0},
        {"fase": "Group Stage", "tipo": 223, "partidos": 2, "con_eventos": 1},
        {"fase": "Final", "tipo": 224, "partidos": 1, "con_eventos": 1},
        {"fase": "(sin fase)", "tipo": 0, "partidos": 1, "con_eventos": 1},
    ]


def test_ambito_de_las_fases():
    assert ambito_de("Group Stage") == ambito_de("Group stage") == ambito_de("League Stage") == "grupos"
    assert ambito_de("8th Finals") == ambito_de("Knockout Round Play-offs") == ambito_de("Final") == "eliminatorias"
    assert ambito_de("Play-offs") == ambito_de("3rd Qualifying Round") == ambito_de("1st Round") == "fuera"
    with pytest.raises(FaseDesconocida):
        ambito_de("Super Final")


def test_resumen_europeo_solo_cuenta_desde_la_fase_de_grupos():
    def partido(identificador, estado, fase, tipos):
        return {"id": identificador, "state_id": estado, "stage_id": fase,
                "events": [{"type_id": t} for t in tipos]}

    eventos = {"data": {"fixtures": [
        partido(1, 5, 10, [16, 20]), partido(2, 5, 10, []), partido(3, 7, 20, [17, 21, 19]),
        partido(4, 5, 30, [16, 16]), partido(5, 10, 10, [])]}}
    fases = {"data": {"stages": [
        {"id": 10, "name": "Group Stage"}, {"id": 20, "name": "Final"}, {"id": 30, "name": "Play-offs"}]}}
    assert resumen_europeo(eventos, fases) == {
        "partidos": 3, "de_grupos": 2, "fuera_de_ambito": 1, "con_eventos": 2, "goles_penalti": 1,
        "penaltis_fallados": 1, "rojas": 1, "segundas_amarillas": 1}
    eventos["data"]["fixtures"].append(partido(6, 5, 99, []))
    with pytest.raises(FaseDesconocida):
        resumen_europeo(eventos, fases)


def test_partidos_de_una_temporada_con_nombres_y_marcador():
    from datetime import date

    datos = _equipos()
    for partido, cuando in zip(datos["data"]["fixtures"], ("2021-01-01 20:00:00", "2021-01-02 15:00:00",
                                                          "2021-01-03 15:00:00"), strict=True):
        partido["starting_at"] = cuando
    datos["data"]["fixtures"][1]["state_id"] = 10  # aplazado y con un solo equipo: no lleva fila
    r = partidos_de(datos)
    assert list(r.columns) == [
        "id_fuente", "fecha", "local", "visitante", "id_local", "id_visitante", "goles_local",
        "goles_visitante", "estado_fuente"]
    assert r.iloc[0].tolist() == [1, date(2021, 1, 1), "Alfa", "Beta", 11, 12, 2, 0, 5]
    assert list(r["id_fuente"]) == [1, 4] and pd.isna(r.iloc[1]["goles_local"])


def _temporada_para_leer():
    def evento(tipo, equipo, **mas):
        return {"type_id": tipo, "participant_id": equipo, **mas}

    def partido(identificador, estado, local, visitante, goles=None, arbitro=None):
        nombres = {11: "Alfa", 12: "Beta", 13: "Gamma"}
        marcador = [] if goles is None else [
            {"participant_id": e, "description": "CURRENT", "score": {"goals": g}}
            for e, g in zip((local, visitante), goles, strict=True)]
        arbitros = [] if arbitro is None else [
            {"referee_id": 7, "type_id": 6, "referee": {"id": 7, "name": arbitro}},
            {"referee_id": 8, "type_id": 7, "referee": {"id": 8, "name": "Asistente"}}]
        return {"id": identificador, "state_id": estado, "starting_at": f"2021-01-0{identificador} 20:00:00",
                "participants": [{"id": local, "name": nombres[local], "meta": {"location": "home"}},
                                 {"id": visitante, "name": nombres[visitante], "meta": {"location": "away"}}],
                "scores": marcador, "referees": arbitros}

    eventos = {"data": {"fixtures": [
        {"id": 1, "state_id": 5, "events": [
            evento(16, 11), evento(17, 11), evento(16, 12), evento(20, 12), evento(21, 12),
            evento(20, 12, on_bench=True), evento(20, 11, rescinded=True), evento(19, 11),
            evento(19, 11, rescinded=True), evento(16, 99)]},
        {"id": 2, "state_id": 5, "events": []},
        {"id": 3, "state_id": 5, "events": []},
        {"id": 4, "state_id": 17, "events": [evento(16, 13)]},
        {"id": 5, "state_id": 10, "events": []},
    ]}}
    equipos = {"data": {"fixtures": [
        partido(1, 5, 11, 12, (2, 1), "Mengano"), partido(2, 5, 12, 11, (0, 0)),
        partido(3, 5, 11, 13, (1, 0)), partido(4, 17, 13, 11, (3, 0)), partido(5, 10, 12, 13)]}}
    tabla = pd.DataFrame(
        [("ES-alfa", "ES1", "sportmonks", "Alfa"), ("ES-beta", "ES1", "sportmonks", "Beta"),
         ("ES-gamma", "ES1", "sportmonks", "Gamma")],
        columns=["clave", "liga", "fuente", "nombre"])
    return eventos, equipos, tabla


def test_leer_lleva_una_temporada_al_esquema_comun():
    from datetime import date

    eventos, equipos, tabla = _temporada_para_leer()
    partidos, recuentos = leer(eventos, equipos, "ES1", 2020, tabla, _a_mano(2, goles_penalti_local=1))
    assert list(partidos["id_partido"]) == [
        "ES1-2020-ES-alfa-ES-beta", "ES1-2020-ES-beta-ES-alfa", "ES1-2020-ES-alfa-ES-gamma",
        "ES1-2020-ES-gamma-ES-alfa"]
    assert list(partidos["estado"]) == ["jugado", "jugado", "jugado", "despachos"]
    primero = partidos.iloc[0]
    assert (primero["fecha"], primero["goles_local"], primero["goles_visitante"]) == (date(2021, 1, 1), 2, 1)
    assert primero["arbitro"] == "Mengano" and pd.isna(partidos.iloc[1]["arbitro"])
    assert set(partidos["fuente"]) == {"sportmonks"}
    valores = {(r.id_partido.split("-", 2)[2], r.equipo, r.medida): r.valor for r in recuentos.itertuples()}
    assert valores == {
        # partido con eventos: las tres medidas de los dos equipos, también los ceros, y los
        # goles de penalti, que solo sirven para cotejar con otra fuente
        ("ES-alfa-ES-beta", "ES-alfa", "goles_penalti"): 1,
        ("ES-alfa-ES-beta", "ES-beta", "goles_penalti"): 1,
        ("ES-alfa-ES-beta", "ES-alfa", "penaltis_favor"): 2,
        ("ES-alfa-ES-beta", "ES-beta", "penaltis_favor"): 1,
        ("ES-alfa-ES-beta", "ES-alfa", "expulsiones"): 0,
        ("ES-alfa-ES-beta", "ES-beta", "expulsiones"): 2,
        ("ES-alfa-ES-beta", "ES-alfa", "amarillas"): 1,
        ("ES-alfa-ES-beta", "ES-beta", "amarillas"): 0,
        # partido sin eventos completado a mano: solo los penaltis
        ("ES-beta-ES-alfa", "ES-beta", "penaltis_favor"): 1,
        ("ES-beta-ES-alfa", "ES-alfa", "penaltis_favor"): 0,
        ("ES-beta-ES-alfa", "ES-beta", "goles_penalti"): 1,
        ("ES-beta-ES-alfa", "ES-alfa", "goles_penalti"): 0,
    }


def _en_la_lista_de_despachos(identificador, fuente="sportmonks"):
    return [{"fuente": fuente, "id_partido_fuente": str(identificador),
             "documento": "https://example.org/resolucion", "fecha_consulta": "2026-12-10", "nota": ""}]


def test_un_partido_de_la_lista_de_despachos_no_cuenta_como_jugado_ni_lleva_recuentos():
    # El primero trae eventos y la fuente lo da por terminado, pero se resolvió en los despachos.
    eventos, equipos, tabla = _temporada_para_leer()
    a_mano = _a_mano(2, goles_penalti_local=1)
    antes_partidos, antes = leer(eventos, equipos, "ES1", 2020, tabla, a_mano)
    partidos, recuentos = leer(eventos, equipos, "ES1", 2020, tabla, a_mano, despachos=_en_la_lista_de_despachos(1))
    assert list(partidos["estado"]) == ["despachos", "jugado", "jugado", "despachos"]
    assert list(partidos["id_partido"]) == list(antes_partidos["id_partido"])
    suyo = "ES1-2020-ES-alfa-ES-beta"
    assert (antes["id_partido"] == suyo).any() and not (recuentos["id_partido"] == suyo).any()
    pd.testing.assert_frame_equal(recuentos, antes[antes["id_partido"] != suyo].reset_index(drop=True))


def test_la_lista_de_despachos_de_otra_fuente_no_toca_a_sportmonks():
    eventos, equipos, tabla = _temporada_para_leer()
    partidos, recuentos = leer(
        eventos, equipos, "ES1", 2020, tabla, despachos=_en_la_lista_de_despachos(1, "api_football"))
    antes_partidos, antes = leer(eventos, equipos, "ES1", 2020, tabla)
    pd.testing.assert_frame_equal(partidos, antes_partidos)
    pd.testing.assert_frame_equal(recuentos, antes)


def test_un_aplazado_de_la_lista_de_despachos_sigue_sin_fila():
    eventos, equipos, tabla = _temporada_para_leer()
    partidos = leer(eventos, equipos, "ES1", 2020, tabla, despachos=_en_la_lista_de_despachos(5))[0]
    assert list(partidos["estado"]) == ["jugado", "jugado", "jugado", "despachos"]


def test_leer_estadisticas_no_da_recuentos_de_un_partido_de_la_lista_de_despachos():
    _eventos, equipos, tabla = _temporada_para_leer()
    for partido in equipos["data"]["fixtures"]:
        partido["stage_id"] = 1
    fases = {"data": {"stages": [{"id": 1, "name": "Regular Season"}]}}
    partidos, recuentos = leer_estadisticas(
        _estadisticas_de_liga(), equipos, "ES1", 2020, tabla, fases, despachos=_en_la_lista_de_despachos(1))
    assert list(partidos["estado"]) == ["despachos", "jugado", "jugado", "despachos"]
    # Quedan los otros dos partidos jugados; el de la lista no lleva recuentos.
    assert {i.split("-", 2)[2] for i in recuentos["id_partido"]} == {"ES-beta-ES-alfa", "ES-alfa-ES-gamma"}


def _recuentos_del_primero(eventos_del_primero):
    """Recuentos del primer partido de la temporada de prueba (Alfa, 11, contra Beta, 12) con otros eventos."""
    eventos, equipos, tabla = _temporada_para_leer()
    eventos["data"]["fixtures"][0]["events"] = eventos_del_primero
    recuentos = leer(eventos, equipos, "ES1", 2020, tabla)[1]
    return {(r.equipo, r.medida): r.valor for r in recuentos.itertuples() if r.id_partido.endswith("ES-alfa-ES-beta")}


def _penalti(tipo, equipo, minuto, **mas):
    return {"type_id": tipo, "participant_id": equipo, "minute": minuto, "extra_minute": None, "period_id": 1, **mas}


def test_un_penalti_anotado_dos_veces_cuenta_una():
    # El mismo penalti fallado, dos veces en el mismo minuto, aunque la fuente lo atribuya a otro jugador.
    v = _recuentos_del_primero([_penalti(17, 11, 40, player_id=1), _penalti(17, 11, 40, player_id=2)])
    assert (v[("ES-alfa", "penaltis_favor")], v[("ES-alfa", "goles_penalti")]) == (1, 0)
    v = _recuentos_del_primero([_penalti(16, 11, 40), _penalti(16, 11, 40)])
    assert (v[("ES-alfa", "penaltis_favor")], v[("ES-alfa", "goles_penalti")]) == (1, 1)


def test_un_penalti_fallado_y_repetido_cuenta_uno():
    v = _recuentos_del_primero([_penalti(17, 11, 40), _penalti(16, 11, 41)])
    assert (v[("ES-alfa", "penaltis_favor")], v[("ES-alfa", "goles_penalti")]) == (1, 1)
    # A dos minutos y desordenados en la fuente; y en el mismo minuto.
    assert _recuentos_del_primero([_penalti(16, 11, 42), _penalti(17, 11, 40)])[("ES-alfa", "penaltis_favor")] == 1
    assert _recuentos_del_primero([_penalti(16, 11, 40), _penalti(17, 11, 40)])[("ES-alfa", "penaltis_favor")] == 1
    # Anotado dos veces y además repetido: sigue siendo un penalti.
    tres = [_penalti(17, 11, 40), _penalti(17, 11, 40), _penalti(16, 11, 41)]
    assert _recuentos_del_primero(tres)[("ES-alfa", "penaltis_favor")] == 1


@pytest.mark.parametrize(
    "eventos",
    [
        [_penalti(17, 11, 40), _penalti(16, 11, 43)],  # a tres minutos
        [_penalti(16, 11, 40), _penalti(16, 11, 41)],  # dos goles de penalti en minutos distintos
        [_penalti(16, 11, 40), _penalti(17, 11, 41)],  # primero el gol y después el fallo
        [_penalti(17, 11, 45), _penalti(16, 11, 46, period_id=2)],  # antes y después del descanso
        [_penalti(16, 11, 45, extra_minute=1), _penalti(16, 11, 45, extra_minute=6)],  # mismo minuto, otro añadido
        [{"type_id": 16, "participant_id": 11}, {"type_id": 16, "participant_id": 11}],  # sin minuto no se sabe
    ],
)
def test_dos_penaltis_distintos_del_mismo_equipo_cuentan_dos(eventos):
    assert _recuentos_del_primero(eventos)[("ES-alfa", "penaltis_favor")] == 2


def test_un_penalti_de_cada_equipo_no_se_confunde_con_uno_repetido():
    v = _recuentos_del_primero([_penalti(17, 11, 40), _penalti(16, 12, 41)])
    assert (v[("ES-alfa", "penaltis_favor")], v[("ES-beta", "penaltis_favor")]) == (1, 1)


def test_un_jugador_expulsado_dos_veces_cuenta_una():
    roja = {"type_id": 21, "participant_id": 12, "minute": 70, "player_id": 5}
    assert _recuentos_del_primero([roja, dict(roja)])[("ES-beta", "expulsiones")] == 1
    # A un jugador solo se le expulsa una vez: tampoco cuenta dos con otro minuto u otro tipo, ni si solo trae el nombre.
    con_nombre = dict(roja, player_id=None, player_name="Jugador Uno")
    otra_vez = dict(con_nombre, minute=71, type_id=20)
    assert _recuentos_del_primero([con_nombre, otra_vez])[("ES-beta", "expulsiones")] == 1


def test_dos_expulsados_distintos_cuentan_dos():
    roja = {"type_id": 21, "participant_id": 12, "minute": 70, "player_id": 5}
    assert _recuentos_del_primero([roja, dict(roja, player_id=6)])[("ES-beta", "expulsiones")] == 2
    # Sin jugador no se sabe si es la misma: cuentan las dos.
    sin_jugador = dict(roja, player_id=None)
    assert _recuentos_del_primero([sin_jugador, dict(sin_jugador)])[("ES-beta", "expulsiones")] == 2


def test_una_tarjeta_de_banquillo_sin_jugador_no_cuenta():
    # Desde 2024/25 las tarjetas a los entrenadores llegan sin `coach_id`: sin jugador y marcadas como de banquillo.
    amarilla = {"type_id": 19, "participant_id": 11, "minute": 30}
    del_banquillo = dict(amarilla, on_bench=True)
    v = _recuentos_del_primero([del_banquillo, dict(del_banquillo), dict(amarilla, player_id=7)])
    assert v[("ES-alfa", "amarillas")] == 1


def test_una_tarjeta_sin_jugador_que_no_es_de_banquillo_si_cuenta():
    # En 2024/25 la fuente también deja sin jugador amarillas que el cotejo da por buenas.
    amarilla = {"type_id": 19, "participant_id": 11, "minute": 30}
    assert _recuentos_del_primero([amarilla, dict(amarilla, on_bench=False)])[("ES-alfa", "amarillas")] == 2
    # Y la amarilla a un suplente con nombre, en el banquillo, sigue siendo una amarilla del equipo.
    suplente = dict(amarilla, on_bench=True, player_name="Jugador Tres")
    assert _recuentos_del_primero([suplente, dict(suplente, player_id=8)])[("ES-alfa", "amarillas")] == 2
    # Las expulsiones no cambian: sin jugador y sobre el campo, cuentan todas.
    roja = {"type_id": 20, "participant_id": 12, "minute": 70}
    assert _recuentos_del_primero([roja, dict(roja)])[("ES-beta", "expulsiones")] == 2


def test_amarillas_sin_jugador_de_un_equipo_y_cuantas_son_de_banquillo():
    amarilla = {"type_id": 19, "participant_id": 11}
    eventos = [
        amarilla, dict(amarilla, on_bench=True), dict(amarilla, on_bench=False),
        # No son amarillas sin jugador: con jugador, de un entrenador, anulada, del rival o de otro tipo.
        dict(amarilla, player_id=7), dict(amarilla, player_name="Jugador Dos", on_bench=True), dict(amarilla, coach_id=3),
        dict(amarilla, rescinded=True), dict(amarilla, participant_id=12, on_bench=True), dict(amarilla, type_id=20),
    ]
    assert modulo.amarillas_sin_jugador(eventos, 11) == (3, 1)
    assert modulo.amarillas_sin_jugador(eventos, 12) == (1, 1)


def test_leer_europa_no_cuenta_las_tarjetas_de_banquillo_sin_jugador():
    eventos, equipos, fases = _temporada_europea()
    amarilla = {"type_id": 19, "participant_id": 11}
    eventos["data"]["fixtures"][1]["events"] = [amarilla, dict(amarilla, on_bench=True), dict(amarilla, player_id=7)]
    recuentos = leer_europa(eventos, equipos, fases, "UCL", 2020, {11: "ES-alfa"})[1]
    del_primero = recuentos[recuentos["id_partido"] == "UCL-2020-grupos-ES-alfa-sm-21"]
    valores = {(f.equipo, f.medida): f.valor for f in del_primero.itertuples()}
    assert valores[("ES-alfa", "amarillas")] == 2


def test_leer_europa_tampoco_cuenta_dos_veces_un_evento_repetido():
    eventos, equipos, fases = _temporada_europea()
    roja = {"type_id": 21, "participant_id": 21, "minute": 70, "player_id": 5}
    # El segundo partido de la prueba es el de la fase de grupos; el primero es de una ronda previa.
    eventos["data"]["fixtures"][1]["events"] = [roja, dict(roja), _penalti(17, 11, 40), _penalti(16, 11, 41)]
    recuentos = leer_europa(eventos, equipos, fases, "UCL", 2020, {11: "ES-alfa"})[1]
    del_primero = recuentos[recuentos["id_partido"] == "UCL-2020-grupos-ES-alfa-sm-21"]
    valores = {(f.equipo, f.medida): f.valor for f in del_primero.itertuples()}
    assert (valores[("sm-21", "expulsiones")], valores[("ES-alfa", "penaltis_favor")]) == (1, 1)


def test_leer_se_detiene_ante_un_equipo_sin_equivalencia():
    from arbitraje.equipos import EquipoDesconocido

    eventos, equipos, tabla = _temporada_para_leer()
    with pytest.raises(EquipoDesconocido):
        leer(eventos, equipos, "ES1", 2020, tabla[tabla["nombre"] != "Gamma"])


def test_leer_dice_que_partidos_estan_repetidos_en_la_fuente():
    eventos, equipos, tabla = _temporada_para_leer()
    repetido = dict(equipos["data"]["fixtures"][0], id=9, starting_at="2021-01-09 20:00:00")
    equipos["data"]["fixtures"].append(repetido)
    with pytest.raises(RespuestaConErrores, match=r"ES1 2020: partido repetido en la fuente: 1 \(2021-01-01, estado 5\) y 9 \(2021-01-09, estado 5\)"):
        leer(eventos, equipos, "ES1", 2020, tabla)


def test_leer_deja_fuera_los_partidos_que_no_son_de_la_fase_regular():
    eventos, equipos, tabla = _temporada_para_leer()
    for partido in equipos["data"]["fixtures"]:
        partido["stage_id"] = 1
    desempate = dict(equipos["data"]["fixtures"][0], id=9, starting_at="2021-06-11 20:00:00", stage_id=2)
    equipos["data"]["fixtures"].append(desempate)
    fases = {"data": {"stages": [{"id": 1, "name": "Regular Season"}, {"id": 2, "name": "Relegation Decider"}]}}
    partidos, _ = leer(eventos, equipos, "ES1", 2020, tabla, fases_json=fases)
    assert len(partidos) == 4 and "2021-06-11" not in set(map(str, partidos["fecha"]))
    fases["data"]["stages"][1]["name"] = "Fase inventada"
    with pytest.raises(FaseDesconocida):
        leer(eventos, equipos, "ES1", 2020, tabla, fases_json=fases)


def test_resumen_de_las_estadisticas_por_equipo():
    def dato(tipo, lado, valor):
        return {"type_id": tipo, "location": lado, "data": {"value": valor}}

    def partido(identificador, estado, fase, datos):
        return {"id": identificador, "state_id": estado, "stage_id": fase, "statistics": datos}

    temporada = {"data": {"fixtures": [
        partido(1, 5, 1, [dato(56, "home", 10), dato(56, "away", 12), dato(42, "home", 8),
                          dato(42, "away", 5), dato(86, "home", 3), dato(84, "home", 2),
                          dato(47, "home", 1), dato(34, "home", 7)]),
        partido(2, 7, 1, [dato(56, "home", 9)]),
        partido(3, 5, 1, []),
        partido(4, 10, 1, [dato(56, "home", 99), dato(56, "away", 99)]),
        partido(5, 5, 2, [dato(56, "home", 50), dato(56, "away", 50)]),
    ]}}
    fases = {"data": {"stages": [{"id": 1, "name": "Regular Season"}, {"id": 2, "name": "Relegation Decider"}]}}
    assert resumen_estadisticas(temporada, fases) == {
        "partidos": 3, "con_faltas": 1, "con_tiros": 1, "faltas": 31, "tiros": 13, "tiros_puerta": 3,
        "amarillas": 2, "rojas": 0, "segundas_amarillas": 0, "penaltis": 1}


def test_bajar_de_nuevo_vuelve_a_pedir_lo_ya_descargado(monkeypatch, tmp_path):
    pedidos = []
    monkeypatch.setattr(modulo, "ruta_verificada", lambda fichero: tmp_path)
    monkeypatch.setattr(modulo, "descargar", lambda url, destino, **_: pedidos.append(url))
    destino = modulo.BRUTO / "season_ES1_2024.json"
    assert modulo._bajar("https://x", destino, {}) is False
    assert pedidos == []
    assert modulo._bajar("https://x", destino, {}, de_nuevo=True) is True
    assert pedidos == ["https://x"]


def _temporada_europea():
    def evento(tipo, equipo, **mas):
        return {"type_id": tipo, "participant_id": equipo, **mas}

    def partido(identificador, estado, fase, local, visitante, goles=None, leg="1/2"):
        nombres = {11: "Alfa", 21: "Omega", 22: "Sigma"}
        marcador = [] if goles is None else [
            {"participant_id": e, "description": "CURRENT", "score": {"goals": g}}
            for e, g in zip((local, visitante), goles, strict=True)]
        return {"id": identificador, "state_id": estado, "stage_id": fase, "leg": leg,
                "starting_at": f"2021-02-0{identificador} 21:00:00",
                "participants": [{"id": local, "name": nombres[local], "meta": {"location": "home"}},
                                 {"id": visitante, "name": nombres[visitante], "meta": {"location": "away"}}],
                "scores": marcador}

    fases = {"data": {"stages": [
        {"id": 1, "name": "2nd Qualifying Round"}, {"id": 2, "name": "Group Stage"},
        {"id": 3, "name": "Quarter-finals"}, {"id": 4, "name": "Final"}]}}
    equipos = {"data": {"fixtures": [
        partido(1, 5, 1, 11, 21, (1, 0)),  # ronda previa: fuera de ámbito
        partido(2, 5, 2, 11, 21, (2, 1), leg="1/1"),  # fase de grupos
        partido(3, 8, 3, 11, 21, (1, 1)),  # cuartos, decidido por penaltis, con el mismo local
        partido(4, 5, 4, 21, 22, (0, 1), leg="1/1"),  # final, sin eventos
        partido(5, 17, 2, 22, 11, (0, 3), leg="1/1"),  # resuelto en los despachos
        partido(6, 10, 2, 21, 22, leg="1/1"),  # aplazado
    ]}}
    eventos = {"data": {"fixtures": [
        {"id": 1, "state_id": 5, "stage_id": 1, "events": [evento(16, 11)]},
        {"id": 2, "state_id": 5, "stage_id": 2, "events": [
            evento(16, 11), evento(17, 21), evento(20, 21), evento(20, 21, on_bench=True), evento(19, 11)]},
        {"id": 3, "state_id": 8, "stage_id": 3, "events": [
            evento(16, 21), evento(23, 11), evento(23, 21), evento(22, 11), evento(23, 21)]},
        {"id": 4, "state_id": 5, "stage_id": 4, "events": []},
        {"id": 5, "state_id": 17, "stage_id": 2, "events": [evento(16, 22)]},
        {"id": 6, "state_id": 10, "stage_id": 2, "events": []},
    ]}}
    return eventos, equipos, fases


def _estadisticas_europeas(faltas=12):
    def dato(equipo, lado, valor, tipo=56):
        return {"type_id": tipo, "participant_id": equipo, "location": lado, "data": {"value": valor}}

    return {"data": {"fixtures": [
        {"id": 2, "state_id": 5, "stage_id": 2, "statistics": [
            dato(11, "home", faltas), dato(21, "away", faltas + 2), dato(11, "home", 9, tipo=42)]},
        {"id": 3, "state_id": 8, "stage_id": 3, "statistics": [dato(11, "home", faltas), dato(21, "away", faltas)]},
        {"id": 4, "state_id": 5, "stage_id": 4, "statistics": [dato(21, "home", faltas), dato(22, "away", faltas)]},
    ]}}


def test_leer_europa_lleva_una_temporada_al_esquema_europeo():
    eventos, equipos, fases = _temporada_europea()
    partidos, recuentos = leer_europa(eventos, equipos, fases, "UCL", 2020, {11: "ES-alfa"})
    assert list(partidos.columns) == list(COLUMNAS_PARTIDOS_EUROPA)
    # El equipo de las cinco ligas conserva su clave; los demás la reciben de su identificador.
    assert list(partidos["id_partido"]) == [
        "UCL-2020-grupos-ES-alfa-sm-21", "UCL-2020-eliminatorias-ES-alfa-sm-21",
        "UCL-2020-eliminatorias-sm-21-sm-22", "UCL-2020-grupos-sm-22-ES-alfa"]
    assert list(partidos["fase"]) == ["grupos", "eliminatorias", "eliminatorias", "grupos"]
    assert list(partidos["neutral"]) == [False, False, True, False]
    assert list(partidos["estado"]) == ["jugado", "jugado", "jugado", "despachos"]
    assert partidos["arbitro"].isna().all()
    valores = {(f.id_partido.split("-")[2], f.equipo, f.medida): f.valor for f in recuentos.itertuples()}
    assert valores == {
        ("grupos", "ES-alfa", "penaltis_favor"): 1, ("grupos", "ES-alfa", "expulsiones"): 0,
        ("grupos", "ES-alfa", "amarillas"): 1, ("grupos", "sm-21", "penaltis_favor"): 1,
        ("grupos", "sm-21", "expulsiones"): 1, ("grupos", "sm-21", "amarillas"): 0,
        # La tanda (tipos 22 y 23) no cuenta: solo el penalti en juego.
        ("eliminatorias", "ES-alfa", "penaltis_favor"): 0, ("eliminatorias", "ES-alfa", "expulsiones"): 0,
        ("eliminatorias", "ES-alfa", "amarillas"): 0, ("eliminatorias", "sm-21", "penaltis_favor"): 1,
        ("eliminatorias", "sm-21", "expulsiones"): 0, ("eliminatorias", "sm-21", "amarillas"): 0,
    }
    fila = resumen_de_europa(partidos, recuentos).iloc[0]
    assert (fila["liga"], fila["partidos"], fila["de_grupos"], fila["neutrales"], fila["no_jugados"]) == ("UCL", 4, 2, 1, 1)
    assert (fila["de_las_cinco_ligas"], fila["penaltis_favor"], fila["faltas"]) == (1, 4, 0)


def test_leer_europa_se_detiene_ante_una_fase_sin_clasificar():
    eventos, equipos, fases = _temporada_europea()
    fases["data"]["stages"][1]["name"] = "Super Ronda"
    with pytest.raises(FaseDesconocida, match="UCL 2020"):
        leer_europa(eventos, equipos, fases, "UCL", 2020, {})


def test_leer_europa_se_detiene_si_un_partido_unico_decidido_por_penaltis_no_acaba_en_empate():
    eventos, equipos, fases = _temporada_europea()
    equipos["data"]["fixtures"][2]["scores"][0]["score"]["goals"] = 5
    # En una vuelta puede pasar: la tanda llega por el global de la eliminatoria.
    leer_europa(eventos, equipos, fases, "UCL", 2020, {})
    equipos["data"]["fixtures"][2]["leg"] = "1/1"
    with pytest.raises(RespuestaConErrores, match="penaltis"):
        leer_europa(eventos, equipos, fases, "UCL", 2020, {})


def test_leer_europa_da_las_faltas_solo_si_la_temporada_es_apta():
    eventos, equipos, fases = _temporada_europea()
    _, recuentos = leer_europa(eventos, equipos, fases, "UCL", 2020, {11: "ES-alfa"}, _estadisticas_europeas())
    # También las de la final, que no trae eventos.
    assert sorted(recuentos.loc[recuentos["medida"] == "faltas", "valor"]) == [12, 12, 12, 12, 12, 14]
    _, recuentos = leer_europa(eventos, equipos, fases, "UCL", 2020, {11: "ES-alfa"}, _estadisticas_europeas(faltas=1))
    assert "faltas" not in set(recuentos["medida"])


def test_la_tanda_de_penaltis_no_cuenta_como_penaltis_en_juego():
    eventos, _equipos, fases = _temporada_europea()
    assert penaltis_en_juego_con_tanda(eventos, fases) == [1]


def test_identificadores_de_los_equipos_de_las_cinco_ligas():
    _eventos, equipos, tabla = _temporada_para_leer()
    de_la_fuente = partidos_de(equipos)
    assert identificadores_de([("ES1", de_la_fuente)], tabla) == {11: "ES-alfa", 12: "ES-beta", 13: "ES-gamma"}
    otra = tabla.assign(liga="EN1", clave=tabla["clave"].str.replace("ES-", "EN-"))
    with pytest.raises(ClaveRepetida):
        identificadores_de([("ES1", de_la_fuente), ("EN1", de_la_fuente)], pd.concat([tabla, otra]))


def test_las_tarjetas_a_un_entrenador_no_cuentan():
    eventos, equipos, tabla = _temporada_para_leer()
    antes = leer(eventos, equipos, "ES1", 2020, tabla)[1]
    eventos["data"]["fixtures"][0]["events"] += [
        {"type_id": 20, "participant_id": 11, "coach_id": 77},
        {"type_id": 21, "participant_id": 11, "coach_id": 77, "on_bench": False},
        {"type_id": 19, "participant_id": 12, "coach_id": 78},
    ]
    despues = leer(eventos, equipos, "ES1", 2020, tabla)[1]
    pd.testing.assert_frame_equal(antes, despues)


def _estadisticas_de_liga():
    def dato(lado, tipo, valor):
        return {"type_id": tipo, "location": lado, "data": {"value": valor}}

    return {"data": {"fixtures": [
        {"id": 1, "state_id": 5, "stage_id": 1, "statistics": [
            dato("home", 56, 12), dato("home", 47, 2), dato("home", 83, 1), dato("away", 56, 14)]},
        {"id": 2, "state_id": 5, "stage_id": 1, "statistics": [
            dato("home", 56, 10), dato("away", 56, 11), dato("away", 47, 1)]},
        {"id": 3, "state_id": 5, "stage_id": 1, "statistics": [dato("home", 56, 13), dato("away", 56, 9)]},
        {"id": 4, "state_id": 17, "stage_id": 1, "statistics": [dato("home", 56, 10), dato("home", 47, 3)]},
    ]}}


def test_leer_estadisticas_da_penaltis_y_rojas_por_equipo_con_los_ceros():
    _eventos, equipos, tabla = _temporada_para_leer()
    for partido in equipos["data"]["fixtures"]:
        partido["stage_id"] = 1
    fases = {"data": {"stages": [{"id": 1, "name": "Regular Season"}]}}
    partidos, recuentos = leer_estadisticas(_estadisticas_de_liga(), equipos, "ES1", 2020, tabla, fases)
    assert list(partidos["estado"]) == ["jugado", "jugado", "jugado", "despachos"]
    assert set(partidos["fuente"]) == set(recuentos["fuente"]) == {"sportmonks_estadisticas"}
    sin_faltas = recuentos[recuentos["medida"] != "faltas"]
    valores = {(r.id_partido.split("-", 2)[2], r.equipo, r.medida): r.valor for r in sin_faltas.itertuples()}
    assert valores == {
        ("ES-alfa-ES-beta", "ES-alfa", "penaltis_favor"): 2, ("ES-alfa-ES-beta", "ES-alfa", "expulsiones"): 1,
        # Los penaltis y las rojas solo traen fila si no son cero: quien trae otras estadísticas lleva un cero.
        ("ES-alfa-ES-beta", "ES-beta", "penaltis_favor"): 0, ("ES-alfa-ES-beta", "ES-beta", "expulsiones"): 0,
        ("ES-beta-ES-alfa", "ES-beta", "penaltis_favor"): 0, ("ES-beta-ES-alfa", "ES-beta", "expulsiones"): 0,
        ("ES-beta-ES-alfa", "ES-alfa", "penaltis_favor"): 1, ("ES-beta-ES-alfa", "ES-alfa", "expulsiones"): 0,
        ("ES-alfa-ES-gamma", "ES-alfa", "penaltis_favor"): 0, ("ES-alfa-ES-gamma", "ES-alfa", "expulsiones"): 0,
        ("ES-alfa-ES-gamma", "ES-gamma", "penaltis_favor"): 0, ("ES-alfa-ES-gamma", "ES-gamma", "expulsiones"): 0,
    }
    # Si las estadísticas de la temporada no están completas, no da ningún recuento.
    incompletas = _estadisticas_de_liga()
    incompletas["data"]["fixtures"][2]["statistics"] = []
    assert leer_estadisticas(incompletas, equipos, "ES1", 2020, tabla, fases)[1].empty


def _liga_con_fase():
    _eventos, equipos, tabla = _temporada_para_leer()
    for partido in equipos["data"]["fixtures"]:
        partido["stage_id"] = 1
    return equipos, tabla, {"data": {"stages": [{"id": 1, "name": "Regular Season"}]}}


def test_las_estadisticas_dan_las_faltas_de_cada_equipo():
    """Para la robustez «misma fuente» del control europeo (protocolo, sección 14)."""
    equipos, tabla, fases = _liga_con_fase()
    recuentos = leer_estadisticas(_estadisticas_de_liga(), equipos, "ES1", 2020, tabla, fases)[1]
    faltas = recuentos[recuentos["medida"] == "faltas"]
    valores = {(r.id_partido.split("-", 2)[2], r.equipo): r.valor for r in faltas.itertuples()}
    assert valores == {
        ("ES-alfa-ES-beta", "ES-alfa"): 12, ("ES-alfa-ES-beta", "ES-beta"): 14,
        ("ES-beta-ES-alfa", "ES-beta"): 10, ("ES-beta-ES-alfa", "ES-alfa"): 11,
        ("ES-alfa-ES-gamma", "ES-alfa"): 13, ("ES-alfa-ES-gamma", "ES-gamma"): 9,
    }  # fmt: skip
    assert set(faltas["fuente"]) == {"sportmonks_estadisticas"}


def test_un_equipo_sin_el_dato_de_faltas_no_lleva_fila_de_faltas(monkeypatch):
    """Ausente no es cero: unas faltas a cero harían de exposición nula en las amarillas por falta."""
    equipos, tabla, fases = _liga_con_fase()
    estadisticas = _estadisticas_de_liga()
    primero = estadisticas["data"]["fixtures"][0]
    primero["statistics"] = [
        d for d in primero["statistics"] if not (d["location"] == "away" and d["type_id"] == 56)
    ] + [{"type_id": 42, "location": "away", "data": {"value": 7}}]
    monkeypatch.setattr(modulo, "faltas_aptas", lambda *a, **k: True)
    recuentos = leer_estadisticas(estadisticas, equipos, "ES1", 2020, tabla, fases)[1]
    del_partido = recuentos[recuentos["id_partido"].str.endswith("ES-alfa-ES-beta")]
    faltas = del_partido[del_partido["medida"] == "faltas"]
    assert list(faltas["equipo"]) == ["ES-alfa"]
    # El visitante trae otra estadística: sus ceros de penaltis y rojas siguen.
    suyos = del_partido[del_partido["equipo"] == "ES-beta"]
    assert dict(zip(suyos["medida"], suyos["valor"], strict=True)) == {"penaltis_favor": 0, "expulsiones": 0}


def test_leer_estadisticas_no_da_ceros_de_una_medida_que_la_temporada_no_trae():
    _eventos, equipos, tabla = _temporada_para_leer()
    for partido in equipos["data"]["fixtures"]:
        partido["stage_id"] = 1
    fases = {"data": {"stages": [{"id": 1, "name": "Regular Season"}]}}
    sin_penaltis = _estadisticas_de_liga()
    for partido in sin_penaltis["data"]["fixtures"]:
        partido["statistics"] = [d for d in partido["statistics"] if d["type_id"] != 47]
    recuentos = leer_estadisticas(sin_penaltis, equipos, "ES1", 2020, tabla, fases)[1]
    # Las faltas están completas, pero ningún partido trae penaltis: es una ausencia, no 6 ceros.
    assert set(recuentos["medida"]) == {"expulsiones", "faltas"}
    assert (recuentos["medida"] == "expulsiones").sum() == 6
    # Un dato sin valor tampoco es un cero.
    for partido in sin_penaltis["data"]["fixtures"]:
        partido["statistics"].append({"type_id": 47, "location": "home", "data": {"value": None}})
    medidas = set(leer_estadisticas(sin_penaltis, equipos, "ES1", 2020, tabla, fases)[1]["medida"])
    assert medidas == {"expulsiones", "faltas"}
