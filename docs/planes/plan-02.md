# Plan 2: viabilidad de fuentes e ingesta a ciegas

> **Para quien lo ejecute con agentes:** SUB-SKILL OBLIGATORIA: superpowers:subagent-driven-development o superpowers:executing-plans, tarea a tarea. Los pasos usan casillas (`- [ ]`) para el seguimiento.

**Estado:** aprobado por Luis el 8 de diciembre de 2026, con los umbrales, la regla de elección y el reparto de entornos tal como figuran aquí.

**Objetivo:** saber con qué fuentes legítimas se puede medir cada cosa, liga a liga y temporada a temporada, y dejar ingeridos y cegados los datos que no dependen de esa respuesta.

**Arquitectura:** tres capas de datos. `datos/raw/` guarda cada descarga tal cual, anotada en el manifiesto. `datos/intermedio/` guarda las tablas normalizadas con nombres. `datos/ciego/` guarda las mismas tablas con códigos, y es lo único que leerá el análisis. Ninguna de las tres se sube a git; del ciego se suben las huellas. Las fuentes se autorizan una a una en `datos/fuentes.csv` y el código se niega a descargar de una fuente sin veredicto.

**Herramientas:** Python ≥ 3.11, pandas, pyarrow, DuckDB, pytest, ruff. La descarga usa `urllib` de la biblioteca estándar. Ninguna dependencia nueva.

**Especificación:** `PROTOCOLO.md` v1.0 (secciones 4, 5 y 10), `CLAUDE.md` y `docs/diseno.md`.

**Clasificación:** trabajo preparatorio previsto en la sección 4 del protocolo. No calcula ningún contraste ni ninguna cifra por equipo o por árbitro.

**Alcance:** la fase 2, en dos partes. La parte I (tareas 1 a 8) está detallada y termina en una puerta: el informe de viabilidad y la decisión de Luis. La parte II (tareas 9 a 12) fija ya sus contratos y criterios, pero los pasos del adaptador de la fuente elegida se escriben en una adenda (`plan-02b.md`) después de la puerta, porque dependen de qué fuente salga.

## Restricciones globales

- A ciegas: ninguna tabla, gráfico, salida de terminal ni mensaje con cifras agregadas por equipo o por árbitro con nombre. Los agregados de esta fase son por liga, temporada y fuente.
- La capa con nombres solo se mira partido a partido, para resolver una equivalencia de nombres o una discrepancia entre fuentes.
- Solo se lee un fichero en bruto si figura en `datos/manifest.csv` y su huella coincide.
- Solo se descarga de una fuente cuyo veredicto en `datos/fuentes.csv` sea `permitido`, `permitido con condiciones` o `permiso concedido`.
- Ante una barrera contra robots (verificación humana, 403, 429, página de desafío) la descarga se detiene y se anota. No se reintenta, no se cambia de agente, de red ni de cabeceras.
- Agente declarado en cada petición: `datos-arbitraje/0.1 (+https://github.com/luissancho/datos-arbitraje)`.
- Pausa mínima entre peticiones al mismo servidor: 5 segundos; 10 en fuentes que sirven páginas.
- Los criterios de viabilidad de la tarea 7 se fijan en este plan, antes de ver ningún dato, y no se retocan después.
- La sal no se imprime, no se registra y no sale del `.env` del Mac de Luis. Las pruebas usan la sal `sal-de-prueba`.
- Una clave canónica de equipo o de árbitro no se renombra nunca; solo se añaden alias.
- Identificadores de código en español sin tildes. Textos y mensajes de commit en español.
- Primero la prueba que falla, después el código.
- La sesión remota no escribe en `.claude/` ni en `.github/workflows/`.
- Commits locales en `dev` al cerrar cada tarea. `git push`, etiquetas y publicaciones, solo con el visto bueno expreso de Luis cada vez.

## Dónde se ejecuta cada cosa (propuesta, a confirmar por Luis)

| Qué | Dónde | Por qué |
|---|---|---|
| Desarrollo y pruebas con datos sintéticos | Entorno de Claude y GitHub Actions | No necesitan datos reales ni la sal |
| Descargas, ingesta y cegado con datos reales | Mac de Luis, en `~/HD/Proyectos/Code/datos-arbitraje` | Allí están la sal y `datos/raw/`; BDFutbol solo responde desde allí |

Requiere un Python ≥ 3.11 en el Mac. Propuesta: `brew install uv`, y en la carpeta del repositorio `uv venv --python 3.12 && uv pip install -e ".[dev]"`. Lo instala Luis o lo autoriza.

## Focos de revisión

1. **Una página de barrera o de error llega con estado 200 en lugar del fichero.** No se guarda, no se anota en el manifiesto y no se reintenta. Prueba en la tarea 2.
2. **Un dato ausente se lee como cero** (casilla de rojas vacía, árbitro vacío). Ausente es ausente: el partido queda fuera de esa medida y se cuenta. Prueba en la tarea 6.
3. **Un nombre de equipo sin equivalencia, o parecido a otro.** La ingesta se detiene; nunca crea un equipo nuevo ni adivina por parecido. Prueba en la tarea 4.
4. **La sal falta o no es la sellada.** El cegado se niega a escribir. Ninguna tabla cegada puede salir de la sal de prueba. Prueba en la tarea 5.
5. **Un CSV antiguo con filas irregulares, fechas de dos cifras u otra codificación.** No se pierde ningún partido en silencio y el calendario de cada liga y temporada cuadra. Prueba en la tarea 6.

---

# Parte I: hasta la puerta de viabilidad

### Tarea 1: registro de fuentes y manifiesto

**Ficheros:**
- Crear: `datos/fuentes.csv`, `docs/fuentes.md`, `src/arbitraje/manifiesto.py`
- Modificar: `.gitignore` (añadir `datos/intermedio/` y `datos/ciego/*.parquet`), `tests/test_estructura.py` (añadir `datos/fuentes.csv` y `docs/fuentes.md` a `REQUERIDOS`); además, en `tests/test_estructura.py`, la búsqueda de vocabulario vetado pasa a ser por palabra completa
- Prueba: `tests/test_manifiesto.py`

