# Plan 3: Elo, modelo de lo esperable, placebos y potencia, a ciegas

> **Para quien lo ejecute con agentes:** SUB-SKILL OBLIGATORIA: superpowers:subagent-driven-development o superpowers:executing-plans, tarea a tarea. Los pasos usan casillas (`- [ ]`) para el seguimiento.

**Estado:** aprobado por Luis el 10 de diciembre de 2026, con sus doce precisiones y su alcance. Lo ejecuta Claude en la propia sesión, sin subagentes.

**Objetivo:** dejar escrito, probado y ejecutado a ciegas todo el método que la fase 4 aplicará tal cual: Elo, modelo de conteo, anomalías, contraste por placebos (A y B), contraste de mecanismo (C), control europeo y tabla de potencia con las tasas reales.

**Arquitectura:** módulos pequeños en `src/arbitraje/`, cada uno con una responsabilidad, que solo leen `datos/ciego/` y `analisis/003-tasas-base/tasas.csv`. Todo lo que va por club o por partido se escribe en `datos/modelo/`, fuera de git; al terminal y a los ficheros versionados solo llegan agregados, y lo vigila una guardia (`arbitraje.agregados`). Los scripts de `analisis/004-…` y `005-…` son los únicos que tocan datos reales.

**Herramientas:** Python ≥ 3.11, pandas, numpy, scipy, statsmodels, pyarrow, pytest, ruff. Ninguna dependencia nueva.

**Especificación:** `PROTOCOLO.md` v1.4 (secciones 3 a 7, 10 y 14), `CLAUDE.md`, `docs/diseno.md` (secciones 8 y 11) y `analisis/003-tasas-base/README.md`. El diseño está en el protocolo: este plan no lo cambia.

**Clasificación:** trabajo preparatorio de la fase 3. No calcula ningún contraste, no añade filas a `RESULTADOS.md` y no cambia `PROTOCOLO.md`: no hay desviación.

**Alcance:** tres partes. La parte I (tareas 1 a 11) es código con datos sintéticos. La parte II (tareas 12 y 13), tras la puerta 1, ejecuta sobre `datos/ciego`. La parte III (tarea 14), tras la puerta 2, calcula la potencia. **Fuera:** el barrido (sección 8) y los árbitros (sección 9), con plan propio; la robustez europea «misma fuente en los dos lados», que pide ingerir las faltas de liga de Sportmonks (adenda `plan-03b.md`); la etiqueta `metodo-v1.0`, el desvelado y los contrastes reales (fase 4).

## Precisiones

Lo que el protocolo deja a quien construye. Se fijan aquí, antes de tocar datos reales, y no se retocan después.

1. **Comparables.** Valen las club-temporadas de cualquier temporada en que la medida entra, no solo las del periodo contrastado. La desviación típica del dominio es la de ese mismo universo.
2. **Repeticiones.** Una variante quita o cambia ligas y temporadas en los datos y repite todo (tabla, modelo, anomalías, comparables), salvo el Elo, que solo usa resultados. El tamaño de los conjuntos es el número de temporadas que le quedan al club en el periodo.
3. **Sobredispersión.** Binomial negativa NB2 frente a Poisson por razón de verosimilitudes, con el valor p partido por dos (hipótesis en la frontera) y α = 0,05. Si no se rechaza, o la binomial negativa no converge, Poisson.
4. **Elo.** Esperado logístico con escala 400; solo victoria, empate o derrota, sin margen de goles ni regresión entre temporadas. «Últimos clasificados»: 3-1-0, después diferencia de goles, goles a favor y código del equipo; sin sanciones. Entra como ascendido todo club que no jugó en esa liga la temporada anterior, aunque tenga Elo de antes. En la primera temporada de cada liga todos empiezan en 1500. Solo cuentan los partidos jugados, por fecha y, a igual fecha, por `id_partido`.
5. **Penaltis por tiro.** Recuento de penaltis a favor con los tiros propios como exposición. No lleva saldo: su anomalía es la del recuento. Un equipo sin tiros en un partido no entra.
6. **Potencia real.** Se inyecta un efecto multiplicativo en los recuentos simulados de cada club de La Liga presente en todas las temporadas del periodo y se compara con la distribución real de placebos. Se publica solo el rango entre esos clubes, sin códigos, y solo si son tres o más.
7. **Ciego estricto.** En la fase 3 tampoco se muestra nada por código de club, de árbitro o de partido.
8. **Control europeo.** El lado de liga usa el periodo entero de la medida, aunque una temporada europea salga de ella; en las amarillas por falta, las mismas temporadas (sección 14). Los 30 partidos cuentan solo los de competiciones y temporadas que entran. Un solo Elo europeo para las tres competiciones, desde 2000/01; el resultado es el marcador que da la fuente, y un empate resuelto por penaltis es empate.
9. **Temporadas que entran.** `tasas.csv` se extiende a amarillas, faltas y tiros: 98 % de los partidos con dato y, en las faltas, media de 15 a 40 por partido. Una medida con exposición entra donde entran su recuento y su exposición.
10. **Hipótesis C.** Veterano es el árbitro cuyo primer partido de La Liga en los datos es anterior al 1 de julio de 2018. Los partidos sin árbitro quedan fuera y se cuentan. La diferencia es veteranos menos nuevos.
11. **Temporada completada a mano.** La Premier League 2020/21, en los penaltis, no se distingue en la columna `fuente`: sale de la constante `variantes.COMPLETADAS`, que refleja `datos/correcciones.csv`.
12. **Periodo de las secundarias.** Las temporadas de la ventana de la hipótesis (2005 a 2017 en A, 2018 a 2025 en B) en que la medida entra en La Liga. Con las principales da 13, 12 y 8, como fija la sección 7.

## Restricciones globales

