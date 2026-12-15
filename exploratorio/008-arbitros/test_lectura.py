"""La lectura fijada de antemano y el texto de `RESULTADOS-ARBITROS.md` (plan 5, tarea 8)."""

import lectura
import pandas as pd
import pytest
from lectura import DETECTABLE, ENTRADA, FRASES, NOTAS, TITULOS, resumen, texto
from seudonimos import TABLAS

from arbitraje import contiene_vetado

CLUB = "FC Barcelona"


def _colectivo(*filas):
    base = {c: "" for c in TABLAS["colectivo"]}
    base.update({"fecha": "2026-12-20", "tipo": "exploratorio", "repeticion": "principal",
                 "periodo": "2005/06–2025/26", "partidos": 7000, "parejas": 300, "equipos": 40,
                 "arbitros": 60, "efecto": 1.01, "p": 0.4, "p_corregida": 0.8,
                 "detectable_una": 4.0, "detectable_diez": 1.75, "veredicto": "no se rechaza",
                 "commit": "abc1234", "publicado": "no"})
    salida = []
    for fila in filas:
        nueva = {**base, **fila}
        nueva["id"] = nueva.get("id") or f"{nueva['liga']}-{nueva['medida']}-{nueva['repeticion']}"
        salida.append(nueva)
    return pd.DataFrame(salida, columns=list(TABLAS["colectivo"]))


def _parejas(*filas):
    base = {c: "" for c in TABLAS["parejas"]}
    base.update({"tipo": "exploratorio", "partidos": 12, "temporadas": "2010/11–2015/16",
                 "efecto": 0.1, "efecto_sin_contraer": 0.2, "p": 0.3, "p_corregida": 0.9,
                 "mitad_1": 0.1, "mitad_2": 0.1, "replica": True, "destacada": False,
                 "commit": "abc1234"})
    return pd.DataFrame([{**base, **f} for f in filas], columns=list(TABLAS["parejas"]))


def _robustez():
    return pd.DataFrame(columns=list(TABLAS["robustez"]))


def _potencia(una=4.0, diez=1.75, mas=3.0, menos=0.25, contra=2.5):
    filas = []
    for liga in ("ES1", "EN1", "DE1", "IT1", "FR1"):
        for medida in ("penaltis", "expulsiones", "amarillas_por_falta"):
            filas.append({"alcance": "colectivo", "liga": liga, "medida": medida,
                          "escenario": "una", "sentido": "", "al_50": 3.0, "al_80": una})
            filas.append({"alcance": "colectivo", "liga": liga, "medida": medida,
                          "escenario": "diez_por_ciento", "sentido": "", "al_50": 1.5, "al_80": diez})
            for tramo in ("10-14", "15-24", "25+"):
                filas.append({"alcance": "individual", "liga": liga, "medida": medida,
                              "escenario": tramo, "sentido": "mas", "al_50": 2.0, "al_80": mas})
                filas.append({"alcance": "individual", "liga": liga, "medida": medida,
                              "escenario": tramo, "sentido": "menos", "al_50": 0.5, "al_80": menos})
                filas.append({"alcance": "individual", "liga": liga, "medida": medida,
                              "escenario": tramo, "sentido": "contra", "al_50": 2.0, "al_80": contra})
    return pd.DataFrame(filas)


def _nivel():
    return pd.DataFrame([
        {"liga": "ES1", "medida": "penaltis", "alcance": "colectivo", "tramo": "", "tasa": 0.045,
         "alguna_destacada": None},
        {"liga": "ES1", "medida": "penaltis", "alcance": "individual", "tramo": "10-14",
         "tasa": 0.051, "alguna_destacada": 0.0},
        {"liga": "IT1", "medida": "penaltis", "alcance": "colectivo", "tramo": "", "tasa": 0.06,
         "alguna_destacada": None},
    ])


def _equilibrio(p=0.3):
    return pd.DataFrame([{"liga": "ES1", "medida": "penaltis", "partidos": 7000, "parejas": 300,
                          "efecto": 1.0, "p": p}])


def _suelo(aislada=True):
    return pd.DataFrame([
        {"medida": "penaltis", "parejas_10": 3000, "m": 3000, "n": 10000,
         "aislada_posible": aislada, "en_el_suelo": 6},
        {"medida": "total", "parejas_10": 9000, "m": 9000, "n": 10000,
         "aislada_posible": aislada, "en_el_suelo": 18},
    ])