**Produce:**
- `RAIZ`, `MANIFIESTO`, `FUENTES`: `Path`
- `VEREDICTOS_QUE_PERMITEN = ("permitido", "permitido con condiciones", "permiso concedido")`
- `huella(ruta: Path) -> str`
- `fuente_autorizada(fuente: str, fuentes: Path = FUENTES) -> bool`
- `registrar(ruta: Path, *, fuente: str, url: str, licencia: str, notas: str = "", manifiesto: Path = MANIFIESTO, fuentes: Path = FUENTES, raiz: Path = RAIZ) -> dict[str, str]`
- `ruta_verificada(fichero: str, manifiesto: Path = MANIFIESTO, raiz: Path = RAIZ) -> Path`
- Excepciones `FuenteNoAutorizada`, `NoRegistrado`, `HuellaDistinta`

`datos/fuentes.csv` tiene la cabecera `fuente,sitio,condiciones_url,fecha_lectura,robots,origen,veredicto,nota`. `origen` vale `propio`, `licenciado` o `volcado de terceros`. `veredicto` vale uno de los tres que permiten, `pendiente` o `no permitido`. Arranca con una fila por candidata de la tarea 3, todas en `pendiente`.

`docs/fuentes.md` es el catálogo que cita la sección 4 del protocolo. Hoy vive solo en el proyecto de Claude; se copia al repositorio para que sea público.

- [ ] **Paso 1: escribir las pruebas que fallan**

```python
def test_registra_y_es_idempotente(tmp_path):
    # dos llamadas con el mismo fichero y contenido b"hola\n"
    assert len(filas) == 1
    assert filas[0]["sha256"] == hashlib.sha256(b"hola\n").hexdigest()
    assert filas[0]["bytes"] == "5"
    assert filas[0]["fichero"] == "datos/raw/prueba/a.csv"   # relativo a la raíz

def test_cambio_de_contenido_anade_fila(tmp_path):
    assert len(filas) == 2
    assert filas[1]["notas"].startswith("sustituye a ")

def test_fuente_sin_veredicto_no_registra(tmp_path):
    with pytest.raises(FuenteNoAutorizada): ...          # veredicto "pendiente"
    assert manifiesto.read_text().splitlines() == [CABECERA]

def test_fichero_alterado_no_se_lee(tmp_path):
    with pytest.raises(HuellaDistinta): ruta_verificada(...)

def test_fichero_sin_registrar_no_se_lee(tmp_path):
    with pytest.raises(NoRegistrado): ruta_verificada(...)

def test_toda_fuente_del_manifiesto_esta_autorizada():
    for fila in csv.DictReader(MANIFIESTO.open(encoding="utf-8")):
        assert fuente_autorizada(fila["fuente"]), fila["fuente"]
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_manifiesto.py -v`. Esperado: FALLA por módulo inexistente.
- [ ] **Paso 3: implementar** `manifiesto.py`. El manifiesto solo crece: nunca se reescribe ni se borra una fila. La fecha va en UTC con formato ISO 8601.
- [ ] **Paso 4: crear** `datos/fuentes.csv`, `docs/fuentes.md` y los cambios de `.gitignore` y `test_estructura.py`.
- [ ] **Paso 4 bis: corregir la búsqueda de vocabulario vetado.** Hoy compara subcadenas, así que "tamaño" contiene `amaño` y "robots" contiene `robo`: el primer hilo que diga "tamaño del efecto" rompería la prueba. Extraer `contiene_vetado(texto: str) -> list[str]` a `src/arbitraje/__init__.py`, con límites de palabra, y usarla en `test_sin_vocabulario_vetado`.

```python
def test_vetado_por_palabra_completa():
    assert contiene_vetado("el tamaño del efecto y el fichero robots.txt") == []
    assert contiene_vetado("Fue un ROBO.") == ["robo"]
    assert contiene_vetado("esto demuestra que hubo amaño") == ["amaño", "demuestra que"]
```

- [ ] **Paso 5: ejecutar** `pytest -v && ruff check .`. Esperado: PASA.
- [ ] **Paso 6: commit** `Añade el registro de fuentes y el manifiesto de descargas`.

### Tarea 2: descarga educada

**Ficheros:**
- Crear: `src/arbitraje/descarga.py`
- Prueba: `tests/test_descarga.py`

**Consume:** `registrar` y `fuente_autorizada` de la tarea 1.

**Produce:**
- `AGENTE`, `PAUSA_MINIMA_S = 5.0`
- `parece_barrera(estado: int, cabeceras: Mapping[str, str], cuerpo: bytes) -> bool`
- `permitido_por_robots(url: str, robots_txt: str, agente: str = AGENTE) -> bool`
- `descargar(url: str, destino: Path, *, fuente: str, licencia: str, tipo: Literal["csv", "json", "html", "binario"], notas: str = "", pausa: float = PAUSA_MINIMA_S, abrir=urllib.request.urlopen, dormir=time.sleep) -> dict[str, str]`
- Excepciones `BarreraDetectada`, `NoPermitidoPorRobots`, `ContenidoInesperado`

Una barrera es cualquiera de: estado 403, 429 o 503; cabecera `cf-mitigated`; o cuerpo HTML con alguna de las marcas `Just a moment`, `cf-chl`, `captcha`, `verify you are human`, `Access denied`. Un HTML sin esas marcas cuando se esperaba `csv`, `json` o `binario` es `ContenidoInesperado`.

- [ ] **Paso 1: escribir las pruebas que fallan,** con un `abrir` falso que cuenta sus llamadas