- A ciegas: ninguna tabla, salida de terminal, fichero versionado ni mensaje con filas por equipo, árbitro o partido, tampoco con código. Los agregados son por liga o competición, temporada, medida y variante, o rangos entre tres clubes o más.
- Solo se lee `datos/ciego/`, `analisis/003-tasas-base/tasas.csv` y lo que este plan escribe en `datos/modelo/`. Nunca `datos/intermedio/` ni `datos/raw/`, salvo la tarea 4, que consolida y ciega.
- Las pruebas usan datos sintéticos y la sal `sal-de-prueba`. Ninguna prueba lee `datos/ciego/`.
- Ningún script de la parte II o III se ejecuta antes de su puerta. Ninguno calcula el estadístico observado de un club en una ventana de contraste con datos reales: eso es la fase 4.
- Valores del protocolo, sin cambios: Elo 1500, K = 20, ventaja local 60; banda 0,5 desviaciones típicas, pasos de 0,1, mínimo 100 comparables; 10.000 conjuntos, permutaciones y remuestreos; semilla 2026; correlación intraclase 0,2; 30 partidos europeos y 20 comparables; α = 0,05.
- La sal no se imprime ni sale del `.env`.
- Identificadores en español sin tildes; textos y commits en español; primero la prueba que falla.
- Commit local en `dev` al cerrar cada tarea. `git push`, etiquetas y publicaciones, solo con el visto bueno expreso de Luis; el push lo hace él.

## Focos de revisión

1. **Un dato ausente se lee como cero al montar la tabla.** Un partido sin el recuento de los dos equipos queda fuera y se cuenta. Prueba en la tarea 5.
2. **Una liga y temporada sin variación** (todo ceros) o un ajuste que no converge deja anomalías vacías sin avisar. Se detiene con el nombre del grupo, o cae a Poisson. Prueba en la tarea 7.
3. **Menos comparables que el tamaño del conjunto,** o menos de 100 con todo el universo. Lo primero se detiene; lo segundo usa todos y lo dice. Prueba en la tarea 8.
4. **Las ligas y temporadas con otra fuente no son la lista cerrada del protocolo.** La ejecución se detiene. Prueba en la tarea 6.
5. **Una tabla con códigos llega al terminal o a un fichero versionado.** La guardia lo impide y una prueba estática vigila los scripts. Prueba en la tarea 1.

---

# Parte I: código, con datos sintéticos

### Tarea 1: guardia de salida agregada

**Ficheros:**
- Crear: `src/arbitraje/agregados.py`, `tests/test_agregados.py`
- Modificar: `.gitignore` (añadir `datos/modelo/`)

**Produce:**
- `COLUMNAS_VETADAS = frozenset({"equipo", "rival", "club", "local", "visitante", "arbitro", "id_partido"})`
- `class NoEsAgregado(Exception)`
- `exigir_agregado(tabla: pd.DataFrame) -> pd.DataFrame`: lanza si hay una columna vetada o un valor de texto con forma de código (`E-`, `A-` o `P-` más `ciego.LONGITUD` cifras hexadecimales).
- `escribir(tabla: pd.DataFrame, ruta: Path) -> None` (CSV con `lineterminator="\n"`) e `imprimir(tabla: pd.DataFrame) -> None`: pasan antes por la guardia.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_rechaza_columna_de_equipo():
    with pytest.raises(NoEsAgregado): exigir_agregado(pd.DataFrame({"equipo": ["x"], "n": [1]}))

def test_rechaza_codigo_en_cualquier_columna():
    with pytest.raises(NoEsAgregado): exigir_agregado(pd.DataFrame({"nota": ["E-0123456789"]}))

def test_acepta_agregado_de_liga(tmp_path):
    t = pd.DataFrame({"liga": ["ES1"], "temporada": [2010], "n": [380]})
    escribir(t, tmp_path / "a.csv")
    assert (tmp_path / "a.csv").read_text() == "liga,temporada,n\nES1,2010,380\n"

def test_scripts_de_fase_3_solo_salen_por_la_guardia():
    for script in [*RAIZ.glob("analisis/004-*/*.py"), *RAIZ.glob("analisis/005-*/*.py")]:
        texto = script.read_text(encoding="utf-8")
        assert "print(" not in texto and ".to_csv(" not in texto, script.name
```

- [ ] **Paso 2:** `pytest tests/test_agregados.py -v`. Esperado: FALLA por módulo inexistente.
- [ ] **Paso 3:** implementar `agregados.py` y el cambio de `.gitignore`.
- [ ] **Paso 4:** `pytest tests/test_agregados.py -v` y `ruff check .`. Esperado: PASA.
- [ ] **Paso 5:** commit `Guardia de salida agregada para la fase 3`.

### Tarea 2: Elo de liga

**Ficheros:** crear `src/arbitraje/elo.py`, `tests/test_elo.py`.

**Produce:**
- `INICIAL = 1500.0`, `K = 20.0`, `VENTAJA_LOCAL = 60.0`, `ULTIMOS = 3`
- `esperado(elo_local: float, elo_visitante: float, ventaja: float = VENTAJA_LOCAL) -> float`
- `clasificacion(partidos: pd.DataFrame) -> pd.DataFrame`: de una liga y temporada; columnas `equipo, puntos, diferencia, goles_favor`, ordenada de primero a último (precisión 4).
- `elo_de_liga(partidos: pd.DataFrame) -> pd.DataFrame`: una fila por partido jugado, `id_partido, elo_local, elo_visitante`, los dos antes del partido.
- `elo_final(partidos: pd.DataFrame) -> pd.DataFrame`: `liga, temporada, equipo, elo` tras el último partido de cada equipo en la temporada.
- `class TemporadaSinAnterior(Exception)`: una liga con un salto de temporadas.

- [ ] **Paso 1: pruebas que fallan** (ayudante `_liga(filas)` que monta partidos con `COLUMNAS_PARTIDOS`)

```python
def test_esperado_con_ventaja_local():
    assert esperado(1500, 1500) == pytest.approx(0.58550, abs=1e-5)
    assert esperado(1500, 1500, ventaja=0) == 0.5

