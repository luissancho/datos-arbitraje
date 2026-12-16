"""Las horas de servidor de las fusiones y las etiquetas, con una respuesta de gh inventada (plan 6, tarea 4)."""

import csv

import fechas

FUSIONES = [  # gh las da de la más reciente a la más antigua
    {"number": 7, "title": "Sal", "mergedAt": "2026-12-11T09:20:00Z", "mergeCommit": {"oid": "m7" * 20}},
    {"number": 6, "title": "Método", "mergedAt": "2026-12-11T08:10:00Z", "mergeCommit": {"oid": "m6" * 20}},
    {"number": 8, "title": "Resultados", "mergedAt": "2026-12-11T10:48:00Z", "mergeCommit": {"oid": "m8" * 20}},
]
ETIQUETAS = {"metodo-v1.0": "e1" * 20, "suelta": "e9" * 20}
HITOS = {"s0" * 20: "la sal", "r0" * 20: "los resultados"}
# Qué commit está dentro de qué fusión: cada fusión contiene lo de las anteriores.
CONTIENE = {
    "m6" * 20: {"e1" * 20},
    "m7" * 20: {"e1" * 20, "s0" * 20},
    "m8" * 20: {"e1" * 20, "s0" * 20, "r0" * 20},
}


def es_ancestro(commit, fusion):
    return commit == fusion or commit in CONTIENE.get(fusion, set())


def filas():
    return fechas.filas(FUSIONES, ETIQUETAS, HITOS, es_ancestro)


def test_una_fila_por_fusion_en_orden_de_hora():
    fusiones = [f for f in filas() if f["tipo"] == "fusion"]
    assert [f["nombre"] for f in fusiones] == ["#6", "#7", "#8"]
    assert fusiones[0]["hora_fusion"] == "2026-12-11T08:10:00Z"
    assert fusiones[0]["commit"] == ("m6" * 20)[:7]


def test_la_etiqueta_lleva_la_primera_fusion_que_la_contiene():
    etiqueta = next(f for f in filas() if f["nombre"] == "metodo-v1.0")
    assert etiqueta["tipo"] == "etiqueta"
    assert (etiqueta["fusion"], etiqueta["hora_fusion"]) == ("#6", "2026-12-11T08:10:00Z")


def test_una_etiqueta_que_no_esta_en_master_queda_sin_fusion():
    suelta = next(f for f in filas() if f["nombre"] == "suelta")
    assert (suelta["fusion"], suelta["hora_fusion"]) == ("", "")


def test_los_hitos_llevan_su_fusion():
    hitos = {f["nombre"]: f["fusion"] for f in filas() if f["tipo"] == "hito"}
    assert hitos == {"la sal": "#7", "los resultados": "#8"}


def test_escribe_el_csv_con_su_cabecera(tmp_path):
    ruta = tmp_path / "fechas.csv"
    fechas.escribir(filas(), ruta)
    with open(ruta, encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        assert tuple(lector.fieldnames) == fechas.COLUMNAS
        assert len(list(lector)) == 3 + 2 + 2


def test_el_orden_se_comprueba():
    assert fechas.en_orden(filas(), ["metodo-v1.0", "la sal", "los resultados"])
    assert not fechas.en_orden(filas(), ["los resultados", "la sal"])
    assert not fechas.en_orden(filas(), ["suelta", "la sal"])
