# Plan 1: configuración del proyecto y protocolo sellado

> **Para quien lo ejecute con agentes:** SUB-SKILL OBLIGATORIA: superpowers:subagent-driven-development (recomendada) o superpowers:executing-plans, tarea a tarea. Los pasos usan casillas (`- [ ]`) para el seguimiento.

**Objetivo:** dejar el proyecto de Claude configurado, el repositorio público creado y el protocolo v1.0 sellado y anunciado, sin haber mirado ningún resultado.

**Arquitectura:** el repositorio de GitHub es la casa única de método, código y resultados. El proyecto de Claude guarda instrucciones, tres skills y documentos de contexto que apuntan al repositorio. Unas pocas pruebas automáticas vigilan que el protocolo no cambie sin dejar rastro.

**Herramientas:** Python ≥ 3.11, pytest, ruff, scipy, numpy, GitHub Actions. DuckDB, Parquet y statsmodels se declaran como dependencias pero no se usan hasta el plan 2.

**Diseño:** `claude/diseno-proyecto.md`, versión 2, aprobada por Luis el 7 de diciembre de 2026.

**Alcance:** fases 0 y 1 del diseño. Las fases 2 a 6 tendrán cada una su plan, escrito al llegar, porque la prueba de viabilidad de fuentes condiciona todo lo posterior.

## Precisión respecto al diseño

El diseño describe el contraste por placebos con clubes-ventana. Solo una docena de clubes europeos han sido tan dominantes durante 17 temporadas seguidas, y con doce placebos ningún resultado puede bajar de p ≈ 0,15. El protocolo usará como unidad el **club-temporada**: cientos de casos comparables, de los que se extraen conjuntos del mismo tamaño que el periodo contrastado. El puesto entre clubes-ventana se conserva como dato descriptivo.

## Restricciones globales

- Contraste bilateral, α = 0,05.
- Periodos: A, 2001/02–2017/18; B y C, 2018/19–2025/26.
- Solo liga. Fuera copas, competiciones europeas y la temporada en curso.
- Ningún resultado del Barcelona ni de un árbitro se calcula ni se mira antes de la fase 4.
- Las barreras contra robots no se sortean.
- Textos en español. Código bajo MIT, textos bajo CC BY 4.0.
- De las fuentes con condiciones restrictivas se publican scripts y agregados, no el volcado en bruto.
- Vocabulario vetado en todo texto publicable: `favoreció`, `perjudicó`, `robo`, `robaron`, `atraco`, `comprado`, `compraron`, `amaño`, `amañado`, `prueba de corrupción`, `demuestra que`.
- Publicar, etiquetar y empujar al repositorio público exige el visto bueno expreso de Luis en cada ocasión. Los tuits los publica él.

## Focos de revisión

1. **Declaración del autor vacía al sellar.** El protocolo no puede sellarse con el marcador `[[LUIS]]`. Prueba en la tarea 7.
2. **Protocolo modificado tras el sellado sin anotarlo.** La huella de `PROTOCOLO.md` debe coincidir con la última registrada, y cada huella nueva debe tener su entrada en `DESVIACIONES.md`. Prueba en la tarea 8.
3. **Vocabulario vetado en un texto publicable.** Prueba en la tarea 4.
4. **Datos reales colándose en el cálculo de potencia.** El módulo de potencia no lee ficheros. Prueba en la tarea 6.
5. **Skills que remiten a un protocolo que aún no existe.** Cada skill indica que, hasta el sellado, manda el diseño. Comprobación en la tarea 3.

---

### Tarea 1: instrucciones del proyecto

**Ficheros:** crear `claude/instrucciones-proyecto.md` en el proyecto de Claude.

**Produce:** el texto que rige cada conversación del proyecto.

- [ ] **Paso 1: redactar las instrucciones** con estas diez reglas, en este orden:
  1. Al empezar, leer `estado.md` y el `PROTOCOLO.md` del repositorio; hasta que exista, el diseño.
  2. Clasificar cada petición como confirmatoria, exploratoria o fuera de protocolo. Lo que quede fuera se anota en `DESVIACIONES.md` antes de ejecutarse.
  3. Antes de la fase 4, trabajar solo con códigos anónimos.
  4. Todo número sale de código versionado en el repositorio. Nunca de cálculo mental.
  5. Toda cifra lleva denominador, comparables y probabilidad corregida.
  6. Vocabulario vetado y presunción de inocencia, con la lista de las restricciones globales.
  7. Si un resultado contradice la expectativa de Luis, se dice lo primero y sin rodeos.
  8. Antes de publicar, `auditoria-anomalia`. Para el hilo, `hilo-arbitraje` y la skill de estilo de Luis.
  9. No sortear barreras contra robots ni condiciones de uso.
  10. Al cerrar la sesión, actualizar `estado.md`.
