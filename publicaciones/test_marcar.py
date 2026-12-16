"""El marcador de lo publicado, sobre copias sintéticas de las tablas (plan 6, tarea 3)."""

import csv

import marcar
import pytest

RESULTADOS_CSV = (
    "id,bloque,repeticion,efecto,p,commit,publicado\n"
    "A-penaltis-principal,confirmatorio,principal,0.020065418041775324,0.44395560443955606,"
    "afd7120,no\n"
    "A-penaltis-sin_recambio,confirmatorio,sin_recambio,0.021808791464107455,0.38,afd7120,no\n"
    "A-faltas-principal,secundario,principal,-0.1,0.5,afd7120,no\n"
    "A-europa-principal,europeo,principal,0.3,,afd7120,no\n"
)
RESULTADOS_MD = """# Resultados

| id | medida | efecto | commit | publicado |
|---|---|---|---|---|
| A-penaltis-principal | penaltis | +0,0201 | afd7120 | no |
| A-faltas-principal | faltas | -0,1000 | afd7120 | no |
| A-europa-principal | europa | +0,3000 | afd7120 | no |

Texto que dice no | sí | no y no es una tabla.

## Robustez

| id | repetición | efecto | commit | publicado |
|---|---|---|---|---|
| A-penaltis-sin_recambio | sin_recambio | +0,0218 | afd7120 | no |
"""
COLECTIVO = (
    "id,tipo,liga,efecto,commit,publicado\n"
    "ES1-penaltis-principal,exploratorio,ES1,0.0123456789,1d3fef9,no\n"
    "DE1-amarillas-principal,exploratorio,DE1,-0.5,1d3fef9,no\n"
)
CSV_006 = "analisis/006-contrastes/resultados.csv"
CSV_008 = "exploratorio/008-arbitros/colectivo.csv"


@pytest.fixture
def raiz(tmp_path):
    for ruta, texto in (
        (CSV_006, RESULTADOS_CSV), ("RESULTADOS.md", RESULTADOS_MD), (CSV_008, COLECTIVO),
        ("publicaciones/publicados.csv", "hilo,fecha,url,filas\n"),
    ):
        (tmp_path / ruta).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / ruta).write_bytes(texto.encode("utf-8"))
    return tmp_path


def foto(raiz):
    return {ruta: (raiz / ruta).read_bytes() for ruta in (CSV_006, "RESULTADOS.md", CSV_008)}


def cambios(antes, despues):
    """Las líneas que cambian, por fichero: (antes, después)."""
    salida = {}
    for ruta in antes:
        viejas = antes[ruta].decode().splitlines()
        nuevas = despues[ruta].decode().splitlines()
        assert len(viejas) == len(nuevas), ruta
        salida[ruta] = [(v, n) for v, n in zip(viejas, nuevas, strict=True) if v != n]
    return salida


def publicado_csv(raiz, ruta):
    with open(raiz / ruta, encoding="utf-8", newline="") as f:
        return {fila["id"]: fila["publicado"] for fila in csv.DictReader(f)}


def publicado_md(raiz):
    valores = {}
    for linea in (raiz / "RESULTADOS.md").read_text(encoding="utf-8").splitlines():
        celdas = [c.strip() for c in linea.split("|")[1:-1]]
        if linea.startswith("| ") and celdas[0] not in ("id",) and not celdas[0].startswith("---"):
            valores[celdas[0]] = celdas[-1]
    return valores


