"""Vigila que el andamiaje del repositorio no se rompa."""

from pathlib import Path

from arbitraje import VOCABULARIO_VETADO

RAIZ = Path(__file__).resolve().parents[1]

REQUERIDOS = [
    "README.md",
    "CLAUDE.md",
    "LICENSE",
    "LICENSE-textos",
    "PROTOCOLO.md",
    "DESVIACIONES.md",
    "RESULTADOS.md",
    "datos/manifest.csv",
    "pyproject.toml",
    "docs/diseno.md",
    ".claude/skills/analisis-arbitral/SKILL.md",
    ".claude/skills/auditoria-anomalia/SKILL.md",
    ".claude/skills/hilo-arbitraje/SKILL.md",
]

COLUMNAS = (
    "| id | fecha | tipo | hipótesis | medida | periodo | n | efecto "
    "| IC 95 % | p | p corregida | puesto entre placebos | veredicto "
    "| commit | publicado |"
)

CABECERA = "fuente,url,fichero,fecha_descarga_utc,sha256,bytes,licencia,notas"

FRASE_PUENTE = "Hasta que exista `PROTOCOLO.md` sellado, manda `docs/diseno.md`"


def test_ficheros_requeridos():
    for f in REQUERIDOS:
        assert (RAIZ / f).is_file(), f


def test_columnas_resultados():
    assert COLUMNAS in (RAIZ / "RESULTADOS.md").read_text(encoding="utf-8")


def test_cabecera_manifiesto():
    primera = (RAIZ / "datos/manifest.csv").read_text(encoding="utf-8").splitlines()[0]
    assert primera == CABECERA


def test_sin_vocabulario_vetado():
    textos = [RAIZ / "RESULTADOS.md", *RAIZ.glob("publicaciones/*.md")]
    for t in textos:
        cuerpo = t.read_text(encoding="utf-8").lower()
        for palabra in VOCABULARIO_VETADO:
            assert palabra not in cuerpo, (t.name, palabra)


def test_skills_remiten_al_diseno_hasta_el_sellado():
    for skill in RAIZ.glob(".claude/skills/*/SKILL.md"):
        assert FRASE_PUENTE in skill.read_text(encoding="utf-8"), skill.parent.name