def _texto(colectivo=None, parejas=None, *, suelo=None, ya_visto=(0, 0), equilibrio=None):
    colectivo = _colectivo({"liga": "ES1", "medida": "penaltis"}) if colectivo is None else colectivo
    parejas = _parejas() if parejas is None else parejas
    return texto(colectivo, parejas, _robustez(), _potencia(), _nivel(),
                 _equilibrio() if equilibrio is None else equilibrio,
                 _suelo() if suelo is None else suelo, ya_visto, (33_000, 996))


def _seccion(t, titulo):
    resto = t.split(titulo, 1)[1]
    siguientes = [resto.index(x) for x in TITULOS if x != titulo and x in resto]
    return resto[: min(siguientes)] if siguientes else resto.split("\n## ", 1)[0]


def test_empieza_por_exploratorio():
    t = _texto()
    assert t.startswith("# Resultados exploratorios: árbitros\n\n")
    assert t.split("\n\n")[1].startswith("Exploratorio.")
    assert ENTRADA in t


def test_el_resumen_empieza_por_lo_que_no_respalda_la_sospecha():
    colectivo = _colectivo({"liga": "ES1", "medida": "penaltis"})
    parejas = _parejas({"liga": "ES1", "medida": "penaltis", "seudonimo": "ES1-01", "equipo": CLUB,
                        "destacada": True, "efecto_sin_contraer": 0.5, "p_corregida": 0.01})
    t = resumen(colectivo, parejas)
    assert t.index(TITULOS[0]) < t.index(TITULOS[1]) < t.index(TITULOS[2]) < t.index(TITULOS[3])
    assert "La Liga" in _seccion(t, TITULOS[0])
    assert "ES1-01" in _seccion(t, TITULOS[1]) and "ES1-01" not in _seccion(t, TITULOS[0])


def test_una_desviacion_desfavorable_va_en_la_primera_lista():
    parejas = _parejas({"liga": "ES1", "medida": "expulsiones", "seudonimo": "ES1-02",
                        "equipo": CLUB, "destacada": True, "efecto_sin_contraer": -0.5})
    t = resumen(_colectivo({"liga": "ES1", "medida": "expulsiones"}), parejas)
    assert "ES1-02" in _seccion(t, TITULOS[0])
    assert "ES1-02" not in _seccion(t, TITULOS[1])


def test_las_destacadas_de_otros_clubes_van_en_la_tercera_en_los_dos_sentidos():
    parejas = _parejas(
        {"liga": "IT1", "medida": "penaltis", "seudonimo": "IT1-03", "equipo": "Juventus",
         "destacada": True, "efecto_sin_contraer": 0.4},
        {"liga": "ES1", "medida": "penaltis", "seudonimo": "ES1-04", "equipo": "Real Madrid",
         "destacada": True, "efecto_sin_contraer": -0.4},
    )
    t = resumen(_colectivo({"liga": "ES1", "medida": "penaltis"}), parejas)
    tercera = _seccion(t, TITULOS[2])
    assert "IT1-03" in tercera and "ES1-04" in tercera
    assert "a favor del equipo" in tercera and "en contra del equipo" in tercera


def test_una_sola_pareja_va_en_singular():
    parejas = _parejas({"liga": "ES1", "medida": "penaltis", "seudonimo": "ES1-01", "equipo": CLUB})
    primera = _seccion(resumen(_colectivo({"liga": "ES1", "medida": "penaltis"}), parejas), TITULOS[0])
    assert "penaltis: 1 pareja del FC Barcelona, 1 sin destacar" in primera


def test_el_club_se_cuenta_por_medida_en_la_primera_lista():
    parejas = _parejas(
        {"liga": "ES1", "medida": "penaltis", "seudonimo": "ES1-01", "equipo": CLUB},
        {"liga": "ES1", "medida": "penaltis", "seudonimo": "ES1-02", "equipo": CLUB},
    )
    primera = _seccion(resumen(_colectivo({"liga": "ES1", "medida": "penaltis"}), parejas), TITULOS[0])
    assert "penaltis: 2 parejas del FC Barcelona, 2 sin destacar" in primera


def test_un_colectivo_que_se_rechaza_va_en_la_tercera_tambien_en_la_liga():
    colectivo = _colectivo({"liga": "ES1", "medida": "penaltis", "veredicto": "se rechaza",
                            "p_corregida": 0.01})
    t = resumen(colectivo, _parejas())
    assert "La Liga" in _seccion(t, TITULOS[2]) and "La Liga" not in _seccion(t, TITULOS[0])


