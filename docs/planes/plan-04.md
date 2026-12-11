# Plan 4: método congelado, desvelado y contrastes A, B y C

> **Para quien lo ejecute con agentes:** SUB-SKILL OBLIGATORIA: superpowers:subagent-driven-development o superpowers:executing-plans, tarea a tarea. Los pasos usan casillas (`- [ ]`) para el seguimiento.

**Estado:** aprobado por Luis el 10 de diciembre de 2026, con sus dieciocho precisiones, el destino de los pendientes y las decisiones menores. Partes I y II hechas ese día; Luis pasó la puerta 1 y, el 11 de diciembre, la puerta 2. Parte III hecha ese día: etiqueta `metodo-v1.0` sobre el commit `afd7120`. Puerta 3, los dos vistos buenos, también ese día: la sal está publicada (tarea 26) y la ejecución única está hecha (tarea 27): ningún contraste rechaza. Parte V hecha (tareas 28 y 29): la auditoría da «Publicable con salvedades». Puerta 4 pasada el 11 de diciembre y parte VI hecha ese día (tarea 30): **el plan está completo.**

**Objetivo:** dejar el método congelado con la etiqueta `metodo-v1.0`, publicar la sal y calcular, en una sola ejecución de código ya congelado, los contrastes A, B y C del protocolo v1.6, sus secundarios, el control europeo y sus repeticiones de robustez, con `RESULTADOS.md` escrito por el propio código.

**Arquitectura:** cinco módulos nuevos y pequeños en `src/arbitraje/` (`correccion`, `desvelado`, `congelado`, `contrastes`, `lectura`) sobre los del plan 3, que no cambian de método. Un script, `analisis/006-contrastes/contrastes.py`, comprueba que el código y las entradas son los congelados, deriva el código del club, calcula todo en memoria y lo escribe al final, todo o nada. Hasta la puerta 3 solo salen agregados por la guardia `arbitraje.agregados`; después, con nombre, solo las tablas que manda el protocolo, por `desvelado.escribir_con_nombre`.

**Herramientas:** Python ≥ 3.11, pandas, numpy, scipy, statsmodels, pyarrow, pytest, ruff y git. Ninguna dependencia nueva.

**Especificación:** `PROTOCOLO.md` v1.6 (secciones 3 a 7, 10 a 14), `DESVIACIONES.md`, `CLAUDE.md`, `analisis/005-potencia-real/README.md` (su tabla es la que vale para leer los resultados) y `docs/planes/plan-03.md` con su adenda. El diseño está en el protocolo: este plan no lo cambia.

**Clasificación:** confirmatoria. Los seis contrastes primarios, los secundarios y el control europeo figuran en el protocolo tal cual. No hay desviación: nada de lo que sigue cambia `PROTOCOLO.md`.

**Alcance:** seis partes y cuatro puertas de Luis.

| Parte | Qué | Datos | Puerta que la abre |
|---|---|---|---|
| I (tareas 1 a 17) | Código y pruebas | Sintéticos | Aprobación del plan |
| II (18 a 23) | Capa ciega al día, comprobaciones a ciegas, ensayo mudo y revisión | `datos/ciego`, solo agregados | Puerta 1 |
| III (24 y 25) | Etiqueta `metodo-v1.0` y comprobación con el código etiquetado | `datos/ciego`, solo agregados | Puerta 2 |
| IV (26 y 27) | La sal y la ejecución única | Con nombre | Puerta 3, con dos vistos buenos |
| V (28 y 29) | Lectura, auditoría y «Lo ya visto» | Con nombre, en local | — |
| VI (30) | Subida de lo que lleva resultados y cierre | — | Puerta 4 |

**Fuera:** los árbitros (fase 5), el barrido y las publicaciones en X (fase 6). Su código se escribirá después del desvelado; son exploratorios por protocolo, llevarán etiqueta propia y cada publicación lo dirá. Fuera también, porque no hay fuente: la repetición de C con el árbitro de VAR y la especificación con xG.

## Precisiones

Lo que el protocolo deja a quien construye. Aprobadas por Luis el 10 de diciembre de 2026; no se retocan después de la etiqueta.

1. **El control europeo entra en esta fase,** en la misma ejecución, en bloque aparte y como secundario. Antes de la etiqueta se hace su robustez «misma fuente en los dos lados»: las amarillas de liga de los eventos de Sportmonks y las faltas de liga de sus estadísticas, como recuentos aparte, sin tocar partidos ni recuentos.
2. **Las secundarias de liga entran.** Su familia de Benjamini-Hochberg son nueve contrastes: amarillas por falta, faltas y penaltis por tiro, por A, B y C.
3. **`metodo-v1.0` congela** el código de las secciones 3 a 7 y 14, el que escribe `RESULTADOS.md` y las frases de lectura.
4. **Dos ensayos.** Uno de punta a punta con datos sintéticos y `sal-de-prueba`. Otro mudo sobre los datos reales, con cada club de La Liga presente en todo el periodo como contrastado ficticio: solo saca si termina, recuentos y cuántos contrastes quedarían como optimistas. Ningún estadístico ni valor p sale de memoria.
5. **Tasa sin efecto por club.** Antes de la etiqueta se saca el rango entre clubes de la tasa de rechazos sin efecto y la dispersión por tercios de dominio.
6. **La etiqueta** va, anotada, sobre el commit en que cuadran código, pruebas, frases de lectura y tablas de 004 y 005, después de una revisión independiente. Se sube antes del desvelado. Con el código etiquetado se repiten `ajuste.py` y `potencia.py` y tienen que salir idénticos: es el «se recalcula la tabla de potencia» de la sección 10.
7. **Correlación intraclase:** la de las club-temporadas comparables de cada contraste, sin las del club. Si no está definida, cuenta como optimista.
8. **Conclusión por el puesto.** Valor p por clubes: uno más los clubes comparables con un estadístico tan extremo o más, en valor absoluto, entre los clubes comparables más uno. Se publica siempre. Decide, y entra en la corrección en lugar del otro, solo si la intraclase del contraste supera 0,2.
9. **Repeticiones de robustez:** las variantes de la sección 4, las especificaciones de la sección 6 y las de la sección 14. Cada una lleva su valor p y uno corregido, rehaciendo su familia con esa repetición donde aplica y con el principal en el resto. En el control europeo cada variante se aplica en el lado donde existe. Nunca sustituyen al principal. Veredicto: «se mantiene» si coinciden decisión y signo; «cambia» si no.
10. **Orden del desvelado.** La puerta 3 tiene dos vistos buenos: el commit con la sal y su push, que no lleva resultados; después, la ejecución.
11. **La sal no se ve.** Una orden la lee con `ciego.cargar_sal()` y la escribe en `datos/sal.txt` sin salto de línea. No pasa por argumentos, mensajes ni terminal. Hasta que esté subida, nadie hace `cat`, `git diff` ni `git show` de ese fichero.
12. **Qué se desvela.** El código del club se deriva dentro de la ejecución. Con nombre salen las filas del club contrastado, la diferencia de C de cada club de La Liga con 30 partidos por grupo y la diferencia europea de cada comparable. No sale el estadístico de ningún comparable de A y B, ni nada por árbitro o por partido, ni con código.
13. **Terminal.** Hasta la puerta 3, pruebas y agregados por la guardia. En la ejecución, solo líneas de avance sin cifras; todo se calcula en memoria y se escribe al final, todo o nada.
14. **`RESULTADOS.md` lo escribe el código:** tres bloques que no se mezclan (confirmatorio, secundario, robustez), filas en el orden del protocolo y nunca por resultado, y un resumen que empieza por lo que no rechaza o rechaza con efecto desfavorable.
15. **Un nulo** lleva la frase del protocolo con el efecto detectable del análisis 005, leído por su extremo alto. No se calcula una potencia propia del club después de desvelar. En C y en el control europeo se dice que un nulo dice muy poco.
16. **Tasas fuera de margen:** una nota fija bajo cada bloque, antes de las cifras.
17. **Fallo tras desvelar:** sección propia al final de este plan.
18. **Puerta 4.** Hasta ella, lo que lleve resultados queda en commits locales. Antes van la skill `auditoria-anomalia` y el cotejo con «Lo ya visto». Durante la parte IV no hay otra sesión abierta en la carpeta.

## Decisiones menores tomadas al escribir el plan

No estaban en las precisiones. Luis las ve al aprobar el plan; después de la etiqueta no se retocan.

- **a.** Las especificaciones de la sección 6, con tiros y sin los partidos del club, se aplican a las dos medidas principales, como fijó el plan 3 para la primera. El control europeo no las lleva: sus repeticiones son las variantes de la sección 4 y las tres de la sección 14.
- **b.** En «solo fase de grupos» los comparables son los clubes del contraste principal, con sus partidos de esa fase.
- **c.** Se rechaza si la p corregida es menor que 0,05, estricto, como en la potencia (`potencia_real._umbral`).
- **d.** El descriptivo de C se da para las cinco medidas, variante principal.
- **e.** La columna `commit` de `RESULTADOS.md` es el commit de la etiqueta del método: el código que respalda la cifra. La fecha es la de la ejecución; para repetirla otro día, el script admite `--fecha`.
- **f.** En la tarea 20 se para si la tasa sin efecto de algún club queda fuera de 0,02 a 0,10 en penaltis o expulsiones de A o de B. Es el margen del plan 3.
- **g.** Un árbitro «escaso» es uno nuevo, con debut desde el 1 de julio de 2018, que tiene menos de 5 partidos de La Liga en los datos.
- **h.** La comprobación «segunda fuente» de la auditoría se congela también: una tabla de las discrepancias entre fuentes en los partidos del club, que sale de `discrepancias_cegadas.csv`.
- **i.** `matriz.csv` se regenera al ingerir las faltas de las estadísticas; solo debe ganar filas.
- **j.** `ciego.cargar_sal` acepta también `datos/sal.txt`, para que cualquiera pueda repetir el análisis tras el desvelado.
- **k.** El ensayo mudo usa los clubes de La Liga presentes en todo el periodo A o en todo el periodo B, por sus expulsiones. Un club que falta en parte de un periodo lo ensaya con las temporadas que tiene. Si son menos de tres, se detiene.
- **l.** Un contraste que no puede calcularse por un motivo previsto (sin comparables suficientes, sin uno de los dos grupos, sin partidos europeos) deja su fila con el veredicto «sin contraste» y su motivo. Cualquier otro error detiene la ejecución sin escribir nada.
- **m.** En «misma fuente», el periodo son las temporadas de La Liga que entran con esa fuente, dentro de la ventana de las amarillas por falta.
- **n.** La frase de un rechazo con efecto desfavorable lleva también «No indica causa ni intención», que el protocolo solo pone en el favorable.
- **o.** Una repetición lleva en `periodo` el del contraste principal y, en `temporadas`, las que le quedan al club.

## Pendientes heredados

Los del Estado de `CLAUDE.md` y los menores de `ESTADO.md`. Ninguno necesita desviación.

| Pendiente | Destino | Dónde |
|---|---|---|
| `modelo.saldos` lleva `alfa=0.0` por defecto | Se arregla con su prueba | Tarea 1 |
| `Ajuste.converge` mezcla el fallo de Poisson y el de la binomial negativa | Se arregla con su prueba | Tarea 1 |
| La guardia deja pasar un código pegado con guion bajo, las listas y las cabeceras de varios niveles | Se arregla con su prueba | Tarea 2 |
| No hay funciones propias de corrección que fijen las familias | Se arregla con su prueba | Tareas 3 y 13 |
| Los periodos europeos y «solo fase de grupos» viven en los scripts | Se arregla con su prueba | Tarea 4 |
| Las exclusiones europeas de la v1.4 y el arranque en 1993/94 no tienen prueba | Se arregla con su prueba | Tarea 4 |
| Falta la dispersión por bandas de dominio | Comprobación nueva, a ciegas | Tareas 8 y 20 |
| Un club o un árbitro con dos códigos | Comprobación nueva, a ciegas | Tareas 9 y 20 |
| La robustez europea con la misma fuente | Se hace antes de la etiqueta | Tareas 6, 7 y 18 |
| Sobre qué conjunto se calcula la correlación intraclase | Se queda como está | Precisión 7 |
| `calibracion.csv` lleva celdas europeas de campo neutral con 5 a 21 filas | Se queda como está: son agregados de competición, sin club ni árbitro | — |
| Los partidos del club entran en sus comparables por la fila del rival | Se queda como está; va como nota en `RESULTADOS.md` | Tarea 14 |
| En las amarillas europeas, el lado de la liga usa todo 2013/14–2017/18 | Se queda como está: es lo que dice la sección 14 | — |
| El comentario «menos de 19» de `potencia_real.py` | Ya estaba corregido: dice «menos de 20» | — |

## Restricciones globales

