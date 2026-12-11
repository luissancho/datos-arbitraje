"""Desvelado: publicar la sal sin mostrarla, el club contrastado y las tablas con nombre."""

import hashlib
import re

import pandas as pd
import pytest

from arbitraje import ciego, congelado, desvelado
from arbitraje.agregados import NoEsAgregado
from arbitraje.ciego import SalInvalida
from arbitraje.desvelado import (
    CLUB_CONTRASTADO,
    NOMBRE_DEL_CLUB,
    SAL_PUBLICADA,
    TABLAS_CON_NOMBRE,
    YaDesvelado,
    codigo_del_club,
    escribir_con_nombre,
    nombres,
    publicar_sal,
)
from arbitraje.manifiesto import RAIZ

SAL = "sal-de-prueba"


@pytest.fixture
def huella(tmp_path):
    ruta = tmp_path / "sal.sha256"
    ruta.write_text(hashlib.sha256(SAL.encode()).hexdigest() + "\n", encoding="utf-8")
    return ruta


def test_publicar_sal_escribe_la_cadena_sin_salto_y_no_la_imprime(tmp_path, huella, capsys):
    ruta = publicar_sal(tmp_path / "sal.txt", sal=SAL, huella_publicada=huella)
    assert ruta == tmp_path / "sal.txt"
    assert ruta.read_bytes() == SAL.encode()
    salida = capsys.readouterr()
    assert SAL not in salida.out and SAL not in salida.err


def test_una_sal_que_no_es_la_sellada_no_escribe_nada_ni_sale_en_el_error(tmp_path, huella):
    with pytest.raises(SalInvalida) as error:
        publicar_sal(tmp_path / "sal.txt", sal="otra-sal", huella_publicada=huella)
    assert "otra-sal" not in str(error.value)
    assert not (tmp_path / "sal.txt").exists()


def test_no_se_publica_dos_veces(tmp_path, huella):
    ya_escrita = tmp_path / "sal.txt"
    ya_escrita.write_text("lo que hubiera", encoding="utf-8")
    with pytest.raises(YaDesvelado):
        publicar_sal(ya_escrita, sal=SAL, huella_publicada=huella)
    assert ya_escrita.read_text(encoding="utf-8") == "lo que hubiera"


def test_sin_darsela_publicar_sal_lee_la_del_entorno(tmp_path, huella, monkeypatch):
    monkeypatch.setenv("ARBITRAJE_SAL", SAL)
    monkeypatch.setattr(ciego, "FICHERO_ENV", tmp_path / "no-existe.env")
    ruta = publicar_sal(tmp_path / "sal.txt", huella_publicada=huella)
    assert ruta.read_bytes() == SAL.encode()


def test_la_sal_publicada_del_repositorio_coincide_con_la_huella():
    assert RAIZ / "datos" / "sal.txt" == SAL_PUBLICADA == ciego.SAL_PUBLICADA
    if SAL_PUBLICADA.exists():  # pasa en vacío hasta el desvelado
        assert hashlib.sha256(SAL_PUBLICADA.read_bytes()).hexdigest() == ciego.HUELLA_SAL.read_text().strip()


def test_el_club_contrastado_tiene_clave_en_las_equivalencias():
    claves = pd.read_csv(RAIZ / "datos" / "equivalencias" / "equipos.csv")["clave"]
    assert (claves == CLUB_CONTRASTADO).any()


def test_el_codigo_del_club_es_el_del_ciego():
    assert codigo_del_club(SAL) == ciego.codigo("ES-barcelona", "equipo", SAL)