```python
def test_barrera_con_estado_200_no_guarda_nada(tmp_path):
    # cuerpo b"<html><title>Just a moment...</title></html>", tipo="csv"
    with pytest.raises(BarreraDetectada): ...
    assert not destino.exists()
    assert manifiesto.read_text().splitlines() == [CABECERA]

@pytest.mark.parametrize("estado", [403, 429, 503])
def test_barrera_no_se_reintenta(tmp_path, estado):
    with pytest.raises(BarreraDetectada): ...
    assert llamadas_al_fichero == 1

def test_html_inesperado(tmp_path):
    with pytest.raises(ContenidoInesperado): ...      # "<html>404</html>" con tipo="csv"
    assert not destino.exists()

def test_robots_prohibe_y_no_se_pide(tmp_path):
    # robots.txt: "User-agent: *\nDisallow: /datos/"
    with pytest.raises(NoPermitidoPorRobots): ...
    assert llamadas_al_fichero == 0

def test_fuente_pendiente_no_se_pide(tmp_path):
    with pytest.raises(FuenteNoAutorizada): ...
    assert llamadas_totales == 0

def test_descarga_correcta_queda_en_el_manifiesto(tmp_path):
    assert destino.read_bytes() == b"Div,Date\nSP1,01/01/01\n"
    assert fila["url"] == URL and fila["fuente"] == "prueba"

def test_pausa_entre_peticiones_al_mismo_servidor(tmp_path):
    assert sum(pausas) >= PAUSA_MINIMA_S               # dos descargas seguidas
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_descarga.py -v`. Esperado: FALLA.
- [ ] **Paso 3: implementar** `descarga.py`. Un intento por URL. El fichero se escribe en un temporal y solo se mueve a `destino` cuando ha pasado todas las comprobaciones. El `robots.txt` de cada servidor se pide una vez por ejecución.
- [ ] **Paso 4: ejecutar** `pytest -v && ruff check .`. Esperado: PASA.
- [ ] **Paso 5: commit** `Añade la descarga con respeto a robots.txt y detección de barreras`.

### Tarea 3: viabilidad legal de las candidatas

Lo primero que se ejecuta con el exterior, y no descarga ningún dato de partidos: solo se leen condiciones de uso, `robots.txt` y documentación.

**Ficheros:**
- Modificar: `datos/fuentes.csv`, `docs/fuentes.md`
- Crear: `docs/permisos/solicitud-<fuente>.md`, uno por fuente que exija permiso
- Prueba: `tests/test_fuentes.py`

**Candidatas.** La lista se fija aquí para no ir de compras después. Si aparece otra, se añade con fecha y motivo.

| N.º | Fuente | Para qué | Origen |
|---|---|---|---|
| 1 | football-data.co.uk | Resultados, faltas, tarjetas, tiros; árbitro en la Premier | propio |
| 2 | Volcado `dcaribou/transfermarkt-datasets` | Árbitro, tarjetas y goles de penalti por partido | volcado de terceros |
| 3 | worldfootball.net | Fichas de partido; declara detalle completo de España desde 1928 | propio |
| 4 | BDFutbol, desde el Mac | Fichas de La Liga con árbitro y penaltis | propio |
| 5 | API-Football | Árbitro y eventos por partido, de pago | licenciado |
| 6 | Sportmonks | Lo mismo, con histórico como complemento de pago | licenciado |
| 7 | FBref | Árbitro y penaltis por partido en las estadísticas básicas | propio |
| 8 | Understat | xG desde 2014/15 | propio |
| 9 | Conjuntos abiertos de Kaggle con eventos (European Soccer Database y similares) | Segunda fuente para un tramo de años | volcado de terceros |
| 10 | Webs oficiales de las cinco ligas y designaciones de la RFEF | Árbitro de campo y de VAR | propio |
| 11 | Transfermarkt directo | Penaltis uno a uno y árbitros | propio; solo con permiso expreso |

- [ ] **Paso 1: escribir la prueba que falla**

```python
VEREDICTOS = {"permitido", "permitido con condiciones", "permiso concedido",
              "pendiente", "no permitido"}
ORIGENES = {"propio", "licenciado", "volcado de terceros"}

def test_fuentes_bien_formadas():
    for f in filas:
        assert f["veredicto"] in VEREDICTOS and f["origen"] in ORIGENES, f["fuente"]
        if f["veredicto"] != "pendiente":
            assert f["condiciones_url"].startswith("https://"), f["fuente"]
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["fecha_lectura"]), f["fuente"]
            assert f["robots"] in {"permite", "prohíbe", "sin robots.txt"}, f["fuente"]

def test_las_once_candidatas_tienen_veredicto():
    assert len(filas) >= 11
    assert all(f["veredicto"] != "pendiente" for f in filas)
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_fuentes.py -v`. Esperado: FALLA, todas en `pendiente`.
- [ ] **Paso 3: por cada candidata,** leer sus condiciones de uso y su `robots.txt` y anotar en `datos/fuentes.csv`: la URL de las condiciones, la fecha, qué dice `robots.txt` de las rutas que harían falta, y el veredicto. En `docs/fuentes.md`, la cláusula que decide, resumida con enlace. Si las condiciones callan sobre el uso automatizado o lo prohíben, el veredicto es `no permitido` y la vía es pedir permiso.
- [ ] **Paso 4: para las fuentes de pago,** anotar precio, temporadas que declaran cubrir y si la licencia permite publicar agregados. No se crea ninguna cuenta: eso lo decide y lo hace Luis.
- [ ] **Paso 5: redactar las solicitudes de permiso** para las fuentes `no permitido` que cubran penaltis o árbitro: quién es el autor, qué es el proyecto, qué datos se piden, a qué ritmo, y que solo se publicarán agregados. Las envía Luis desde su correo, si quiere. Cada respuesta se archiva en `docs/permisos/` y, si concede, el veredicto pasa a `permiso concedido`.
- [ ] **Paso 6: ejecutar** `pytest -v`. Esperado: PASA.
- [ ] **Paso 7: commit** `Anota las condiciones de uso de las once fuentes candidatas`.

