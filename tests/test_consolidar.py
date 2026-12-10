"""La consolidación: cada medida de su fuente, y el árbitro de la principal y con clave."""

import re
from datetime import date

import pandas as pd
import pytest

from arbitraje import ciego, consolidar
from arbitraje.consolidar import ArbitroSinClave
from arbitraje.equipos import COLUMNAS
from arbitraje.esquema import COLUMNAS_PARTIDOS, COLUMNAS_RECUENTOS, id_partido

FD, SM, TM = "football_data", "sportmonks", "transfermarkt_datasets"
ESD, EST = "kaggle_esd", "sportmonks_estadisticas"


def _partido(fuente, liga, temporada, arbitro=None, local="alfa", visitante="beta", estado="jugado"):
    local, visitante = f"{liga[:2]}-{local}", f"{liga[:2]}-{visitante}"
    return {
        "id_partido": id_partido(liga, temporada, local, visitante),
        "liga": liga,
        "temporada": temporada,
        "fecha": date(temporada, 9, 1),
        "local": local,
        "visitante": visitante,
        "goles_local": 1,
        "goles_visitante": 0,
        "estado": estado,
        "arbitro": arbitro,
        "fuente": fuente,
    }


def _partidos(*filas):
    return pd.DataFrame(list(filas), columns=list(COLUMNAS_PARTIDOS))


def _recuentos(*filas):
    return pd.DataFrame(list(filas), columns=list(COLUMNAS_RECUENTOS))


def _equivalencias(*filas):
    return pd.DataFrame(list(filas), columns=COLUMNAS)


def _por_fuente(**tablas):
    return {fuente: tablas.get(fuente, _partidos()) for fuente in (FD, SM, TM)}


def _sin_recuentos():
    return {fuente: _recuentos() for fuente in (FD, SM, TM, ESD, EST)}


def _arbitro_por_temporada(partidos):
    return dict(zip(partidos["temporada"], partidos["arbitro"], strict=True))


def test_cada_medida_sale_de_su_fuente():
    p = _partido(FD, "DE1", 2010)
    i = p["id_partido"]
    recuentos = {
        FD: _recuentos(
            (i, "DE-alfa", "expulsiones", 1, FD),
            (i, "DE-alfa", "amarillas", 2, FD),
            (i, "DE-alfa", "faltas", 11, FD),
            (i, "DE-alfa", "tiros", 9, FD),
            (i, "DE-alfa", "tiros_puerta", 4, FD),
        ),
        SM: _recuentos(
            (i, "DE-alfa", "penaltis_favor", 2, SM),
            (i, "DE-alfa", "expulsiones", 0, SM),
            (i, "DE-alfa", "amarillas", 3, SM),
        ),
        TM: _recuentos((i, "DE-alfa", "goles_penalti", 1, TM), (i, "DE-alfa", "expulsiones", 0, TM)),
    }
    _, r = consolidar.consolidar(_por_fuente(football_data=_partidos(p)), recuentos, _equivalencias())
    assert {(f.medida, f.fuente, f.valor) for f in r.itertuples()} == {
        ("penaltis_favor", SM, 2),
        ("expulsiones", FD, 1),
        ("amarillas", FD, 2),
        ("faltas", FD, 11),
        ("tiros", FD, 9),
        ("tiros_puerta", FD, 4),
    }
    assert list(r.columns) == list(COLUMNAS_RECUENTOS)


