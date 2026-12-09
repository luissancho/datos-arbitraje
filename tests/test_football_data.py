"""El adaptador de football-data.co.uk no pierde partidos ni confunde vacío con cero."""

from datetime import date
from pathlib import Path

import pytest

from arbitraje.equipos import EquipoDesconocido, cargar_equivalencias
from arbitraje.esquema import validar_partidos, validar_recuentos
from arbitraje.fuentes.football_data import (
    ColumnaAusente,
    FechaFueraDeTemporada,
    FilaIncompleta,
    leer,
    proponer_clave,
    url,
)

TABLA = cargar_equivalencias(Path(__file__).parent / "datos" / "equivalencias.csv")
CABECERA = "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,Referee,HS,AS,HST,AST,HF,AF,HY,AY,HR,AR"


def _fichero(tmp_path, lineas, cabecera=CABECERA, codificacion="utf-8"):
    ruta = tmp_path / "SP1.csv"
    ruta.write_bytes(("\n".join([cabecera, *lineas]) + "\n").encode(codificacion))
    return ruta


def _leer(tmp_path, lineas, temporada=2005, **opciones):
    return leer(_fichero(tmp_path, lineas, **opciones), "ES1", temporada, TABLA)


def test_url():
    assert url("ES1", 2005) == "https://www.football-data.co.uk/mmz4281/0506/SP1.csv"
    assert url("EN1", 1999).endswith("/9900/E0.csv")
    assert url("DE1", 2025).endswith("/2526/D1.csv")
    assert url("IT1", 1993).endswith("/9394/I1.csv")


def test_fechas_de_dos_y_cuatro_cifras(tmp_path):
    p, _ = _leer(
        tmp_path,
        ["SP1,14/08/93,Alfa,Beta,1,0,H", "SP1,09/05/1994,Beta,Alfa,0,0,D"],
        temporada=1993,
        cabecera="Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR",
    )
    assert list(p["fecha"]) == [date(1993, 8, 14), date(1994, 5, 9)]


def test_fecha_fuera_de_temporada_falla(tmp_path):
    with pytest.raises(FechaFueraDeTemporada):
        _leer(
            tmp_path,
            ["SP1,14/08/97,Alfa,Beta,1,0,H"],
            temporada=1993,
            cabecera="Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR",
        )


def test_vacio_no_es_cero(tmp_path):
    _, r = _leer(
        tmp_path,
        [
            "SP1,10/09/05,Alfa,Beta,1,0,H,,10,5,4,2,12,15,2,3,,0",
            "SP1,17/09/05,Beta,Alfa,0,2,A,,7,9,1,5,14,11,1,1,1,0",
        ],
    )
    exp = r[r["medida"] == "expulsiones"]
    assert len(exp) == 3
    assert sorted(exp["valor"]) == [0, 0, 1]
    assert "ES-alfa" not in set(exp[exp["id_partido"] == "ES1-2005-ES-alfa-ES-beta"]["equipo"])


def test_recuentos_de_cada_equipo(tmp_path):
    _, r = _leer(tmp_path, ["SP1,10/09/05,Alfa,Beta,1,0,H,,10,5,4,2,12,15,2,3,0,1"])
    valores = {(f.equipo, f.medida): f.valor for f in r.itertuples()}
    assert valores[("ES-alfa", "tiros")] == 10 and valores[("ES-beta", "tiros")] == 5
    assert valores[("ES-alfa", "tiros_puerta")] == 4 and valores[("ES-beta", "faltas")] == 15
    assert valores[("ES-alfa", "amarillas")] == 2 and valores[("ES-beta", "expulsiones")] == 1
    assert "penaltis_favor" not in set(r["medida"])


def test_arbitro_vacio_es_nulo(tmp_path):
    p, _ = _leer(tmp_path, ["SP1,10/09/05,Alfa,Beta,1,0,H,,10,5,4,2,12,15,2,3,0,0"])
    assert p["arbitro"].isna().all()


def test_fila_irregular_no_pierde_el_partido(tmp_path):
    p, _ = _leer(
        tmp_path,
        [
            "SP1,10/09/05,Alfa,Beta,1,0,H,,10,5,4,2,12,15,2,3,0,0",
            "SP1,11/09/05,Gama,Delta,2,2,D,,8,8,3,3,10,10,1,1,0,0,,,,",
            "",
            "SP1,17/09/05,Beta,Gama,0,1,A",
            ",,,,,,,,,,,,,,,,,",
            "SP1,18/09/05,Delta,Alfa,3,0,H,,9,4,6,1,13,9,0,2,0,0",
        ],
    )
    assert len(p) == 4
    assert list(p["goles_local"]) == [1, 2, 0, 3]


