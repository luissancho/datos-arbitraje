"""El ensayo mudo de la ejecución única, con datos sintéticos (plan 4, tarea 16)."""

import dataclasses
import re

import pandas as pd
import pytest

import sintetico
from arbitraje import agregados, contrastes
from arbitraje.agregados import exigir_agregado
from arbitraje.manifiesto import RAIZ
from arbitraje.potencia_real import PocosClubes

COLUMNAS = ["bloque", "clubes", "terminan", "sin_contraste", "optimistas", "incoherencias", "errores", "segundos_max"]
SALDOS = "saldos_liga_expulsiones_principal.parquet"
N = 100
SIN_VALORES = {"efecto": None, "p": None, "p_decide": None, "p_corregida": None}


@pytest.fixture(scope="module")
def script():
    return sintetico.script("006-contrastes", "ensayo")


@pytest.fixture(scope="module")
def datos(capa_ajustada):
    return contrastes.cargar(capa_ajustada)


@pytest.fixture(scope="module")
def clubes(script, datos):
    return script.clubes_del_ensayo(datos)


@pytest.fixture(scope="module")
def tabla(script, datos, clubes):
    """El ensayo de tres clubes con el cálculo de verdad."""
    return script.ensayar(datos, clubes[:3], n=N)


def _fila(**cambios) -> dict:
    """Una fila de resultados coherente: un contraste principal que no se rechaza."""
    limpia = {"bloque": "confirmatorio", "repeticion": "principal", "veredicto": "no se rechaza", "optimista": False}
    limpia |= {"efecto": 0.01, "p": 0.4, "p_decide": 0.4, "p_corregida": 0.8}
    return {**dict.fromkeys(contrastes.COLUMNAS), **limpia, **cambios}


def _resultados(*filas: dict) -> pd.DataFrame:
    return pd.DataFrame(list(filas), columns=list(contrastes.COLUMNAS))


def _recortados(datos, carpeta, sin: dict[str, list[int]]):
    """Los datos, con unos saldos de expulsiones a los que les faltan las temporadas dichas de cada club."""
    saldos = pd.read_parquet(datos.modelo / SALDOS)
    for club, temporadas in sin.items():
        saldos = saldos[~((saldos["equipo"] == club) & saldos["temporada"].isin(temporadas))]
    saldos.to_parquet(carpeta / SALDOS)
    return dataclasses.replace(datos, modelo=carpeta)


# --- Qué clubes se ensayan (decisión k) ---


def test_los_clubes_del_ensayo_son_los_de_la_liga_que_estan_en_todo_un_periodo(datos, clubes):
    de_la_liga = datos.partidos.loc[datos.partidos["liga"] == "ES1", "local"]
    # En la capa sintética los ocho clubes están todas las temporadas.
    assert clubes == sorted(de_la_liga.unique()) and len(clubes) == sintetico.CLUBES


def test_basta_con_estar_en_todo_el_periodo_a_o_en_todo_el_b(script, datos, clubes, tmp_path):
    solo_en_b, solo_en_a, en_ninguno = clubes[1], clubes[2], clubes[3]
    recortados = _recortados(datos, tmp_path, {solo_en_b: [2010], solo_en_a: [2020], en_ninguno: [2010, 2020]})
    assert script.clubes_del_ensayo(recortados) == [club for club in clubes if club != en_ninguno]


def test_con_menos_de_tres_clubes_en_un_periodo_se_detiene(script, datos, clubes, tmp_path):
    recortados = _recortados(datos, tmp_path, {club: [2010] for club in clubes[2:]})
    with pytest.raises(PocosClubes):
        script.clubes_del_ensayo(recortados)


# --- Qué se cuenta de cada club ---


def test_cuenta_por_bloque_las_filas_principales_sin_contraste_y_las_optimistas(script):
    sin_contraste = {"veredicto": "sin contraste", **SIN_VALORES}
    cuenta = script.de_un_club(
        _resultados(
            _fila(),
            _fila(**sin_contraste),
            _fila(optimista=True, p_clubes=0.5, p_decide=0.5),
            # Lo que no es la fila principal de un contraste no cuenta.
            _fila(repeticion="sin_publico", **sin_contraste),
            _fila(repeticion="sin_recambio", optimista=True, p_clubes=0.5, p_decide=0.5),
            _fila(bloque="europeo", **sin_contraste),
            _fila(bloque="europeo", veredicto="descriptivo", p=None, p_decide=None, p_corregida=None),
        )
    )
    assert list(cuenta.index) == list(contrastes.FAMILIAS)
    assert cuenta.loc["confirmatorio"].to_dict() == {"sin_contraste": 1, "optimistas": 1, "incoherencias": 0}
    assert cuenta.loc["secundario"].to_dict() == {"sin_contraste": 0, "optimistas": 0, "incoherencias": 0}
    assert cuenta.loc["europeo"].to_dict() == {"sin_contraste": 1, "optimistas": 0, "incoherencias": 0}