### Tarea 4: esquema común e identidad de equipos

**Ficheros:**
- Crear: `src/arbitraje/esquema.py`, `src/arbitraje/equipos.py`, `datos/equivalencias/equipos.csv` (solo la cabecera `clave,liga,fuente,nombre`)
- Pruebas: `tests/test_esquema.py`, `tests/test_equipos.py`, `tests/datos/equivalencias.csv` (equipos inventados)

**Produce, en `esquema.py`:**
- `LIGAS = {"ES1": "La Liga", "EN1": "Premier League", "DE1": "Bundesliga", "IT1": "Serie A", "FR1": "Ligue 1"}`
- `MEDIDAS = ("penaltis_favor", "expulsiones", "amarillas", "faltas", "tiros", "tiros_puerta")`. Todas son del equipo: penaltis señalados a su favor, expulsiones propias, faltas cometidas.
- `ESTADOS = ("jugado", "suspendido", "despachos")`
- `TEMPORADA_MIN_ELO = 1993`, `TEMPORADA_MIN = 2000`, `TEMPORADA_MAX = 2025`. Una temporada es el año en que empieza: 2005 es la 2005/06.
- `COLUMNAS_PARTIDOS = ("id_partido", "liga", "temporada", "fecha", "local", "visitante", "goles_local", "goles_visitante", "estado", "arbitro", "fuente")`
- `COLUMNAS_RECUENTOS = ("id_partido", "equipo", "medida", "valor", "fuente")`. Formato largo. Un dato ausente no tiene fila; un cero es una fila con valor 0.
- `id_partido(liga: str, temporada: int, local: str, visitante: str) -> str`
- `equipos_esperados(liga: str, temporada: int) -> int | None`, con los valores de la sección 5 de `docs/hechos-verificados.md`; `None` antes de 2000.
- `TEMPORADAS_INCOMPLETAS = {("FR1", 2019)}`
- `validar_partidos(df) -> None`, `validar_recuentos(df) -> None`, que lanzan `EsquemaInvalido`
- `comprobar_calendario(partidos) -> pd.DataFrame` con columnas `liga, temporada, equipos, partidos, esperados, completo`

El identificador de partido no lleva fecha: en una liga a doble vuelta cada pareja juega una vez en cada campo, y así dos fuentes que discrepen en la fecha siguen casando.

**Produce, en `equipos.py`:**
- `cargar_equivalencias(ruta: Path = EQUIVALENCIAS) -> pd.DataFrame`
- `clave_de(nombre: str, fuente: str, liga: str, tabla: pd.DataFrame) -> str`
- `pendientes(nombres: Iterable[str], fuente: str, liga: str, tabla: pd.DataFrame) -> list[str]`
- Excepciones `EquipoDesconocido`, `EquivalenciasInvalidas`

- [ ] **Paso 1: escribir las pruebas que fallan**

```python
def test_id_partido():
    assert id_partido("ES1", 2005, "ES-alfa", "ES-beta") == "ES1-2005-ES-alfa-ES-beta"

def test_equipos_esperados():
    assert equipos_esperados("IT1", 2003) == 18 and equipos_esperados("IT1", 2004) == 20
    assert equipos_esperados("FR1", 2001) == 18 and equipos_esperados("FR1", 2002) == 20
    assert equipos_esperados("FR1", 2023) == 18 and equipos_esperados("DE1", 2010) == 18
    assert equipos_esperados("ES1", 1995) is None

def test_partido_repetido_falla():        # misma pareja y campo dos veces en la temporada
    with pytest.raises(EsquemaInvalido): validar_partidos(df)

def test_medida_desconocida_falla():
    with pytest.raises(EsquemaInvalido): validar_recuentos(df)      # medida "corners"

def test_valor_nulo_falla():
    with pytest.raises(EsquemaInvalido): validar_recuentos(df)      # la ausencia va sin fila

def test_calendario_completo_e_incompleto():
    assert bool(cal.loc[0, "completo"]) is True       # 4 equipos, 12 partidos
    assert bool(cal.loc[1, "completo"]) is False      # 4 equipos, 11 partidos

def test_nombre_conocido():
    assert clave_de("Alfa", "football_data", "ES1", TABLA) == "ES-alfa"

def test_alias_lleva_a_la_misma_clave():
    assert clave_de("Alfa CF", "otra", "ES1", TABLA) == "ES-alfa"

def test_nombre_desconocido_detiene():
    with pytest.raises(EquipoDesconocido): clave_de("Gamma", "football_data", "ES1", TABLA)

def test_no_adivina_por_parecido():
    with pytest.raises(EquipoDesconocido): clave_de("Alfa B", "football_data", "ES1", TABLA)
    with pytest.raises(EquipoDesconocido): clave_de("alfa", "football_data", "ES1", TABLA)

def test_tabla_ambigua_no_carga(tmp_path):            # (fuente, liga, nombre) con dos claves
    with pytest.raises(EquivalenciasInvalidas): cargar_equivalencias(ruta)
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_esquema.py tests/test_equipos.py -v`. Esperado: FALLA.
- [ ] **Paso 3: implementar** los dos módulos. `clave_de` solo quita espacios al principio y al final; cualquier otra diferencia es un nombre distinto.
- [ ] **Paso 4: ejecutar** `pytest -v && ruff check .`. Esperado: PASA.
- [ ] **Paso 5: commit** `Añade el esquema común y la tabla de equivalencias de equipos`.

### Tarea 5: módulo de ciego

**Ficheros:**
- Crear: `src/arbitraje/ciego.py`, `datos/ciego/HUELLAS.csv` (cabecera `fichero,sha256,filas,fecha_utc`)
- Prueba: `tests/test_ciego.py`

**Consume:** las columnas de `esquema.py`.