def test_primer_partido_y_actualizacion():
    # a gana en casa a b; después b recibe a a
    e = elo_de_liga(_liga([("ES1", 1993, "1993-09-01", "a", "b", 1, 0), ("ES1", 1993, "1993-09-08", "b", "a", 0, 0)]))
    assert list(e.iloc[0][["elo_local", "elo_visitante"]]) == [1500.0, 1500.0]
    assert e.iloc[1]["elo_visitante"] == pytest.approx(1508.29, abs=0.01)   # a
    assert e.iloc[1]["elo_local"] == pytest.approx(1491.71, abs=0.01)       # b

def test_clasificacion_desempata_por_diferencia_y_goles():   # 3-1-0, diferencia, goles a favor, código
def test_ascendido_entra_con_la_media_de_los_tres_ultimos():
    # temporada 1 con a, b, c, d; en la 2, n sustituye a d
    assert elo_n_en_su_primer_partido == pytest.approx(finales_de_los_tres_ultimos.mean())
def test_club_que_vuelve_entra_como_ascendido():             # no recupera su Elo de dos temporadas antes
def test_partido_de_despachos_ni_cuenta_ni_tiene_fila():
def test_misma_fecha_se_ordena_por_id_partido():             # barajar las filas no cambia el resultado
def test_salto_de_temporadas_detiene():
    with pytest.raises(TemporadaSinAnterior): ...