def test_donde_falla_la_principal_la_medida_sale_de_la_fuente_de_recambio():
    # Sección 4 del protocolo, versión 1.4: la lista de cambios de fuente es cerrada.
    assert consolidar.RECAMBIOS == {
        ("penaltis_favor", "EN1", 2008): ESD,
        ("penaltis_favor", "DE1", 2014): ESD,
        **{("penaltis_favor", liga, 2024): EST for liga in ("DE1", "EN1", "ES1", "FR1", "IT1")},
        ("expulsiones", "EN1", 2025): TM,
    }
    casos = (("EN1", 2007), ("EN1", 2008), ("EN1", 2025), ("ES1", 2023), ("ES1", 2024))
    filas = [_partido(FD, liga, temporada) for liga, temporada in casos]
    en07, en08, en25, es23, es24 = (fila["id_partido"] for fila in filas)
    recuentos = {
        FD: _recuentos((en08, "EN-alfa", "expulsiones", 1, FD), (en25, "EN-alfa", "expulsiones", 0, FD)),
        SM: _recuentos(
            (en07, "EN-alfa", "penaltis_favor", 1, SM),
            (en08, "EN-alfa", "penaltis_favor", 0, SM),
            (es23, "ES-alfa", "penaltis_favor", 2, SM),
            (es24, "ES-alfa", "penaltis_favor", 1, SM),
        ),
        ESD: _recuentos((en07, "EN-alfa", "penaltis_favor", 5, ESD), (en08, "EN-alfa", "penaltis_favor", 3, ESD)),
        EST: _recuentos((es23, "ES-alfa", "penaltis_favor", 9, EST), (es24, "ES-alfa", "penaltis_favor", 4, EST)),
        TM: _recuentos((en08, "EN-alfa", "expulsiones", 7, TM), (en25, "EN-alfa", "expulsiones", 2, TM)),
    }
    _, r = consolidar.consolidar(_por_fuente(football_data=_partidos(*filas)), recuentos, _equivalencias())
    assert {(f.id_partido, f.medida, f.valor, f.fuente) for f in r.itertuples()} == {
        (en07, "penaltis_favor", 1, SM),
        (en08, "penaltis_favor", 3, ESD),
        # La Liga 2023/24 sigue en los eventos: solo los contradicen las estadísticas del mismo proveedor.
        (es23, "penaltis_favor", 2, SM),
        (es24, "penaltis_favor", 4, EST),
        (en08, "expulsiones", 1, FD),
        (en25, "expulsiones", 2, TM),
    }


def test_los_partidos_salen_de_la_fuente_de_resultados():
    comun = _partido(FD, "DE1", 2010)
    solo_sm = _partido(SM, "DE1", 2010, local="gamma", visitante="delta")
    recuentos = {
        FD: _recuentos((comun["id_partido"], "DE-alfa", "expulsiones", 0, FD)),
        SM: _recuentos(
            (comun["id_partido"], "DE-alfa", "penaltis_favor", 0, SM),
            (solo_sm["id_partido"], "DE-gamma", "penaltis_favor", 1, SM),
        ),
    }
    partidos = _por_fuente(
        football_data=_partidos(comun), sportmonks=_partidos({**comun, "fuente": SM}, solo_sm)
    )
    p, r = consolidar.consolidar(partidos, recuentos, _equivalencias())
    assert list(p["id_partido"]) == [comun["id_partido"]]
    assert list(p["fuente"]) == [FD]
    assert list(p.columns) == list(COLUMNAS_PARTIDOS)
    assert set(r["id_partido"]) == {comun["id_partido"]}
    assert consolidar.sin_partido(recuentos, p) == 1


def test_el_arbitro_sale_de_la_principal_y_pasa_a_clave():
    partidos = _por_fuente(
        football_data=_partidos(_partido(FD, "DE1", 2010, arbitro="F. Uno")),
        sportmonks=_partidos(_partido(SM, "DE1", 2010, arbitro="Fulano Uno")),
    )
    tabla = _equivalencias(("DE-fulano-uno", "DE1", SM, "Fulano Uno"))
    p, _ = consolidar.consolidar(partidos, _sin_recuentos(), tabla)
    assert list(p["arbitro"]) == ["DE-fulano-uno"]


def test_en_la_premier_no_hay_arbitro_antes_de_2009():
    partidos = _por_fuente(
        football_data=_partidos(
            _partido(FD, "EN1", 2008, arbitro="Sin Clave"), _partido(FD, "EN1", 2009, arbitro="M Dos")
        )
    )
    p, _ = consolidar.consolidar(
        partidos, _sin_recuentos(), _equivalencias(("EN-m-dos", "EN1", FD, "M Dos"))
    )
    arbitro = _arbitro_por_temporada(p)
    assert pd.isna(arbitro[2008])
    assert arbitro[2009] == "EN-m-dos"


def test_la_liga_se_completa_con_sportmonks_solo_antes_de_2012():
    temporadas = (2011, 2012, 2013)
    partidos = _por_fuente(
        football_data=_partidos(*(_partido(FD, "ES1", t) for t in temporadas)),
        sportmonks=_partidos(*(_partido(SM, "ES1", t, arbitro="Cuatro, B.") for t in temporadas)),
        transfermarkt_datasets=_partidos(
            _partido(TM, "ES1", 2012, arbitro="Antonio Tres"), _partido(TM, "ES1", 2013)
        ),
    )
    tabla = _equivalencias(
        ("ES-antonio-tres", "ES1", TM, "Antonio Tres"), ("ES-b-cuatro", "ES1", SM, "Cuatro, B.")
    )
    p, _ = consolidar.consolidar(partidos, _sin_recuentos(), tabla)
    arbitro = _arbitro_por_temporada(p)
    assert arbitro[2011] == "ES-b-cuatro"
    assert arbitro[2012] == "ES-antonio-tres"
    assert pd.isna(arbitro[2013])