**Produce:**
- `codigo(clave: str, tipo: Literal["equipo", "arbitro", "partido"], sal: str) -> str`
- `cargar_sal(entorno: Mapping[str, str] = os.environ, fichero_env: Path | None = RAIZ / ".env", huella_publicada: Path = RAIZ / "datos" / "sal.sha256") -> str`
- `cegar(partidos: pd.DataFrame, recuentos: pd.DataFrame, sal: str) -> tuple[pd.DataFrame, pd.DataFrame]`
- `python -m arbitraje.ciego [--origen DIR]`: lee `partidos.parquet` y `recuentos.parquet` de `DIR` (por defecto `datos/intermedio/consolidado/`), escribe `datos/ciego/partidos.parquet` y `recuentos.parquet` y añade sus huellas a `HUELLAS.csv`. Mientras no exista `datos/equivalencias/arbitros.csv`, deja `arbitro` vacío en la salida
- Excepciones `SalInvalida`, `ColisionDeCodigos`

**Derivación del código,** que queda publicada para que cualquiera la repita tras el desvelado: los diez primeros caracteres hexadecimales de HMAC-SHA256 con la sal como clave y `"{tipo}:{clave}"` como mensaje, ambos en UTF-8, con el prefijo `E-`, `A-` o `P-`. La huella de la sal es el SHA-256 de la cadena en UTF-8 sin espacios ni saltos alrededor, como dice el README.

Se ciegan `local`, `visitante`, `equipo`, `arbitro` e `id_partido`. Liga, temporada, fecha y goles se conservan: el modelo los necesita, y el protocolo ya admite que un club puede reconocerse por sus cifras.

- [ ] **Paso 1: escribir las pruebas que fallan**

```python
SAL = "sal-de-prueba"

def test_codigo_determinista_y_con_formato():
    c = codigo("ES-alfa", "equipo", SAL)
    assert c == codigo("ES-alfa", "equipo", SAL)
    assert re.fullmatch(r"E-[0-9a-f]{10}", c)

def test_el_tipo_y_la_sal_cambian_el_codigo():
    assert codigo("x", "equipo", SAL)[2:] != codigo("x", "arbitro", SAL)[2:]
    assert codigo("x", "equipo", SAL) != codigo("x", "equipo", "otra")

def test_cegar_no_deja_ningun_nombre():
    texto = pc.to_csv() + rc.to_csv()
    for nombre in ("ES-alfa", "ES-beta", "Árbitro Uno"):
        assert nombre not in texto

def test_cegar_conserva_la_estructura():
    assert len(pc) == len(partidos) and len(rc) == len(recuentos)
    assert set(rc["id_partido"]) <= set(pc["id_partido"])
    assert pc["local"].nunique() == partidos["local"].nunique()
    assert list(pc.columns) == list(COLUMNAS_PARTIDOS)

def test_sal_ausente(tmp_path):
    with pytest.raises(SalInvalida): cargar_sal({}, None, huella)

def test_sal_distinta_de_la_sellada(tmp_path):
    with pytest.raises(SalInvalida): cargar_sal({"ARBITRAJE_SAL": "otra"}, None, huella)

def test_sal_correcta_con_salto_de_linea(tmp_path):
    assert cargar_sal({"ARBITRAJE_SAL": SAL + "\n"}, None, huella) == SAL

def test_el_error_no_contiene_la_sal(tmp_path):
    with pytest.raises(SalInvalida) as e: cargar_sal({"ARBITRAJE_SAL": "secreto-123"}, None, huella)
    assert "secreto-123" not in str(e.value)

def test_la_sal_de_prueba_no_es_la_sellada():
    sellada = (RAIZ / "datos" / "sal.sha256").read_text(encoding="utf-8").strip()
    assert hashlib.sha256(SAL.encode()).hexdigest() != sellada

def test_cli_sin_sal_no_escribe(tmp_path, monkeypatch):
    assert main([...]) != 0
    assert list(salida.glob("*.parquet")) == []
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_ciego.py -v`. Esperado: FALLA.
- [ ] **Paso 3: implementar** `ciego.py`. `cegar` lanza `ColisionDeCodigos` si dos claves distintas dan el mismo código.
- [ ] **Paso 4: ejecutar** `pytest -v && ruff check .`. Esperado: PASA.
- [ ] **Paso 5: commit** `Añade el módulo de ciego: códigos derivados de la sal sellada`.

### Tarea 6: ingesta de football-data.co.uk

Solo si la tarea 3 le dio un veredicto que permite.

**Ficheros:**
- Crear: `src/arbitraje/fuentes/__init__.py`, `src/arbitraje/fuentes/football_data.py`
- Modificar: `datos/equivalencias/equipos.csv`, `datos/manifest.csv`, `datos/ciego/HUELLAS.csv`, `docs/hechos-verificados.md` (sección 5)
- Pruebas: `tests/test_football_data.py`, ficheros sintéticos en `tests/datos/football_data/`

**Consume:** `descargar` (tarea 2), `clave_de`, `id_partido`, `validar_*`, `comprobar_calendario` (tarea 4), `python -m arbitraje.ciego` (tarea 5).

**Produce:**
- `DIVISIONES = {"ES1": "SP1", "EN1": "E0", "DE1": "D1", "IT1": "I1", "FR1": "F1"}`
- `url(liga: str, temporada: int) -> str`
- `leer(ruta: Path, liga: str, temporada: int, tabla: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]`, que devuelve partidos y recuentos en el esquema común. Es el contrato de todo adaptador de fuente.
- `python -m arbitraje.fuentes.football_data descargar|ingerir`
- Excepciones `FilaIncompleta`, `FechaFueraDeTemporada`