```

- [ ] **Paso 2:** `pytest tests/test_elo.py -v`. Esperado: FALLA.
- [ ] **Paso 3:** implementar. Cada liga por separado; el Elo de un club pasa de una temporada a la siguiente sin cambios si sigue en la liga.
- [ ] **Paso 4:** `pytest tests/test_elo.py -v`. Esperado: PASA.
- [ ] **Paso 5:** commit `Elo de liga con los parámetros del protocolo`.

### Tarea 3: Elo europeo

**Ficheros:** modificar `src/arbitraje/elo.py`, `tests/test_elo.py`.

**Produce:** `elo_europeo(partidos_europa: pd.DataFrame) -> pd.DataFrame`, con las mismas columnas que `elo_de_liga`. Un solo Elo para las tres competiciones, en orden de fecha; un club entra con 1500 en su primer partido; con `neutral` no hay ventaja local (precisión 8).

- [ ] **Paso 1: pruebas que fallan**

```python
def test_campo_neutral_sin_ventaja():      # dos clubes de 1500 en campo neutral, gana el local: 1510 y 1490
def test_el_elo_pasa_de_una_competicion_y_temporada_a_otra():
def test_club_nuevo_entra_con_1500_aunque_sea_2015():
def test_empate_resuelto_por_penaltis_es_empate():   # marcador 1-1: los dos de 1500 en campo neutral siguen en 1500
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Elo europeo`.

### Tarea 4: recuentos alternativos en la capa ciega

Lleva al ciego los penaltis de La Liga 2023/24 de las estadísticas de Sportmonks (sección 4, versión 1.4). Solo código y pruebas; se ejecuta en la tarea 12.

**Ficheros:** modificar `src/arbitraje/consolidar.py`, `src/arbitraje/ciego.py`, `tests/test_consolidar.py`, `tests/test_ciego.py`.

**Produce:**
- `consolidar.ALTERNATIVAS: dict[tuple[str, str, int], str] = {("penaltis_favor", "ES1", 2023): "sportmonks_estadisticas"}`. Lista cerrada.
- `consolidar.alternativos(recuentos: dict[str, pd.DataFrame], partidos: pd.DataFrame) -> pd.DataFrame`, con `COLUMNAS_RECUENTOS`. `consolidar.ejecutar` la escribe en `consolidado/recuentos_alternativos.parquet`.
- `ciego.ejecutar` ciega ese fichero, si existe, en `datos/ciego/recuentos_alternativos.parquet` y anota su huella. `ciego.cegar_recuentos(recuentos: pd.DataFrame, sal: str) -> pd.DataFrame`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_alternativos_solo_trae_la_lista_cerrada():
    a = alternativos(recuentos, partidos)
    assert set(a["fuente"]) == {"sportmonks_estadisticas"} and set(a["medida"]) == {"penaltis_favor"}
    assert set(a["id_partido"]) == ids_de_es1_2023

def test_consolidar_no_cambia_con_las_alternativas():   # los recuentos principales de ES1 2023 siguen saliendo de sportmonks

def test_alternativos_llevan_los_mismos_codigos(tmp_path):
    # mismo equipo y mismo partido: mismo código en recuentos.parquet y en recuentos_alternativos.parquet
def test_sin_fichero_de_alternativos_no_falla(tmp_path):
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, `pytest tests/test_consolidar.py tests/test_ciego.py -v` (PASA).
- [ ] **Paso 5:** commit `Recuentos alternativos en lo consolidado y en el ciego`.

### Tarea 5: temporadas que entran y tabla del modelo

**Ficheros:**
- Crear: `src/arbitraje/tabla.py`, `tests/test_tabla.py`
- Modificar: `src/arbitraje/viabilidad.py`, `analisis/003-tasas-base/tasas.py`, `tests/test_tasas.py`

**Produce:**
- `viabilidad.motivo_de_exclusion(medida: str, apta: bool, con_fallados: bool, falla_cotejo: bool, total: int, con_dato: int) -> str`: `""`, `"sin dato"`, `"sin fallados"`, `"cotejo"` o `"faltas inverosímiles"` (usa `faltas_verosimiles`). `tasas.py` la usa y añade a `MEDIDAS` `amarillas`, `faltas` y `tiros`, sin medidas de cotejo (precisión 9).
- `tabla.Medida`: dataclass congelada `(nombre: str, recuento: str, exposicion: str | None, saldo: Literal["propio_menos_rival", "rival_menos_propio", "sin_saldo"], principal: bool)`.
- `tabla.MEDIDAS: dict[str, Medida]`:

| nombre | recuento | exposición | saldo | principal |
|---|---|---|---|---|
| `penaltis` | `penaltis_favor` | — | `propio_menos_rival` | sí |
| `expulsiones` | `expulsiones` | — | `rival_menos_propio` | sí |
| `amarillas_por_falta` | `amarillas` | `faltas` | `rival_menos_propio` | no |
| `faltas` | `faltas` | — | `rival_menos_propio` | no |
| `penaltis_por_tiro` | `penaltis_favor` | `tiros` | `sin_saldo` | no |

- `tabla.VENTANAS = {"A": (2005, 2017), "B": (2018, 2025)}`
- `tabla.que_entran(tasas: pd.DataFrame, medida: Medida) -> set[tuple[str, int]]`: pares (liga o competición, temporada) con `entra` en el recuento y, si la hay, en la exposición. Lanza `MedidaSinTasas` si el recuento o la exposición no tienen filas en `tasas`.
- `tabla.temporadas(hipotesis: str, medida: Medida, entran: set[tuple[str, int]], liga: str = "ES1") -> tuple[int, ...]` (precisión 12).
- `tabla.tabla_de_equipos(partidos, recuentos, elo, medida: Medida, entran: set[tuple[str, int]], *, con_tiros: bool = False) -> tuple[pd.DataFrame, dict[str, int]]`. Una fila por partido y equipo: `id_partido, liga, temporada, grupo, fecha, equipo, rival, campo, arbitro, elo, elo_rival, valor, exposicion`; `fase` si los partidos la traen; `tiros, tiros_rival` con `con_tiros`. `grupo` es `"<liga>-<temporada>"`; `campo` vale `local`, `visitante` o `neutral`. El segundo valor cuenta los partidos excluidos: `no_jugados`, `sin_dato`, `sin_exposicion`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_faltas_inverosimiles_no_entran():
    assert motivo_de_exclusion("faltas", True, True, False, total=159, con_dato=125) == "faltas inverosímiles"
    assert motivo_de_exclusion("faltas", True, True, False, total=3000, con_dato=125) == ""

def test_periodos_de_las_principales_con_las_tasas_del_repositorio():
    tasas = pd.read_csv(RAIZ / "analisis/003-tasas-base/tasas.csv")
    for nombre, hipotesis, n in [("expulsiones", "A", 13), ("penaltis", "A", 12), ("penaltis", "B", 8), ("expulsiones", "B", 8)]:
        m = MEDIDAS[nombre]
        assert len(temporadas(hipotesis, m, que_entran(tasas, m))) == n

def test_medida_con_exposicion_entra_donde_entran_las_dos():   # amarillas entra, faltas no: fuera
def test_medida_sin_filas_en_tasas_detiene():
    with pytest.raises(MedidaSinTasas): ...

def test_partido_sin_el_dato_de_un_equipo_queda_fuera_y_se_cuenta():
    tabla, fuera = tabla_de_equipos(...)          # p2 solo trae el recuento del local
    assert "p2" not in set(tabla["id_partido"]) and fuera["sin_dato"] == 1
    assert tabla["valor"].notna().all()           # ausente nunca es cero

def test_un_cero_es_un_dato():                    # fila con valor 0: el partido entra
def test_equipo_sin_faltas_queda_fuera_de_amarillas_por_falta():   # fuera["sin_exposicion"] == 1
def test_dos_filas_por_partido_con_rival_y_elo_cruzados():
def test_campo_neutral_en_europa():               # las dos filas llevan campo == "neutral"
def test_temporada_que_no_entra_no_aparece():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, `pytest tests/test_tabla.py tests/test_tasas.py -v` (PASA). No se ejecuta `tasas.py`: es la tarea 12.
- [ ] **Paso 5:** commit `Temporadas que entran en las secundarias y tabla del modelo`.

### Tarea 6: variantes

**Ficheros:** crear `src/arbitraje/variantes.py`, `tests/test_variantes.py`.

**Consume:** `tabla.Medida`, `consolidar.ELECCION`, `consolidar.RECAMBIOS`, `consolidar.ALTERNATIVAS`.

**Produce:**
- `VARIANTES = ("principal", "sin_recambio", "sin_publico", "sin_completadas", "con_estadisticas")`
- `SIN_PUBLICO = frozenset({2019, 2020})`
- `COMPLETADAS: dict[str, frozenset[tuple[str, int]]] = {"penaltis_favor": frozenset({("EN1", 2020)})}` (precisión 11)
- `con_recambio(partidos, recuentos, recuento: str) -> set[tuple[str, int]]`: ligas y temporadas con algún recuento cuya `fuente` no es `ELECCION[recuento]`.
- `comprobar_recambios(partidos, recuentos) -> None`: lanza `RecambioInesperado` si, para alguna medida de `ELECCION`, `con_recambio` no coincide con las claves de `RECAMBIOS`.
- `aplican(medida: Medida, partidos, recuentos, alternativos) -> tuple[str, ...]`: las variantes que cambian algo para esa medida, siempre con `principal` la primera.
- `aplicar(variante: str, medida: Medida, partidos, recuentos, alternativos) -> tuple[pd.DataFrame, pd.DataFrame]`: partidos y recuentos de la variante. `sin_*` quita las ligas y temporadas; `con_estadisticas` sustituye los recuentos de las ligas y temporadas de `alternativos` por los suyos. Lanza `VarianteNoAplica` si no cambia nada.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_con_recambio_sale_de_la_columna_fuente():
    assert con_recambio(partidos, recuentos, "expulsiones") == {("EN1", 2025)}

def test_lista_que_no_es_la_cerrada_detiene():
    with pytest.raises(RecambioInesperado): comprobar_recambios(partidos, recuentos_con_otra_fuente_en_it1_2010)

def test_sin_recambio_quita_la_liga_y_temporada_entera():      # ni partidos ni recuentos de EN1 2025
def test_sin_publico_quita_2019_y_2020_en_todas_las_ligas():
def test_con_estadisticas_sustituye_y_no_anade():              # mismo número de filas; valores de alternativos
def test_expulsiones_no_tiene_con_estadisticas_ni_sin_completadas():
    assert aplican(MEDIDAS["expulsiones"], ...) == ("principal", "sin_recambio", "sin_publico")
def test_penaltis_por_tiro_hereda_las_de_penaltis():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Variantes: sin recambio, sin público, sin completadas y con estadísticas`.