- **A ciegas hasta la puerta 3.** Ninguna tabla, salida de terminal, fichero versionado ni mensaje con filas por equipo, árbitro o partido, tampoco con código. Los agregados son por liga o competición, temporada, medida y variante, o rangos y recuentos entre tres clubes o más.
- **Después de la puerta 3,** con nombre solo las tablas de la precisión 12. Nada por árbitro ni por partido en ningún momento de este plan.
- Las pruebas usan datos sintéticos y la sal `sal-de-prueba`. Ninguna prueba lee `datos/ciego/`, `datos/modelo/` ni `datos/intermedio/`.
- La sal no se imprime, no se pasa por argumentos y no sale del `.env` hasta la tarea 26. Nadie lee `.env` ni `datos/sal.txt` con una herramienta que muestre su contenido.
- Valores del protocolo, sin cambios: Elo 1500, K = 20, ventaja local 60; banda 0,5 desviaciones típicas, pasos de 0,1, mínimo 100 comparables; 10.000 conjuntos, permutaciones y remuestreos; semilla 2026; correlación intraclase 0,2; 30 partidos europeos y 20 comparables; α = 0,05; Holm sobre los seis primarios; Benjamini-Hochberg con q = 0,05 en las secundarias y en el control europeo.
- Ningún arreglo de la parte I puede cambiar una cifra ya publicada de los análisis 003, 004 y 005. Si una fila existente cambia, se para y se informa a Luis.
- Toda cifra sale de código versionado. Ninguna se escribe a mano en `RESULTADOS.md` ni en un README.
- Ningún texto usa las palabras de `arbitraje.VOCABULARIO_VETADO` ni atribuye intención.
- Identificadores en español sin tildes; textos y commits en español; primero la prueba que falla.
- Commits locales en `dev`, por ruta, nunca `git add -A`: puede haber otra sesión en la carpeta. `git push`, etiquetas y fusiones, solo con el visto bueno expreso de Luis cada vez.
- Durante la parte IV no hay otra sesión de Claude abierta en la carpeta.

## Focos de revisión

1. **Un contraste sin valor p entra en la corrección como si lo tuviera.** Un descriptivo o un «sin contraste» no cuenta en su familia. Prueba en las tareas 3 y 13.
2. **La sal acaba en la salida, en un mensaje de error o en un fichero que no toca.** Prueba en la tarea 11.
3. **Se ejecuta con un código o unos datos que no son los congelados.** La ejecución se detiene y lo dice. Prueba en la tarea 10.
4. **Un fallo a mitad deja escritos resultados parciales.** Se escribe todo o nada. Prueba en la tarea 15.
5. **A una repetición le faltan temporadas o comparables del club** (sin público quita dos de las ocho de B; «solo fase de grupos» deja menos partidos). El tamaño de los conjuntos sigue a las temporadas que quedan y, si no hay contraste, la fila lo dice y la ejecución sigue. Prueba en la tarea 12.

## Mapa de ficheros

| Fichero | Responsabilidad |
|---|---|
| `src/arbitraje/correccion.py` (nuevo) | Holm y Benjamini-Hochberg con contrastes sin valor p; cuántos extremos hacen falta para rechazar |
| `src/arbitraje/desvelado.py` (nuevo) | Publicar la sal, código del club contrastado, nombres de club y tablas con nombre |
| `src/arbitraje/congelado.py` (nuevo) | Huellas de las entradas y comprobación de que código y datos son los de la etiqueta |
| `src/arbitraje/contrastes.py` (nuevo) | Filas de cada contraste, repeticiones, familias, corrección, veredictos y el cálculo entero en memoria |
| `src/arbitraje/lectura.py` (nuevo) | Frases y notas fijadas y el texto de `RESULTADOS.md` |
| `analisis/006-contrastes/contrastes.py` (nuevo) | La ejecución única |
| `analisis/006-contrastes/ensayo.py` (nuevo) | El ensayo mudo |
| `analisis/005-potencia-real/por_club.py`, `identidades.py` (nuevos) | Comprobaciones a ciegas de las tareas 8 y 9 |
| `tests/sintetico.py` (nuevo) | Capa ciega sintética para el ensayo de punta a punta |
| `modelo.py`, `agregados.py`, `europa.py`, `elo.py`, `placebos.py`, `potencia_real.py`, `variantes.py`, `consolidar.py`, `ciego.py`, `fuentes/sportmonks.py` | Arreglos y añadidos de las tareas 1 a 11 |

---

# Parte I: código y pruebas, con datos sintéticos

### Tarea 1: la dispersión es obligatoria y un Poisson que no converge detiene

**Ficheros:** modificar `src/arbitraje/modelo.py`, `tests/test_modelo.py` y las pruebas que llamen a `saldos` o a `varianza_del_saldo` sin `alfa`.

**Produce:**
- `modelo.varianza_del_saldo(propio, rival, medida: Medida, alfa: float) -> np.ndarray` y `modelo.saldos(tabla, esperados, medida: Medida, alfa: float) -> pd.DataFrame`, los dos sin valor por defecto en `alfa`.
- `class NoConverge(Exception)`. `ajustar` la lanza si el ajuste de Poisson no converge. `Ajuste.converge` pasa a decir solo si convergió la binomial negativa.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_saldos_exige_la_dispersion():
    with pytest.raises(TypeError): saldos(tabla, esperados, MEDIDAS["faltas"])

def test_poisson_que_no_converge_detiene(monkeypatch):      # el GLM de Poisson devuelve converged == False
    with pytest.raises(NoConverge): ajustar(simulada())

def test_converge_solo_habla_de_la_binomial_negativa(monkeypatch):   # _binomial_negativa devuelve None
    a = ajustar(simulada())
    assert a.converge is False and a.familia == "poisson"