@pytest.mark.parametrize(
    "cambios",
    [
        {"p": 0.0},
        {"p": 1.5},
        {"p_clubes": -0.1},
        {"p_sin_tipificar": 1.01},
        {"p_decide": 0.0, "p_corregida": 0.0},
        {"efecto": float("inf")},
        {"estadistico": float("-inf")},
        {"p_corregida": 0.3},
    ],
)
def test_una_fila_incoherente_se_cuenta_tambien_si_es_una_repeticion(script, cambios):
    cuenta = script.de_un_club(_resultados(_fila(), _fila(repeticion="sin_publico", **cambios)))
    assert cuenta["incoherencias"].to_dict() == {"confirmatorio": 1, "secundario": 0, "europeo": 0}


def test_un_vacio_o_un_valor_p_de_uno_no_son_incoherencias(script):
    cuenta = script.de_un_club(
        _resultados(
            _fila(p=1.0, p_decide=1.0, p_corregida=1.0),
            _fila(veredicto="sin contraste", **SIN_VALORES),
            _fila(bloque="europeo", veredicto="descriptivo", p=None, p_decide=None, p_corregida=None),
        )
    )
    assert cuenta["incoherencias"].sum() == 0


# --- El ensayo ---


def test_cuenta_las_discrepancias_cuyo_partido_no_esta_en_la_capa_ciega(script, datos):
    assert len(datos.discrepancias) > 0 and script.discrepancias_sin_partido(datos) == 0
    ajenas = datos.discrepancias.head(3).assign(id_partido=["x1", "x2", "x2"])
    con_ajenas = dataclasses.replace(datos, discrepancias=pd.concat([datos.discrepancias, ajenas], ignore_index=True))
    assert script.discrepancias_sin_partido(con_ajenas) == 3


def test_el_ensayo_solo_escribe_recuentos(tabla):
    assert list(tabla.columns) == COLUMNAS
    exigir_agregado(tabla)
    assert list(tabla["bloque"]) == list(contrastes.FAMILIAS)
    assert (tabla["clubes"] == 3).all() and (tabla["terminan"] == 3).all()
    assert (tabla["errores"] == "").all() and (tabla["incoherencias"] == 0).all()
    assert (tabla["segundos_max"] > 0).all() and tabla["segundos_max"].nunique() == 1


def test_los_recuentos_se_suman_entre_clubes(script, datos, monkeypatch):
    sin_contraste = _fila(veredicto="sin contraste", **SIN_VALORES)
    de_cada_uno = {
        "uno": _resultados(_fila(), sin_contraste),
        "dos": _resultados(sin_contraste, _fila(bloque="europeo", optimista=True), _fila(bloque="europeo", p=2.0)),
        "tres": _resultados(sin_contraste, _fila(bloque="europeo", optimista=True)),
    }
    monkeypatch.setattr(contrastes, "calcular", lambda datos, club, nombres, **_: {"resultados": de_cada_uno[club]})
    tabla = script.ensayar(datos, list(de_cada_uno), n=N).set_index("bloque")
    assert tabla.loc["confirmatorio", ["sin_contraste", "optimistas", "incoherencias"]].tolist() == [3, 0, 0]
    assert tabla.loc["secundario", ["sin_contraste", "optimistas", "incoherencias"]].tolist() == [0, 0, 0]
    assert tabla.loc["europeo", ["sin_contraste", "optimistas", "incoherencias"]].tolist() == [0, 2, 1]