### Tarea 7: modelo de conteo y anomalías

**Ficheros:** crear `src/arbitraje/modelo.py`, `tests/test_modelo.py`.

**Consume:** la tabla de `tabla_de_equipos`.

**Produce:**
- `ALFA_DISPERSION = 0.05`
- `Ajuste`: dataclass `(familia: Literal["binomial negativa", "poisson"], alfa: float, p_dispersion: float, converge: bool, n: int, coeficientes: pd.Series, errores: pd.Series, resultado: object)`.
- `ajustar(tabla: pd.DataFrame, *, con_tiros: bool = False, sin_elo: bool = False, sin_club: str | None = None) -> Ajuste`. Fórmula: `valor ~ C(grupo) + C(campo) + elo + elo_rival`, con el Elo en centenas; `+ C(fase)` si la tabla trae `fase`; `+ tiros + tiros_rival` con `con_tiros`; sin los dos Elo con `sin_elo`; `exposicion`, si no es nula, como exposición. `sin_club` ajusta sin los partidos de ese club. Elección de familia según la precisión 3.
- `esperado(ajuste: Ajuste, tabla: pd.DataFrame) -> np.ndarray`
- `saldos(tabla: pd.DataFrame, esperados: np.ndarray, medida: Medida) -> pd.DataFrame`: una fila por partido y equipo, `id_partido, liga, temporada, fecha, equipo, rival, arbitro, anomalia, esperado_propio, esperado_rival`. `anomalia` es la del saldo según `medida.saldo`; con `sin_saldo`, la del recuento propio.
- `class SinVariacion(Exception)`: un `grupo` con todos los valores a cero; el mensaje lo nombra.

- [ ] **Paso 1: pruebas que fallan** (datos simulados con `np.random.default_rng(1)`, 20.000 filas, 10 grupos)

```python
def test_poisson_si_no_hay_sobredispersion():
    assert ajustar(simulada(alfa=0)).familia == "poisson"

def test_binomial_negativa_si_la_hay():
    a = ajustar(simulada(alfa=1.0))
    assert a.familia == "binomial negativa" and 0.7 < a.alfa < 1.3 and a.p_dispersion < 0.05

def test_recupera_el_efecto_de_jugar_en_casa():     # simulado con +0,30 en el logaritmo
    assert ajustar(simulada(local=0.30)).coeficientes["C(campo)[T.local]"] == pytest.approx(0.30, abs=0.05)

def test_las_anomalias_suman_cero_en_cada_grupo():   # con Poisson, |suma| < 1e-6

def test_la_exposicion_multiplica_lo_esperado():     # doble exposición, doble esperado
def test_grupo_todo_ceros_detiene_y_lo_nombra():
    with pytest.raises(SinVariacion, match="ES1-2010"): ...
def test_si_la_binomial_negativa_no_converge_cae_a_poisson():   # con monkeypatch; converge == False
def test_saldo_de_penaltis_es_propio_menos_rival():
def test_saldo_de_expulsiones_es_rival_menos_propio():
def test_los_saldos_de_un_partido_son_opuestos():    # salvo sin_saldo
def test_sin_club_no_usa_sus_partidos_pero_predice_para_todos():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar con statsmodels (Poisson por `GLM`; NB2 arrancando en los coeficientes de Poisson), ejecutar (PASA).
- [ ] **Paso 5:** commit `Modelo de conteo, elección de familia y anomalías de saldo`.

### Tarea 8: dominio, comparables y contraste por placebos

**Ficheros:** crear `src/arbitraje/placebos.py`, `tests/test_placebos.py`.

**Consume:** `saldos` (tarea 7) y la tabla de equipos con `elo`.

**Produce:**
- `SEMILLA = 2026`, `N = 10_000`, `BANDA = 0.5`, `PASO = 0.1`, `MIN_COMPARABLES = 100`, `ICC_LIMITE = 0.2`
- `dominio(tabla: pd.DataFrame) -> pd.DataFrame`: `liga, temporada, equipo, dominio`; media del Elo previo del club en sus partidos de la temporada menos la media de todas las filas de su liga y temporada.
- `por_club_temporada(saldos: pd.DataFrame) -> pd.DataFrame`: `liga, temporada, equipo, partidos, suma`.
- `estadistico(filas: pd.DataFrame) -> float`: `suma` total entre `partidos` totales.
- `comparables(club_temporadas, dominios, club: str, temporadas: Sequence[int]) -> tuple[pd.DataFrame, float]`: las club-temporadas comparables y la banda usada (precisión 1). Lanza `SinComparables` si hay menos que temporadas tiene el club.
- `valor_p(observado: float, comparables: pd.DataFrame, tamano: int, *, n: int = N, semilla: int = SEMILLA) -> float`
- `puesto(observado: float, comparables: pd.DataFrame) -> tuple[int, int]`: puesto del club entre los clubes comparables, por la media de cada club (1 es la mayor), y cuántos clubes son, él incluido.
- `icc(comparables: pd.DataFrame) -> float`: correlación intraclase de un factor con grupos desiguales, sobre la anomalía media por partido de cada club-temporada; no baja de 0.
- `intervalo(filas_del_club: pd.DataFrame, *, n: int = N, semilla: int = SEMILLA) -> tuple[float, float]`: percentiles 2,5 y 97,5 remuestreando sus temporadas.
- `contraste(club_temporadas, dominios, club: str, temporadas: Sequence[int]) -> dict`: claves `partidos, temporadas, efecto, ic_bajo, ic_alto, p, puesto, clubes, comparables, banda, icc, optimista`.

Holm y Benjamini-Hochberg: `statsmodels.stats.multitest.multipletests`, sin función propia.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_dominio_es_la_diferencia_con_la_media_de_su_liga():   # dos clubes, Elo 1600 y 1400: +100 y -100
def test_el_club_contrastado_no_es_comparable_de_si_mismo():
def test_la_banda_se_ensancha_de_0_1_en_0_1_hasta_100():
    comp, banda = comparables(...)                 # 150 club-temporadas repartidas
    assert len(comp) >= 100 and banda > 0.5 and round(banda * 10) == pytest.approx(banda * 10)
def test_universo_con_menos_de_100_los_usa_todos():
def test_menos_comparables_que_temporadas_detiene():
    with pytest.raises(SinComparables): ...
def test_valor_p_extremos():
    assert valor_p(1.0, todos_a_cero, 8) == pytest.approx(1 / 10_001)
    assert valor_p(0.0, todos_a_cero, 8) == 1.0
def test_valor_p_es_reproducible():                # dos llamadas, mismo valor
def test_valor_p_uniforme_sin_efecto():            # 400 clubes sintéticos: entre el 2 % y el 9 % con p < 0,05
def test_el_tamano_es_el_de_las_temporadas_que_quedan():   # periodo de 8 con una quitada: conjuntos de 7
def test_puesto_del_mayor_es_el_primero():
def test_icc_alta_con_clubes_distintos_y_baja_con_ruido(): # > 0,8 y < 0,1
def test_optimista_si_la_icc_supera_0_2():
def test_intervalo_contiene_el_efecto_y_es_reproducible():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Dominio, comparables y contraste por placebos`.