def test_nombres_da_un_nombre_por_codigo_y_el_del_club_es_el_fijado():
    equivalencias = pd.DataFrame(
        [
            ("ES-barcelona", "ES1", "football_data", "Barcelona"),
            ("ES-barcelona", "ES1", "sportmonks", "Barça"),
            ("EN-uno", "EN1", "sportmonks", "Uno FC"),
            ("EN-uno", "EN1", "football_data", "Uno"),
            # Sin fila de football_data: el de la primera fuente por orden alfabético.
            ("ES-otro", "ES1", "transfermarkt_datasets", "Otro Club de Fútbol"),
            ("ES-otro", "ES1", "sportmonks", "Otro CF"),
        ],
        columns=["clave", "liga", "fuente", "nombre"],
    )
    assert nombres(equivalencias, SAL) == {
        codigo_del_club(SAL): NOMBRE_DEL_CLUB,
        ciego.codigo("EN-uno", "equipo", SAL): "Uno",
        ciego.codigo("ES-otro", "equipo", SAL): "Otro CF",
    }
    assert NOMBRE_DEL_CLUB == "FC Barcelona"


def _descriptivo():
    return pd.DataFrame(
        [("penaltis", "Uno", 120, 80, 0.01)], columns=list(TABLAS_CON_NOMBRE["descriptivo_c"])
    )


def test_las_tablas_con_nombre_tienen_sus_columnas_fijadas():
    assert TABLAS_CON_NOMBRE == {
        "descriptivo_c": ("medida", "club", "veteranos", "nuevos", "diferencia"),
        "descriptivo_europa": (
            "hipotesis", "medida", "club", "partidos_liga", "partidos_europa", "diferencia", "tipificada",
        ),
        "cotejo_del_club": ("medida", "fuente_a", "fuente_b", "periodo", "lado", "filas", "suma_a", "suma_b"),
    }  # fmt: skip


def test_escribir_con_nombre_escribe_la_tabla_con_sus_columnas(tmp_path):
    ruta = tmp_path / "descriptivo_c.csv"
    escribir_con_nombre(_descriptivo(), ruta, "descriptivo_c")
    assert ruta.read_text(encoding="utf-8") == "medida,club,veteranos,nuevos,diferencia\npenaltis,Uno,120,80,0.01\n"


def test_escribir_con_nombre_rechaza_columnas_de_mas_y_codigos(tmp_path):
    ruta, tabla = tmp_path / "descriptivo_c.csv", _descriptivo()
    with pytest.raises(NoEsAgregado):
        escribir_con_nombre(tabla.assign(arbitro="x"), ruta, "descriptivo_c")
    with pytest.raises(NoEsAgregado):
        escribir_con_nombre(tabla.assign(club="E-0123456789"), ruta, "descriptivo_c")
    with pytest.raises(NoEsAgregado):
        escribir_con_nombre(tabla[["club", "medida", "veteranos", "nuevos", "diferencia"]], ruta, "descriptivo_c")
    with pytest.raises(NoEsAgregado):
        escribir_con_nombre(tabla, ruta, "descriptivo_europa")
    assert not ruta.exists()


@pytest.fixture
def de_prueba(tmp_path, huella, monkeypatch):
    """La orden, con la sal de prueba y todas sus rutas dentro de `tmp_path`."""
    monkeypatch.setenv("ARBITRAJE_SAL", SAL)
    monkeypatch.setattr(ciego, "FICHERO_ENV", tmp_path / "no-existe.env")
    monkeypatch.setattr(ciego, "HUELLA_SAL", huella)
    monkeypatch.setattr(ciego, "SAL_PUBLICADA", tmp_path / "datos" / "sal.txt")
    monkeypatch.setattr(desvelado, "SAL_PUBLICADA", tmp_path / "datos" / "sal.txt")
    monkeypatch.setattr(desvelado, "RAIZ", tmp_path)
    (tmp_path / "datos").mkdir()
    return tmp_path / "datos" / "sal.txt"


def test_la_orden_sal_exige_el_congelado_y_no_muestra_la_sal(de_prueba, monkeypatch, capsys):
    monkeypatch.setattr(congelado, "exigir", lambda: "abc1234")
    assert desvelado.main(["sal"]) == 0
    assert de_prueba.read_bytes() == SAL.encode()
    salida = capsys.readouterr()
    assert salida.out.strip() == "Sal escrita en datos/sal.txt; su huella coincide con la sellada"
    assert SAL not in salida.out + salida.err
    # La segunda vez no la pisa.
    assert desvelado.main(["sal"]) == 1
    assert SAL not in capsys.readouterr().out