Correspondencia de columnas: `FTHG`/`FTAG` a goles; `HS`/`AS` a `tiros`; `HST`/`AST` a `tiros_puerta`; `HF`/`AF` a `faltas`; `HY`/`AY` a `amarillas`; `HR`/`AR` a `expulsiones`; `Referee` a `arbitro`. Temporadas 1993 a 2025: 165 ficheros, a `datos/raw/football-data/{división}_{aabb}.csv`. También se descarga y se anota su `notes.txt`.

El árbitro se guarda en la capa con nombres y todavía no pasa al ciego: hace falta antes la tabla de equivalencias de árbitros, que llega en la tarea 9.

- [ ] **Paso 1: escribir las pruebas que fallan**

```python
def test_url():
    assert url("ES1", 2005) == "https://www.football-data.co.uk/mmz4281/0506/SP1.csv"
    assert url("EN1", 1999).endswith("/9900/E0.csv")
    assert url("DE1", 2025).endswith("/2526/D1.csv")

def test_fechas_de_dos_y_cuatro_cifras():
    assert list(p["fecha"]) == [date(1993, 8, 14), date(1994, 5, 9)]     # "14/08/93", "09/05/1994"

def test_fecha_fuera_de_temporada_falla():
    with pytest.raises(FechaFueraDeTemporada): leer(...)                  # "14/08/97" en la 1993

def test_vacio_no_es_cero():
    # partido 1: HR="" y AR="0"; partido 2: HR="1" y AR="0"
    exp = r[r["medida"] == "expulsiones"]
    assert len(exp) == 3
    assert sorted(exp["valor"]) == [0, 0, 1]

def test_arbitro_vacio_es_nulo():
    assert p["arbitro"].isna().all()

def test_fila_irregular_no_pierde_el_partido():
    assert len(p) == 4          # una fila con comas de más y una línea en blanco

def test_codificacion_antigua():
    assert p.loc[0, "arbitro"] == "A Muñoz"          # fichero en cp1252

def test_partido_sin_goles_falla():
    with pytest.raises(FilaIncompleta): leer(...)

def test_equipo_desconocido_detiene():
    with pytest.raises(EquipoDesconocido): leer(...)

def test_salida_cumple_el_esquema():
    validar_partidos(p); validar_recuentos(r)
    assert set(p["fuente"]) == {"football_data"}
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_football_data.py -v`. Esperado: FALLA.
- [ ] **Paso 3: implementar** el adaptador. Se lee con el módulo `csv` por nombre de columna, nunca descartando líneas defectuosas. Codificación: UTF-8 y, si falla, cp1252. Años de dos cifras: de 93 a 99 son del siglo XX.
- [ ] **Paso 4: ejecutar** `pytest -v && ruff check .`. Esperado: PASA. Commit `Añade el adaptador de football-data.co.uk`.
- [ ] **Paso 5: descargar,** en el Mac: `python -m arbitraje.fuentes.football_data descargar`. Esperado: 166 filas nuevas en el manifiesto o, ante una barrera, parada inmediata y nota en `docs/fuentes.md`.
- [ ] **Paso 6: rellenar** `datos/equivalencias/equipos.csv` a partir de la lista de nombres distintos por liga. Se revisan los nombres, sin ninguna cifra al lado.
- [ ] **Paso 7: ingerir** con `python -m arbitraje.fuentes.football_data ingerir`. Escribe `datos/intermedio/football_data/` y muestra solo la tabla de `comprobar_calendario`. Toda liga y temporada sale completa o está en `TEMPORADAS_INCOMPLETAS`; cualquier otra falta se investiga partido a partido y se anota en `docs/fuentes.md`.
- [ ] **Paso 8: actualizar** la sección 5 de `docs/hechos-verificados.md`: el número de equipos de Bundesliga, Premier y La Liga desde 2000/01 queda comprobado con los datos o corregido.
- [ ] **Paso 9: cegar** con `python -m arbitraje.ciego --origen datos/intermedio/football_data`. Esperado: dos ficheros en `datos/ciego/` y dos filas en `HUELLAS.csv`.
- [ ] **Paso 10: commit** `Ingiere y ciega football-data.co.uk: resultados desde 1993/94`.

### Tarea 7: viabilidad de cobertura

Se mide qué da cada fuente autorizada, por liga y temporada. Los criterios quedan fijados aquí.

**Ficheros:**
- Crear: `src/arbitraje/viabilidad.py`, `analisis/001-viabilidad-fuentes/matriz.py`, `analisis/001-viabilidad-fuentes/matriz.csv`
- Prueba: `tests/test_viabilidad.py`

**Criterios.**

| Criterio | Valor |
|---|---|
| Cobertura mínima de una medida en una liga y temporada | 98 % de los partidos jugados, con el dato de los dos equipos |
| Penaltis: la fuente registra los fallados | Goles de penalti entre el 65 % y el 90 % de los señalados, por liga y bloque de cinco temporadas. Un 100 % indica que solo anota los marcados |
| Árbitro | Nombre no vacío en el 98 % de los partidos |
| Fuentes por páginas: tamaño de la prueba | Los dos primeros partidos de cada liga en las temporadas 2000, 2001, 2005, 2010, 2017, 2018 y 2025: 70 páginas como máximo, con 10 segundos de pausa |
| Fuentes de pago | Se usa lo que declare su documentación y su plan gratuito. Sin cuenta nueva sin el visto bueno de Luis |

**Regla de elección,** también fijada ahora:

1. Para cada medida, la fuente principal es la apta que cubre más ligas y temporadas entre 2000 y 2025. A igualdad, la de origen `propio` o `licenciado` antes que un volcado de terceros.
2. Se prefiere una sola fuente principal por medida para las cinco ligas. Si ninguna las cubre, se combinan por liga y se dice.
3. Cuando dos fuentes discrepen en un partido, vale la principal. Solo se corrige con un tercer documento primario, y la corrección se anota en `datos/correcciones.csv`.
4. Una liga y temporada entra en el análisis de una medida solo si la cobertura llega al 98 %.