### Tarea 9: hipótesis C

**Ficheros:** crear `src/arbitraje/mecanismo.py`, `tests/test_mecanismo.py`.

**Produce:**
- `CORTE = date(2018, 7, 1)`, `DESDE = 2018`, `MIN_POR_GRUPO = 30`
- `veteranos(partidos: pd.DataFrame, liga: str = "ES1") -> set[str]` (precisión 10).
- `clasificar(saldos_del_club: pd.DataFrame, veteranos: set[str]) -> tuple[pd.DataFrame, int]`: añade `grupo` (`veterano` o `nuevo`); el entero cuenta los partidos sin árbitro, que quedan fuera.
- `diferencia(clasificados: pd.DataFrame) -> float`: veteranos menos nuevos. Lanza `SinGrupo` si falta uno.
- `valor_p(clasificados: pd.DataFrame, *, n: int = 10_000, semilla: int = 2026) -> float`: permuta las etiquetas dentro de cada temporada.
- `contraste(saldos, partidos, club: str) -> dict`: `veteranos, nuevos, sin_arbitro, diferencia, ic_bajo, ic_alto, p`.
- `descriptivo(saldos, partidos, liga: str = "ES1") -> pd.DataFrame`: la diferencia de cada club con `MIN_POR_GRUPO` partidos en cada grupo. Va por club: solo se usará en la fase 4.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_veterano_por_su_primer_partido_en_los_datos():   # debuta el 30-6-2018: veterano; el 1-7-2018: nuevo
def test_partidos_sin_arbitro_fuera_y_contados():
def test_temporada_con_un_solo_grupo_no_mueve_la_permutacion():
def test_p_pequeno_con_grupos_muy_separados_y_alto_sin_diferencia():
def test_falta_un_grupo_detiene():
    with pytest.raises(SinGrupo): ...
def test_descriptivo_exige_30_por_grupo():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Contraste de mecanismo: veteranos frente a nuevos`.

### Tarea 10: control europeo

**Ficheros:** crear `src/arbitraje/europa.py`, `tests/test_europa.py`.

**Consume:** `saldos` de liga y de Europa (el modelo europeo es `modelo.ajustar` sobre la tabla europea, que trae `fase` y `campo`).

**Produce:**
- `MIN_PARTIDOS = 30`, `MIN_COMPARABLES = 20`
- `VENTANAS_AMARILLAS = {"A": (2013, 2017), "B": (2018, 2025)}`
- `diferencias(saldos_liga, saldos_europa, temporadas: Sequence[int]) -> pd.DataFrame`: por club, `equipo, partidos_liga, anomalia_liga, partidos_europa, anomalia_europa, diferencia` (liga menos Europa), con los partidos de esas temporadas (precisión 8).
- `contraste(dif: pd.DataFrame, club: str) -> dict`: `partidos_europa, diferencia, p, puesto, comparables, descriptivo`. Con menos de 20 comparables, `p` es `None` y `descriptivo` es `True`.
- `intervalo(saldos_liga, saldos_europa, club: str, temporadas, *, n: int = 10_000, semilla: int = 2026) -> tuple[float, float]`.

Robustez de la sección 14: sin Elo, `ajustar(..., sin_elo=True)`; solo fase de grupos, la tabla europea filtrada antes de ajustar.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_diferencia_es_liga_menos_europa():
def test_club_con_29_partidos_europeos_no_es_comparable():
def test_menos_de_20_comparables_queda_descriptivo():
    r = contraste(dif_con_19, "c")
    assert r["p"] is None and r["descriptivo"] is True
def test_p_con_20_comparables():                   # el club tiene la mayor diferencia: p == 1/21
def test_la_liga_usa_el_periodo_entero_aunque_falte_una_temporada_europea():
def test_el_club_contrastado_tambien_necesita_30():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Control europeo: diferencia entre liga y Europa`.

### Tarea 11: potencia con el método real

**Ficheros:** crear `src/arbitraje/potencia_real.py`, `tests/test_potencia_real.py`.

**Consume:** `placebos`, `mecanismo`, `europa`, `modelo.Ajuste`, `tabla.Medida`.