- [ ] **Paso 2: Luis pega el texto** en las instrucciones del proyecto.
- [ ] **Paso 3: verificar.** `project_info` devuelve `instructions` no vacío y contiene "códigos anónimos".

### Tarea 2: documentos de contexto

**Ficheros:** crear `claude/estado.md` y `claude/fuentes.md` en el proyecto de Claude.

- [ ] **Paso 1: `estado.md`** con cuatro apartados: fase actual, último trabajo hecho, pendiente de Luis, pendiente de Claude. Valor inicial: fase 0.
- [ ] **Paso 2: `fuentes.md`** con una fila por fuente y estas columnas: fuente, qué da, cobertura comprobada, fecha de la comprobación, acceso, condiciones de uso, pendiente. Filas iniciales: football-data.co.uk, Transfermarkt, volcado abierto de Transfermarkt, Understat, y "árbitro de VAR: sin fuente".
- [ ] **Paso 3: verificar.** `project_info` lista ambos documentos.

### Tarea 3: las tres skills

**Produce:** tres propuestas de skill que Luis guarda desde su tarjeta.

- [ ] **Paso 1: `analisis-arbitral`.** Se usa cuando Luis pide un análisis o una cifra. Pasos: clasificar la petición; comprobar que los datos están en el manifiesto; ejecutar a ciegas; crear `analisis/NNN-titulo/` con pregunta, código, resultado y veredicto; añadir la fila a `RESULTADOS.md`; actualizar `estado.md`.
- [ ] **Paso 2: `auditoria-anomalia`.** Se usa antes de publicar cualquier resultado. Lista de comprobación: reproducir desde los datos en bruto; segunda fuente; corrección por comparaciones múltiples; dos especificaciones alternativas; explicación inocente más fuerte; vocabulario. Apartado propio para árbitros con las cinco reglas de la sección 9 del diseño. Veredicto: publicable, publicable con salvedades o no publicable.
- [ ] **Paso 3: `hilo-arbitraje`.** Se usa para convertir un resultado auditado en hilo. Cada hilo lleva: el dato con denominador, los comparables, la probabilidad corregida, lo que el dato no demuestra, el enlace al commit y, si es confirmatorio, la fila completa de la tabla. Remite a la skill de estilo de Luis para la voz. Guarda el texto en `publicaciones/`.
- [ ] **Paso 4: comprobar** que las tres incluyen la frase "Hasta que exista `PROTOCOLO.md` sellado, manda `diseno-proyecto.md`".
- [ ] **Paso 5: Luis guarda las tres** desde sus tarjetas.

### Tarea 4: repositorio y andamiaje

**Ficheros:**
- Crear: `README.md`, `LICENSE`, `LICENSE-textos`, `PROTOCOLO.md`, `DESVIACIONES.md`, `RESULTADOS.md`, `datos/manifest.csv`, `pyproject.toml`, `.gitignore`, `docs/diseno.md`, `docs/planes/plan-01.md`, `src/arbitraje/__init__.py`, `publicaciones/.gitkeep`, `analisis/.gitkeep`, `.github/workflows/pruebas.yml`
- Prueba: `tests/test_estructura.py`

**Produce:** paquete `arbitraje` instalable; constante `arbitraje.VOCABULARIO_VETADO: tuple[str, ...]`.

- [ ] **Paso 1: Luis crea el repositorio público vacío** en su cuenta, con el nombre que elija, y da acceso de escritura a esta sesión.
- [ ] **Paso 2: escribir la prueba que falla**