**Produce:**
- `COBERTURA_MINIMA = 0.98`, `CONVERSION_PENALTIS = (0.65, 0.90)`, `MUESTRA_TEMPORADAS = (2000, 2001, 2005, 2010, 2017, 2018, 2025)`
- `cobertura(partidos: pd.DataFrame, recuentos: pd.DataFrame, medida: str) -> pd.DataFrame` con columnas `liga, temporada, partidos_jugados, partidos_con_dato, cobertura, apta`
- `es_apta(con_dato: int, jugados: int) -> bool`
- `conversion_plausible(goles: int, senalados: int) -> bool`
- `matriz.csv` con cabecera `fuente,medida,liga,temporada,partidos_jugados,partidos_con_dato,cobertura,apta`. Las medidas de la matriz son las de `MEDIDAS` más `penaltis_fallados`, `arbitro`, `arbitro_var` y `xg`.

- [ ] **Paso 1: escribir las pruebas que fallan**

```python
def test_cobertura_exige_el_dato_de_los_dos_equipos():
    assert int(c.loc[0, "partidos_con_dato"]) == 1      # 2 partidos; en uno falta un equipo

def test_umbral():
    assert es_apta(373, 380) is True
    assert es_apta(372, 380) is False
    assert es_apta(0, 0) is False

def test_conversion():
    assert conversion_plausible(75, 100) is True
    assert conversion_plausible(100, 100) is False
    assert conversion_plausible(0, 0) is False

def test_matriz_sin_equipos_ni_arbitros():
    assert cabecera == "fuente,medida,liga,temporada,partidos_jugados,partidos_con_dato,cobertura,apta"

def test_toda_fuente_de_la_matriz_esta_autorizada():
    for f in {fila["fuente"] for fila in matriz}:
        assert fuente_autorizada(f), f

def test_tablas_publicadas_sin_nombres():
    nombres = {n.lower() for n in equivalencias["nombre"]} | {c.lower() for c in equivalencias["clave"]}
    for ruta in [*RAIZ.glob("analisis/00[1-9]*/*.csv"), *RAIZ.glob("datos/ciego/*.csv")]:
        texto = ruta.read_text(encoding="utf-8").lower()
        assert not any(n in texto for n in nombres), ruta.name
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_viabilidad.py -v`. Esperado: FALLA.
- [ ] **Paso 3: implementar** `viabilidad.py` y `matriz.py`. Commit `Añade los criterios de viabilidad y la matriz de cobertura`.
- [ ] **Paso 4: football-data.** Ejecutar `matriz.py` sobre `datos/intermedio/football_data/`. Sale la cobertura real de faltas, tarjetas, rojas, tiros y árbitro por liga y temporada.
- [ ] **Paso 5: volcado abierto,** si la tarea 3 lo autorizó. Descargar solo las tablas de partidos y de eventos, anotarlas en el manifiesto y medir con DuckDB, agrupando por competición y temporada: primera temporada disponible, partidos con árbitro, expulsiones, goles de penalti y si existen los penaltis fallados.
- [ ] **Paso 6: fuentes por páginas autorizadas.** La muestra de 70 páginas, con `descargar`. Se anota qué campos trae la ficha: árbitro, expulsiones con su tipo, penaltis marcados y fallados. Ante una barrera, se para y se anota.
- [ ] **Paso 7: fuentes de pago.** Cobertura declarada por liga y temporada, y qué tipos de evento distinguen.
- [ ] **Paso 8: árbitro de VAR.** Buscar una fuente pública de designaciones de La Liga desde 2018/19 y anotar el resultado, aunque sea "sin fuente".
- [ ] **Paso 9: ejecutar** `pytest -v`. Esperado: PASA. Commit `Mide la cobertura de las fuentes autorizadas`.

### Tarea 8: informe de viabilidad y decisión de Luis

**Ficheros:**
- Crear: `analisis/001-viabilidad-fuentes/README.md`, `analisis/001-viabilidad-fuentes/resumen.py`
- Modificar: `docs/fuentes.md`, `CLAUDE.md` (sección Estado), `estado.md` del proyecto de Claude
- Prueba: `tests/test_viabilidad.py`

**Consume:** `matriz.csv` y `datos/fuentes.csv`.

- [ ] **Paso 1: escribir la prueba que falla**

```python
def test_el_resumen_del_readme_es_el_del_script():
    generado = subprocess.run([sys.executable, "analisis/001-viabilidad-fuentes/resumen.py"],
                              capture_output=True, text=True, check=True, cwd=RAIZ).stdout
    assert generado.strip() in (RAIZ / "analisis/001-viabilidad-fuentes/README.md").read_text(encoding="utf-8")
```

- [ ] **Paso 2: escribir `resumen.py`,** que imprime en Markdown, por medida y liga, la primera y la última temporada apta de cada fuente y la fuente principal que sale de la regla de elección.
- [ ] **Paso 3: redactar el README** con las secciones de la skill `analisis-arbitral`: pregunta, clasificación, datos, método, resultado y veredicto. El veredicto dice, sin adornos:
  - qué fuente principal sale para cada medida;
  - qué tramos de las hipótesis A, B y C quedan sin datos, si alguno;
  - si el análisis de árbitros y el del árbitro de VAR tienen fuente;
  - si hace falta una enmienda de datos y qué recortaría;
  - qué depende de un permiso pendiente o de pagar una API.
- [ ] **Paso 4: ejecutar** `pytest -v && ruff check .`. Esperado: PASA. Commit `Informe de viabilidad de fuentes`.
- [ ] **Paso 5: PUERTA. Luis decide:** las fuentes principales; si acepta un volcado de terceros; si paga una API; si envía solicitudes de permiso y espera respuesta; y el recorte de alcance, si lo hay.
- [ ] **Paso 6: escribir** `docs/planes/plan-02b.md` con los pasos de la tarea 9 para la fuente decidida, y actualizar el estado.