def test_cada_club_se_calcula_como_contrastado_con_nombres_de_mentira(script, datos, clubes, monkeypatch):
    llamadas = []

    def calcular(datos, club, nombres, *, commit, fecha, n):
        llamadas.append((club, n))
        # Hay nombre para todos los clubes de la capa, y ninguno es un nombre de verdad ni un código.
        equipos = set(datos.partidos["local"]) | set(datos.partidos["visitante"])
        assert equipos <= set(nombres) and len(set(nombres.values())) == len(nombres)
        assert not any(agregados._CODIGO.search(nombre) for nombre in nombres.values())
        assert not set(nombres.values()) & set(datos.equivalencias["nombre"])
        return {"resultados": _resultados(_fila())}

    monkeypatch.setattr(contrastes, "calcular", calcular)
    script.ensayar(datos, clubes[:3], n=N)
    assert llamadas == [(club, N) for club in clubes[:3]]


def test_un_club_que_falla_se_cuenta_y_no_detiene(script, datos, clubes, monkeypatch):
    clubes = clubes[:3]

    def calcular(datos, club, nombres, **_):
        if club == clubes[0]:
            raise KeyError(club)
        return {"resultados": _resultados(_fila())}

    monkeypatch.setattr(contrastes, "calcular", calcular)
    tabla = script.ensayar(datos, clubes, n=N)
    assert tabla.loc[0, "terminan"] == len(clubes) - 1 and "KeyError: 1" in tabla.loc[0, "errores"]
    assert (tabla["clubes"] == len(clubes)).all() and (tabla["errores"] == "KeyError: 1").all()
    # El mensaje de la excepción, que aquí lleva el código del club, no sale.
    exigir_agregado(tabla)


def test_los_errores_van_por_nombre_de_excepcion_con_su_recuento(script, datos, monkeypatch):
    fallos = {"uno": KeyError("a"), "dos": ValueError("b"), "tres": KeyError("c")}

    def calcular(datos, club, nombres, **_):
        if club in fallos:
            raise fallos[club]
        return {"resultados": _resultados(_fila())}

    monkeypatch.setattr(contrastes, "calcular", calcular)
    tabla = script.ensayar(datos, [*fallos, "cuatro"], n=N)
    assert (tabla["errores"] == "KeyError: 2; ValueError: 1").all() and (tabla["terminan"] == 1).all()


def test_con_dos_clubes_se_detiene(script, datos, clubes, monkeypatch):
    monkeypatch.setattr(contrastes, "calcular", lambda *_, **__: pytest.fail("no debe calcular nada"))
    with pytest.raises(PocosClubes):
        script.ensayar(datos, clubes[:2], n=N)


# --- El script ---


def test_el_script_escribe_el_ensayo_y_no_imprime_cifras_ni_codigos(
    script, capa_ajustada, clubes, tmp_path, monkeypatch, capsys
):
    de_verdad = script.clubes_del_ensayo
    monkeypatch.setattr(script, "RAIZ", capa_ajustada)
    monkeypatch.setattr(script, "AQUI", tmp_path)
    monkeypatch.setattr(script, "N", 50)
    monkeypatch.setattr(script, "clubes_del_ensayo", lambda datos: de_verdad(datos)[:3])
    capsys.readouterr()
    assert script.main() == 0
    salida = capsys.readouterr().out
    assert "club 3 de 3" in salida
    discrepancias = pd.read_csv(capa_ajustada / "analisis" / "002-cotejo-fuentes" / "discrepancias_cegadas.csv")
    assert f"discrepancias cuyo partido no está en la capa ciega: 0 de {len(discrepancias)}" in salida
    assert not re.search(r"\d[.,]\d", salida) and not agregados._CODIGO.search(salida)
    assert [ruta.name for ruta in tmp_path.iterdir()] == ["ensayo.csv"]
    escrita = pd.read_csv(tmp_path / "ensayo.csv")
    assert list(escrita.columns) == COLUMNAS and list(escrita["bloque"]) == list(contrastes.FAMILIAS)
    assert (escrita["terminan"] == 3).all() and escrita["errores"].isna().all()


def test_el_script_usa_los_conjuntos_del_protocolo(script):
    assert script.N == 10_000


def test_el_ensayo_no_exige_la_etiqueta_ni_lee_la_sal():
    texto = (RAIZ / "analisis/006-contrastes/ensayo.py").read_text(encoding="utf-8")
    assert "exigir(" not in texto and "cargar_sal" not in texto
    assert "ARBITRAJE_SAL" not in texto and "sal.txt" not in texto and "desvelado" not in texto