```python
REQUERIDOS = ["README.md", "LICENSE", "LICENSE-textos", "PROTOCOLO.md",
              "DESVIACIONES.md", "RESULTADOS.md", "datos/manifest.csv",
              "pyproject.toml", "docs/diseno.md"]
COLUMNAS = ("| id | fecha | tipo | hipótesis | medida | periodo | n | efecto "
            "| IC 95 % | p | p corregida | puesto entre placebos | veredicto "
            "| commit | publicado |")
CABECERA = "fuente,url,fichero,fecha_descarga_utc,sha256,bytes,licencia,notas"

def test_ficheros_requeridos():
    for f in REQUERIDOS:
        assert (RAIZ / f).is_file(), f

def test_columnas_resultados():
    assert COLUMNAS in (RAIZ / "RESULTADOS.md").read_text()

def test_cabecera_manifiesto():
    assert (RAIZ / "datos/manifest.csv").read_text().splitlines()[0] == CABECERA

def test_sin_vocabulario_vetado():
    textos = [RAIZ / "RESULTADOS.md", *RAIZ.glob("publicaciones/*.md")]
    for t in textos:
        cuerpo = t.read_text().lower()
        for palabra in VOCABULARIO_VETADO:
            assert palabra not in cuerpo, (t.name, palabra)
```

- [ ] **Paso 3: ejecutar** `pytest tests/test_estructura.py -v`. Esperado: FALLA por ficheros inexistentes.
- [ ] **Paso 4: crear el andamiaje.** `.gitignore` excluye `datos/raw/` y `.env`. `PROTOCOLO.md` contiene solo el título y "Borrador sin sellar". `docs/diseno.md` es copia del diseño v2. El flujo de GitHub Actions ejecuta `ruff check` y `pytest` en cada push.
- [ ] **Paso 5: ejecutar** `pytest -v`. Esperado: PASA.
- [ ] **Paso 6: commit y, con el visto bueno de Luis, push.**

### Tarea 5: hechos de partida verificados

**Ficheros:** crear `docs/hechos-verificados.md`.

**Produce:** las fechas y cifras que el protocolo cita, cada una con su fuente.

- [ ] **Paso 1: verificar con al menos dos fuentes independientes** y anotar URL y fecha de consulta:
  - primer y último pago documentado del FC Barcelona a sociedades de Enríquez Negreira;
  - fechas de su cargo en el CTA;
  - estado procesal de la causa;
  - temporada de entrada del VAR en cada una de las cinco ligas;
  - número de equipos por liga y temporada desde 2000/01.
- [ ] **Paso 2: tasas base agregadas.** Penaltis y expulsiones por partido, por liga y temporada, tomadas de totales de liga ya publicados. Ningún dato por equipo.
- [ ] **Paso 3: lista de lo ya visto.** Entre diez y quince cifras sobre arbitraje y Barcelona o Real Madrid que hayan circulado en prensa, con enlace. Se listan, no se evalúan.
- [ ] **Paso 4: comprobar** que ninguna fila queda sin URL.
- [ ] **Paso 5: commit.**

### Tarea 6: potencia simulada

**Ficheros:**
- Crear: `src/arbitraje/potencia.py`, `analisis/000-potencia-simulada/README.md`
- Prueba: `tests/test_potencia.py`

**Consume:** las tasas base de la tarea 5, como números escritos a mano en el README.

**Produce:**
- `efecto_minimo_detectable(tasa_base: float, n_partidos: int, alfa: float = 0.05, potencia: float = 0.80) -> float`, que devuelve la razón de tasas mayor que 1 detectable con un contraste bilateral de Poisson frente a una tasa conocida.
- `potencia_simulada(tasa_base: float, n_partidos: int, razon: float, alfa: float = 0.05, n_sim: int = 10000, semilla: int = 0) -> float`.

- [ ] **Paso 1: escribir las pruebas que fallan**

