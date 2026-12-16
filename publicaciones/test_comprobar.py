"""El comprobador de hilos, con hilos inventados y un repositorio de prueba (plan 6, tarea 2)."""

import subprocess

import comprobar
import pytest

URL = "https://github.com/luissancho/datos-arbitraje"
CABECERA = {
    "bloque": "confirmatorio",
    "fuentes": "RESULTADOS.md, tabla.csv",
    "respaldo": "{dentro} (metodo-v1.0)",
    "auditoria": "analisis/README.md, «Publicable con salvedades»",
    "salvedades": "1, 2",
    "estado": "borrador",
    "url": "",
}
TABLA = (
    "id,p,partidos,periodo\nA,0.069834512,456,2006/07–2017/18\nB,-0.12049,7607,2018/19\n"
    "C,33.4,12,2018/19\n"
)
MARKDOWN = (
    "Ningún contraste rechaza. El valor p de A es 0,0698 en 456 partidos; 1 de 18.\n"
    "El efecto de D es -0,5555. Temporada 2016/17, a las 10:25:19, en 48 partidos; el 25 %.\n"
    "Protocolo, versión 1.7.\n"
)


def git(raiz, *args):
    salida = subprocess.run(["git", "-C", str(raiz), *args], check=True, capture_output=True,
                            text=True)
    return salida.stdout.strip()


@pytest.fixture
def repo(tmp_path):
    """Un repositorio con un commit en `origin/master` y otro que no lo está."""
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "prueba@example.com")
    git(tmp_path, "config", "user.name", "Prueba")
    (tmp_path / "RESULTADOS.md").write_text(MARKDOWN, encoding="utf-8")
    (tmp_path / "tabla.csv").write_text(TABLA, encoding="utf-8")
    (tmp_path / "analisis").mkdir()
    (tmp_path / "analisis" / "README.md").write_text("auditoría\n", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "dentro")
    dentro = git(tmp_path, "rev-parse", "--short=7", "HEAD")
    git(tmp_path, "update-ref", "refs/remotes/origin/master", "HEAD")
    git(tmp_path, "tag", "metodo-v1.0")
    (tmp_path / "otro.txt").write_text("x\n", encoding="utf-8")
    git(tmp_path, "add", "otro.txt")
    git(tmp_path, "commit", "-q", "-m", "fuera")
    fuera = git(tmp_path, "rev-parse", "--short=7", "HEAD")
    (tmp_path / "publicaciones").mkdir()
    return tmp_path, dentro, fuera


def hilo(repo, *tuits, quitar=(), avisos=None, **cambios):
    raiz, dentro, _ = repo
    cabecera = {**CABECERA, **cambios}
    cabecera["respaldo"] = cabecera["respaldo"].format(dentro=dentro)
    lineas = ["# Hilo de prueba", ""]
    lineas += [f"{clave}: {valor}".rstrip() for clave, valor in cabecera.items() if clave not in quitar]
    cuerpo = "\n\n---\n\n".join(f"{i}/ {t}" for i, t in enumerate(tuits, 1))
    texto = "\n".join(lineas) + "\n\n---\n\n" + cuerpo + "\n\n## Comprobaciones\n\n- Nada.\n"
    ruta = raiz / "publicaciones" / "009-prueba.md"
    ruta.write_text(texto, encoding="utf-8")
    return comprobar.comprobar(ruta, raiz, traer=False, avisos=avisos)


PRIMERO = "Ningún contraste confirmatorio rechaza."


def test_un_hilo_limpio_no_da_fallos(repo):
    assert hilo(repo, PRIMERO, "El valor p de A es 0,0698 en 456 partidos.") == []


def test_la_cabecera_incompleta_falla(repo):
    fallos = hilo(repo, PRIMERO, quitar=("salvedades",))
    assert any("salvedades" in f for f in fallos)


def test_un_bloque_que_no_existe_falla(repo):
    assert any("bloque" in f for f in hilo(repo, PRIMERO, bloque="opinión"))


def test_publicado_sin_url_falla(repo):
    assert any("url" in f for f in hilo(repo, PRIMERO, estado="publicado"))


def test_el_enlace_cuenta_como_23():
    enlace = f"{URL}/commit/0123456789abcdef0123456789abcdef01234567"
    assert comprobar.largo(f"Ver {enlace}") == 4 + 23
    assert comprobar.largo("á" * 280) == 280
    assert comprobar.largo("🙂") == 2


def test_un_tuit_de_281_falla_y_uno_de_280_no(repo):
    _, dentro, _ = repo
    enlace = f"{URL}/commit/{dentro}"
    relleno = "x" * (280 - 23 - 1 - len("2/ "))
    assert hilo(repo, PRIMERO, f"{relleno} {enlace}") == []
    fallos = hilo(repo, PRIMERO, f"{relleno}x {enlace}")
    assert any("tuit 2" in f and "281" in f for f in fallos)


def test_una_cifra_que_no_esta_falla(repo):
    fallos = hilo(repo, PRIMERO, "El valor p de A es 0,0699.")
    assert any("tuit 2" in f and "0,0699" in f for f in fallos)