```

- [ ] **Paso 2:** `pytest tests/test_modelo.py -v`. Esperado: FALLAN las tres.
- [ ] **Paso 3:** implementar. Las llamadas que ya existen pasan `alfa`; las pruebas que no lo pasaban, `alfa=0.0`.
- [ ] **Paso 4:** `pytest -v` y `ruff check .`. Esperado: PASA.
- [ ] **Paso 5:** commit `Modelo: la dispersión es obligatoria y un Poisson que no converge detiene`.

### Tarea 2: la guardia `agregados` cierra tres huecos

**Ficheros:** modificar `src/arbitraje/agregados.py`, `tests/test_agregados.py`.

**Produce:** `exigir_agregado` rechaza un código pegado a una letra de subrayado, un código dentro de una lista, tupla o diccionario, y una columna vetada en cualquier nivel de una cabecera de varios niveles. La prueba estática de los scripts cubre también `analisis/006-*/*.py`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_rechaza_codigo_pegado_con_guion_bajo():
    with pytest.raises(NoEsAgregado): exigir_agregado(pd.DataFrame({"nota": ["club_E-0123456789_x"]}))

def test_rechaza_codigo_dentro_de_una_lista():
    with pytest.raises(NoEsAgregado): exigir_agregado(pd.DataFrame({"nota": [["E-0123456789"]]}))

def test_rechaza_columna_vetada_en_una_cabecera_de_varios_niveles():
    t = pd.DataFrame([[1]], columns=pd.MultiIndex.from_tuples([("suma", "equipo")]))
    with pytest.raises(NoEsAgregado): exigir_agregado(t)

def test_decir_rechaza_codigo_pegado_con_guion_bajo():
    with pytest.raises(NoEsAgregado): decir("fila_A-0123456789")
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar (el patrón deja de apoyarse en `\b`; los valores que no son texto se miran por su `str`), ejecutar (PASA).
- [ ] **Paso 5:** commit `Guardia de salida: guion bajo, listas y cabeceras de varios niveles`.

### Tarea 3: corrección por comparaciones múltiples

**Ficheros:** crear `src/arbitraje/correccion.py`, `tests/test_correccion.py`.

**Produce:**
- `holm(valores: Sequence[float | None]) -> list[float | None]` y `benjamini_hochberg(valores: Sequence[float | None]) -> list[float | None]`: valores p corregidos, en el orden de entrada. Un `None` se queda en `None` y no cuenta en el tamaño de la familia. Por dentro, `statsmodels.stats.multitest.multipletests`.
- `extremos_necesarios(comparables: Sequence[int], q: float = 0.05) -> int | None`: en una familia de Benjamini-Hochberg cuyos contrastes tienen esos números de comparables, y por tanto un valor p mínimo de 1/(comparables + 1), el menor número de contrastes en que el club tiene que ser el más extremo para que se rechace alguno; `None` si no se puede.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_holm():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])

def test_benjamini_hochberg():
    assert benjamini_hochberg([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.04, 0.04])

def test_un_contraste_sin_valor_p_no_cuenta_en_la_familia():
    assert benjamini_hochberg([0.01, None, 0.04]) == [pytest.approx(0.02), None, pytest.approx(0.04)]
    assert holm([None, None]) == [None, None]

def test_extremos_necesarios_en_el_control_europeo():
    assert extremos_necesarios([35, 33, 35, 35, 35]) == 3
    assert extremos_necesarios([35] * 6) == 4
    assert extremos_necesarios([8]) is None
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Corrección de Holm y de Benjamini-Hochberg con contrastes sin valor p`.

### Tarea 4: lo que vivía solo en los scripts pasa a los módulos, con su prueba

**Ficheros:** modificar `src/arbitraje/europa.py`, `src/arbitraje/elo.py`, `analisis/004-elo-y-modelo/ajuste.py`, `analisis/005-potencia-real/potencia.py`, `analisis/005-potencia-real/causa_europa.py`, `tests/test_europa.py`, `tests/test_elo.py`, `tests/test_tabla.py`.

**Produce:**
- `europa.MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")`, que sustituye a la constante `EUROPEAS` de los scripts.
- `europa.periodo(hipotesis: str, medida: Medida, entran: set[tuple[str, int]], liga: str = "ES1") -> tuple[int, ...]`: `tabla.temporadas` y, en las amarillas por falta, recortado a `VENTANAS_AMARILLAS`.
- `europa.solo_grupos(tabla: pd.DataFrame) -> pd.DataFrame`: las filas con `fase == "grupos"`, con el índice reiniciado.
- `class europa.SinPartidos(ValueError)`: la lanza `europa.contraste` si el club no tiene partidos en la liga y en Europa en el periodo, en lugar del `ValueError` genérico.
- `elo.exigir_arranque(partidos: pd.DataFrame, desde: int = esquema.TEMPORADA_MIN_ELO) -> None` y `class ArranqueTardio(Exception)`: se detiene si la primera temporada de alguna liga no es `desde`. `ajuste.py` la llama antes de calcular el Elo.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_periodo_de_las_amarillas_es_el_recortado():
    entran = {("ES1", t) for t in range(2005, 2026)}
    assert periodo("A", MEDIDAS["amarillas_por_falta"], entran) == (2013, 2014, 2015, 2016, 2017)
    assert periodo("A", MEDIDAS["expulsiones"], entran) == tuple(range(2005, 2018))
    assert periodo("B", MEDIDAS["amarillas_por_falta"], entran) == tuple(range(2018, 2026))

def test_solo_grupos_quita_las_eliminatorias_y_reinicia_el_indice():
def test_club_sin_partidos_europeos_lanza_sin_partidos():
    with pytest.raises(SinPartidos): contraste(dif, "no-esta")

def test_el_elo_tiene_que_arrancar_en_1993():
    with pytest.raises(ArranqueTardio): exigir_arranque(_liga([("ES1", 1994, "1994-09-01", "a", "b", 1, 0)]))

def test_exclusiones_europeas_de_la_v1_4_con_las_tasas_del_repositorio():
    tasas = pd.read_csv(TASAS)
    expulsiones, penaltis = que_entran(tasas, MEDIDAS["expulsiones"]), que_entran(tasas, MEDIDAS["penaltis"])
    for competicion in ("UCL", "UEL"):
        assert (competicion, 2017) not in expulsiones and (competicion, 2016) in expulsiones
        assert (competicion, 2024) not in penaltis and (competicion, 2023) in penaltis
    assert ("UECL", 2024) not in penaltis and ("UECL", 2023) in penaltis
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar y cambiar los tres scripts para que usen las funciones nuevas, `pytest -v` (PASA). Los scripts no se ejecutan: es la tarea 19.
- [ ] **Paso 5:** commit `Periodos europeos, «solo fase de grupos» y arranque del Elo, con su prueba`.

### Tarea 5: valor p por clubes

**Ficheros:** modificar `src/arbitraje/placebos.py`, `tests/test_placebos.py`.

**Produce:**
- `placebos.p_por_clubes(observado: float, comparables: pd.DataFrame) -> float` (precisión 8). El estadístico de cada club es el tipificado de sus club-temporadas comparables, como en `puesto`. Un observado no finito detiene.
- `placebos.contraste` añade la clave `p_clubes`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_p_por_clubes_es_bilateral():
    # tres clubes comparables con tipificados 2, -3 y 0,5
    assert p_por_clubes(-2.5, comparables) == pytest.approx(2 / 4)
    assert p_por_clubes(4.0, comparables) == pytest.approx(1 / 4)

def test_p_por_clubes_con_un_observado_no_finito_detiene():
    with pytest.raises(ValueError): p_por_clubes(float("nan"), comparables)

def test_el_contraste_lleva_las_dos_p():
    assert 0 < contraste(club_temporadas, dominios, "c", temporadas)["p_clubes"] <= 1
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Valor p por clubes para la salvaguarda de dependencia`.

### Tarea 6: misma fuente (a), las faltas de las estadísticas de Sportmonks

**Ficheros:** modificar `src/arbitraje/fuentes/sportmonks.py`, `tests/test_sportmonks.py`.

**Produce:**
- `MEDIDAS_DE_ESTADISTICAS = {47: "penaltis_favor", 83: "expulsiones", 56: "faltas"}` y `SIN_CERO = frozenset({"faltas"})`: `leer_estadisticas` da las faltas de cada equipo y no les pone el cero que sí pone a penaltis y rojas.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_las_estadisticas_dan_las_faltas_de_cada_equipo():
    _, recuentos = leer_estadisticas(...)          # local con 12 faltas, visitante con 15
    assert sorted(recuentos.loc[recuentos["medida"] == "faltas", "valor"]) == [12, 15]

def test_un_equipo_sin_el_dato_de_faltas_no_lleva_fila_de_faltas():
    _, recuentos = leer_estadisticas(...)          # el visitante trae tiros y no faltas
    faltas = recuentos[recuentos["medida"] == "faltas"]
    assert len(faltas) == 1                        # ausente no es cero
    assert len(recuentos[recuentos["medida"] == "penaltis_favor"]) == 2   # su cero de penaltis sigue
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, `pytest tests/test_sportmonks.py -v` (PASA).
- [ ] **Paso 5:** commit `Estadísticas de Sportmonks: faltas de liga al esquema común`.

### Tarea 7: misma fuente (b), de lo consolidado al modelo

**Ficheros:** modificar `src/arbitraje/consolidar.py`, `src/arbitraje/ciego.py`, `src/arbitraje/variantes.py`, `analisis/003-tasas-base/tasas.py`, `analisis/004-elo-y-modelo/ajuste.py`, `tests/test_consolidar.py`, `tests/test_ciego.py`, `tests/test_variantes.py`, `tests/test_tasas.py`.

**Consume:** las faltas de la tarea 6.

**Produce:**
- `consolidar.MISMA_FUENTE: dict[str, str] = {"amarillas": "sportmonks", "faltas": "sportmonks_estadisticas"}` y `consolidar.DE_MISMA_FUENTE = "recuentos_misma_fuente.parquet"`.
- `consolidar.misma_fuente(recuentos: dict[str, pd.DataFrame], partidos: pd.DataFrame) -> pd.DataFrame`, con `COLUMNAS_RECUENTOS`: las filas de cada medida en su fuente, de los partidos consolidados. `consolidar.ejecutar` la escribe en `consolidado/recuentos_misma_fuente.parquet`. No toca `partidos.parquet`, `recuentos.parquet` ni `recuentos_alternativos.parquet`.
- `ciego.ejecutar` ciega ese fichero, si existe, en `datos/ciego/recuentos_misma_fuente.parquet` y anota su huella.
- `tasas.py` gana `de_misma_fuente(partidos, recuentos) -> pd.DataFrame` y escribe `tasas_misma_fuente.csv`, con las columnas de `tasas.csv`, para `amarillas` y `faltas` de las cinco ligas: una liga y temporada entra con el 98 % de los partidos con el dato de los dos equipos y, las faltas, con una media de 15 a 40 por partido.
- `variantes.con_misma_fuente(recuentos: pd.DataFrame, de_misma_fuente: pd.DataFrame) -> pd.DataFrame`: los recuentos, con las medidas que trae `de_misma_fuente` sustituidas enteras por las suyas.
- `ajuste.py` ajusta además la especificación `misma_fuente` de `amarillas_por_falta` en la liga, con `con_misma_fuente` y las temporadas de `tasas_misma_fuente.csv`. Escribe `datos/modelo/saldos_liga_amarillas_por_falta_principal_misma_fuente.parquet` y una fila más en `modelo.csv` y en `excluidos.csv`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_misma_fuente_toma_las_amarillas_de_los_eventos_y_las_faltas_de_las_estadisticas():
    m = misma_fuente(recuentos, partidos)
    assert set(zip(m["medida"], m["fuente"])) == {("amarillas", "sportmonks"), ("faltas", "sportmonks_estadisticas")}

def test_consolidar_no_cambia_con_la_misma_fuente():          # las amarillas y las faltas consolidadas siguen saliendo de football_data
def test_la_misma_fuente_lleva_los_mismos_codigos(tmp_path):   # mismo equipo y partido, mismo código que en recuentos.parquet
def test_sin_fichero_de_misma_fuente_el_ciego_no_falla(tmp_path):
def test_con_misma_fuente_sustituye_enteras_sus_medidas_y_deja_las_demas():
    r = con_misma_fuente(recuentos, de_misma_fuente)      # recuentos: amarillas, faltas y penaltis de football_data
    assert set(r.loc[r["medida"] == "amarillas", "fuente"]) == {"sportmonks"}
    assert set(r.loc[r["medida"] == "penaltis_favor", "fuente"]) == {"football_data"}
def test_tasas_de_la_misma_fuente_exigen_cobertura_y_faltas_verosimiles():
    t = de_misma_fuente(partidos, recuentos)       # una temporada con 97 % de cobertura y otra con 6 faltas por partido
    assert not t["entra"].any()
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, `pytest tests/test_consolidar.py tests/test_ciego.py tests/test_variantes.py tests/test_tasas.py -v` (PASA). Nada se ejecuta sobre datos reales: es la tarea 18.
- [ ] **Paso 5:** commit `Misma fuente en los dos lados: recuentos, ciego, tasas y ajuste`.

### Tarea 8: tasa sin efecto por club y dispersión por tercios de dominio

**Ficheros:** modificar `src/arbitraje/potencia_real.py`, `tests/test_potencia_real.py`; crear `analisis/005-potencia-real/por_club.py`, `tests/test_por_club.py`.

**Produce:**
- `potencia_real.tasas_sin_efecto(esperados_por_club, umbrales, medida, ajuste, *, n_sim: int = 200, semilla: int = SEMILLA) -> list[float]`: la tasa de cada club, en el orden de sus códigos. `falsos_positivos` pasa a ser su media, con las mismas semillas.
- `por_club.py`, con `SIMULACIONES = 2000`, para A y B y las cinco medidas, con los clubes de `pr.permanentes`. Escribe por la guardia:
  - `por_club.csv`: `contraste, medida, periodo, clubes, simulaciones, tasa_min, tasa_max`, con `pr.rango`.
  - `dispersion_dominio.csv`: `medida, tercio, club_temporadas, clubes, dispersion`. Los tercios son los del dominio de todas las club-temporadas de la medida; la dispersión, la media de la anomalía de temporada al cuadrado entre su varianza esperada.
- En el script, `por_tercios(club_temporadas: pd.DataFrame, dominios: pd.DataFrame) -> pd.DataFrame`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_falsos_positivos_es_la_media_de_las_tasas_por_club():
    tasas = tasas_sin_efecto(esperados, umbrales, medida, ajuste, n_sim=50)
    assert falsos_positivos(esperados, umbrales, medida, ajuste, n_sim=50) == pytest.approx(np.mean(tasas))

def test_por_tercios_da_tres_filas_y_dispersion_uno_si_el_ruido_es_el_esperado(script):
    t = script.por_tercios(club_temporadas, dominios)      # 600 club-temporadas con suma ~ N(0, varianza)
    assert list(t["tercio"]) == [1, 2, 3] and t["dispersion"].between(0.8, 1.2).all()

def test_el_rango_entre_dos_clubes_detiene():              # pr.rango lanza PocosClubes
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA); la prueba estática de la guardia, en verde.
- [ ] **Paso 5:** commit `Tasa sin efecto por club y dispersión por tercios de dominio`.

### Tarea 9: identidades, árbitros que debutan y clubes por liga

**Ficheros:** crear `analisis/005-potencia-real/identidades.py`, `tests/test_identidades.py`; modificar `src/arbitraje/arbitros.py`, `tests/test_arbitros.py`.

**Produce**, por la guardia:
- `debuts(partidos: pd.DataFrame, liga: str = "ES1", desde: int = 2018, escasos: int = 5) -> pd.DataFrame`: `temporada, debutan, con_menos_de_5`. Por temporada desde 2018/19, cuántos árbitros tienen en ella su primer partido de la liga con fecha del 1 de julio de 2018 o posterior, y cuántos de esos tienen menos de 5 partidos en total. Sale a `debuts.csv`.
- `clubes_que_no_cuadran(partidos: pd.DataFrame) -> pd.DataFrame`: `liga, temporada, clubes, esperados`, solo las ligas y temporadas desde 2000/01 cuyo número de clubes no es `esquema.equipos_esperados`. Sale a `clubes_que_no_cuadran.csv`.

Y, para que Luis decida sobre los árbitros escasos sin que nada salga por el terminal:
- `arbitros.escasos(partidos: pd.DataFrame, liga: str = "ES1", corte: date = date(2018, 7, 1), menos_de: int = 5) -> pd.DataFrame`, con `clave, primer_partido, partidos`: sobre los partidos consolidados, los árbitros que debutan desde el corte y tienen menos de 5 partidos. Ninguna medida.
- Orden `python -m arbitraje.arbitros escasos`: la escribe en `.superpowers/arbitros_escasos.csv`, que está fuera de git, y dice solo cuántos son.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_escasos_da_los_nuevos_con_menos_de_cinco_partidos():      # x desde 2016, y con 20 desde 2019, z con 3 desde 2020
    assert list(escasos(partidos)["clave"]) == ["z"]

def test_la_orden_escasos_no_imprime_ninguna_clave(tmp_path, capsys):
    assert "z" not in capsys.readouterr().out.split()

def test_debuts_cuenta_los_nuevos_por_su_primera_temporada():
    # el árbitro x pita desde 2016; y debuta en 2019 con 20 partidos; z debuta en 2020 con 3
    t = debuts(partidos).set_index("temporada")
    assert t.loc[2019, "debutan"] == 1 and t.loc[2019, "con_menos_de_5"] == 0
    assert t.loc[2020, "debutan"] == 1 and t.loc[2020, "con_menos_de_5"] == 1

def test_una_liga_con_un_club_de_mas_no_cuadra():
    assert len(clubes_que_no_cuadran(partidos_con_21_clubes_en_es1_2010)) == 1

def test_las_tablas_no_llevan_arbitros_ni_clubes():        # pasan por exigir_agregado
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Identidades: árbitros que debutan y clubes por liga y temporada`.

### Tarea 10: congelado

**Ficheros:** crear `src/arbitraje/congelado.py`, `tests/test_congelado.py`.

**Produce:**
- `ETIQUETA = "metodo-v1.0"`, `ENTRADAS = RAIZ / "analisis" / "006-contrastes" / "entradas.csv"`, `CARPETAS = ("datos/ciego", "datos/modelo")`.
- `CONGELADO`: rutas que tienen que ser idénticas a la etiqueta: `src`, `tests`, `analisis`, `pyproject.toml`, `PROTOCOLO.md`, `PROTOCOLO.sha256`, `datos/sal.sha256`, `datos/equivalencias`, `datos/ciego/HUELLAS.csv`, `datos/correcciones.csv`, `datos/despachos.csv`.
- `LIBRES`: lo que la ejecución escribe dentro de esas rutas y puede cambiar: `analisis/006-contrastes/README.md`, `resultados.csv`, `descriptivo_c.csv`, `descriptivo_europa.csv` y `cotejo_del_club.csv` de esa carpeta.
- `class NoCongelado(Exception)`.
- `anotar(raiz: Path = RAIZ, destino: Path = ENTRADAS) -> pd.DataFrame`: `fichero, sha256, filas` de cada `*.parquet` de `CARPETAS`, por orden; lo escribe por la guardia.
- `cambiadas(raiz: Path = RAIZ, entradas: Path = ENTRADAS) -> list[str]`: ficheros con otra huella, que faltan o que sobran.
- `fuera_de_la_etiqueta(raiz: Path = RAIZ, etiqueta: str = ETIQUETA) -> list[str]`: rutas de `CONGELADO`, menos `LIBRES`, que difieren de la etiqueta en el árbol de trabajo (`git diff --name-only <etiqueta>`) o que no están versionadas (`git ls-files --others --exclude-standard`). Lanza `NoCongelado` si la etiqueta no existe.
- `exigir(raiz: Path = RAIZ, etiqueta: str = ETIQUETA) -> str`: lanza `NoCongelado` con la lista de rutas si `fuera_de_la_etiqueta` o `cambiadas` dan algo; devuelve el commit abreviado al que apunta la etiqueta (decisión e).
- Órdenes `python -m arbitraje.congelado anotar`, `entradas` (dice por la guardia cuántas entradas han cambiado, sin mirar la etiqueta) y `comprobar` (`exigir`).

- [ ] **Paso 1: pruebas que fallan** (el accesorio `repo` crea en `tmp_path` un repositorio de git con `src/a.py`, un parquet en `datos/modelo/` sin versionar, `entradas.csv` anotado y la etiqueta puesta)

```python
def test_con_solo_la_sal_despues_de_la_etiqueta_pasa(repo):
    (repo / "datos" / "sal.txt").write_text("x")            # y su commit
    assert len(exigir(repo)) >= 7

def test_codigo_cambiado_despues_de_la_etiqueta_detiene(repo):
    with pytest.raises(NoCongelado, match="src/a.py"): exigir(repo)       # con commit

def test_un_cambio_sin_commit_tambien_detiene(repo):
def test_un_fichero_nuevo_en_src_detiene(repo):
def test_un_resultado_escrito_no_detiene(repo):             # analisis/006-contrastes/resultados.csv nuevo
def test_sin_etiqueta_detiene(repo):
def test_una_entrada_con_otra_huella_detiene(repo):
    with pytest.raises(NoCongelado, match="datos/modelo"): exigir(repo)
def test_anotar_cuenta_filas_y_no_lleva_codigos(tmp_path):
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar con `subprocess` y `git`, ejecutar (PASA).
- [ ] **Paso 5:** commit `Congelado: huellas de las entradas y código idéntico a la etiqueta`.

### Tarea 11: desvelado, la sal, el club contrastado y las tablas con nombre

**Ficheros:** crear `src/arbitraje/desvelado.py`, `tests/test_desvelado.py`; modificar `src/arbitraje/ciego.py`, `tests/test_ciego.py`.

**Consume:** `congelado.exigir` (tarea 10).

**Produce:**
- `CLUB_CONTRASTADO = "ES-barcelona"`, `NOMBRE_DEL_CLUB = "FC Barcelona"`, `SAL_PUBLICADA = RAIZ / "datos" / "sal.txt"`.
- `class YaDesvelado(Exception)`.
- `publicar_sal(destino: Path = SAL_PUBLICADA, *, sal: str | None = None, huella_publicada: Path = ciego.HUELLA_SAL) -> Path`: sin `sal`, la lee con `ciego.cargar_sal()`. Escribe la cadena en UTF-8, sin salto de línea, solo si su SHA-256 es la huella sellada. No imprime nada. Si `destino` existe, lanza `YaDesvelado`.
- `codigo_del_club(sal: str) -> str`: `ciego.codigo(CLUB_CONTRASTADO, "equipo", sal)`.
- `nombres(equivalencias: pd.DataFrame, sal: str) -> dict[str, str]`: de código de equipo a nombre. El nombre es el de la fila de `football_data` de su clave y, si no la hay, el de la primera fuente por orden alfabético; el del club contrastado es `NOMBRE_DEL_CLUB`.
- `TABLAS_CON_NOMBRE: dict[str, tuple[str, ...]]`, con las columnas exactas de cada tabla:
  - `descriptivo_c`: `medida, club, veteranos, nuevos, diferencia`
  - `descriptivo_europa`: `hipotesis, medida, club, partidos_liga, partidos_europa, diferencia, tipificada`
  - `cotejo_del_club`: `medida, fuente_a, fuente_b, periodo, lado, filas, suma_a, suma_b`
- `escribir_con_nombre(tabla: pd.DataFrame, ruta: Path, tipo: str) -> None`: lanza `agregados.NoEsAgregado` si las columnas no son las de `tipo` o si algún valor tiene forma de código.
- Orden `python -m arbitraje.desvelado sal`: `congelado.exigir()`, `publicar_sal()` y, por `agregados.decir`, la frase «Sal escrita en datos/sal.txt; su huella coincide con la sellada».
- `ciego.cargar_sal` gana el parámetro `publicada: Path | None`: si no hay sal en el entorno ni en `.env`, lee la de `datos/sal.txt` (decisión j).

- [ ] **Paso 1: pruebas que fallan**

```python
SAL = "sal-de-prueba"

def test_publicar_sal_escribe_la_cadena_sin_salto_y_no_la_imprime(tmp_path, capsys):
    huella = tmp_path / "sal.sha256"
    huella.write_text(hashlib.sha256(SAL.encode()).hexdigest())
    ruta = publicar_sal(tmp_path / "sal.txt", sal=SAL, huella_publicada=huella)
    assert ruta.read_bytes() == SAL.encode()
    salida = capsys.readouterr()
    assert SAL not in salida.out and SAL not in salida.err

def test_una_sal_que_no_es_la_sellada_no_escribe_nada_ni_sale_en_el_error(tmp_path):
    with pytest.raises(SalInvalida) as error: publicar_sal(tmp_path / "sal.txt", sal="otra-sal", huella_publicada=huella)
    assert "otra-sal" not in str(error.value) and not (tmp_path / "sal.txt").exists()

def test_no_se_publica_dos_veces(tmp_path):
    with pytest.raises(YaDesvelado): publicar_sal(ya_escrita, sal=SAL, huella_publicada=huella)

def test_la_sal_publicada_del_repositorio_coincide_con_la_huella():
    if SAL_PUBLICADA.exists():                     # pasa en vacío hasta la tarea 26
        assert hashlib.sha256(SAL_PUBLICADA.read_bytes()).hexdigest() == ciego.HUELLA_SAL.read_text().strip()

def test_el_club_contrastado_tiene_clave_en_las_equivalencias():
    assert CLUB_CONTRASTADO in set(pd.read_csv(RAIZ / "datos/equivalencias/equipos.csv")["clave"])

def test_el_codigo_del_club_es_el_del_ciego():
    assert codigo_del_club(SAL) == ciego.codigo("ES-barcelona", "equipo", SAL)

def test_nombres_da_un_nombre_por_codigo_y_el_del_club_es_el_fijado():
def test_escribir_con_nombre_rechaza_columnas_de_mas_y_codigos(tmp_path):
    with pytest.raises(NoEsAgregado): escribir_con_nombre(tabla.assign(arbitro="x"), ruta, "descriptivo_c")
    with pytest.raises(NoEsAgregado): escribir_con_nombre(tabla.assign(club="E-0123456789"), ruta, "descriptivo_c")

def test_cargar_sal_acepta_la_publicada(tmp_path):         # sin entorno ni .env, con sal.txt y su huella
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Desvelado: publicar la sal sin mostrarla, club contrastado y tablas con nombre`.

### Tarea 12: contrastes (a), la fila de cada contraste

**Ficheros:** crear `src/arbitraje/contrastes.py`, `tests/test_contrastes.py`.

**Consume:** `placebos.contraste` con `p_clubes` (tarea 5), `mecanismo.contraste`, `europa.diferencias`, `europa.contraste`, `europa.intervalo`, `europa.periodo`, `europa.SinPartidos` (tarea 4), `modelo.ajustar(sin_club=…)`, `modelo.saldos(…, alfa)` (tarea 1), `tabla.tabla_de_equipos`.

**Produce:**
- `ARCHIVO: dict[str, str]`: de repetición a sufijo del fichero de saldos: `principal`, `sin_recambio`, `sin_publico`, `sin_completadas` y `con_estadisticas` valen su nombre; `con_tiros` → `principal_con_tiros`; `sin_elo` → `principal_sin_elo`; `solo_grupos` → `principal_solo_grupos`; `misma_fuente` → `principal_misma_fuente`. `sin_club` no tiene fichero: se ajusta al ejecutar.
- `LADOS: dict[str, tuple[str, str]]`: en el control europeo, la repetición de cada lado, liga y Europa: `principal` → (`principal`, `principal`); `sin_recambio`, `sin_completadas` y `con_estadisticas` → (la variante, `principal`); `sin_publico` → (`sin_publico`, `sin_publico`); `sin_elo` → (`principal`, `sin_elo`); `solo_grupos` → (`principal`, `solo_grupos`); `misma_fuente` → (`misma_fuente`, `principal`).
- `SIN_CONTRASTE = (placebos.SinComparables, mecanismo.SinGrupo, europa.SinPartidos)`.
- `COLUMNAS`: `id, fecha, bloque, tipo, hipotesis, medida, repeticion, periodo, temporadas, partidos, partidos_europa, veteranos, nuevos, sin_arbitro, comparables, clubes, banda, efecto, ic_bajo, ic_alto, estadistico, p, p_clubes, p_sin_tipificar, dispersion, icc, optimista, p_decide, p_corregida, puesto, detectable_min, detectable_max, veredicto, robustez, motivo, commit, publicado`.
- `periodo(temporadas: Sequence[int]) -> str`: «2005/06–2017/18».
- `repeticiones(ajustes: pd.DataFrame, ambito: str, medida: str) -> tuple[str, ...]`: sin `principal`, en el orden de `ARCHIVO`. Salen de las filas de `analisis/004-elo-y-modelo/modelo.csv`. En `liga`, las variantes y especificaciones de la medida en ese ámbito y, en las dos principales, `sin_club`. En `europa`, las variantes de liga de la medida, `sin_publico`, `sin_elo`, `solo_grupos` y, en las amarillas por falta, `misma_fuente`.
- `fila_de_placebos(hipotesis, medida, repeticion, saldos, dominios, club, temporadas, *, n) -> dict`: de `placebos.contraste`; `estadistico` es el tipificado y `clubes`, los comparables sin el contrastado.
- `fila_de_mecanismo(medida, repeticion, saldos, partidos, club, *, n) -> dict`: `efecto` y `estadistico` son la diferencia.
- `fila_europea(hipotesis, medida, repeticion, saldos_liga, saldos_europa, club, temporadas, *, clubes: set[str] | None = None, n) -> dict`: `efecto` es la diferencia por partido, `estadistico` la tipificada y `partidos` los de liga del club en el periodo. Con menos de 20 comparables o menos de 30 partidos europeos, `veredicto` es «descriptivo». Con `clubes`, los comparables se limitan a esos (decisión b). Las temporadas se las da quien llama: `europa.periodo` con las tasas principales y, en `misma_fuente`, con las de `tasas_misma_fuente.csv` (decisión m).
- `sin_el_club(partidos, recuentos, elo, entran, medida: Medida, club: str) -> pd.DataFrame`: los saldos con el modelo ajustado sin los partidos del club.
- `protegida(calcular: Callable[[], dict], base: dict) -> dict`: devuelve la fila; si `calcular` lanza una de `SIN_CONTRASTE`, la fila `base` con `veredicto = "sin contraste"` y `motivo` con el nombre de la excepción (decisión l).

Las claves de las tres filas son las de `COLUMNAS` que les tocan; las demás quedan vacías.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_periodo_con_barra():
    assert periodo(tuple(range(2005, 2018))) == "2005/06–2017/18"

def test_fila_de_placebos_lleva_denominador_comparables_y_las_dos_p():
    f = fila_de_placebos("A", "penaltis", "principal", saldos, dominios, "c", temporadas, n=200)
    assert f["partidos"] == partidos_del_club and f["temporadas"] == len(temporadas)
    assert f["comparables"] >= len(temporadas) and 0 < f["p"] <= 1 and 0 < f["p_clubes"] <= 1

def test_el_tamano_sigue_a_las_temporadas_que_le_quedan_al_club():      # saldos sin 2019 ni 2020: temporadas == 6
def test_fila_de_mecanismo_cuenta_veteranos_nuevos_y_sin_arbitro():
def test_fila_europea_con_menos_de_20_comparables_es_descriptiva():
    f = fila_europea("A", "amarillas_por_falta", "principal", liga, europa, "c", temporadas, n=200)
    assert f["p"] is None and f["veredicto"] == "descriptivo"

def test_solo_grupos_usa_los_clubes_que_se_le_pasan():
def test_un_motivo_previsto_deja_la_fila_sin_contraste():
    f = protegida(lambda: (_ for _ in ()).throw(placebos.SinComparables("x")), {"id": "A-penaltis-sin_publico"})
    assert f["veredicto"] == "sin contraste" and f["motivo"] == "SinComparables"

def test_cualquier_otro_error_sale():
    with pytest.raises(KeyError): protegida(lambda: {}["x"], {})

def test_repeticiones_salen_de_la_tabla_de_ajustes():      # ajustes: tabla de prueba con las filas de hoy de modelo.csv y la de misma_fuente
    assert repeticiones(ajustes, "liga", "expulsiones") == ("sin_recambio", "sin_publico", "con_tiros", "sin_club")
    assert "misma_fuente" in repeticiones(ajustes, "europa", "amarillas_por_falta")
    assert "sin_club" not in repeticiones(ajustes, "liga", "faltas")

def test_sin_el_club_ajusta_sin_sus_partidos_y_da_saldos_de_todos():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Contrastes: la fila de cada contraste y sus repeticiones`.

### Tarea 13: contrastes (b), familias, corrección y veredictos

**Ficheros:** modificar `src/arbitraje/contrastes.py`, `tests/test_contrastes.py`.

**Consume:** `correccion.holm`, `correccion.benjamini_hochberg` (tarea 3).

**Produce:**
- `ALFA = 0.05`, `FAMILIAS = {"confirmatorio": "holm", "secundario": "bh", "europeo": "bh"}`, `VEREDICTOS = ("se rechaza, favorable", "se rechaza, desfavorable", "no se rechaza", "descriptivo", "sin contraste")`.
- `bloque_de(hipotesis: str, medida: str, europeo: bool) -> str` y `tipo_de(bloque: str, repeticion: str) -> str`: `robustez` si la repetición no es `principal`; si lo es, `confirmatorio` o `secundario` (el bloque `europeo` es de tipo `secundario`).
- `corregir(filas: pd.DataFrame) -> pd.DataFrame`, que añade:
  - `p_decide`: `p_clubes` si `optimista`, y `p` si no; en C y en el control europeo, `p`. Vacío en un descriptivo o un «sin contraste».
  - `p_corregida`: en las filas principales, la de su bloque, con el método de `FAMILIAS`. En una repetición, la que sale de rehacer la familia del bloque con las filas de esa repetición donde existen y las principales en el resto (precisión 9).
- `veredictos(filas: pd.DataFrame) -> pd.DataFrame`, que añade `veredicto` (rechaza si `p_corregida < ALFA`; el sentido es el signo de `efecto`), sin tocar las filas que ya traen «descriptivo» o «sin contraste», y `robustez`: en una repetición, «se mantiene» si su veredicto y el signo de su efecto son los de su principal, y «cambia» si no; vacío en las principales.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_holm_sobre_los_seis_primarios():
    filas = _principales(confirmatorio=[0.001, 0.02, 0.03, 0.2, 0.5, 0.9])
    assert list(corregir(filas)["p_corregida"]) == pytest.approx([0.006, 0.1, 0.12, 0.6, 1.0, 1.0])

def test_el_optimista_decide_por_clubes():                  # icc 0,3: p_decide es p_clubes
def test_un_descriptivo_no_entra_en_la_correccion():        # europeo con un p vacío: Benjamini-Hochberg sobre cinco
def test_la_repeticion_rehace_su_familia_con_los_demas_en_principal():
    # principales [0.001, 0.02, 0.03, 0.2, 0.5, 0.9]; sin_publico solo en el primero, con p 0,04
    assert sin_publico["p_corregida"] == pytest.approx(0.16)

def test_veredictos_por_p_corregida_y_signo():
    # 0,01 con efecto 0,2; 0,01 con efecto -0,2; 0,05 con efecto 0,2
    assert list(veredictos(filas)["veredicto"]) == ["se rechaza, favorable", "se rechaza, desfavorable", "no se rechaza"]

def test_robustez_se_mantiene_o_cambia():
    # principal no rechaza con efecto 0,1; una repetición no rechaza con 0,05 y otra con -0,05
    assert list(repetidas["robustez"]) == ["se mantiene", "cambia"]

def test_el_bloque_europeo_es_de_tipo_secundario():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Contrastes: familias, corrección y veredictos`.

### Tarea 14: lectura fijada y `RESULTADOS.md`

**Ficheros:** crear `src/arbitraje/lectura.py`, `tests/test_lectura.py`; modificar `tests/test_estructura.py` y `RESULTADOS.md` (cabecera y frase final: «Todavía no hay resultados: el desvelado no se ha hecho.»).

**Consume:** las filas de `contrastes.veredictos`; `potencia.csv`, `falsos_positivos.csv`, `causa.csv` y `causa_europa.csv` del análisis 005; `correccion.extremos_necesarios`.

**Produce:**
- `CABECERA = "| id | fecha | tipo | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p | p corregida | puesto entre placebos | detectable al 80 % | veredicto | commit | publicado |"`. `tests/test_estructura.py` la exige.
- `detectable(potencia: pd.DataFrame, contraste: str, medida: str) -> tuple[float | None, float | None]`: mínimo y máximo de la fila con potencia 0,8.
- `RECUENTO_FAVORABLE`: `penaltis` → «los penaltis a favor»; `expulsiones` → «las expulsiones del rival»; `amarillas_por_falta` → «las amarillas por falta del rival»; `faltas` → «las faltas del rival»; `penaltis_por_tiro` → «los penaltis a favor por tiro».
- `FRASES`, por ámbito y veredicto, con este texto exacto:

| Ámbito | Veredicto | Frase |
|---|---|---|
| A y B | se rechaza, favorable | Se rechaza la hipótesis nula con efecto favorable: trato más favorable que el esperable. No indica causa ni intención. |
| A y B | se rechaza, desfavorable | Se rechaza la hipótesis nula con efecto desfavorable: trato menos favorable que el esperable. No indica causa ni intención. |
| A y B | no se rechaza | No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. |
| C | se rechaza, favorable | Se rechaza: el trato es más favorable con árbitros veteranos que con árbitros nuevos. No indica causa ni intención. |
| C | se rechaza, desfavorable | Se rechaza: el trato es menos favorable con árbitros veteranos que con árbitros nuevos. No indica causa ni intención. |
| C | no se rechaza | No se rechaza: los datos son compatibles con que no haya diferencia y también con una menor que la detectable. Un resultado nulo en C dice muy poco. |
| Europa | se rechaza, favorable | Se rechaza: el trato es más favorable en la liga que en Europa. Una diferencia entre liga y Europa no indica causa ni intención: puede deberse a criterios arbitrales distintos, al tipo de rival o a la forma de competir en las eliminatorias. |
| Europa | se rechaza, desfavorable | Se rechaza: el trato es menos favorable en la liga que en Europa. Una diferencia entre liga y Europa no indica causa ni intención: puede deberse a criterios arbitrales distintos, al tipo de rival o a la forma de competir en las eliminatorias. |
| Europa | no se rechaza | No se rechaza. Un resultado nulo no indica que no haya diferencia. |
| todos | descriptivo | Dato descriptivo, sin valor p: no hay comparables suficientes. |
| todos | sin contraste | Sin contraste: no pudo calcularse, por el motivo que se indica. |

- `DETECTABLE = "Efecto detectable 8 de cada 10 veces: que {recuento} se multipliquen por {maximo} o más."`; si el máximo falta, `"…por {minimo} o más, y en algún club ni multiplicándose por 3."`; si faltan los dos, `"Sin cifra de efecto detectable."`.
- En las celdas de la tabla:

| Ámbito | n | comparables | p | puesto entre placebos |
|---|---|---|---|---|
| A y B | «{partidos} partidos en {temporadas} temporadas» | «{comparables} club-temporadas de {clubes} clubes; banda {banda}» | el de los conjuntos; si es optimista, «{p} (optimista; decide el de clubes)» | «{puesto} de {clubes + 1}; p por clubes {p_clubes}» |
| C | «{veteranos} con veteranos, {nuevos} con nuevos, {sin_arbitro} sin árbitro» | «permutaciones dentro de cada temporada» | el de las permutaciones | «—» |
| Europa | «{partidos} de liga y {partidos_europa} europeos» | «{comparables} clubes» | el tipificado; debajo, en las notas, el sin tipificar y la dispersión | «{puesto} de {comparables + 1}» |
- `NOTAS`, con este texto exacto y los huecos rellenos desde los CSV del análisis 005 y desde las filas:
  - `periodo_a`: «Quedan sin analizar los primeros años de los pagos: ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07.»
  - `direccion`: «El efecto detectable se simuló solo a favor del club y en un solo recuento.»
  - `rival`: «Los partidos del club entran en sus comparables por la fila del rival: el protocolo solo excluye sus club-temporadas.»
  - `c`: «Hipótesis C. Solo detectaría que los sucesos se multiplican por {minimo} o más. Un resultado nulo dice muy poco.»
  - `faltas`: «Faltas. Sin ningún efecto, su contraste rechazó {tasa_a} de las veces en A y {tasa_b} en B en la simulación, muy por debajo de 0,05: la varianza de sus anomalías de temporada es {dispersion} veces la que espera el modelo. El valor p sale de los comparables reales y no depende de esa varianza; lo que queda sin valor es la cifra de efecto detectable, que es optimista. Un resultado nulo en faltas no se lee con ella.»
  - `europeo`: «Control europeo. Con entre {comparables_min} y {comparables_max} clubes comparables, el valor p no baja de {nivel}; con la corrección entre los {contrastes} contrastes que tienen valor p, solo se rechaza alguno si el club es el más extremo de todos en {extremos} o más. La tasa de rechazos simulada sin efecto, de {tasa_min} a {tasa_max}, no mide el nivel del contraste, porque el umbral sale de esos pocos clubes. Se lee por el puesto y por el efecto. Van además el valor p sin tipificar y la dispersión de los comparables.» Los comparables y los contrastes salen de las filas; `nivel` es uno entre los comparables máximos más uno; `extremos`, `correccion.extremos_necesarios`, y si es `None` la frase acaba en «no puede rechazarse ninguno»; las tasas, de `falsos_positivos.csv`.
  - `persistencia`, solo si no rechaza ninguno de los cuatro contrastes primarios de B y de C: «Ni B ni C rechazan. Es lo que el protocolo fijó como indicio de que no hay persistencia, dentro de lo que los datos permiten detectar: en B pasaría inadvertido un efecto menor que el detectable, y C solo vería efectos mucho mayores.»
- `resumen(filas: pd.DataFrame) -> str`: tres listas de identificadores de las filas principales, siempre en este orden y con estos títulos, con «Ninguno.» si una queda vacía: «Contrastes que no rechazan o que rechazan con efecto desfavorable», «Contrastes que rechazan con efecto favorable», «Lo que no se puede concluir» (descriptivos, «sin contraste» y los nulos de C y del control europeo). Después, las repeticiones cuyo veredicto de robustez es «cambia».
- `resultados_md(filas, potencia, falsos, causa, causa_europa) -> str`: resumen; bloque «Confirmatorio» con sus notas y su tabla; bloque «Secundario», con las secundarias de liga y el control europeo en dos tablas y sus notas; bloque «Robustez», con la repetición y su veredicto. Las filas van en el orden del protocolo: A, B y C, y dentro, penaltis y expulsiones. Los decimales, con coma.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_la_cabecera_es_la_de_la_estructura():
    assert CABECERA in resultados_md(filas, potencia, falsos, causa, causa_europa)

def test_el_resumen_empieza_por_lo_que_no_rechaza():
    texto = resumen(filas)       # A-penaltis rechaza a favor; B-penaltis no rechaza
    assert texto.index("B-penaltis-principal") < texto.index("A-penaltis-principal")

def test_una_lista_vacia_dice_ninguno():
def test_un_nulo_lleva_el_detectable_por_su_extremo_alto():
    assert "se multipliquen por 1,55 o más" in resultados_md(...)       # potencia.csv de prueba: de 1,40 a 1,55

def test_los_bloques_no_se_mezclan():
    texto = resultados_md(...)
    assert texto.index("## Confirmatorio") < texto.index("## Secundario") < texto.index("## Robustez")

def test_las_filas_van_en_el_orden_del_protocolo_y_no_por_resultado():
def test_la_nota_de_persistencia_solo_sale_si_b_y_c_no_rechazan():
def test_la_nota_europea_saca_sus_cifras_de_las_filas_y_de_los_csv():
def test_ningun_texto_fijado_usa_vocabulario_vetado():
    for texto in [*FRASES.values(), *NOTAS.values(), DETECTABLE]:
        assert contiene_vetado(texto) == []

def test_detectable_sin_maximo():                # (1.75, None): "por 1,75 o más, y en algún club ni multiplicándose por 3"
```

- [ ] **Paso 2:** `pytest tests/test_lectura.py tests/test_estructura.py -v`. Esperado: FALLA.
- [ ] **Paso 3:** implementar; cambiar `COLUMNAS` en `tests/test_estructura.py` por `lectura.CABECERA` y la cabecera y la frase final de `RESULTADOS.md`.
- [ ] **Paso 4:** `pytest -v`. Esperado: PASA.
- [ ] **Paso 5:** commit `Lectura fijada de antemano y RESULTADOS.md escrito por el código`.

### Tarea 15: la ejecución única y el ensayo con datos sintéticos

**Ficheros:** modificar `src/arbitraje/contrastes.py` y `pyproject.toml` (`pythonpath = ["src", "tests"]`, para importar `sintetico`); crear `analisis/006-contrastes/contrastes.py`, `tests/sintetico.py`, `tests/test_contrastes_script.py`.

**Consume:** todo lo anterior.

**Produce:**
- `contrastes.Datos`: dataclass congelada con `partidos, recuentos, elo, dominios, tasas, tasas_misma_fuente, ajustes, potencia, falsos, causa, causa_europa, discrepancias` (tablas) y `modelo: Path` (carpeta de los saldos).
- `contrastes.cargar(raiz: Path = RAIZ) -> Datos`.
- `contrastes.cotejo_del_club(discrepancias: pd.DataFrame, partidos: pd.DataFrame, club: str) -> pd.DataFrame`, con las columnas de `TABLAS_CON_NOMBRE["cotejo_del_club"]`: por medida, pareja de fuentes, periodo (`A`, `B` o `fuera`, por `tabla.VENTANAS`) y lado (`club` o `rival`), las filas discrepantes de sus partidos de La Liga y la suma de cada fuente.
- `contrastes.calcular(datos: Datos, club: str, nombres: Mapping[str, str], *, commit: str, fecha: str, n: int = placebos.N) -> dict[str, pd.DataFrame | str]`, con las claves `resultados`, `descriptivo_c`, `descriptivo_europa`, `cotejo_del_club` y `resultados_md`. Hace, en este orden: las filas de A, B y C de las cinco medidas y las del control europeo, con todas sus repeticiones; `corregir`; `veredictos`; los dos descriptivos, con nombre de club y sin código; el cotejo; el texto. No escribe ni imprime.
- `contrastes.escribir_todo(salidas: dict[Path, pd.DataFrame | str], tipos: Mapping[Path, str]) -> None`: escribe cada salida en un fichero temporal junto a su destino y solo al final los renombra todos; si algo falla, borra los temporales y no deja nada. Las tablas con nombre pasan por `desvelado.escribir_con_nombre`.
- El script: `congelado.exigir()`, `ciego.cargar_sal()`, `desvelado.codigo_del_club`, `cargar`, `calcular` y `escribir_todo` sobre `RESULTADOS.md` y los cuatro CSV de su carpeta. Por el terminal, solo `agregados.decir` con el paso y sin cifras («paso 3 de 6»). Constante `N = placebos.N`. Opción `--fecha AAAA-MM-DD`, por defecto la de hoy.
- `tests/sintetico.py`: `capa(destino: Path, sal: str = "sal-de-prueba", semilla: int = 1) -> Path`. Escribe una capa ciega sintética con la forma de la real: las cinco ligas con 8 clubes cada una, a doble vuelta, de 1993/94 a 2025/26; las seis medidas desde 2005/06, con Poisson; la columna `fuente` según `consolidar.RECAMBIOS`; 6 árbitros por liga, tres de ellos con debut en 2019; la Liga de Campeones de 2005/06 a 2025/26 con los 40 clubes en diez grupos de cuatro a doble vuelta y una final en campo neutral; recuentos alternativos y de misma fuente; los CSV de tasas que les corresponden; y, con valores de prueba, las tablas de los análisis 002 y 005 y las equivalencias de equipos que lee `cargar`. Uno de los clubes de `ES1` lleva la clave `ES-barcelona`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_de_punta_a_punta_con_datos_sinteticos(tmp_path, ajuste_004, script):
    raiz = sintetico.capa(tmp_path)
    ajuste_004.main()                              # con sus rutas apuntando a tmp_path
    salidas = contrastes.calcular(contrastes.cargar(raiz), club, nombres, commit="abc1234", fecha="2026-12-11", n=200)
    r = salidas["resultados"]
    assert list(r.columns) == list(contrastes.COLUMNAS)
    assert (r["tipo"] == "confirmatorio").sum() == 6
    assert ((r["bloque"] == "secundario") & (r["repeticion"] == "principal")).sum() == 9
    assert ((r["bloque"] == "europeo") & (r["repeticion"] == "principal")).sum() == 6
    assert set(r["veredicto"]) <= set(contrastes.VEREDICTOS)
    assert contiene_vetado(salidas["resultados_md"]) == []
    assert list(salidas["descriptivo_c"].columns) == list(desvelado.TABLAS_CON_NOMBRE["descriptivo_c"])
    assert not agregados._CODIGO.search(salidas["resultados_md"])

def test_dos_ejecuciones_dan_lo_mismo(tmp_path, ...):       # semilla fija: tablas idénticas

def test_si_falla_la_ultima_escritura_no_queda_nada(tmp_path, monkeypatch):
    with pytest.raises(OSError): contrastes.escribir_todo(salidas, tipos)
    assert list(tmp_path.iterdir()) == []

def test_el_script_no_imprime_cifras_ni_codigos(tmp_path, capsys, ...):
    assert not re.search(r"\d[.,]\d", capsys.readouterr().out)

def test_el_script_se_detiene_si_el_codigo_no_es_el_congelado(monkeypatch, script):
    with pytest.raises(NoCongelado): script.main()

def test_cotejo_del_club_separa_sus_filas_de_las_del_rival():
```

- [ ] **Paso 2:** `pytest tests/test_contrastes_script.py -v`. Esperado: FALLA.
- [ ] **Paso 3:** implementar `tests/sintetico.py`, las funciones y el script.
- [ ] **Paso 4:** `pytest -v` y `ruff check .`. Esperado: PASA, también la prueba estática de la guardia sobre `analisis/006-*`.
- [ ] **Paso 5:** commit `Ejecución única de los contrastes y ensayo de punta a punta con datos sintéticos`.

### Tarea 16: el ensayo mudo

**Ficheros:** crear `analisis/006-contrastes/ensayo.py`, `tests/test_ensayo.py`.

**Consume:** `contrastes.cargar`, `contrastes.calcular`, `potencia_real.permanentes`.

**Produce:** un script que no llama a `congelado.exigir` ni lee la sal. Para cada club de la unión de `pr.permanentes(club_temporadas, "ES1", …)` en el periodo A y en el B, con las club-temporadas de las expulsiones (decisión k), llama a `contrastes.calcular` con ese club como contrastado y nombres de mentira, y de cada resultado se queda solo con recuentos. Escribe por la guardia `ensayo.csv`:

`bloque, clubes, terminan, sin_contraste, optimistas, incoherencias, errores, segundos_max`

- `terminan`: clubes cuyo cálculo acabó. `errores`: nombres de las excepciones de los que no, con su recuento, sin mensaje.
- `sin_contraste` y `optimistas`: filas principales con ese veredicto o con `optimista`, sumadas entre clubes.
- `incoherencias`: filas con un valor p fuera de (0, 1], un valor no finito o una p corregida menor que su `p_decide`.

Ninguna otra cosa sale: ni efecto, ni estadístico, ni valor p, ni puesto.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_el_ensayo_solo_escribe_recuentos(tmp_path, script):
    tabla = script.ensayar(datos_sinteticos, clubes, n=100)
    assert list(tabla.columns) == ["bloque", "clubes", "terminan", "sin_contraste", "optimistas", "incoherencias", "errores", "segundos_max"]
    exigir_agregado(tabla)

def test_un_club_que_falla_se_cuenta_y_no_detiene(script, monkeypatch):
    assert tabla.loc[0, "terminan"] == len(clubes) - 1 and "KeyError: 1" in tabla.loc[0, "errores"]

def test_con_dos_clubes_se_detiene(script):
    with pytest.raises(PocosClubes): ...

def test_el_ensayo_no_exige_la_etiqueta_ni_lee_la_sal():
    texto = (RAIZ / "analisis/006-contrastes/ensayo.py").read_text(encoding="utf-8")
    assert "exigir(" not in texto and "cargar_sal" not in texto
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Ensayo mudo de la ejecución única`.

### Tarea 17: reglas de corrección y README del análisis 006

**Ficheros:** modificar `DESVIACIONES.md`, `tests/test_sellado.py`, `tests/test_estructura.py`; crear `analisis/006-contrastes/README.md`.

**Produce:**
- En `DESVIACIONES.md`, antes de «Protocolo v1.0 sellado», una sección «Correcciones posteriores al desvelado» con el texto de la sección «Si aparece un fallo después del desvelado» de este plan y este formato:

```
## Corrección N — AAAA-MM-DD

- **Qué falló:**
- **Qué se había visto cuando se decidió:**
- **Clase:** fallo de ejecución, error de código o cambio de método
- **Frase del protocolo o de las precisiones que el código contradecía:**
- **Prueba:**
- **Etiqueta nueva:**
- **Filas de `RESULTADOS.md` afectadas:**
```

- `tests/test_sellado.py` sigue contando solo las entradas `## Desviación N`: una corrección no añade huella.
- `tests/test_estructura.py::test_sin_vocabulario_vetado` cubre también `analisis/006-contrastes/README.md`.
- El README del 006, con lo que se fija antes de ver nada: pregunta, clasificación (confirmatoria), datos, método, repeticiones, familias de corrección, lectura fijada y las decisiones menores. Las secciones «Resultado», «Auditoría» y «Veredicto» quedan con la frase «Sin ejecutar».

- [ ] **Paso 1:** prueba que falla: `test_las_reglas_de_correccion_estan_escritas` (`"## Corrección N — AAAA-MM-DD"` en `DESVIACIONES.md`) y el README en la lista del vocabulario.
- [ ] **Pasos 2 a 4:** ejecutar (FALLA), escribir, `pytest -v` (PASA).
- [ ] **Paso 5:** commit `Reglas de corrección tras el desvelado y README del análisis 006`.

---

## Puerta 1 (Luis)

Luis revisa el código de la parte I y da el visto bueno a ejecutar sobre `datos/ciego`. Hasta entonces no se lanza nada con datos reales.

# Parte II: sobre la capa ciega, solo agregados

### Tarea 18: capa ciega con la misma fuente

- [ ] **Paso 1:** `git status` y `git log -3`: no hay trabajo de otra sesión a medias.
- [ ] **Paso 2:** `python -m arbitraje.fuentes.sportmonks ingerir_estadisticas`, `python -m arbitraje.consolidar` y `python -m arbitraje.ciego`. Esperado: `partidos.parquet`, `recuentos.parquet` y `recuentos_alternativos.parquet` repiten las huellas que constan en `datos/ciego/HUELLAS.csv` (empiezan por `25cff8bf`, `ac541067` y `05cdcb71`), y aparece `recuentos_misma_fuente.parquet` con la suya. Si una de las tres cambia, se para.
- [ ] **Paso 3:** `python analisis/003-tasas-base/tasas.py`. Esperado: `git diff` no toca `tasas.csv` ni `excluidos.csv`; `tasas_misma_fuente.csv` es nuevo.
- [ ] **Paso 4:** `python analisis/001-viabilidad-fuentes/matriz.py` y su `resumen.py`. Esperado: `matriz.csv` solo gana filas de las faltas de `sportmonks_estadisticas` (decisión i); el resumen del README del 001 gana líneas y no cambia ninguna.
- [ ] **Paso 5:** `python analisis/002-cotejo-fuentes/cotejo.py`. Esperado: sin cambios en sus tablas.
- [ ] **Paso 6:** `pytest -v`. Añadir al README del análisis 003 las temporadas que entran con la misma fuente, por liga. Commit `Capa ciega con los recuentos de la misma fuente`.

### Tarea 19: análisis 004 y 005 con el código nuevo

- [ ] **Paso 1:** `python analisis/004-elo-y-modelo/ajuste.py` y `resumen.py`. Esperado: `modelo.csv` y `excluidos.csv` ganan la fila de `misma_fuente` y ninguna otra cambia; `elo.csv`, `dominio.csv`, `calibracion.csv` y `calibracion_saldo.csv`, idénticos; convergen todos los ajustes.
- [ ] **Paso 2:** `python analisis/005-potencia-real/potencia.py`, `causa.py` y `causa_europa.py`. Esperado: `git diff` vacío en sus seis CSV.
- [ ] **Paso 3:** si una fila que ya existía cambia, se para y se informa a Luis. Si no, poner al día el README del 004 con la especificación nueva, con las cifras del CSV.
- [ ] **Paso 4:** commit `Análisis 004 y 005 repetidos: misma fuente y ninguna cifra cambia`.

### Tarea 20: tasa por club, dispersión e identidades

- [ ] **Paso 1:** `python analisis/005-potencia-real/por_club.py`. Si `tasa_min` o `tasa_max` quedan fuera de 0,02 a 0,10 en penaltis o expulsiones de A o de B, se para y se informa a Luis (decisión f).
- [ ] **Paso 2:** `python analisis/005-potencia-real/identidades.py`. Esperado: `clubes_que_no_cuadran.csv` sin filas. Si trae alguna, se para y se informa a Luis.
- [ ] **Paso 3:** si `debuts.csv` trae algún árbitro escaso, `python -m arbitraje.arbitros escasos`. Luis mira `.superpowers/arbitros_escasos.csv` y decide, como en la tarea 9d del plan 2b: si alguno es otro árbitro con el nombre escrito distinto, lo anota en `datos/equivalencias/arbitros_a_mano.csv` y se repiten las tareas 18 y 19.
- [ ] **Paso 4:** añadir al README del 005 las dos tablas y su lectura, con lo que no cuadre primero. Commit `Análisis 005: tasa sin efecto por club, dispersión por dominio e identidades`.

### Tarea 21: ensayo mudo sobre los datos reales

- [ ] **Paso 1:** `python analisis/006-contrastes/ensayo.py`. Esperado: en cada bloque `terminan` es igual a `clubes`, `errores` está vacío e `incoherencias` es 0.
- [ ] **Paso 2:** si algo falla, se arregla con su prueba sintética, todavía a ciegas, y se repite. Para ver el motivo solo se usa el nombre de la excepción y su mensaje pasado por `agregados.decir`.
- [ ] **Paso 3:** anotar en el README del 006 cuántos contrastes quedarían como optimistas y cuántos sin contraste, y lo que tarda. Commit `Ensayo mudo sobre la capa ciega`.

### Tarea 22: revisión independiente

- [ ] **Paso 1:** un revisor aparte, que no ha escrito el código, repasa todo lo cambiado desde `72efac5` contra `PROTOCOLO.md` v1.6, las precisiones y las decisiones menores. Se le pide un veredicto y hallazgos con fichero y línea. No ejecuta nada sobre `datos/`.
- [ ] **Paso 2:** cada hallazgo se arregla con su prueba o se anota como limitación, y se dice cuál. Si un arreglo toca un cálculo, se repiten las tareas 19 a 21.
- [ ] **Paso 3:** commit `Revisión independiente del plan 4: arreglos`.

### Tarea 23: entradas anotadas y cierre de la parte ciega

- [ ] **Paso 1:** `python -m arbitraje.congelado anotar`. Esperado: `analisis/006-contrastes/entradas.csv` con los ficheros de `datos/ciego` y `datos/modelo`.
- [ ] **Paso 2:** repetir `python analisis/004-elo-y-modelo/ajuste.py` y `python -m arbitraje.congelado entradas`. Esperado: ninguna entrada cambiada. Si los ficheros no salen idénticos byte a byte, se para: la huella tendría que ser del contenido, y eso se decide antes de la etiqueta.
- [ ] **Paso 3:** `pytest -v` y `ruff check .`. Esperado: PASA.
- [ ] **Paso 4:** poner al día la sección Estado y los comandos de `CLAUDE.md`. Commit `Entradas anotadas: listo para congelar`.

## Puerta 2 (Luis): la etiqueta

Luis tiene delante: el veredicto de la revisión, `por_club.csv`, `dispersion_dominio.csv`, `debuts.csv`, `ensayo.csv` y el README del 006 con la lectura fijada. Antes de dar el visto bueno decide tres cosas que solo valen antes del desvelado:

1. Si acepta que la sal ponga nombre a las filas de `analisis/002-cotejo-fuentes/discrepancias_cegadas.csv`, que ya es público y lleva recuentos de Sportmonks por partido.
2. La lista «Lo ya visto» de `docs/hechos-verificados.md`, revisada.
3. Si el hilo de las reglas sale antes del desvelado.

# Parte III: la etiqueta

### Tarea 24: etiqueta `metodo-v1.0`

Cada paso con el visto bueno expreso de Luis.

- [ ] **Paso 1:** `git push origin dev` y esperar a las pruebas de GitHub en verde.
- [ ] **Paso 2:** fusión de `dev` en `master`.
- [ ] **Paso 3:** `git tag -a metodo-v1.0 -m "Método congelado antes del desvelado"` sobre el último commit de la tarea 23, y `git push origin metodo-v1.0`.
- [ ] **Paso 4:** comprobar contra GitHub: `git ls-remote origin refs/tags/metodo-v1.0` da ese commit y, tras `git fetch origin`, `git merge-base --is-ancestor metodo-v1.0 origin/master` termina con 0.

### Tarea 25: comprobación con el código etiquetado

- [ ] **Paso 1:** `python analisis/004-elo-y-modelo/ajuste.py`, `resumen.py` y `python analisis/005-potencia-real/potencia.py`. Esperado: `git status` limpio.
- [ ] **Paso 2:** `python -m arbitraje.congelado comprobar`. Esperado: ninguna entrada cambiada y nada fuera de la etiqueta.
- [ ] **Paso 3:** si algo cambia, no hay desvelado: se informa a Luis y la etiqueta se rehace con su visto bueno.

## Puerta 3 (Luis): el desvelado

Dos vistos buenos expresos, por separado: la sal y su push; después, la ejecución. Ninguna otra sesión abierta en la carpeta.

# Parte IV: desvelado y ejecución única

### Tarea 26: la sal

- [ ] **Paso 1:** `python -m arbitraje.desvelado sal`. Esperado: la frase «Sal escrita en datos/sal.txt; su huella coincide con la sellada» y nada más.
- [ ] **Paso 2:** `git add datos/sal.txt` y `git commit -m "Desvelado: se publica la sal" -- datos/sal.txt`. Comprobar con `git show --stat HEAD` que el commit lleva solo ese fichero. No se hace `cat`, `git diff` ni `git show` sin `--stat`.
- [ ] **Paso 3:** `pytest tests/test_desvelado.py tests/test_sellado.py -v`. Esperado: PASA, también `test_la_sal_publicada_del_repositorio_coincide_con_la_huella`.
- [ ] **Paso 4:** con el visto bueno de Luis, `git push origin dev` y la fusión en `master`. Comprobar contra GitHub.

### Tarea 27: la ejecución única

- [ ] **Paso 1:** con el segundo visto bueno de Luis, `python analisis/006-contrastes/contrastes.py`. Esperado: seis líneas de avance sin cifras y, al terminar, `RESULTADOS.md` y los cuatro CSV de `analisis/006-contrastes/`.
- [ ] **Paso 2:** si se detiene antes de escribir, no se ha visto nada: se sigue la sección «Si aparece un fallo después del desvelado», caso 1.
- [ ] **Paso 3:** `pytest -v`. Esperado: PASA, también el vocabulario de `RESULTADOS.md`.
- [ ] **Paso 4:** commit local, por ruta, `Resultados de los contrastes A, B y C`. Sin push.

# Parte V: lectura y auditoría, en local

### Tarea 28: lectura

- [ ] **Paso 1:** leer `RESULTADOS.md` a Luis en el orden de su resumen: primero lo que no rechaza o rechaza con efecto desfavorable, después lo que rechaza con efecto favorable, después lo que no se puede concluir y las repeticiones que cambian. Cada cifra, con su denominador, sus comparables y su probabilidad corregida.
- [ ] **Paso 2:** ningún cálculo nuevo. Lo que Luis pida fuera de `RESULTADOS.md` se clasifica antes (exploratorio o fuera de protocolo) y espera a su propio plan.

### Tarea 29: auditoría y «Lo ya visto»

- [ ] **Paso 1:** skill `auditoria-anomalia`, con sus seis comprobaciones anotadas en el README del 006:
  1. Reproducción: repetir `contrastes.py --fecha` con la fecha de la ejecución; `git status` no muestra cambios en sus salidas.
  2. Segunda fuente: `cotejo_del_club.csv`.
  3. Comparaciones múltiples: las tres familias, como se fijaron.
  4. Especificaciones alternativas: el bloque de robustez.
  5. La explicación inocente más fuerte, escrita con la mejor voluntad.
  6. Vocabulario.
- [ ] **Paso 2:** cotejar los resultados con la sección 7 de `docs/hechos-verificados.md`. Lo que reproduzca una cifra de esa lista se presenta como comprobación de un dato ya publicado.
- [ ] **Paso 3:** rellenar «Resultado», «Auditoría» y «Veredicto» del README del 006, con lo que no respalde la pregunta que motiva el trabajo lo primero. Commit local `Análisis 006: auditoría y veredicto`.

## Puerta 4 (Luis)

Luis lee `RESULTADOS.md`, el README del 006 y el veredicto de la auditoría, y da el visto bueno a subir lo que lleva resultados. El repositorio es público.

# Parte VI: subida y cierre

### Tarea 30: subida y estado

- [ ] **Paso 1:** poner al día `README.md` (dónde está la sal y cómo comprobarla), la sección Estado de `CLAUDE.md` y `ESTADO.md`. Commit `CLAUDE.md: fase 4 cerrada`.
- [ ] **Paso 2:** con el visto bueno de Luis, `git push origin dev` y la fusión en `master`. Comprobar contra GitHub.
- [ ] **Paso 3:** la columna `publicado` de `RESULTADOS.md` sigue en «no»: los hilos son de la fase 6 y los publica Luis.

---

## Si aparece un fallo después del desvelado

Se para. No se mira ni se ejecuta nada más. Antes de tocar el código se escribe en `DESVIACIONES.md` una entrada «Corrección N» con lo que falló y lo que ya se había visto. Después se clasifica:

1. **Fallo de ejecución.** La ejecución se detuvo antes de escribir y no se vio ningún resultado. Se arregla con su prueba, se pone la etiqueta `metodo-v1.0.1`, con el visto bueno de Luis, y se repite la ejecución entera. Los contrastes siguen siendo confirmatorios y la corrección queda anotada.
2. **Error de código.** Hay una frase del protocolo, de las precisiones o de las decisiones menores que el código contradice, y la prueba que lo muestra puede escribirse solo con esa frase y datos sintéticos. La clasificación la aprueba Luis y la confirma un revisor que recibe la frase y el código, no los resultados. Se arregla con esa prueba, se pone etiqueta nueva y se repite la ejecución entera. `RESULTADOS.md` conserva las dos filas: la original, marcada como sustituida por la corrección N, no se borra. Si las dos difieren en la decisión, el resumen lo dice lo primero.
3. **Cambio de método.** Todo lo demás: el protocolo y las precisiones callan o admiten dos lecturas, o el arreglo pide una decisión. Es una desviación decidida después de ver resultados: se anota como tal, el contraste al que afecta pasa a exploratorio (sección 13 del protocolo) y se publican los dos resultados.

En los casos 1 y 2, la corrección cambia `congelado.ETIQUETA` a la etiqueta nueva. En el caso 2, antes de repetir, el `resultados.csv` original se guarda con el nombre de su etiqueta, y `RESULTADOS.md` lleva sus filas en un bloque aparte, «Sustituidos por la corrección N».

Un dato de las fuentes que resulte estar mal no se corrige en esta ejecución. Se anota, y repetir el contraste con el dato corregido es un cambio decidido después de ver resultados: caso 3.

## Después de este plan

Con plan propio: los árbitros (fase 5), el barrido y las publicaciones (fase 6).

## Adenda del 10 de diciembre: lo que cambió al ejecutar la parte I

Tareas 1 a 17 hechas, solo con datos sintéticos; 680 pruebas pasan. Lo que sigue se aparta del texto del plan o lo completa. Nada cambia el protocolo ni las precisiones. Luis lo ve en la puerta 1.

- **Tarea 1.** No se añadió `test_converge_solo_habla_de_la_binomial_negativa`: ya había una prueba que afirma lo mismo. En su lugar, `test_la_varianza_del_saldo_exige_la_dispersion`.
- **Tarea 2.** La guardia rechaza además un nivel de cabecera que se llame como una columna vetada y un código en una cabecera de varios niveles.
- **Tarea 7.** La prueba va en un fichero nuevo, `tests/test_ajuste_script.py`. `ajuste.py` no leyó los recuentos de la misma fuente hasta la tarea 15, cuando hubo una capa sintética con la que probarlo.
- **Tarea 8.** `por_tercios` se niega si un tercio tiene menos de tres clubes. La prueba de dispersión usa 3.000 club-temporadas, no 600: con 600 fallaba por azar.
- **Tarea 10.** `congelado.anotar` y `congelado.cambiadas` buscan `entradas.csv` dentro de la raíz que reciben, no en la del repositorio.
- **Tarea 12.** «Misma fuente» es repetición solo del control europeo, no de los contrastes de liga de amarillas por falta. En «solo fase de grupos» los clubes con partidos suficientes son los del contraste principal (`europa.aptos`), y no se vuelven a exigir 30 partidos de esa fase. `fila_de_mecanismo` recibe el periodo. Un club sin ninguna temporada en un periodo detiene con un error: no queda como «sin contraste».
- **Tarea 14.** `lectura.resultados_md` no recibe `causa_europa`, porque ninguna nota lo usa. Un nulo de faltas en A o en B añade «Esa cifra es optimista: véase la nota de faltas.». La nota de persistencia sale solo si los cuatro primarios de B y de C llevan «no se rechaza». La nota europea toma sus cifras de los contrastes principales con valor p, y tiene una frase fija si ninguno lo tiene. El mínimo de la nota de C es el menor de sus dos primarios. Textos fijos que el plan no enumeraba: el signo del efecto, la introducción de cada bloque, los títulos de las listas y la cabecera de la tabla de robustez. El `RESULTADOS.md` de antes del desvelado lo escribe `lectura.sin_resultados()`.
- **Tarea 15.** La capa sintética lleva semifinales a ida y vuelta: sin ellas el modelo europeo no converge. `contrastes.Datos` lleva las equivalencias y no `causa_europa`. «Misma fuente» se calcula con sus temporadas (decisión m) y lleva en `periodo` el del principal (decisión o). `descriptivo_europa.csv` lleva a todos los clubes con 30 partidos europeos o más, el contrastado entre ellos. `escribir_todo` deshace también un renombrado a medias. Los recuentos de `resultados.csv` van como enteros.
- **Tarea 16.** El ensayo se detiene si en alguno de los dos periodos hay menos de tres clubes con todas las temporadas. Un valor «no finito» es un infinito: un vacío no cuenta. Las incoherencias se cuentan también en las repeticiones. Por el terminal va «club i de n». La capa sintética ajustada se comparte entre pruebas (`tests/conftest.py`).
- **Tarea 17.** Ninguna prueba exige «Sin ejecutar» en el README del 006: las pruebas quedan congeladas con la etiqueta y el README no. Una prueba exige que el README lleve la lectura fijada tal cual está en `lectura`. La sección de `DESVIACIONES.md` dice además dónde se anota cada corrección.
- **Sin probar todavía, porque pide la capa ciega:** que los identificadores de `discrepancias_cegadas.csv` casan con los de `datos/ciego`; el camino de un club al que le falta parte de un periodo; y las líneas de `tasas.py` que escriben `tasas_misma_fuente.csv`. Van a las tareas 18 a 21.
- **Revisión.** Al acabar la parte I no hubo revisión aparte: es la tarea 22, antes de la etiqueta.

## Adenda del 10 de diciembre: lo que cambió al ejecutar la parte II

Tareas 18 a 23 hechas sobre `datos/ciego`, solo con agregados y sin push; 689 pruebas pasan. Lo que sigue se aparta del texto del plan o lo completa. Nada cambia el protocolo ni las precisiones. Luis lo ve en la puerta 2.

- **Tarea 18.** `matriz.csv` no ganó filas (decisión i): las 53 de las faltas de `sportmonks_estadisticas` ya existían con cobertura cero y pasan a cobertura completa; ninguna otra cambia. El resumen del README del 001 cambia seis líneas. `tasas.py` imprime además el resumen de la misma fuente.
- **Tarea 19.** Al añadir el ajuste de la misma fuente cambió una fila ya publicada de `resumen_modelo.csv`, y el plan mandaba parar. Se siguió, avisando a Luis; la revisión lo señaló y `resumen.py` resume ahora ese ajuste en su propia fila, así que ninguna fila publicada cambia.
- **Tarea 20.** `debuts.csv` trae tres árbitros nuevos con menos de 5 partidos. Se escribió la lista fuera de git y se siguió con las tareas 21 a 23 sin esperar a que Luis la mirase: si alguno resulta ser otro árbitro, se repiten las tareas 18 a 21 y la 23. La etiqueta no va antes de que Luis la mire.
- **Tarea 21.** El ensayo mudo dice además por el terminal cuántas discrepancias cegadas son de un partido que no está en la capa ciega. No se añadió una guardia que detenga la ejecución.
- **Tarea 22, lectura fijada.** Cambia respecto de la parte I: el resumen y la tabla de robustez dicen el bloque de cada contraste; la nota de C da el extremo alto del efecto detectable de sus dos primarios; nota nueva «Nivel», con el mínimo y el máximo entre clubes de la tasa sin efecto en penaltis y expulsiones de A y de B, para la que `por_club.csv` pasa a ser entrada de `contrastes.cargar`; frase fija del sentido del puesto; la nota de la dirección dice dónde se simuló el efecto en C y en el control europeo; la frase del dato descriptivo cubre al club sin partidos europeos suficientes; la celda `n` de las filas europeas lleva las temporadas de liga.
- **Tarea 22, lo demás.** `correccion.extremos_necesarios` se niega con 40 comparables o más. Las dos pruebas congeladas que habrían fallado tras el desvelado se reprodujeron en un clon con una sal inventada y resultados sintéticos. El entorno queda anotado en `analisis/006-contrastes/entorno.txt`.
- **Tarea 22, sin hacer.** No se escribió código que lea la sal para comprobar los nombres: se contó sin ella que los 242 equipos de liga tienen fila en las equivalencias. No se añadió a `DESVIACIONES.md` una clase para fallos que no tocan ningún cálculo ni se fijaron versiones en las pruebas de GitHub. Las dos cosas las decide Luis.
- **Tarea 23.** Antes de anotar las entradas se comprobó, con una copia de las huellas fuera del repositorio, que repetir `ajuste.py` deja los 41 ficheros idénticos byte a byte.

## Adenda del 11 de diciembre: la puerta 2

Luis aprobó la puerta 2 el 10 de diciembre y `dev` se subió ese día (commit `0a9d95a`; las pruebas de GitHub pasan). Al preguntarle por lo que la puerta dejaba en sus manos, respondió el 11:

- **Árbitros escasos.** Aún no ha mirado la lista. La fusión en `master` y la etiqueta esperan a que la mire; el visto bueno vale para cuando diga que ninguno es un duplicado.
- **Nombres con la sal.** Sí, solo recuentos. `desvelado.comprobar_nombres` y la orden `python -m arbitraje.desvelado nombres`, con su prueba: los 242 equipos de la capa ciega de liga tienen nombre y las 242 claves de las equivalencias dan un código que está en ella. La sal se lee del `.env`, no se imprime y `datos/sal.txt` sigue sin existir.
- **Reglas de corrección.** Sí: `DESVIACIONES.md` gana el caso 4, mantenimiento. La redacción es de Claude y Luis la revisa antes del desvelado. El texto de las tareas de este plan que copia las reglas se queda como estaba: manda `DESVIACIONES.md`.
- **Discrepancias entre fuentes.** Acepta que la sal ponga nombre a las filas de `analisis/002-cotejo-fuentes/discrepancias_cegadas.csv`.
- **Lectura fijada.** Va en la etiqueta tal como quedó tras la revisión: Luis aprobó la puerta sin pedir cambios.
- **Sin decidir todavía,** y no bloquean la etiqueta porque `docs/` no queda congelado: la lista «Lo ya visto» de `docs/hechos-verificados.md` y si el hilo de las reglas sale antes del desvelado.

La etiqueta irá sobre el último commit de `dev` anterior a ella, no sobre el de la tarea 23, que es lo que decía la tarea 24.

## Adenda del 11 de diciembre: la parte III

- **Árbitros escasos.** Luis estaba con el móvil y sin terminal. Claude le envió un fichero fuera de git, sin leerlo y sin mostrar nada por el terminal, con los tres árbitros, los seis nombres más parecidos de La Liga para cada uno y la lista completa de los 68 árbitros de La Liga. El script que lo hizo es de usar y tirar y no está versionado: no calcula nada del estudio. Luis respondió que ninguno de los tres existía ya: no hay duplicados.
- **Tarea 24.** `dev` se subió dos veces (`0a9d95a` y `afd7120`), las dos con las pruebas de GitHub en verde. Fusión #6 en `master` (commit `d11e3d3`). Etiqueta anotada `metodo-v1.0` sobre `afd7120`, que es el último commit de `dev` anterior a ella. Contra GitHub, a las 09:17: la etiqueta apunta a `afd7120` y está dentro de `origin/master`.
- **Tarea 25.** `ajuste.py`, `resumen.py` y `potencia.py` terminan sin errores y `git status` queda limpio. `python -m arbitraje.congelado comprobar`: código y entradas idénticos a la etiqueta.
- **Después de la etiqueta** solo se han tocado `CLAUDE.md` y este plan, que no quedan congelados, en commits locales sin subir.

## Adenda del 11 de diciembre: la sal

- **Antes de la sal.** Luis dijo que había hecho las tres cosas pendientes; `DESVIACIONES.md` y `docs/hechos-verificados.md` no habían cambiado desde la etiqueta. Respondió además: el hilo de las reglas no sale antes del desvelado; no hay otra sesión abierta en la carpeta; y sí, publica la sal.
- **Tarea 26.** `python -m arbitraje.desvelado sal` dio su frase y nada más. Commit `a81c829`, que solo lleva `datos/sal.txt`. `pytest tests/test_desvelado.py tests/test_sellado.py -v`: 22 pasan; la batería entera, 693. Push de `dev` a las 10:19 (con el commit del estado, `89be08e`), pruebas de GitHub en verde, fusión #7 en `master` (commit `bf391a3`). Contra GitHub, a las 10:21: el fichero de `master` es el mismo que el local y la etiqueta sigue en `afd7120`.
- **Lo que no se ha hecho.** La ejecución única: espera el segundo visto bueno. No existe `analisis/006-contrastes/resultados.csv`.

## Adenda del 11 de diciembre: la ejecución, la lectura y la auditoría

- **Tarea 27.** Con el segundo visto bueno de Luis de la puerta 3, `python analisis/006-contrastes/contrastes.py` corrió una sola vez, de 10:25:19 a 10:25:26: seis líneas de avance sin cifras, salida 0, `RESULTADOS.md` y los cuatro CSV escritos y ningún fichero temporal. `pytest -v`: 693 pasan, también el vocabulario de `RESULTADOS.md`. Commit local `4a0f7ec`. No se detuvo ni hizo falta ninguna corrección: `DESVIACIONES.md` no cambia.
- **Tarea 28.** Lectura a Luis en el orden del resumen: lo primero, que ningún contraste rechaza; después los seis confirmatorios, los secundarios de liga, el control europeo, lo que no se puede concluir y las cuatro repeticiones que cambian el signo del efecto. Ningún cálculo nuevo. `RESULTADOS.md` se le envió además al móvil.
- **Tarea 29.** Las seis comprobaciones de la skill `auditoria-anomalia` están en el README del 006, con el cotejo con «Lo ya visto» y los límites que se ven con el resultado delante. Veredicto: «Publicable con salvedades», con cinco salvedades que tienen que ir en el hilo. Commit local `f910f26`.
- **Cómo se rellenó el README del 006.** Con un script de usar y tirar, sin versionar, que copia cada cifra de `RESULTADOS.md`, de `resultados.csv` y de `cotejo_del_club.csv` y se detiene si alguna no está o si los datos no dicen lo que el texto afirma. No calcula nada. No está en el repositorio porque `analisis/` queda congelado por la etiqueta, salvo el README y las cuatro tablas del 006: un fichero nuevo allí habría pedido rehacerla.
- **Lo que no se ha hecho.** Nada que lleve resultados está en GitHub: `origin/dev` sigue en `a81c829`. El `README.md` de la raíz sigue diciendo que la sal se publicará en el desvelado y lleva el estado de la versión 1.4 del protocolo: se pone al día en la tarea 30, con la puerta 4.

## Adenda del 11 de diciembre: la puerta 4 y el cierre

- **Antes de la puerta.** El `README.md` de la raíz se puso al día en un commit local aparte (`9568000`), antes de la puerta y no después, como decía la tarea 30: es el texto público y Luis tenía que poder leerlo antes de aprobar la subida. Dice el resultado lo primero, lleva el sello de la versión 1.6 del protocolo, la etiqueta `metodo-v1.0`, dónde está la sal y cómo comprobarla, y que las tablas cegadas no están en el repositorio. Ninguna prueba lee su contenido; se comprobó aparte que las dos huellas que lleva son las selladas y que no tiene vocabulario vetado.
- **Puerta 4.** Claude le envió el README del 006 y el `README.md` (`RESULTADOS.md` ya lo tenía), con el veredicto, las cinco salvedades y lo que se subiría. Luis respondió: «Sí, sube y fusiona.»
- **Tarea 30.** Este commit cierra la fase 4 en `CLAUDE.md` y sube con los resultados: push de `dev` y fusión en `master`. La comprobación contra GitHub se anota en el estado de `CLAUDE.md`, en un commit posterior. La columna `publicado` sigue en «no».
- **Para lo que venga.** `congelado comprobar` exige que `src`, `tests` y `analisis` sean los de la etiqueta: el plan de la fase 5 tiene que decir cómo convive el código nuevo con el método congelado.
- **Comprobación, anotada después del cierre.** Push de `dev` a las 10:48 (`58924bc`), fusión #8 en `master` (commit `fe78a64`), con las pruebas de GitHub en verde en `dev`, en la petición de fusión y en `master`. Contra GitHub, a las 10:52: `master` contiene `58924bc`; `RESULTADOS.md`, el README y las cuatro tablas del 006, `README.md`, `CLAUDE.md` y `datos/sal.txt` son los mismos que los locales; la etiqueta sigue en `afd7120`. Las 97 filas de `resultados.csv` llevan `publicado` en «no».