def test_la_orden_sal_no_escribe_si_el_codigo_no_es_el_congelado(de_prueba, monkeypatch, capsys):
    def detener():
        raise congelado.NoCongelado("no coincide con la etiqueta: src/a.py")

    monkeypatch.setattr(congelado, "exigir", detener)
    assert desvelado.main(["sal"]) == 1
    assert not de_prueba.exists()
    assert "src/a.py" in capsys.readouterr().out


def test_sin_nombre_cuenta_los_codigos_distintos_que_no_estan_en_la_tabla():
    tabla = {"E-0000000001": "Uno", "E-0000000002": "Dos"}
    assert desvelado.sin_nombre(["E-0000000001", "E-0000000002", "E-0000000001"], tabla) == 0
    assert desvelado.sin_nombre(["E-0000000001", "E-0000000003", "E-0000000003", "E-0000000004"], tabla) == 2


def _capa_de_mentira(raiz, en_la_capa, con_nombre):
    """Equivalencias y partidos ciegos inventados bajo `raiz`, con la sal de prueba."""
    (raiz / "datos" / "equivalencias").mkdir(parents=True, exist_ok=True)
    (raiz / "datos" / "ciego").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [(clave, "ES1", "football_data", f"Club {numero}") for numero, clave in enumerate(con_nombre)],
        columns=["clave", "liga", "fuente", "nombre"],
    ).to_csv(raiz / "datos" / "equivalencias" / "equipos.csv", index=False)
    codigos = [ciego.codigo(clave, "equipo", SAL) for clave in en_la_capa]
    pd.DataFrame({"local": codigos, "visitante": codigos[::-1]}).to_parquet(
        raiz / "datos" / "ciego" / "partidos.parquet", index=False
    )


def _sin_identidades(texto: str) -> bool:
    return SAL not in texto and "Club" not in texto and not re.search(r"E-[0-9a-f]{10}", texto)


def test_la_orden_nombres_solo_dice_recuentos(de_prueba, tmp_path, capsys):
    claves = ["ES-barcelona", "ES-uno", "EN-dos"]
    _capa_de_mentira(tmp_path, en_la_capa=claves, con_nombre=claves)
    assert desvelado.main(["nombres"]) == 0
    salida = capsys.readouterr()
    assert salida.out.splitlines() == [
        "Equipos de la capa ciega de liga: 3; sin nombre en las equivalencias: 0",
        "Claves de las equivalencias: 3; con un código que no está en la capa ciega: 0",
    ]
    assert _sin_identidades(salida.out + salida.err)
    assert not de_prueba.exists()  # comprobar los nombres no publica la sal


def test_la_orden_nombres_falla_si_un_equipo_de_la_capa_no_tiene_nombre(de_prueba, tmp_path, capsys):
    _capa_de_mentira(
        tmp_path,
        en_la_capa=["ES-barcelona", "ES-uno", "ES-fantasma"],
        con_nombre=["ES-barcelona", "ES-uno", "EN-sobra", "EN-sobra-tambien"],
    )
    assert desvelado.main(["nombres"]) == 1
    salida = capsys.readouterr()
    assert salida.out.splitlines() == [
        "Equipos de la capa ciega de liga: 3; sin nombre en las equivalencias: 1",
        "Claves de las equivalencias: 4; con un código que no está en la capa ciega: 2",
    ]
    assert _sin_identidades(salida.out + salida.err)


def test_la_orden_nombres_sin_la_sal_no_comprueba_nada(de_prueba, tmp_path, monkeypatch, capsys):
    claves = ["ES-barcelona", "ES-uno"]
    _capa_de_mentira(tmp_path, en_la_capa=claves, con_nombre=claves)
    monkeypatch.delenv("ARBITRAJE_SAL")
    assert desvelado.main(["nombres"]) == 1
    salida = capsys.readouterr().out
    assert salida.startswith("No se comprueban los nombres: falta la sal")
    assert "Equipos de la capa ciega" not in salida
