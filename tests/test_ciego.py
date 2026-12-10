"""El ciego: códigos derivados de la sal sellada, y nada sin ella."""

import csv
import hashlib
import re
from datetime import date

import pandas as pd
import pytest

from arbitraje import ciego
from arbitraje.ciego import (
    ColisionDeCodigos,
    SalInvalida,
    cargar_sal,
    cegar,
    codigo,
    ejecutar,
    main,
)
from arbitraje.esquema import (
    COLUMNAS_PARTIDOS,
    COLUMNAS_PARTIDOS_EUROPA,
    COLUMNAS_RECUENTOS,
    id_partido,
)
from arbitraje.manifiesto import RAIZ

SAL = "sal-de-prueba"


def _tablas():
    parejas = [("ES-alfa", "ES-beta", "Árbitro Uno"), ("ES-beta", "ES-alfa", None)]
    partidos = pd.DataFrame(
        [
            {
                "id_partido": id_partido("ES1", 2005, local, visitante),
                "liga": "ES1",
                "temporada": 2005,
                "fecha": date(2005, 9, 1),
                "local": local,
                "visitante": visitante,
                "goles_local": 2,
                "goles_visitante": 1,
                "estado": "jugado",
                "arbitro": arbitro,
                "fuente": "prueba",
            }
            for local, visitante, arbitro in parejas
        ],
        columns=list(COLUMNAS_PARTIDOS),
    )
    recuentos = pd.DataFrame(
        [
            (partidos.loc[0, "id_partido"], "ES-alfa", "expulsiones", 1, "prueba"),
            (partidos.loc[0, "id_partido"], "ES-beta", "expulsiones", 0, "prueba"),
            (partidos.loc[1, "id_partido"], "ES-alfa", "expulsiones", 0, "prueba"),
        ],
        columns=list(COLUMNAS_RECUENTOS),
    )
    return partidos, recuentos


@pytest.fixture
def huella(tmp_path):
    ruta = tmp_path / "sal.sha256"
    ruta.write_text(hashlib.sha256(SAL.encode("utf-8")).hexdigest() + "\n", encoding="utf-8")
    return ruta


def test_codigo_determinista_y_con_formato():
    c = codigo("ES-alfa", "equipo", SAL)
    assert c == codigo("ES-alfa", "equipo", SAL)
    assert re.fullmatch(r"E-[0-9a-f]{10}", c)
    assert re.fullmatch(r"A-[0-9a-f]{10}", codigo("x", "arbitro", SAL))
    assert re.fullmatch(r"P-[0-9a-f]{10}", codigo("x", "partido", SAL))


def test_el_tipo_y_la_sal_cambian_el_codigo():
    assert codigo("x", "equipo", SAL)[2:] != codigo("x", "arbitro", SAL)[2:]
    assert codigo("x", "equipo", SAL) != codigo("x", "equipo", "otra")


def test_cegar_no_deja_ningun_nombre():
    pc, rc = cegar(*_tablas(), SAL)
    texto = pc.to_csv() + rc.to_csv()
    for nombre in ("ES-alfa", "ES-beta", "Árbitro Uno"):
        assert nombre not in texto


def test_cegar_conserva_la_estructura():
    partidos, recuentos = _tablas()
    pc, rc = cegar(partidos, recuentos, SAL)
    assert len(pc) == len(partidos) and len(rc) == len(recuentos)
    assert set(rc["id_partido"]) <= set(pc["id_partido"])
    assert pc["local"].nunique() == partidos["local"].nunique()
    assert list(pc.columns) == list(COLUMNAS_PARTIDOS)
    assert list(rc.columns) == list(COLUMNAS_RECUENTOS)
    assert pc.loc[0, "local"] == pc.loc[1, "visitante"] == rc.loc[0, "equipo"]
    assert list(pc["goles_local"]) == [2, 2] and list(pc["fecha"]) == list(partidos["fecha"])


def test_cegar_deja_vacio_el_arbitro_vacio():
    pc, _ = cegar(*_tablas(), SAL)
    assert re.fullmatch(r"A-[0-9a-f]{10}", pc.loc[0, "arbitro"])
    assert pd.isna(pc.loc[1, "arbitro"])


