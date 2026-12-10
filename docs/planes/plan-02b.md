# Plan 2b: adaptadores de penaltis, expulsiones y árbitro

> **Para quien lo ejecute:** se ejecuta en la propia sesión, tarea a tarea, con la skill superpowers:executing-plans. Los pasos llevan casilla (`- [ ]`).

**Objetivo:** llevar al esquema común las fuentes que Luis confirmó en la puerta de la tarea 8, enlazadas con los equipos y árbitros que ya tienen clave, y dejarlas cegadas.

**Arquitectura:** cada fuente tiene su módulo en `src/arbitraje/fuentes/`, con el contrato de `football_data.leer`: de un fichero en bruto anotado salen dos tablas, `partidos` y `recuentos`. Los nombres de cada fuente se casan con las claves existentes por los resultados de los partidos, nunca por parecido del nombre. `arbitraje.consolidar` reúne las fuentes aplicando la regla de elección, y `arbitraje.ciego` cifra el resultado.

**Herramientas:** Python 3.11, pandas, pytest, ruff. Sin dependencias nuevas.

**Especificación:** `PROTOCOLO.md` v1.2 (secciones 4, 5, 10 y 14), `docs/planes/plan-02.md` (parte II: tareas 9 a 12) y `analisis/001-viabilidad-fuentes/README.md`.

## Restricciones globales

- Fuentes principales: penaltis, Sportmonks; expulsiones, amarillas, faltas y tiros, football-data.co.uk; árbitro de campo, football-data.co.uk en la Premier, Sportmonks en Bundesliga, Serie A y Ligue 1, y el volcado de Transfermarkt en La Liga, completado con Sportmonks.
- `penaltis_favor` cuenta el penalti señalado, se convierta o no: goles de penalti más penaltis fallados del equipo. Las tandas de penaltis no cuentan.
- `expulsiones` cuenta la roja directa y la doble amarilla a un jugador sobre el campo.
- Un dato ausente no lleva fila; un cero es una fila con valor 0.
- Una liga y temporada entra en una medida solo si el 98 % de sus partidos jugados trae el dato de los dos equipos.
- Un nombre de equipo o de árbitro sin equivalencia detiene la ingesta. Una clave no se renombra nunca.
- En Sportmonks cuentan como jugados los estados 5, 7 y 8; el 17 es un partido resuelto en los despachos.
- Los partidos completados a mano entran desde `datos/correcciones.csv`.
- Nada de nombres en lo que se publica: `analisis/`, `datos/ciego/` y la salida de las órdenes solo llevan agregados por liga y temporada o códigos. Las órdenes que proponen equivalencias imprimen nombres, sin ninguna medida.
- Cada descarga, al manifiesto. La clave de Sportmonks, solo en la cabecera.

## Qué mirar en la revisión

- Un partido que Sportmonks fecha en un día distinto que football-data.co.uk, por la hora UTC: no debe quedar sin casar ni casarse con otro.
- Dos partidos del mismo día con el mismo marcador: no deben dar un voto equivocado al casar nombres.
- Un club que cambia de nombre en la fuente entre temporadas: dos nombres, una clave.
- Un evento de penalti de una tanda, o atribuido a un equipo que no juega el partido: no debe sumar.
- Un partido sin eventos que no está en `datos/correcciones.csv`: no debe producir filas con cero.

---

### Tarea 9a: casar los equipos de Sportmonks con las claves existentes

**Ficheros:**
- Modificar: `src/arbitraje/equipos.py`, `src/arbitraje/fuentes/sportmonks.py`, `datos/equivalencias/equipos.csv`
- Pruebas: `tests/test_equipos.py`, `tests/test_sportmonks.py`