**Produce:**
- `POTENCIAS = (0.5, 0.8)`, `REJILLA = np.arange(1.05, 3.0001, 0.05)`, `MIN_CLUBES = 3`
- `permanentes(club_temporadas, liga: str, temporadas: Sequence[int]) -> list[str]`: clubes con todas las temporadas. Lanza `PocosClubes` si son menos de `MIN_CLUBES`.
- `umbral(comparables: pd.DataFrame, tamano: int, *, alfa: float = 0.05, n: int = 10_000, semilla: int = 2026) -> float`: cuantil 1 − α del valor absoluto del estadístico de los conjuntos de placebos.
- `simular(esperados: pd.DataFrame, razon: float, medida: Medida, ajuste: Ajuste, rng) -> np.ndarray`: anomalías de saldo simuladas de los partidos de un club, con la familia y la dispersión del ajuste. `razon` multiplica lo esperado del recuento favorable: el propio con `propio_menos_rival` y `sin_saldo`, el del rival con `rival_menos_propio`.
- `potencia(esperados, umbral: float, razon: float, medida, ajuste, *, n_sim: int = 2000, semilla: int = 2026) -> float`
- `detectable(esperados, umbral, medida, ajuste, potencia_pedida: float) -> float | None`: la menor razón de `REJILLA` que alcanza la potencia; `None` si ninguna.
- `falsos_positivos(esperados_por_club: dict[str, pd.DataFrame], umbrales: dict[str, float], medida, ajuste, *, n_sim: int = 200, semilla: int = 2026) -> float`: proporción de rechazos sin efecto, entre clubes y simulaciones.
- `potencia_c(clasificados_esperados: pd.DataFrame, razon, medida, ajuste, *, n_sim: int = 500, n_perm: int = 1000, semilla: int = 2026) -> float`: efecto solo en los partidos con veterano.
- `potencia_europa(esperados_liga, esperados_europa, umbral: float, razon, medida, ajuste_liga, ajuste_europa, *, n_sim: int = 2000, semilla: int = 2026) -> float`: efecto solo en la liga.
- `rango(valores: Sequence[float | None]) -> tuple[float | None, float | None]`: mínimo y máximo; lanza `PocosClubes` con menos de tres valores.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_sin_efecto_la_potencia_ronda_alfa():       # razon 1: entre 0,02 y 0,10
def test_la_potencia_crece_con_la_razon():          # 1,2 < 1,6 < 2,5
def test_el_efecto_va_al_recuento_favorable():      # expulsiones: sube la media del saldo, no baja
def test_detectable_devuelve_none_si_la_rejilla_no_llega():
def test_permanentes_excluye_al_que_falta_una_temporada():
def test_rango_con_dos_clubes_detiene():
    with pytest.raises(PocosClubes): rango([1.3, 1.5])
def test_falsos_positivos_cerca_de_alfa():          # entre 0,02 y 0,10
def test_potencia_c_usa_solo_los_partidos_con_veterano():
def test_potencia_europa_sin_efecto_ronda_alfa():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, `pytest -v` completo y `ruff check .` (PASA).
- [ ] **Paso 5:** commit `Potencia por inyección de efecto sobre placebos reales`.

---

## Puerta 1 (Luis)

Luis revisa el código de la parte I y da el visto bueno a ejecutar sobre `datos/ciego`. Hasta entonces no se lanza ningún script con datos reales.

# Parte II: sobre la capa ciega, solo agregados

### Tarea 12: capa ciega al día

**Ficheros:** `datos/ciego/HUELLAS.csv`, `analisis/003-tasas-base/tasas.csv`, `excluidos.csv` y `README.md`.

- [ ] **Paso 1:** `python -m arbitraje.consolidar` y `python -m arbitraje.ciego`. Esperado: 484.781 recuentos como antes, y `datos/ciego/recuentos_alternativos.parquet` con su huella en `HUELLAS.csv`.
- [ ] **Paso 2:** `python analisis/003-tasas-base/tasas.py`. Esperado: las filas de `penaltis_favor` y `expulsiones` de `tasas.csv` no cambian (`git diff` solo añade filas de `amarillas`, `faltas` y `tiros`).
- [ ] **Paso 3:** añadir al README del análisis 003 la tabla de temporadas que entran en las tres medidas nuevas, por liga y competición.
- [ ] **Paso 4:** `pytest -v`. Esperado: PASA, también `test_periodos_de_las_principales_con_las_tasas_del_repositorio`.
- [ ] **Paso 5:** commit `Capa ciega con recuentos alternativos y tasas de las secundarias`.

### Tarea 13: Elo y modelo sobre los datos reales

**Ficheros:** crear `analisis/004-elo-y-modelo/ajuste.py` y `README.md`. Escribe, además, en `datos/modelo/` (fuera de git).

`ajuste.py` no lleva `print` ni `to_csv`: sale por `agregados.escribir` e `imprimir`. Hace, en este orden:

1. `variantes.comprobar_recambios`; se detiene si falla.
2. Elo de liga y europeo, a `datos/modelo/elo.parquet` y `elo_europa.parquet`.
3. Para cada medida de `tabla.MEDIDAS`, cada variante de `variantes.aplican` y cada ámbito (liga y, en `penaltis`, `expulsiones` y `amarillas_por_falta`, Europa): tabla, ajuste y saldos, a `datos/modelo/saldos_<ambito>_<medida>_<variante>.parquet`. En la variante `principal` de las dos medidas principales, también las especificaciones `con_tiros` y, en Europa, `sin_elo` y solo fase de grupos.
4. Ficheros agregados en la carpeta del análisis:
   - `elo.csv`: `liga, temporada, clubes, media, desviacion`.
   - `modelo.csv`: `ambito, medida, variante, especificacion, familia, alfa, p_dispersion, converge, n, grupos, coef_local, error_local, coef_elo, error_elo, coef_elo_rival, error_elo_rival`.
   - `excluidos.csv`: `ambito, medida, variante, no_jugados, sin_dato, sin_exposicion`.
   - `calibracion.csv`: `ambito, medida, campo, decil_elo, n, observado, esperado`, con los deciles de la diferencia de Elo entre equipo y rival; solo variante `principal`.
   - `dominio.csv`: `liga, temporada, clubes, desviacion` del dominio.