def test_cegar_no_modifica_las_tablas_de_entrada():
    partidos, recuentos = _tablas()
    cegar(partidos, recuentos, SAL)
    assert partidos.loc[0, "local"] == "ES-alfa" and recuentos.loc[0, "equipo"] == "ES-alfa"


def test_colision_de_codigos(monkeypatch):
    monkeypatch.setattr(ciego, "LONGITUD", 0)
    with pytest.raises(ColisionDeCodigos):
        cegar(*_tablas(), SAL)


def test_sal_ausente(huella):
    with pytest.raises(SalInvalida):
        cargar_sal({}, None, huella)


def test_sal_distinta_de_la_sellada(huella):
    with pytest.raises(SalInvalida):
        cargar_sal({"ARBITRAJE_SAL": "otra"}, None, huella)


def test_sal_correcta_con_salto_de_linea(huella):
    assert cargar_sal({"ARBITRAJE_SAL": SAL + "\n"}, None, huella) == SAL


def test_sal_leida_del_fichero_env(tmp_path, huella):
    env = tmp_path / ".env"
    env.write_text(f'# secreto\nOTRA=1\nARBITRAJE_SAL="{SAL}"\n', encoding="utf-8")
    assert cargar_sal({}, env, huella) == SAL


def test_el_error_no_contiene_la_sal(huella):
    with pytest.raises(SalInvalida) as e:
        cargar_sal({"ARBITRAJE_SAL": "secreto-123"}, None, huella)
    assert "secreto-123" not in str(e.value)


def test_cargar_sal_acepta_la_publicada(tmp_path, huella):
    # Tras el desvelado, cualquiera puede repetir el análisis sin entorno ni .env.
    publicada = tmp_path / "sal.txt"
    publicada.write_bytes(SAL.encode("utf-8"))
    assert cargar_sal({}, None, huella, publicada=publicada) == SAL
    assert cargar_sal({}, tmp_path / "no-existe.env", huella, publicada=publicada) == SAL


def test_la_sal_del_entorno_va_antes_que_la_publicada(tmp_path, huella):
    publicada = tmp_path / "sal.txt"
    publicada.write_text("otra", encoding="utf-8")
    assert cargar_sal({"ARBITRAJE_SAL": SAL}, None, huella, publicada=publicada) == SAL


def test_una_sal_publicada_que_no_es_la_sellada_no_vale(tmp_path, huella):
    publicada = tmp_path / "sal.txt"
    publicada.write_text("secreto-123", encoding="utf-8")
    with pytest.raises(SalInvalida) as e:
        cargar_sal({}, None, huella, publicada=publicada)
    assert "secreto-123" not in str(e.value)


def test_sin_entorno_ni_fichero_ni_publicada_falta_la_sal(tmp_path, huella):
    with pytest.raises(SalInvalida):
        cargar_sal({}, None, huella, publicada=tmp_path / "no-existe.txt")


def test_sin_argumentos_cargar_sal_mira_tambien_la_publicada_del_repositorio(tmp_path, huella, monkeypatch):
    publicada = tmp_path / "sal.txt"
    publicada.write_bytes(SAL.encode("utf-8"))
    monkeypatch.delenv("ARBITRAJE_SAL", raising=False)
    monkeypatch.setattr(ciego, "FICHERO_ENV", tmp_path / "no-existe.env")
    monkeypatch.setattr(ciego, "SAL_PUBLICADA", publicada)
    assert cargar_sal(huella_publicada=huella) == SAL


def test_la_sal_de_prueba_no_es_la_sellada():
    sellada = (RAIZ / "datos" / "sal.sha256").read_text(encoding="utf-8").strip()
    assert hashlib.sha256(SAL.encode("utf-8")).hexdigest() != sellada


def _origen(tmp_path):
    origen = tmp_path / "intermedio"
    origen.mkdir()
    partidos, recuentos = _tablas()
    partidos.to_parquet(origen / "partidos.parquet", index=False)
    recuentos.to_parquet(origen / "recuentos.parquet", index=False)
    return origen