```python
def test_razon_mayor_que_uno():
    assert efecto_minimo_detectable(0.14, 646) > 1

def test_mas_partidos_detecta_efectos_menores():
    assert efecto_minimo_detectable(0.14, 646) < efecto_minimo_detectable(0.14, 20)

def test_coincide_con_la_simulacion():
    r = efecto_minimo_detectable(0.14, 646)
    assert abs(potencia_simulada(0.14, 646, r, n_sim=4000, semilla=1) - 0.80) <= 0.03

def test_no_lee_ficheros():
    fuente = inspect.getsource(arbitraje.potencia)
    for prohibido in ("open(", "read_", "duckdb", "datos/"):
        assert prohibido not in fuente
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_potencia.py -v`. Esperado: FALLA por módulo inexistente.
- [ ] **Paso 3: implementar** ambas funciones con `scipy.stats.poisson` y `numpy.random.default_rng`.
- [ ] **Paso 4: ejecutar** `pytest tests/test_potencia.py -v`. Esperado: PASA.
- [ ] **Paso 5: tabla de potencia en el README.** Filas: 646 partidos (hipótesis A), 304 (hipótesis B), 40 y 20 (un árbitro con un equipo). Columnas: las tasas base mínima, mediana y máxima de la tarea 5.
- [ ] **Paso 6: commit.**

### Tarea 7: protocolo v1.0

**Ficheros:**
- Modificar: `PROTOCOLO.md`
- Prueba: `tests/test_protocolo.py`

**Consume:** `docs/hechos-verificados.md` y la tabla de potencia.

- [ ] **Paso 1: escribir las pruebas que fallan**

```python
SECCIONES = ["1. Declaración del autor", "2. Hechos de partida", "3. Hipótesis",
             "4. Datos y fuentes", "5. Medidas", "6. Modelo de lo esperable",
             "7. Comparables y placebos", "8. Barrido ciego", "9. Árbitros",
             "10. Análisis a ciegas", "11. Reglas de publicación",
             "12. Lo ya visto", "13. Desviaciones y versiones"]

def test_secciones():
    texto = (RAIZ / "PROTOCOLO.md").read_text()
    for s in SECCIONES:
        assert f"## {s}" in texto, s

def test_sin_pendientes():
    texto = (RAIZ / "PROTOCOLO.md").read_text()
    for marca in ("[[LUIS]]", "TBD", "por decidir", "por precisar", "Borrador sin sellar"):
        assert marca not in texto, marca
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_protocolo.py -v`. Esperado: FALLA.
- [ ] **Paso 3: redactar el protocolo** con estos valores fijados:

| Parámetro | Valor |
|---|---|
| Contrastes primarios | 6: saldo de penaltis y saldo de expulsiones, en A, B y C |
| Corrección entre primarios | Holm |
| Penalti | Señalado, se convierta o no |
| Expulsión | Roja directa o doble amarilla a un jugador sobre el campo |
| Modelo de conteo | Binomial negativa con enlace logarítmico; Poisson si no hay sobredispersión |
| Elo | Base 1500, K = 20, ventaja local 60, arranque en 1993/94 |
| Elo de un ascendido | Media de los tres últimos de su liga la temporada anterior |
| Dominio | Elo medio del club en la temporada menos Elo medio de su liga |
| Club-temporada comparable | Dominio ≥ 70 % del dominio medio del club contrastado en su periodo |
| Placebos | 10.000 extracciones de conjuntos de club-temporadas comparables del tamaño del periodo |
| Árbitro veterano | Debut en Primera anterior al 1 de julio de 2018 |
| Temporadas sin público | 2019/20 y 2020/21 incluidas; análisis de sensibilidad sin ellas |
| Barrido | Ventanas de 1, 3 y 5 temporadas; Benjamini-Hochberg con q = 0,05 |
| Árbitro destacable | Mínimo 15 partidos con el equipo; Benjamini-Hochberg sobre todos los pares; mismo signo en las dos mitades de su carrera |
| Ciego | Códigos derivados con una sal secreta; la huella de la sal se publica al sellar |

- [ ] **Paso 4: Luis escribe la sección 1,** con su expectativa y su declaración de simpatías, en lugar del marcador `[[LUIS]]`.
- [ ] **Paso 5: ejecutar** `pytest tests/test_protocolo.py -v`. Esperado: PASA.
- [ ] **Paso 6: commit.**

### Tarea 8: sellado e hilo de las reglas

**Ficheros:**
- Crear: `PROTOCOLO.sha256`, `publicaciones/000-las-reglas.md`
- Modificar: `README.md`
- Prueba: `tests/test_sellado.py`

- [ ] **Paso 1: escribir la prueba que falla**