def test_una_lista_vacia_dice_ninguna():
    t = resumen(_colectivo({"liga": "ES1", "medida": "penaltis"}), _parejas())
    assert "Ninguna." in _seccion(t, TITULOS[1])


def test_sin_contraste_va_en_la_cuarta():
    colectivo = _colectivo({"liga": "EN1", "medida": "amarillas_por_falta",
                            "veredicto": "sin contraste", "motivo": "ninguna pareja de 5 partidos",
                            "p": None, "p_corregida": None})
    assert "Premier League" in _seccion(resumen(colectivo, _parejas()), TITULOS[3])


def test_ninguna_destacada_lleva_la_frase_del_nulo_con_el_detectable():
    t = _texto()
    assert "Ninguna pareja supera la corrección y la réplica." in t
    assert "con 10 a 14 partidos solo se vería que los penaltis a favor se multiplican por 3 o más" in t
    assert "y que bajen, solo si se multiplican por 0,25 o menos." in t
    assert ("En contra del equipo, solo se vería que los penaltis en contra se multiplican por 2,5 "
            "o más.") in t


def test_sin_defecto_detectable_lo_dice():
    t = texto(_colectivo({"liga": "ES1", "medida": "penaltis"}), _parejas(), _robustez(),
              _potencia(menos=None), _nivel(), _equilibrio(), _suelo(), (0, 0), (1, 0))
    assert "y que bajen no se vería." in t


def test_sin_detectable_en_contra_lo_dice():
    t = texto(_colectivo({"liga": "ES1", "medida": "expulsiones"}), _parejas(), _robustez(),
              _potencia(contra=None), _nivel(), _equilibrio(), _suelo(), (0, 0), (1, 0))
    assert "En contra del equipo, no se vería ni que las expulsiones propias se multiplicaran por 10." in t


def test_un_nulo_del_colectivo_lleva_su_detectable():
    t = _texto()
    assert FRASES["no se rechaza"].format(liga="La Liga") in t
    assert DETECTABLE.format(recuento="los penaltis a favor", una="4", diez="1,75") in t


def test_la_nota_del_suelo_sale_si_no_cabe_una_pareja_aislada():
    assert "una pareja aislada no podía destacarse" not in _texto(suelo=_suelo(True))
    t = _texto(suelo=_suelo(False))
    assert "Con 10.000 permutaciones" in t and "no baja de 1/10.001" in t and "al menos 18 quedan a la vez" in t
    assert "una pareja aislada no podía destacarse" in t


def test_lo_ya_visto_va_en_recuento_sin_decir_que_pareja():
    parejas = _parejas({"liga": "ES1", "medida": "penaltis", "seudonimo": "ES1-01", "equipo": CLUB,
                        "destacada": True, "efecto_sin_contraer": 0.5})
    t = _texto(parejas=parejas, ya_visto=(1, 2))
    nota = next(linea for linea in t.splitlines() if "que el autor conocía" in linea)
    assert "1 tocan una pareja destacada y 2 una que no lo está" in nota
    assert "ES1-01" not in nota


def test_sin_ninguna_cifra_ya_vista_lo_dice_sin_recuentos():
    t = _texto(ya_visto=None)
    nota = next(linea for linea in t.splitlines() if "Lo ya visto." in linea)
    assert "no conocía ninguna cifra sobre árbitros concretos" in nota
    assert "tocan una pareja" not in nota


def test_la_asignacion_dice_lo_que_ve():
    assert "no se ve que a unos árbitros les toquen" in _texto(equilibrio=_equilibrio(0.3))
    assert "puede deberse a eso" in _texto(equilibrio=_equilibrio(0.001))


def test_la_contraccion_dice_donde_tau_es_cero():
    parejas = _parejas({"liga": "IT1", "medida": "expulsiones", "seudonimo": "IT1-01",
                        "equipo": "Juventus", "efecto": 0.0})
    t = _texto(parejas=parejas)
    assert "En Serie A (expulsiones), la variación entre parejas no supera la del azar" in t


def test_ningun_texto_fijado_usa_vocabulario_vetado():
    fijados = [ENTRADA, DETECTABLE, *FRASES.values(), *NOTAS.values(), *TITULOS,
               *lectura.PAREJAS.values()]
    assert all(contiene_vetado(f) == [] for f in fijados)
    assert contiene_vetado(_texto(suelo=_suelo(False))) == []