---

# Parte II: después de la puerta

Contratos y criterios, fijados ya. Los pasos de la tarea 9 se escriben en la adenda.

### Tarea 9: adaptadores de penaltis, expulsiones y árbitro

- Un módulo por fuente en `src/arbitraje/fuentes/`, con el mismo contrato que `football_data.leer`.
- `penaltis_favor` cuenta el penalti señalado, se convierta o no. `expulsiones` cuenta la roja directa y la doble amarilla a un jugador sobre el campo. Si la fuente no distingue expulsados del banquillo, se dice en `docs/fuentes.md`.
- Tabla `datos/equivalencias/arbitros.csv`, con las mismas reglas que la de equipos: clave que no se renombra, alias, y parada ante un nombre sin equivalencia. A partir de aquí el árbitro entra en el ciego.
- `python -m arbitraje.consolidar` reúne las fuentes en `datos/intermedio/consolidado/` aplicando la regla de elección de la tarea 7: para cada medida, liga y temporada, la fuente principal.
- El adaptador de Understat, si su veredicto lo permite, añade la medida `xg` desde 2014/15.
- "Veterano" se deriva de los propios datos: primer partido del árbitro en La Liga anterior al 1 de julio de 2018. Exige árbitro por partido en La Liga desde bastante antes de 2018; el informe de la tarea 8 dice desde cuándo lo hay.

### Tarea 10: cotejo entre fuentes

**Ficheros:** crear `src/arbitraje/cotejo.py`, `tests/test_cotejo.py`, `analisis/002-cotejo-fuentes/`.

**Produce:**
- `cotejar(a: pd.DataFrame, b: pd.DataFrame, partidos: pd.DataFrame, medida: str) -> pd.DataFrame` con columnas `liga, temporada, comunes, solo_a, solo_b, iguales, concordancia`. Nunca por equipo.
- `discrepancias(a, b, medida) -> pd.DataFrame` con `id_partido, equipo, valor_a, valor_b`, que se publica solo en su versión cegada.

```python
def test_concordancia():
    assert int(c.loc[0, "comunes"]) == 4 and int(c.loc[0, "iguales"]) == 3
    assert c.loc[0, "concordancia"] == 0.75

def test_solo_en_una_fuente_no_cuenta_como_discrepancia():
    # mismos datos: 4 comunes, uno de ellos distinto, y un quinto que solo está en a
    assert int(c.loc[0, "solo_a"]) == 1
    assert len(discrepancias(a, b, "expulsiones")) == 1

def test_sin_columnas_de_equipo():
    assert "equipo" not in c.columns
```

Se coteja cada medida principal entre la fuente principal y toda otra fuente que la dé. El protocolo obliga a publicar las discrepancias: van a `analisis/002-cotejo-fuentes/`, por liga y temporada. Una concordancia inferior al 97 % en una liga y temporada se investiga antes de seguir y se informa. De paso se aclara qué cuenta football-data como roja y como amarilla cuando hay doble amarilla.

**Cotejo hecho el 10 de diciembre de 2026;** el resultado y las tres decisiones que deja abiertas están en `analisis/002-cotejo-fuentes/README.md`. `cotejar` da además `suma_a` y `suma_b`, la suma de los recuentos comunes en cada fuente, porque en un suceso raro la concordancia sola no dice qué fuente cuenta más. El adaptador de Sportmonks da `goles_penalti` como medida de cotejo y ya no cuenta las tarjetas a entrenadores.

### Tarea 11: enmienda de datos, si hace falta

Solo si el informe muestra que una medida no puede obtenerse para parte del periodo o de las ligas.

**Hecha el 10 de diciembre de 2026 de otra forma:** en lugar de recortar, la Desviación 4 (protocolo v1.4) cambia la fuente donde la principal falla el cotejo. Luis aprobó la propuesta a las 12:17; está en el documento `protocolo-v1.4-propuesta.md` del proyecto.

- Entrada `## Desviación 1 — AAAA-MM-DD` en `DESVIACIONES.md`: qué se recorta, por qué, y que se decidió antes de ver resultados.
- Cambio en la sección 4 de `PROTOCOLO.md`, línea nueva en `PROTOCOLO.sha256` y huella nueva en el README. Solo recorta alcance: no toca medidas, modelo ni contrastes.
- `pytest tests/test_sellado.py -v` pasa. Luis lee y aprueba la enmienda antes del commit, y el push espera su visto bueno.

### Tarea 12: tasas base y cierre de la fase

- `analisis/003-tasas-base/`: penaltis y expulsiones por partido, por liga y temporada, desde la capa ciega. Solo agregados de liga. Sustituye a los rangos publicados que usó el análisis 000; la tabla de potencia se rehace en la fase 3.
- Partidos excluidos por suspensión, por resolución en los despachos o por falta de dato: cuántos, por liga y temporada.
- Segunda fuente para las filas "(una fuente)" de `docs/hechos-verificados.md`, que sigue pendiente.
- `python -m arbitraje.ciego` final y `HUELLAS.csv` al día.
- Estado actualizado en `CLAUDE.md` y en `estado.md`: fase 3.

**Hecha el 10 de diciembre de 2026,** salvo la segunda fuente de los hechos verificados, que sigue pendiente. La tarea 11 se hizo ese mismo día como Desviación 4 (protocolo v1.4): la fase 2 queda cerrada.

---

## Lo que necesito de Luis, por orden

1. Aprobar o corregir este plan, en especial tres cosas: los umbrales de la tarea 7, la regla de elección y que los datos reales vivan y se procesen en su Mac.
2. Instalar `uv` y Python 3.12 en el Mac, o autorizarlo.
3. Tras la tarea 3: decidir si envía las solicitudes de permiso.
4. En la puerta de la tarea 8: fuentes principales, volcado de terceros sí o no, API de pago sí o no, y recorte de alcance.
5. El visto bueno para cada push.