```python
def test_huella_vigente():
    huellas = (RAIZ / "PROTOCOLO.sha256").read_text().split()
    actual = hashlib.sha256((RAIZ / "PROTOCOLO.md").read_bytes()).hexdigest()
    assert actual == huellas[-1]

def test_cada_cambio_tiene_su_desviacion():
    huellas = (RAIZ / "PROTOCOLO.sha256").read_text().split()
    entradas = (RAIZ / "DESVIACIONES.md").read_text().count("\n## Desviación")
    assert entradas == len(huellas) - 1
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_sellado.py -v`. Esperado: FALLA por fichero inexistente.
- [ ] **Paso 3: Luis lee el protocolo completo y lo aprueba.**
- [ ] **Paso 4: sellar.** Escribir la huella en `PROTOCOLO.sha256`, copiarla en el `README.md`, crear la etiqueta anotada `protocolo-v1.0`.
- [ ] **Paso 5: ejecutar** `pytest -v`. Esperado: PASA todo.
- [ ] **Paso 6: con el visto bueno de Luis, push de commits y etiqueta.**
- [ ] **Paso 7: borrador del hilo** con `hilo-arbitraje` y la skill de estilo de Luis: qué se va a contrastar, qué lo desmentiría, la expectativa declarada, el enlace a la etiqueta y la huella.
- [ ] **Paso 8: Luis publica el hilo** y su URL se anota en `publicaciones/000-las-reglas.md`.
- [ ] **Paso 9: actualizar `estado.md`** a fase 2.

---

## Lo que necesito de Luis, por orden

1. Pegar las instrucciones en el proyecto (tarea 1).
2. Guardar las tres skills (tarea 3).
3. Crear el repositorio, elegir su nombre y dar acceso (tarea 4).
4. Escribir su declaración (tarea 7).
5. Aprobar el protocolo, autorizar el push y publicar el hilo (tarea 8).

---

## Enmiendas durante la ejecución

**7 de diciembre de 2026, tarea 4.** Acordado con Luis:

- Se añaden `CLAUDE.md` en la raíz y las tres skills en `.claude/skills/`, para que las reglas viajen con el repositorio al trabajar con Claude Code. El repositorio es la versión que manda.
- El andamiaje se crea primero en local, en `~/HD/Proyectos/Code/datos-arbitraje`. El paso 1 de la tarea 4, crear el repositorio remoto, queda pendiente de Luis, igual que `git init` y el primer commit.
- La frase puente de las skills pasa a ser "Hasta que exista `PROTOCOLO.md` sellado, manda `docs/diseno.md` (en el proyecto de Claude, `diseno-proyecto.md`)", y una prueba la vigila.

**8 de diciembre de 2026, tarea 7.** Cambios respecto a la tabla de parámetros de este plan, hechos al redactar el protocolo:

- **Comparables.** La regla "dominio ≥ 70 % del club contrastado" se sustituye por una banda de ±0,5 desviaciones típicas alrededor de su dominio, ensanchable hasta reunir 100 club-temporadas. La regla del 70 % no servía para el barrido, donde hay clubes con dominio negativo, y usar dos reglas distintas habría sido una elección más que justificar.
- **Salvaguarda de dependencia.** Se añade la correlación intraclase dentro de cada club: si supera 0,2, la conclusión se toma del puesto entre clubes y no del valor p por club-temporadas.
- **Hipótesis C.** El valor p sale de permutar las etiquetas de veterano y nuevo dentro de cada temporada. La comparación con otros clubes queda como dato descriptivo.
- **Añadidos:** semilla 2026, intervalo de confianza por remuestreo, calibración del barrido con 1.000 simulaciones, cláusula de enmienda de datos y tabla de lectura de resultados.
- **Ramas.** El protocolo se sella en `master`; el trabajo diario va en `dev`.

**8 de diciembre de 2026, sección 1 del protocolo.** Luis decidió no hacer explícitas sus simpatías ni sus vínculos. La sección 1 contiene solo su expectativa, qué la desmentiría y el compromiso de publicar los seis contrastes. El paso 4 de la tarea 7 queda cumplido con ese texto, pendiente de que Luis lo apruebe.

**8 de diciembre de 2026, sección 9 del protocolo.** Decisión de Luis: el mínimo para analizar una pareja de árbitro y equipo baja de 15 a 10 partidos, y el análisis de árbitros incorpora las amarillas por falta donde existan las faltas por partido. La tabla de potencia añade los casos de 15 y 10 partidos.
