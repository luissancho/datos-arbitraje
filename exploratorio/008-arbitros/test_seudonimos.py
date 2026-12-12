"""Seudónimos y guardia de salida (plan 5, tarea 7, precisiones 17 y 18, decisión D4)."""

import pandas as pd
import pytest
from seudonimos import TABLAS, LlevaIdentidad, escribir, prohibidos_de, seudonimos


def test_el_seudonimo_sigue_el_orden_del_codigo():
    resultado = seudonimos({"ES1": ["A-ffffffffff", "A-0000000000"]})
    assert resultado[("ES1", "A-0000000000")] == "ES1-01"
    assert resultado[("ES1", "A-ffffffffff")] == "ES1-02"


def test_el_seudonimo_no_depende_de_ningun_resultado():
    # Solo recibe códigos: el mismo conjunto en otro orden, o repetido, da lo mismo.
    uno = seudonimos({"ES1": ["A-0000000002", "A-0000000001"], "IT1": ["A-0000000003"]})
    otro = seudonimos({"IT1": ["A-0000000003"], "ES1": ["A-0000000001", "A-0000000002", "A-0000000001"]})
    assert uno == otro
    assert uno[("IT1", "A-0000000003")] == "IT1-01"


def test_el_seudonimo_lleva_tres_cifras_si_la_liga_pasa_de_99():
    codigos = [f"A-{n:010x}" for n in range(100)]
    resultado = seudonimos({"DE1": codigos})
    assert resultado[("DE1", codigos[0])] == "DE1-001"
    assert resultado[("DE1", codigos[-1])] == "DE1-100"
    assert seudonimos({"DE1": codigos[:99]})[("DE1", codigos[98])] == "DE1-99"


def test_las_tablas_tienen_sus_columnas():
    assert TABLAS["colectivo"][:4] == ("id", "fecha", "tipo", "liga")
    assert "seudonimo" in TABLAS["parejas"] and "arbitro" not in TABLAS["parejas"]
    assert TABLAS["robustez"][-1] == "commit"


def _parejas(**cambios):
    fila = {columna: 0 for columna in TABLAS["parejas"]}
    fila.update({"tipo": "exploratorio", "liga": "ES1", "medida": "penaltis",
                 "seudonimo": "ES1-01", "equipo": "FC Barcelona"})
    fila.update(cambios)
    return pd.DataFrame([fila], columns=list(TABLAS["parejas"]))


def test_una_tabla_limpia_se_escribe(tmp_path):
    ruta = tmp_path / "parejas.csv"
    escribir(_parejas(), ruta, "parejas", frozenset({"Pepe Pérez", "ES-pepe-perez"}))
    assert pd.read_csv(ruta)["seudonimo"].tolist() == ["ES1-01"]


def test_un_nombre_de_arbitro_detiene_y_no_sale_en_el_error(tmp_path):
    ruta = tmp_path / "texto.md"
    with pytest.raises(LlevaIdentidad) as error:
        escribir("texto con Pepe Pérez", ruta, None, frozenset({"Pepe Pérez"}))
    assert "Pepe" not in str(error.value) and not ruta.exists()


def test_una_clave_en_una_celda_detiene(tmp_path):
    ruta = tmp_path / "parejas.csv"
    with pytest.raises(LlevaIdentidad) as error:
        escribir(_parejas(equipo="ES-pepe-perez"), ruta, "parejas", frozenset({"ES-pepe-perez"}))
    assert "pepe" not in str(error.value) and not ruta.exists()


def test_un_codigo_detiene(tmp_path):
    ruta = tmp_path / "parejas.csv"
    for codigo in ("A-0123456789", "E-abcdef0123", "P-0000000000"):
        with pytest.raises(LlevaIdentidad) as error:
            escribir(_parejas(seudonimo=codigo), ruta, "parejas", frozenset())
        assert codigo not in str(error.value)
    with pytest.raises(LlevaIdentidad):
        escribir("el árbitro A-0123456789 dirigió", tmp_path / "t.md", None, frozenset())
    assert not ruta.exists()


def test_columnas_de_mas_detienen(tmp_path):
    ruta = tmp_path / "parejas.csv"
    with pytest.raises(LlevaIdentidad):
        escribir(_parejas().assign(arbitro="x"), ruta, "parejas", frozenset())
    with pytest.raises(LlevaIdentidad):
        escribir(_parejas().drop(columns="commit"), ruta, "parejas", frozenset())
    assert not ruta.exists()


def test_una_tabla_pide_su_tipo(tmp_path):
    with pytest.raises(LlevaIdentidad):
        escribir(_parejas(), tmp_path / "x.csv", None, frozenset())
    with pytest.raises(LlevaIdentidad):
        escribir("texto", tmp_path / "x.md", "parejas", frozenset())


def test_prohibidos_de_reune_claves_y_nombres(tmp_path):
    arbitros = tmp_path / "arbitros.csv"
    arbitros.write_text("clave,liga,fuente,nombre\nES-pepe-perez,ES1,f,Pepe Pérez\n"
                        "ES-pepe-perez,ES1,g,J. Pérez\n", encoding="utf-8")
    a_mano = tmp_path / "a_mano.csv"
    a_mano.write_text("liga,fuente,nombre,clave,motivo\nES1,h,José Pérez,ES-pepe-perez,uno\n",
                      encoding="utf-8")
    assert prohibidos_de(arbitros, a_mano) == frozenset(
        {"ES-pepe-perez", "Pepe Pérez", "J. Pérez", "José Pérez"}
    )