def test_una_cifra_del_markdown_escrita_igual_vale(repo):
    assert hilo(repo, PRIMERO, "Queda el 1 de 18 entre sus comparables.") == []


def test_una_cifra_del_markdown_no_vale_dentro_de_otra(repo):
    fallos = hilo(repo, PRIMERO, "El valor p de A es 0,069.")
    assert any("0,069" in f for f in fallos)


def test_una_cifra_del_csv_redondeada_y_con_coma_vale(repo):
    assert hilo(repo, PRIMERO, "Con toda su precisión, 0,069834512; redondeada, 0,07.") == []


def test_un_negativo_lleva_su_signo(repo):
    assert hilo(repo, PRIMERO, "El efecto de B es −0,12.") == []
    assert any("0,12" in f for f in hilo(repo, PRIMERO, "El efecto de B es 0,12."))


def test_los_miles_van_con_punto(repo):
    assert hilo(repo, PRIMERO, "Son 7.607 parejas.") == []
    assert any("7.608" in f for f in hilo(repo, PRIMERO, "Son 7.608 parejas."))


def test_las_temporadas_se_buscan_tal_cual(repo):
    assert hilo(repo, PRIMERO, "De 2006/07 a 2017/18, y en 2018/19.") == []
    assert any("2019/20" in f for f in hilo(repo, PRIMERO, "En 2019/20."))


def test_un_porcentaje_vale_como_fraccion(repo):
    assert hilo(repo, PRIMERO, "El 7 % y el 6,98 %.") == []


def test_los_enteros_de_0_a_10_no_cuentan(repo):
    assert hilo(repo, PRIMERO, "Seis contrastes: 3 de A, 2 de B y 1 de C; 10 en total.") == []


def test_un_numero_dentro_de_un_enlace_no_cuenta(repo):
    _, dentro, _ = repo
    assert hilo(repo, PRIMERO, f"Commit: {URL}/commit/{dentro}, carpeta 9999.") != []
    assert hilo(repo, PRIMERO, f"Commit: {URL}/commit/{dentro}") == []


def test_un_commit_sin_enlace_no_es_una_cifra(repo):
    _, dentro, _ = repo
    assert hilo(repo, PRIMERO, f"Respaldo: {dentro}.") == []


def test_una_palabra_vetada_falla(repo):
    fallos = hilo(repo, PRIMERO, "Esto demuestra que no hay nada.")
    assert any("vetad" in f for f in fallos)


def test_un_verbo_de_intencion_falla(repo):
    for frase in ("El árbitro quiso ayudar.", "Lo hicieron deliberadamente."):
        assert any("intención" in f for f in hilo(repo, PRIMERO, frase)), frase


def test_no_se_rechaza_no_se_escribe_como_no_ocurrio(repo):
    assert any("no ocurrió" in f for f in hilo(repo, PRIMERO, "El trato no ocurrió."))


def test_el_secundario_empieza_por_secundario(repo):
    assert any("Secundario." in f for f in hilo(repo, PRIMERO, bloque="secundario"))
    assert hilo(repo, "Secundario. Ninguna rechaza.", bloque="secundario") == []


def test_el_exploratorio_empieza_por_exploratorio(repo):
    assert any("Exploratorio." in f for f in hilo(repo, PRIMERO, bloque="exploratorio"))
    assert hilo(repo, "Exploratorio. Nada se destaca.", bloque="exploratorio") == []


def test_el_fuera_de_protocolo_empieza_por_su_nombre(repo):
    fallos = hilo(repo, PRIMERO, bloque="fuera de protocolo")
    assert any("Fuera de protocolo." in f for f in fallos)
    assert hilo(repo, "Fuera de protocolo. No es un contraste.", bloque="fuera de protocolo") == []


def test_el_confirmatorio_dice_primero_que_ninguno_rechaza(repo):
    fallos = hilo(repo, "Estos son los resultados.")
    assert any("rechaza" in f for f in fallos)


def test_un_commit_que_no_esta_en_master_falla(repo):
    _, dentro, fuera = repo
    assert hilo(repo, PRIMERO, f"{URL}/commit/{dentro}") == []
    fallos = hilo(repo, PRIMERO, f"{URL}/commit/{fuera}")
    assert any(fuera in f and "master" in f for f in fallos)


def test_el_respaldo_tiene_que_estar_en_master(repo):
    _, _, fuera = repo
    fallos = hilo(repo, PRIMERO, respaldo=f"{fuera} (metodo-v1.0)")
    assert any("respaldo" in f for f in fallos)


def test_la_carpeta_enlazada_existe_en_ese_commit(repo):
    _, dentro, _ = repo
    assert hilo(repo, PRIMERO, f"{URL}/tree/{dentro}/analisis") == []
    fallos = hilo(repo, PRIMERO, f"{URL}/tree/{dentro}/no-existe")
    assert any("no-existe" in f for f in fallos)