def test_las_filas_van_en_el_orden_fijado_y_no_por_resultado():
    colectivo = _colectivo(
        {"liga": "FR1", "medida": "penaltis", "p": 0.001},
        {"liga": "ES1", "medida": "expulsiones", "p": 0.9},
        {"liga": "ES1", "medida": "penaltis", "p": 0.5},
        {"liga": "EN1", "medida": "penaltis", "p": 0.01},
    )
    t = _texto(colectivo=colectivo)
    tabla = t.split("## Test colectivo", 1)[1]
    posiciones = [tabla.index(f"| {liga} | {medida} |") for liga, medida in (
        ("La Liga", "penaltis"), ("La Liga", "expulsiones"), ("Premier League", "penaltis"),
        ("Ligue 1", "penaltis"))]
    assert posiciones == sorted(posiciones)


def test_las_destacadas_van_en_su_tabla_y_las_demas_a_parejas_csv():
    parejas = _parejas(
        {"liga": "ES1", "medida": "penaltis", "seudonimo": "ES1-01", "equipo": CLUB,
         "destacada": True, "efecto_sin_contraer": 0.5, "p_corregida": 0.01},
        {"liga": "ES1", "medida": "penaltis", "seudonimo": "ES1-05", "equipo": "Getafe"},
    )
    t = _texto(parejas=parejas)
    bloque = t.split("## Parejas", 1)[1].split("\n## ", 1)[0]
    assert "| ES1-01 |" in bloque and "ES1-05" not in bloque
    assert lectura.PAREJAS["las demás"] in bloque
    assert lectura.PAREJAS["destacada"] in bloque


def test_decimales_con_coma():
    assert "| 0,4000 |" in _texto()


@pytest.mark.parametrize("medida", ["penaltis", "expulsiones", "amarillas_por_falta"])
def test_cada_medida_tiene_su_recuento(medida):
    t = _texto(colectivo=_colectivo({"liga": "ES1", "medida": medida}))
    assert lectura.RECUENTO_FAVORABLE[medida] in t


def test_la_nota_de_cobertura_dice_las_temporadas_con_huecos():
    huecos = (("ES1", 2005), ("ES1", 2006), ("DE1", 2000))
    t = texto(_colectivo({"liga": "ES1", "medida": "penaltis"}), _parejas(), _robustez(), _potencia(),
              _nivel(), _equilibrio(), _suelo(), (0, 0), (33_000, 996, huecos))
    assert ("Falta el árbitro en más del 2 % de los partidos de estas temporadas, que entran solo "
            "con los que lo tienen: La Liga, 2005/06 y 2006/07; Bundesliga, 2000/01.") in t
    assert "Falta el árbitro en más" not in _texto()


def _potencia_por_ligas(sentido, valores):
    """La potencia de `_potencia` con la razón individual de un sentido distinta en cada liga."""
    potencia = _potencia()
    for liga, valor in valores.items():
        filas = (potencia["alcance"] == "individual") & (potencia["liga"] == liga) & (
            potencia["sentido"] == sentido)
        potencia.loc[filas, "al_80"] = valor
    return potencia


@pytest.mark.parametrize("valores, cifra, detras", [
    ({"ES1": 8.75, "EN1": 9.5, "DE1": 9.0, "IT1": 9.0, "FR1": None}, "8,75 a 9,5",
     ", según la liga, y en alguna liga ni eso"),
    ({"ES1": 2.75, "EN1": 3.5, "DE1": 3.0, "IT1": 3.0, "FR1": 3.0}, "2,75 a 3,5", ", según la liga"),
    ({"ES1": 3.0, "EN1": 3.0, "DE1": 3.0, "IT1": 3.0, "FR1": None}, "3", ", y en alguna liga ni eso"),
])
@pytest.mark.parametrize("sentido, recuento, cola", [
    ("mas", "los penaltis a favor se multiplican por", "o más"),
    ("menos", "y que bajen, solo si se multiplican por", "o menos"),
    ("contra", "los penaltis en contra se multiplican por", "o más"),
])
def test_con_la_razon_distinta_entre_ligas_o_mas_va_con_la_cifra(valores, cifra, detras, sentido,
                                                                 recuento, cola):
    """Corrección 1 (árbitros): «o más» y «o menos» siguen a la cifra; la liga, después."""
    frase = lectura.frase_ninguna_destacada(_potencia_por_ligas(sentido, valores), "penaltis")
    assert f"{recuento} {cifra} {cola}{detras}" in frase
    assert f"{detras} {cola}" not in frase
