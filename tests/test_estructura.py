"""Vigila que el andamiaje del repositorio no se rompa."""

from pathlib import Path

from arbitraje import contiene_vetado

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
    "docs/fuentes.md",
    "datos/fuentes.csv",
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
        assert contiene_vetado(t.read_text(encoding="utf-8")) == [], t.name


def test_vetado_por_palabra_completa():
    assert contiene_vetado("el tamaño del efecto y el fichero robots.txt") == []
    assert contiene_vetado("Fue un ROBO.") == ["robo"]
    assert contiene_vetado("esto demuestra que hubo amaño") == ["amaño", "demuestra que"]


def test_skills_remiten_al_diseno_hasta_el_sellado():
    for skill in RAIZ.glob(".claude/skills/*/SKILL.md"):
        assert FRASE_PUENTE in skill.read_text(encoding="utf-8"), skill.parent.name