def test_ejecutar_escribe_las_tablas_y_sus_huellas(tmp_path):
    destino = tmp_path / "ciego"
    ejecutar(_origen(tmp_path), destino, SAL, con_arbitro=False)
    pc = pd.read_parquet(destino / "partidos.parquet")
    assert pc["arbitro"].isna().all()
    assert "ES-alfa" not in pc.to_csv()
    with (destino / "HUELLAS.csv").open(encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    assert [f["filas"] for f in filas] == ["2", "3"]
    assert filas[0]["sha256"] == hashlib.sha256((destino / "partidos.parquet").read_bytes()).hexdigest()


def test_cli_sin_sal_no_escribe(tmp_path, monkeypatch):
    monkeypatch.delenv("ARBITRAJE_SAL", raising=False)
    monkeypatch.setattr(ciego, "FICHERO_ENV", tmp_path / "no-existe.env")
    # Tras el desvelado la sal está publicada en el repositorio, y `cargar_sal` la leería.
    monkeypatch.setattr(ciego, "SAL_PUBLICADA", tmp_path / "no-existe.txt")
    salida = tmp_path / "ciego"
    assert main(["--origen", str(_origen(tmp_path)), "--destino", str(salida)]) != 0
    assert list(salida.glob("*.parquet")) == []


def test_cli_con_la_sal_de_prueba_no_escribe(tmp_path, monkeypatch):
    monkeypatch.setenv("ARBITRAJE_SAL", SAL)
    monkeypatch.setattr(ciego, "FICHERO_ENV", tmp_path / "no-existe.env")
    salida = tmp_path / "ciego"
    assert main(["--origen", str(_origen(tmp_path)), "--destino", str(salida)]) != 0
    assert list(salida.glob("*.parquet")) == []


def test_ejecutar_ciega_las_tablas_europeas_con_los_codigos_de_la_liga(tmp_path):
    origen = tmp_path / "europa"
    origen.mkdir()
    fila = {
        "id_partido": "UCL-2020-grupos-ES-alfa-sm-21", "liga": "UCL", "temporada": 2020,
        "fecha": date(2020, 10, 20), "local": "ES-alfa", "visitante": "sm-21", "goles_local": 1,
        "goles_visitante": 0, "estado": "jugado", "arbitro": None, "fuente": "sportmonks",
        "fase": "grupos", "neutral": False,
    }
    pd.DataFrame([fila], columns=list(COLUMNAS_PARTIDOS_EUROPA)).to_parquet(origen / "partidos.parquet", index=False)
    pd.DataFrame(
        [(fila["id_partido"], "ES-alfa", "penaltis_favor", 1, "sportmonks")], columns=list(COLUMNAS_RECUENTOS)
    ).to_parquet(origen / "recuentos.parquet", index=False)
    destino = tmp_path / "ciego"
    ejecutar(origen, destino, SAL, con_arbitro=False, europa=True)
    cegados = pd.read_parquet(destino / "partidos_europa.parquet")
    assert cegados.loc[0, "local"] == codigo("ES-alfa", "equipo", SAL)
    assert list(cegados[["fase", "neutral"]].iloc[0]) == ["grupos", False]
    assert len(pd.read_parquet(destino / "recuentos_europa.parquet")) == 1
    assert not (destino / "partidos.parquet").exists()
    with (destino / "HUELLAS.csv").open(encoding="utf-8", newline="") as f:
        assert [h["fichero"] for h in csv.DictReader(f)] == ["partidos_europa.parquet", "recuentos_europa.parquet"]


def test_cegar_recuentos_da_los_mismos_codigos_que_cegar():
    partidos, recuentos = _tablas()
    _, cegados = ciego.cegar(partidos, recuentos, SAL)
    pd.testing.assert_frame_equal(ciego.cegar_recuentos(recuentos, SAL), cegados)


def test_sin_fichero_de_alternativos_no_falla(tmp_path):
    destino = tmp_path / "ciego"
    ejecutar(_origen(tmp_path), destino, SAL, con_arbitro=False)
    assert not (destino / ciego.ALTERNATIVOS).exists()


def test_sin_fichero_de_misma_fuente_no_falla_ni_lo_inventa(tmp_path):
    destino = tmp_path / "ciego"
    ejecutar(_origen(tmp_path), destino, SAL, con_arbitro=False)
    assert not (destino / ciego.DE_MISMA_FUENTE).exists()