**Produce:**
- `sportmonks.partidos_de(equipos_json: dict) -> pd.DataFrame` con columnas `id_fuente, fecha, local, visitante, id_local, id_visitante, goles_local, goles_visitante, estado_fuente`. `fecha` es un `date`; `local` y `visitante`, los nombres de la fuente.
- `equipos.casar_por_resultados(de_la_fuente: pd.DataFrame, de_referencia: pd.DataFrame) -> pd.DataFrame` con columnas `nombre, clave, votos, partidos`. `de_referencia` trae `fecha, local, visitante, goles_local, goles_visitante` con claves. Un partido de la fuente vota si en la referencia hay exactamente un partido con su marcador en su fecha o en un día de diferencia. `partidos` es cuántos jugó ese nombre; `votos`, cuántos votaron por esa clave.
- `equipos.UMBRAL_VOTOS = 0.9` y `equipos.VOTOS_MINIMOS = 10`: una equivalencia se propone sola si su clave reúne al menos el 90 % de los votos del nombre, con 10 votos o más. Si dos nombres acabaran en la misma clave en una misma temporada, la ingesta de la tarea 9b lo detecta como partido repetido.
- Orden `python -m arbitraje.fuentes.sportmonks nombres`: imprime las filas propuestas para `equipos.csv` y, aparte, los nombres que no llegan al umbral.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_casar_por_resultados():
    # A juega 12 partidos como "Alfa FC" y la referencia lo llama "XX-alfa"
    assert fila_alfa == ("Alfa FC", "XX-alfa", 12, 12)

def test_un_marcador_repetido_el_mismo_dia_no_vota():
    assert votos == 0

def test_un_dia_de_diferencia_vale():
    assert votos == 1