def test_una_fuente_que_no_existe_falla(repo):
    fallos = hilo(repo, PRIMERO, fuentes="RESULTADOS.md, no-existe.csv")
    assert any("no-existe.csv" in f for f in fallos)


def test_las_fechas_se_buscan_en_iso(repo):
    raiz, _, _ = repo
    (raiz / "fechas.csv").write_text("pr,fusion\n6,2026-12-11T09:17:02Z\n", encoding="utf-8")
    fuentes = "RESULTADOS.md, fechas.csv"
    assert hilo(repo, PRIMERO, "El 11 de diciembre de 2026, a las 09:17.", fuentes=fuentes) == []
    fallos = hilo(repo, PRIMERO, "El 12 de diciembre de 2026.", fuentes=fuentes)
    assert any("12 de diciembre de 2026" in f for f in fallos)


def test_los_tuits_van_numerados(repo):
    raiz, _, _ = repo
    hilo(repo, PRIMERO, "Segundo.")
    ruta = raiz / "publicaciones" / "009-prueba.md"
    ruta.write_text(ruta.read_text(encoding="utf-8").replace("2/ Segundo", "Segundo"),
                    encoding="utf-8")
    assert any("numer" in f for f in comprobar.comprobar(ruta, raiz, traer=False))


# Arreglos de la revisión final de la parte I.

def test_el_signo_cuenta_tambien_en_el_markdown(repo):
    assert hilo(repo, PRIMERO, "El efecto de D es −0,5555.") == []
    for cifra in ("0,5555", "+0,5555"):
        assert any("0,5555" in f for f in hilo(repo, PRIMERO, f"El efecto de D es {cifra}.")), cifra


@pytest.mark.parametrize("texto", ["De 1,40-1,99.", "Uno de 1/99.", "Con p:0,07.", "Por 1,99x.",
                                   "El 99º.", "Un valor de 0.0698."])
def test_una_cifra_que_no_se_puede_leer_falla(repo, texto):
    assert any("no se puede leer" in f for f in hilo(repo, PRIMERO, texto)), texto


def test_un_entero_no_casa_con_un_trozo_de_temporada_ni_de_hora(repo):
    for texto in ("Son 17 clubes.", "Son 19 clubes.", "Son 25 clubes."):
        assert any("no está" in f for f in hilo(repo, PRIMERO, texto)), texto


def test_un_entero_no_casa_con_una_celda_decimal(repo):
    assert any("33" in f for f in hilo(repo, PRIMERO, "Son 33 partidos."))


def test_un_porcentaje_solo_vale_como_fraccion_o_escrito_igual(repo):
    assert any("48 %" in f for f in hilo(repo, PRIMERO, "El 48 %."))
    assert hilo(repo, PRIMERO, "El 25 %.") == []


def test_un_numero_con_punto_de_miles_no_es_un_anio(repo):
    assert any("2.018" in f for f in hilo(repo, PRIMERO, "Son 2.018 partidos."))


def test_las_etiquetas_se_buscan_en_el_repositorio(repo):
    assert hilo(repo, PRIMERO, "Con la etiqueta metodo-v1.0.") == []
    assert any("metodo-v9.9" in f for f in hilo(repo, PRIMERO, "Con la etiqueta metodo-v9.9."))


def test_la_version_se_busca_en_las_fuentes(repo):
    assert hilo(repo, PRIMERO, "Es la versión 1.7.") == []
    assert any("1.8" in f for f in hilo(repo, PRIMERO, "Es la versión 1.8."))


def test_lo_que_casa_solo_redondeando_da_un_aviso(repo):
    avisos = []
    assert hilo(repo, PRIMERO, "Redondeada, 0,07.", avisos=avisos) == []
    assert any("0,07" in a for a in avisos)
    avisos = []
    assert hilo(repo, PRIMERO, "Es 0,0698.", avisos=avisos) == []
    assert avisos == []


def test_la_puntuacion_tras_un_enlace_cuenta_aparte():
    enlace = f"{URL}/commit/0123456789abcdef0123456789abcdef01234567"
    assert comprobar.largo(f"Ver {enlace}.") == 4 + 23 + 1
    assert comprobar.largo(f"(ver {enlace})") == 5 + 23 + 1


def test_un_enlace_al_repositorio_va_por_commit(repo):
    fallos = hilo(repo, PRIMERO, f"{URL}/blob/master/RESULTADOS.md")
    assert any("por commit" in f for f in fallos)


def test_un_ancla_no_cuenta_como_ruta(repo):
    _, dentro, _ = repo
    assert hilo(repo, PRIMERO, f"{URL}/blob/{dentro}/RESULTADOS.md#resumen") == []


def test_un_fichero_de_publicaciones_no_es_fuente(repo):
    raiz, _, _ = repo
    (raiz / "publicaciones" / "otro.md").write_text("0,4444\n", encoding="utf-8")
    fallos = hilo(repo, PRIMERO, fuentes="RESULTADOS.md, publicaciones/otro.md")
    assert any("publicaciones/otro.md" in f for f in fallos)