- [ ] **Paso 1:** escribir `ajuste.py`. `pytest tests/test_agregados.py -v`: PASA la prueba estática.
- [ ] **Paso 2:** `python analisis/004-elo-y-modelo/ajuste.py`. Esperado: termina sin `RecambioInesperado` ni `SinVariacion`; los cinco CSV existen; `git status` no muestra nada de `datos/modelo/`.
- [ ] **Paso 3:** comprobar con los CSV: la media del Elo por liga y temporada queda cerca de 1500 salvo por los ascensos; `coef_local` es positivo en penaltis a favor y negativo en expulsiones propias; en `calibracion.csv` observado y esperado van parejos en todos los deciles. Lo que no cuadre se anota en el README, no se corrige a ojo.
- [ ] **Paso 4:** escribir el README (pregunta, datos, método, resultado, lectura, limitaciones, veredicto), con las cifras de los CSV.
- [ ] **Paso 5:** commit `Análisis 004: Elo y modelo de lo esperable, a ciegas`.

## Puerta 2 (Luis)

Luis lee el análisis 004 y da el visto bueno a la tarea 14, que usa las anomalías reales de los comparables, siempre agregadas. Si el modelo no convence, se para aquí: cambiarlo es una desviación.

# Parte III: placebos y potencia

### Tarea 14: falsos positivos y tabla de potencia

**Ficheros:** crear `analisis/005-potencia-real/potencia.py` y `README.md`. Lee `datos/modelo/`.

Para cada medida, variante `principal`, y cada hipótesis:

- **A y B:** con los clubes `permanentes` de La Liga en el periodo como contrastados ficticios: sus comparables, su `umbral`, la tasa de `falsos_positivos` y el efecto `detectable` con cada potencia de `POTENCIAS`. Se publica el `rango` entre clubes.
- **C:** con esos mismos clubes y los partidos de La Liga desde 2018/19 clasificados por árbitro: la menor razón de `REJILLA` con `potencia_c` de 0,5 y de 0,8.
- **Control europeo:** con los clubes que tienen 30 partidos europeos o más en el periodo: cuántos son, y el rango del efecto detectable con `potencia_europa`.
- **Correlación intraclase** de las anomalías de temporada, por medida, sobre todas las club-temporadas que entran.

Ficheros agregados:

- `potencia.csv`: `contraste, medida, periodo, clubes, partidos_min, partidos_max, comparables_min, comparables_max, banda_max, potencia, detectable_min, detectable_max`.
- `falsos_positivos.csv`: `contraste, medida, periodo, clubes, simulaciones, tasa`.
- `icc.csv`: `medida, club_temporadas, clubes, icc`.
- `mecanismo.csv`: `temporada, partidos, con_veterano, con_nuevo, sin_arbitro`, de toda La Liga.

- [ ] **Paso 1:** escribir `potencia.py`; prueba estática en verde.
- [ ] **Paso 2:** `python analisis/005-potencia-real/potencia.py`. Esperado: termina sin `PocosClubes`; `tasa` entre 0,02 y 0,10 en cada fila de `falsos_positivos.csv`. Si alguna queda fuera, se para y se informa a Luis.
- [ ] **Paso 3:** escribir el README: la tabla nueva junto a la de `analisis/000-potencia-simulada/`, qué efecto no podría detectarse en cada contraste, y la lectura de la correlación intraclase (si supera 0,2, la conclusión de la fase 4 saldrá del puesto entre clubes).
- [ ] **Paso 4:** `pytest -v` y `ruff check .`. Esperado: PASA.
- [ ] **Paso 5:** commit `Análisis 005: potencia con las tasas reales y falsos positivos del contraste`.

### Tarea 15: cierre

- [ ] **Paso 1:** poner al día la sección Estado, la estructura y los comandos de `CLAUDE.md`, y `ESTADO.md`.
- [ ] **Paso 2:** revisar el plan contra el protocolo: cada párrafo de las secciones 5 a 7 y 14 tiene su función y su prueba.
- [ ] **Paso 3:** commit `CLAUDE.md: fase 3 cerrada`. Sin push: lo hace Luis.

Después, con plan propio: la etiqueta `metodo-v1.0`, el desvelado y los contrastes (fase 4).

## Adenda del 10 de diciembre: lo que cambió al ejecutar

- **Tarea 12.** La capa ciega tiene 484.779 recuentos, no los 484.781 que esperaba el plan: la revisión independiente sacó las dos filas de penaltis de los dos partidos resueltos en los despachos.
- **Tarea 13.** Se añadieron `analisis/004-elo-y-modelo/resumen.py` y cuatro tablas de resumen, para que las cifras de las comprobaciones salgan de código versionado.
- **Tarea 14, paso 2.** Cinco tasas de rechazos sin efecto quedaron fuera del margen y el plan se paró. `analisis/005-potencia-real/causa.py`, que el plan no preveía, comprobó la causa: la escala del estadístico por partido frente a comparables de otras ligas y temporadas.
- **Desviación 5 (protocolo v1.5),** aprobada por Luis ese día: el estadístico de A y B pasa a ser la anomalía tipificada. `modelo.saldos` lleva la varianza esperada de cada partido (`modelo.varianza_del_saldo`); `placebos` tipifica el estadístico, los conjuntos, el puesto y la correlación intraclase; `potencia_real.potencia` tipifica lo simulado. La hipótesis C y el control europeo no cambian. Las tareas 13 y 14 se repitieron con él.
- **Lo que sigue fuera del margen,** todo por debajo: las faltas de A y de B y las amarillas por falta del control europeo. Está en el README del análisis 005.
- **Revisión final.** Un revisor aparte repasó el plan entero: con arreglos, ningún hallazgo crítico. Se arreglaron, con su prueba, la convergencia de la binomial negativa (criterio de parada, precisión de la verosimilitud y dispersión en su límite inferior), el estadístico no finito, que ahora detiene el contraste, y el partido jugado sin goles, que ahora detiene el Elo. Se repitieron las tareas 13 y 14: no cambia ninguna familia ni ningún coeficiente y las tablas de potencia salen idénticas. Queda para Luis si el control europeo se tipifica también (Desviación 6).
- **Desviación 6 (protocolo v1.6),** aprobada por Luis ese día tras una comprobación a ciegas de la escala (`analisis/005-potencia-real/causa_europa.py`): el estadístico del control europeo pasa a ser la diferencia tipificada. Se repitió la tabla de potencia y solo cambian sus filas europeas.