```

- [ ] **Paso 2: ejecutar** `pytest tests/test_equipos.py tests/test_sportmonks.py -v`. Esperado: FALLA por funciones inexistentes.
- [ ] **Paso 3: implementar** las dos funciones y la orden.
- [ ] **Paso 4: ejecutar** las pruebas y `ruff check .`. Esperado: PASA.
- [ ] **Paso 5: en el Mac,** `python -m arbitraje.fuentes.sportmonks nombres`. Añadir a `equipos.csv` las filas propuestas. Los nombres que no lleguen al umbral se deciden con Luis y se anotan en `docs/fuentes.md`.
- [ ] **Paso 6: commit.**

### Tarea 9b: adaptador de Sportmonks para las cinco ligas

**Ficheros:**
- Modificar: `src/arbitraje/fuentes/sportmonks.py`
- Prueba: `tests/test_sportmonks.py`

**Consume:** `partidos_de`, las equivalencias de la tarea 9a, `correcciones.cargar`.

**Produce:**
- `sportmonks.leer(eventos_json, equipos_json, liga, temporada, tabla, correcciones=()) -> tuple[pd.DataFrame, pd.DataFrame]`, en el esquema común. `estado` es `jugado` o `despachos`. Los aplazados y cancelados no llevan fila.
- Medidas: `penaltis_favor`, `expulsiones` y `amarillas`, con fuente `sportmonks`. Un partido jugado con eventos lleva las tres para los dos equipos, también los ceros. Uno sin eventos lleva `penaltis_favor` solo si está en las correcciones, y nada más.
- `expulsiones` no cuenta los eventos con `on_bench` ni las tarjetas con `rescinded`.
- `arbitro`: el nombre del árbitro de campo (tipo 6), o `None`.
- Orden `ingerir`: escribe `datos/intermedio/sportmonks/` y comprueba el calendario.

- [ ] **Paso 1: pruebas que fallan,** una por cada regla de arriba.
- [ ] **Paso 2 a 4:** fallo, implementación, paso.
- [ ] **Paso 5: en el Mac,** `ingerir`, y `matriz.py` para ver la cobertura medida ya partido a partido. Commit.

### Tarea 9c: adaptador del volcado de Transfermarkt

Mismo contrato. Da `arbitro`, `expulsiones` y los goles de penalti, que sirven solo para el cotejo. Sus equipos se casan con `casar_por_resultados`.

**Hecha el 9 de diciembre de 2026.** Lo que fijó:

- `transfermarkt_datasets.partidos_de(games, competicion, temporada)`, `leer(games, events, competicion, liga, temporada, tabla)` y `votos(games, competicion, referencia)`; órdenes `nombres` e `ingerir`.
- El nombre de un club en la tabla de equivalencias es su identificador en el volcado con el prefijo `tm-`. El nombre que trae el volcado no se usa.
- Medidas: `expulsiones`, `amarillas` y `goles_penalti`. Esta última está en `esquema.MEDIDAS_DE_COTEJO`: vale en los recuentos y no es una medida del protocolo. No da `penaltis_favor`, porque no anota los fallados.
- Un partido sin ningún evento lleva su fila y ningún recuento. Una tarjeta sin clasificar, un evento de un club que no juega el partido, un emparejamiento repetido o un partido sin marcador detienen la lectura.
- **Para la tarea 10:** el adaptador de Sportmonks tiene que dar también `goles_penalti` (eventos de tipo 16) para cotejar partido a partido con el volcado.

### Tarea 9d: tabla de árbitros

`datos/equivalencias/arbitros.csv`, con las columnas de la de equipos y las mismas reglas. Los nombres de dos fuentes se casan por los partidos que dirigieron: mismo partido, mismo árbitro. A partir de aquí el árbitro entra en el ciego.

**Empezada el 9 de diciembre de 2026.** Hecho: `arbitros.casar_por_partidos`, `arbitros.situaciones` y la orden `python -m arbitraje.arbitros medir`, que escribe `analisis/001-viabilidad-fuentes/arbitros_entre_fuentes.csv` (recuentos de nombres por liga y par de fuentes, sin nombres).

Lo que enseñó la medición:

- **El volcado de Transfermarkt es la fuente con los nombres más limpios.** Todos sus nombres casan con alguno de Sportmonks, y los de Sportmonks casan con los suyos sin repartirse, salvo cinco. Al revés no: en La Liga, diez nombres del volcado reparten sus partidos entre varios de Sportmonks, que escribe a un mismo árbitro de más de una forma.
- **football-data.co.uk escribe a los árbitros de la Premier de muchas formas:** 164 nombres frente a los 49 del volcado. De ellos, 97 no coinciden en ningún partido con Sportmonks, porque son anteriores a 2009/10, y no hay otra fuente con la que casarlos.
- **Muchos nombres casan sin llegar a diez partidos en común** («escasos» en la tabla): árbitros con pocos partidos.

**Decisión de Luis, 9 de diciembre de 2026, 14:23:** el análisis de árbitros de la Premier League empieza en 2009/10. Recorta el alcance de la sección 9 del protocolo: hay que anotarlo como Desviación 3 antes de ejecutar ningún análisis de árbitros. En el código es `arbitros.INICIO_ARBITRO`.

Cómo se construye la tabla (`arbitros.proponer`, orden `python -m arbitraje.arbitros proponer`):

- Las fuentes se recorren en este orden: volcado de Transfermarkt, Sportmonks, football-data.co.uk. La primera da una clave a cada nombre suyo, sacada del nombre (`clave_nueva`). Cada una de las siguientes se casa con las claves de las anteriores por los partidos que comparten.
- **Seguro:** la clave reúne el 90 % de los votos del nombre, con 10 o más.
- **Escaso y unánime:** menos de 10 votos, todos para la misma clave, y en los partidos de esa clave la fuente no usa ningún nombre que no sea ya suyo. Es la propuesta de Claude para la decisión 1; **Luis no la ha confirmado todavía.**
- **Nombre nuevo:** ningún partido en común con las fuentes anteriores. Recibe clave propia si no está ya usada.
- **Por decidir a mano:** los repartidos, los escasos que no son unánimes y los nombres nuevos cuya clave ya existe.
- Una fuente que no es la principal de la liga y no comparte ningún partido con otra no entra: football-data.co.uk en La Liga, la Bundesliga y la Ligue 1.

**Hecha el 9 de diciembre de 2026.** Luis aceptó a las 14:36 la regla de los escasos y decidió a las 15:47 los 20 nombres dudosos. `datos/equivalencias/arbitros.csv` tiene 824 filas; 21 vienen de `datos/equivalencias/arbitros_a_mano.csv`. Las reglas, las decisiones y sus limitaciones están en `docs/fuentes.md`.

- `arbitros.proponer(tablas, liga, tabla, decisiones=())`; órdenes `medir`, `proponer` y `escribir`. `escribir` no escribe nada si queda algún nombre por decidir, y volver a lanzarla no añade filas.
- El volcado escribe a algún árbitro de dos formas. Se une con una decisión a mano: el segundo nombre recibe la clave del primero.
- **Para la tarea 9e:** `consolidar` toma el árbitro de la fuente principal de cada liga (`arbitros.PRINCIPAL`), lo pasa a clave con esta tabla y deja vacío el de la Premier antes de 2009/10 (`arbitros.INICIO_ARBITRO`). En La Liga, antes de 2012/13, completa con Sportmonks. Un nombre sin clave detiene la consolidación.

### Tarea 9e: consolidar y cegar

`python -m arbitraje.consolidar` reúne las fuentes en `datos/intermedio/consolidado/` con la regla de elección. `python -m arbitraje.ciego` cifra el resultado y pone al día `HUELLAS.csv`.

**Empezada el 10 de diciembre de 2026.** Hecho: `arbitraje.consolidar` con sus pruebas (`tests/test_consolidar.py`). No se ha lanzado sobre los datos reales.

- Los partidos y su resultado salen de football-data.co.uk. Un recuento elegido cuyo partido no esté ahí se descarta, y la orden dice cuántos son.
- «Tiros» son `tiros` y `tiros_puerta`. Las medidas de cotejo no entran.
- Un partido que otra fuente da como suspendido o resuelto en los despachos conserva ese estado.
- En La Liga, desde 2012/13, un partido sin árbitro en el volcado queda vacío: Sportmonks solo completa antes.
- `consolidar` no aplica el umbral del 98 % de cobertura: eso es de quien mide o analiza.
- El error por un nombre sin clave dice la liga, la fuente y cuántos son, sin nombres.

**Decisión de Luis, 10 de diciembre de 2026, entre las 10:43 y las 10:49:** se consolida tal cual y los penaltis de La Liga 2024/25 quedan en cuarentena. Los eventos de Sportmonks dan 78 goles de penalti y 26 fallados; el volcado, 109 goles; la estadística de Sportmonks, 130 penaltis. En 2022/23 y 2023/24 los goles de penalti de las dos fuentes coinciden (83 y 83; 80 y 81). La temporada se volvió a bajar el 10 de diciembre con `sportmonks temporadas --de-nuevo` y los recuentos no cambian. Nada usa los penaltis de esa temporada hasta que el cotejo de la tarea 10 les aplique una regla general y a ciegas, la misma para todas las ligas y temporadas, con el umbral de concordancia del plan 2 (97 %). Si la temporada no la pasa, sale de la medida con una enmienda de datos, que sería la Desviación 4, junto con las demás que descubra el cotejo. Luis descartó las otras dos opciones: dejarla fuera ya, o esperar a bajar el resto de la temporada de API-Football.

**Hecha el 10 de diciembre de 2026.** Se volvió a lanzar `sportmonks ingerir` (39.923 partidos y 230.314 recuentos; el calendario cuadra salvo la Ligue 1 2019/20) y después `consolidar` y `ciego`.

- Lo consolidado: 59.079 partidos, los de football-data.co.uk, 33.996 con árbitro y 2 no jugados; 484.781 recuentos, de los que 76.782 son `penaltis_favor` de Sportmonks y el resto, de football-data.co.uk. Ningún recuento descartado por no tener partido y ningún nombre de árbitro sin clave.
- El ciego lleva lo mismo, con equipos, árbitros y partidos cifrados. Sus huellas están en `datos/ciego/HUELLAS.csv`, que solo crece: las dos últimas filas son las vigentes.

### Tarea 9f: competiciones europeas

Adaptador con el mismo contrato para la Liga de Campeones, la Liga Europa y la Liga Conferencia, desde la fase de grupos. Los clubes de las cinco ligas conservan su clave, que se toma del identificador de equipo de Sportmonks; los demás reciben una clave nueva. Añade a `partidos` la fase y si el campo es neutral, que pide la sección 14 del protocolo. Antes de darlo por bueno: comprobar que las tandas de penaltis no entran en el recuento. Desde la versión 1.2 del protocolo da también `amarillas` (eventos) y `faltas` (estadísticas de equipo), estas solo en las competiciones y temporadas que `faltas_aptas.py` da por aptas.

**Hecha el 10 de diciembre de 2026.** Lo que fijó:

- `sportmonks.leer_europa(eventos_json, equipos_json, fases_json, competicion, temporada, claves, estadisticas_json=None)` y la orden `python -m arbitraje.fuentes.sportmonks europa`, que escribe `datos/intermedio/sportmonks_europa/`. `python -m arbitraje.ciego --europa` lo cifra en `datos/ciego/partidos_europa.parquet` y `recuentos_europa.parquet`, con los mismos códigos de equipo que la liga.
- **Esquema:** el común más `fase` (`grupos` o `eliminatorias`) y `neutral` (`esquema.COLUMNAS_PARTIDOS_EUROPA`, `validar_partidos(..., europa=True)`). El identificador del partido lleva la fase, porque dos equipos pueden cruzarse en la fase de grupos y otra vez en las eliminatorias con el mismo local. El árbitro no entra: el control europeo no lo usa.
- **Claves:** `sportmonks.identificadores_de` saca de los ficheros de liga la clave de cada club por su identificador en Sportmonks; un identificador que lleve a dos claves detiene la orden. Los demás clubes reciben `sm-` y su identificador, sin fila en `equipos.csv`. Un club que no esté en los ficheros de liga de Sportmonks queda con clave `sm-` aunque tenga clave de liga por otra fuente.
- **Campo neutral:** una eliminatoria a partido único (`leg` 1/1 en la fuente), que son las finales y las rondas de agosto de 2020. La fuente da también así dos partidos de la Liga Europa 2009/10 a los que les falta el otro partido de la eliminatoria: quedan como neutrales. Un partido que un club jugó como local fuera de su estadio, por una sede trasladada o por jugar en el exilio, cuenta como local.
- **Penaltis:** los señalados en juego, prórroga incluida (eventos de tipo 16 y 17). La tanda viene con otros tipos (22 y 23) y no cuenta. Comprobado con la propia orden: hay 57 partidos en ámbito decididos por penaltis y el que más penaltis en juego trae tiene 2. Un partido único decidido por penaltis cuyo marcador no sea un empate detiene la lectura; en una vuelta puede no serlo, porque la tanda llega por el global.
- Un partido con prórroga dura 120 minutos y el esquema no lo dice: el modelo de la sección 14 del protocolo no lleva esa variable.
- `faltas`, solo en las competiciones y temporadas que cumplen los criterios de la sección 14 (`sportmonks.faltas_aptas`, los mismos de `faltas_aptas.py`) y para el equipo que trae el dato. `amarillas` y `expulsiones`, de los eventos.
- **Resultado:** 8.107 partidos y 50.032 recuentos. Liga de Campeones: 26 temporadas, 3.468 partidos, 32 en campo neutral. Liga Europa: 26, 3.911 y 36. Liga Conferencia: 5, 728 y 5. Ninguno resuelto en los despachos. Las temporadas sin eventos llevan sus partidos y ningún recuento.
- **Para el cotejo:** comprobar con `sportmonks_fases.csv` si a alguna competición y temporada le faltan partidos.

Las tareas 9c a 9f se detallan al llegar a ellas, con lo que enseñen la 9a y la 9b. Después siguen las tareas 10 a 12 del plan 2: cotejo, tasas base y cierre de la fase.