def test_un_nombre_sin_clave_detiene_la_consolidacion():
    partidos = _por_fuente(
        football_data=_partidos(_partido(FD, "IT1", 2015)),
        sportmonks=_partidos(_partido(SM, "IT1", 2015, arbitro="Desconocido Total")),
    )
    with pytest.raises(ArbitroSinClave) as error:
        consolidar.consolidar(partidos, _sin_recuentos(), _equivalencias())
    assert "IT1" in str(error.value)
    assert "Desconocido" not in str(error.value)


def test_un_partido_de_los_despachos_conserva_su_estado():
    partidos = _por_fuente(
        football_data=_partidos(_partido(FD, "FR1", 2015)),
        sportmonks=_partidos(_partido(SM, "FR1", 2015, estado="despachos")),
    )
    p, _ = consolidar.consolidar(partidos, _sin_recuentos(), _equivalencias())
    assert list(p["estado"]) == ["despachos"]


def _intermedio(tmp_path, arbitro="Fulano Uno"):
    intermedio = tmp_path / "intermedio"
    p = _partido(FD, "DE1", 2010)
    i = p["id_partido"]
    tablas = {
        FD: (_partidos(p), _recuentos((i, "DE-alfa", "expulsiones", 1, FD))),
        SM: (
            _partidos({**p, "arbitro": arbitro, "fuente": SM}),
            _recuentos((i, "DE-alfa", "penaltis_favor", 1, SM)),
        ),
        TM: (_partidos(), _recuentos()),
    }
    for fuente, (partidos, recuentos) in tablas.items():
        (intermedio / fuente).mkdir(parents=True)
        partidos.to_parquet(intermedio / fuente / "partidos.parquet", index=False)
        recuentos.to_parquet(intermedio / fuente / "recuentos.parquet", index=False)
    for fuente in (ESD, EST):
        (intermedio / fuente).mkdir(parents=True)
        _recuentos().to_parquet(intermedio / fuente / "recuentos.parquet", index=False)
    return intermedio


def test_ejecutar_escribe_lo_consolidado_y_el_ciego_cifra_el_arbitro(tmp_path):
    intermedio = _intermedio(tmp_path)
    destino = intermedio / "consolidado"
    tabla = _equivalencias(("DE-fulano-uno", "DE1", SM, "Fulano Uno"))
    consolidar.ejecutar(intermedio, destino, tabla)
    assert list(pd.read_parquet(destino / "partidos.parquet")["arbitro"]) == ["DE-fulano-uno"]
    assert len(pd.read_parquet(destino / "recuentos.parquet")) == 2
    ciego.ejecutar(destino, tmp_path / "ciego", "sal-de-prueba", con_arbitro=True)
    cegados = pd.read_parquet(tmp_path / "ciego" / "partidos.parquet")
    assert re.fullmatch(r"A-[0-9a-f]{10}", cegados.loc[0, "arbitro"])
    assert "fulano" not in cegados.to_csv().lower()


def test_la_orden_no_escribe_nada_si_falta_una_clave(tmp_path, capsys):
    intermedio = _intermedio(tmp_path, arbitro="Desconocido Total")
    destino = intermedio / "consolidado"
    orden = ["--intermedio", str(intermedio), "--destino", str(destino)]
    assert consolidar.main([*orden, "--arbitros", str(tmp_path / "no-existe.csv")]) == 1
    assert not destino.exists() or list(destino.glob("*.parquet")) == []
    salida = capsys.readouterr()
    assert "Desconocido" not in salida.out + salida.err


def test_el_resumen_no_lleva_nombres():
    partidos = _por_fuente(
        football_data=_partidos(_partido(FD, "DE1", 2010)),
        sportmonks=_partidos(_partido(SM, "DE1", 2010, arbitro="Fulano Uno")),
    )
    i = partidos[FD].loc[0, "id_partido"]
    recuentos = {
        FD: _recuentos((i, "DE-alfa", "expulsiones", 1, FD)),
        SM: _recuentos((i, "DE-alfa", "penaltis_favor", 0, SM)),
    }
    tabla = _equivalencias(("DE-fulano-uno", "DE1", SM, "Fulano Uno"))
    resumen = consolidar.resumen(*consolidar.consolidar(partidos, recuentos, tabla))
    fila = resumen.iloc[0]
    assert (fila["liga"], fila["partidos"], fila["con_arbitro"]) == ("DE1", 1, 1)
    assert (fila["penaltis_favor"], fila["expulsiones"]) == (1, 1)
    texto = resumen.to_string().lower()
    assert "alfa" not in texto and "fulano" not in texto