def registro(raiz):
    with open(raiz / "publicaciones/publicados.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def registrar(raiz, hilo):
    marcar.registrar(raiz, hilo, "2026-12-20", f"https://x.com/luis_sancho/status/{hilo}")


def test_el_confirmatorio_solo_cambia_la_columna_publicado_de_sus_filas(raiz):
    antes = foto(raiz)
    registrar(raiz, "001")
    hechos = cambios(antes, foto(raiz))
    assert hechos[CSV_008] == []
    assert [v.split(",")[0] for v, _ in hechos[CSV_006]] == [
        "A-penaltis-principal", "A-penaltis-sin_recambio"]
    for viejo, nuevo in hechos[CSV_006]:
        assert viejo.endswith(",no") and nuevo == viejo[: -len("no")] + "sí"
    assert len(hechos["RESULTADOS.md"]) == 2
    for viejo, nuevo in hechos["RESULTADOS.md"]:
        assert viejo.endswith("| no |") and nuevo == viejo[: -len("no |")] + "sí |"


def test_el_secundario_marca_las_secundarias_y_las_europeas(raiz):
    registrar(raiz, "002")
    assert publicado_csv(raiz, CSV_006) == {
        "A-penaltis-principal": "no", "A-penaltis-sin_recambio": "no",
        "A-faltas-principal": "sí", "A-europa-principal": "sí",
    }


def test_los_arbitros_marcan_todo_el_colectivo(raiz):
    registrar(raiz, "004")
    assert set(publicado_csv(raiz, CSV_008).values()) == {"sí"}
    assert set(publicado_csv(raiz, CSV_006).values()) == {"no"}


def test_las_reglas_se_registran_sin_marcar_ninguna_fila(raiz):
    antes = foto(raiz)
    registrar(raiz, "000")
    assert foto(raiz) == antes
    filas = registro(raiz)
    assert [(f["hilo"], f["filas"]) for f in filas] == [("000", "")]


def test_el_registro_lleva_las_filas_por_su_id(raiz):
    registrar(raiz, "001")
    filas = registro(raiz)
    assert filas[0]["filas"] == f"{CSV_006}:A-penaltis-principal;A-penaltis-sin_recambio"
    assert filas[0]["fecha"] == "2026-12-20"


def test_un_hilo_no_se_registra_dos_veces(raiz):
    registrar(raiz, "001")
    antes = (raiz / "publicaciones/publicados.csv").read_bytes()
    with pytest.raises(marcar.ErrorMarca):
        registrar(raiz, "001")
    assert (raiz / "publicaciones/publicados.csv").read_bytes() == antes


def test_un_hilo_que_no_existe_no_se_registra(raiz):
    with pytest.raises(marcar.ErrorMarca):
        registrar(raiz, "009")


def test_aplicar_dos_veces_da_lo_mismo_que_una(raiz):
    registrar(raiz, "001")
    registrar(raiz, "004")
    una = foto(raiz)
    marcar.aplicar(raiz)
    marcar.aplicar(raiz)
    assert foto(raiz) == una


def test_aplicar_rehace_la_marca_tras_reproducir(raiz):
    registrar(raiz, "002")
    marcada = foto(raiz)
    for ruta, texto in ((CSV_006, RESULTADOS_CSV), ("RESULTADOS.md", RESULTADOS_MD)):
        (raiz / ruta).write_bytes(texto.encode("utf-8"))
    marcar.aplicar(raiz)
    assert foto(raiz) == marcada


def test_una_fila_que_no_existe_detiene_sin_escribir_nada(raiz):
    registrar(raiz, "004")
    registro = raiz / "publicaciones/publicados.csv"
    registro.write_text(
        registro.read_text(encoding="utf-8")
        + f"001,2026-12-21,https://x.com/a,{CSV_006}:A-penaltis-principal;No-existe\n",
        encoding="utf-8",
    )
    antes = foto(raiz)
    with pytest.raises(marcar.ErrorMarca, match="No-existe"):
        marcar.aplicar(raiz)
    assert foto(raiz) == antes


def test_una_fila_que_falta_en_el_markdown_detiene_sin_escribir_nada(raiz):
    md = raiz / "RESULTADOS.md"
    md.write_text(md.read_text(encoding="utf-8").replace(
        "| A-penaltis-sin_recambio | sin_recambio | +0,0218 | afd7120 | no |\n", ""),
        encoding="utf-8")
    antes = foto(raiz)
    with pytest.raises(marcar.ErrorMarca, match="A-penaltis-sin_recambio"):
        registrar(raiz, "001")
    assert foto(raiz) == antes
    assert (raiz / "publicaciones/publicados.csv").read_text() == "hilo,fecha,url,filas\n"


def test_deshacer_deja_la_tabla_como_la_escribio_la_ejecucion(raiz):
    antes = foto(raiz)
    registrar(raiz, "001")
    registrar(raiz, "002")
    registrar(raiz, "004")
    marcar.deshacer(raiz)
    assert foto(raiz) == antes


def test_el_markdown_y_el_csv_quedan_iguales_entre_si(raiz):
    registrar(raiz, "001")
    md, tabla = publicado_md(raiz), publicado_csv(raiz, CSV_006)
    assert md == tabla


def test_la_columna_publicado_tiene_que_ser_la_ultima(raiz):
    (raiz / CSV_008).write_text("id,publicado,commit\nES1-x,no,1d3fef9\n", encoding="utf-8")
    antes = foto(raiz)
    with pytest.raises(marcar.ErrorMarca, match="publicado"):
        registrar(raiz, "004")
    assert foto(raiz) == antes