def test_codificacion_antigua(tmp_path):
    p, _ = _leer(
        tmp_path,
        ["SP1,10/09/05,Alfa,Beta,1,0,H,A Muñoz,10,5,4,2,12,15,2,3,0,0"],
        codificacion="cp1252",
    )
    assert p.loc[0, "arbitro"] == "A Muñoz"


def test_partido_sin_goles_falla(tmp_path):
    with pytest.raises(FilaIncompleta):
        _leer(tmp_path, ["SP1,10/09/05,Alfa,Beta,,,,,10,5,4,2,12,15,2,3,0,0"])


def test_recuento_que_no_es_un_numero_falla(tmp_path):
    with pytest.raises(FilaIncompleta):
        _leer(tmp_path, ["SP1,10/09/05,Alfa,Beta,1,0,H,,10,5,4,2,12,15,2,3,x,0"])


def test_equipo_desconocido_detiene(tmp_path):
    with pytest.raises(EquipoDesconocido):
        _leer(tmp_path, ["SP1,10/09/05,Alfa,Omega,1,0,H,,10,5,4,2,12,15,2,3,0,0"])


def test_fichero_sin_columna_de_equipos_falla(tmp_path):
    with pytest.raises(ColumnaAusente):
        _leer(tmp_path, ["SP1,10/09/05,Alfa,Beta,1,0"], cabecera="Div,Date,Home,Away,FTHG,FTAG")


def test_salida_cumple_el_esquema(tmp_path):
    p, r = _leer(tmp_path, ["SP1,10/09/05,Alfa,Beta,1,0,H,J Ruiz,10,5,4,2,12,15,2,3,0,0"])
    validar_partidos(p)
    validar_recuentos(r)
    assert set(p["fuente"]) == {"football_data"} and set(r["fuente"]) == {"football_data"}
    assert set(p["estado"]) == {"jugado"}
    assert p.loc[0, "id_partido"] == "ES1-2005-ES-alfa-ES-beta"


def test_proponer_clave():
    assert proponer_clave("Ath Madrid", "ES1") == "ES-ath-madrid"
    assert proponer_clave("Nott'm Forest", "EN1") == "EN-nottm-forest"
    assert proponer_clave("St Etienne", "FR1") == "FR-st-etienne"
    assert proponer_clave("Köln", "DE1") == "DE-koln"


def test_ingerir_reune_los_ficheros_y_devuelve_el_calendario(tmp_path):
    from arbitraje.fuentes.football_data import ingerir

    equipos = ["Alfa", "Beta", "Gama", "Delta"]
    lineas = [
        f"SP1,10/09/94,{a},{b},1,0,H" for a in equipos for b in equipos if a != b
    ]
    corta = "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR"
    uno = tmp_path / "a"
    dos = tmp_path / "b"
    uno.mkdir()
    dos.mkdir()
    f1994 = _fichero(uno, lineas, cabecera=corta)
    f1995 = _fichero(dos, [x.replace("/94,", "/95,") for x in lineas[:-1]], cabecera=corta)
    destino = tmp_path / "intermedio"
    calendario = ingerir([(f1994, "ES1", 1994), (f1995, "ES1", 1995)], TABLA, destino)
    assert list(calendario["partidos"]) == [12, 11]
    assert list(calendario["completo"]) == [True, False]
    import pandas as pd

    assert len(pd.read_parquet(destino / "partidos.parquet")) == 23
    assert len(pd.read_parquet(destino / "recuentos.parquet")) == 0


def test_bajar_no_vuelve_a_pedir_lo_ya_anotado():
    from arbitraje.fuentes.football_data import BRUTO, bajar
    from arbitraje.manifiesto import NoRegistrado

    ya = BRUTO / "ya.csv"
    falta = BRUTO / "falta.csv"
    pedidos = []

    def verificada(fichero):
        if fichero.endswith("ya.csv"):
            return ya
        raise NoRegistrado(fichero)

    def descargar_falso(direccion, destino, **opciones):
        pedidos.append((direccion, destino, opciones["fuente"], opciones["tipo"]))

    nuevos = bajar(
        [("https://x.test/ya.csv", ya), ("https://x.test/falta.csv", falta)],
        descargar=descargar_falso,
        verificada=verificada,
    )
    assert nuevos == 1
    assert pedidos == [("https://x.test/falta.csv", falta, "football_data", "csv")]
