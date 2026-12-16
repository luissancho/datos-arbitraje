# Plan 6: publicaciones de lo ya auditado (sección 11)

> **Para quien lo ejecute:** en la propia sesión, tarea a tarea, con la skill superpowers:executing-plans. Los pasos llevan casilla (`- [ ]`). Lee antes las decisiones de Luis y las precisiones: ninguna tarea las repite.

**Estado:** escrito el 16 de diciembre de 2026 y aprobado por Luis ese mismo día, con la opción recomendada en todas sus decisiones (puerta 1). Antes de escribirlo, Luis decidió con la opción recomendada dos cosas que el plan ya no pregunta: la fase 6 se parte en dos planes, este (publicaciones) y el 6b (`docs/planes/plan-06b.md`, el barrido de la sección 8, con su propio hilo), y el hilo de las reglas va aparte y el primero, diciendo sin rodeos que sale después de los resultados. Lo que cambie al ejecutar va en las adendas.

**Objetivo:** redactar, revisar y dejar listos para que Luis los publique en X los hilos de lo que ya está auditado: las reglas, los contrastes del 006 (confirmatorio y secundario, en hilos distintos), el cotejo de terceros del 007 y los árbitros del 008. Y anotar cada publicación cuando Luis diga que ha salido, sin romper la reproducción byte a byte de las ejecuciones.

**Arquitectura:** solo texto en `publicaciones/`: un fichero por hilo, un índice, un registro de lo publicado y cuatro scripts versionados con sus pruebas. Uno comprueba cada hilo (cifras contra sus tablas, largo de cada tuit, vocabulario y enlaces); otro marca la columna `publicado`; el tercero saca de GitHub las horas de servidor que prueban el orden del protocolo, la sal y los resultados; y el cuarto dibuja los gráficos con tablas ya publicadas. No se calcula nada: toda cifra de un hilo está ya en una tabla publicada.

**Herramientas:** Python ≥ 3.11, pandas, pytest y ruff; `gh` para leer las fusiones de GitHub; las skills `hilo-arbitraje`, `estilo-luis-sancho` y `auditoria-anomalia`. Ninguna dependencia nueva.

**Especificación:** `PROTOCOLO.md` v1.7, secciones 1, 3, 11 y 12; `DESVIACIONES.md`; la skill `hilo-arbitraje`; los README de `analisis/006-contrastes/`, `fuera-de-protocolo/007-cotejo-de-terceros/` y `exploratorio/008-arbitros/`, con su auditoría, su veredicto y sus salvedades; `docs/hechos-verificados.md`, secciones 7 a 9; y el plan 1, tarea 8, pasos 7 y 8.

**Clasificación:** no es un análisis. Aplica la sección 11 del protocolo a resultados que ya pasaron la auditoría. No calcula ninguna cifra, no mira ningún dato con nombre que no esté ya en las tablas publicadas, no toca nada congelado y no cambia `PROTOCOLO.md`. Cada hilo dice de qué bloque es: confirmatorio, secundario, fuera de protocolo o exploratorio.

**Alcance:** cinco partes y tres puertas de Luis.

| Parte | Tareas | Qué | Puerta que la abre |
|---|---|---|---|
| I | 1 a 5 | Índice, comprobador, marcador, horas de servidor y gráficos | Puerta 1: este plan |
| II | 6 a 10 | Borradores de los cinco hilos | Puerta 1 |
| III | 11 | Revisión aparte de los textos | — |
| IV | 12 | Subida de `publicaciones/` | Puerta 2: los textos |
| V | 13 y 14 | Cada hilo publicado: URL, marca y estado; cierre | Puerta 3: cada vez que Luis dice que un hilo ha salido |

**Fuera:** el barrido y su hilo (plan 6b); descargas nuevas; el paso de seudónimo a nombre real y el ofrecimiento de réplica a un árbitro; el plan exploratorio que salió del cotejo de terceros; publicar nada en X o en cualquier otra red, que lo hace Luis; cualquier cambio en lo congelado con `metodo-v1.0` o con `metodo-arbitros-v1.0.1`.

## Decisiones que son de Luis

El plan está escrito con la opción recomendada. Si Luis elige otra, se cambia lo que dice la última columna antes de empezar.

| | Decisión | Opciones | Si no es la recomendada |
|---|---|---|---|
| D1 | Cómo se anota «publicado» sin romper la reproducción. El código congelado escribe siempre `publicado = "no"` (`arbitraje.lectura.NO_PUBLICADO`; en el 008, `ejecucion.py`). Si la columna se cambia a mano, la reproducción con `--fecha` vuelve a escribir «no» y deja de salir byte a byte | **(a) recomendada:** `publicaciones/publicados.csv` es el registro (hilo, fecha, URL e identificadores de las filas). `publicaciones/marcar.py` pone «sí» solo en la columna `publicado` de esas filas, en los CSV y, donde la tiene, en el Markdown (`RESULTADOS.md` la tiene; `RESULTADOS-ARBITROS.md`, no). Como el 007 guarda la huella de `analisis/006-contrastes/resultados.csv` entre sus entradas, reproducir pasa a tener un orden fijo: el 006 con `--fecha`, después el 007 con `--fecha` y `--commit`, después el 008 si toca, y al final `marcar.py --aplicar`; entonces `git status` queda limpio. Lo dicen los README del 006, el 007 y el 008, que la ejecución deja editar, y los comandos de `CLAUDE.md`. (b) Dejar la columna en «no» y anotar solo en `publicaciones/`: la tabla diría «no» de algo publicado. (c) Una corrección de mantenimiento (caso 4) para que el código congelado lea `publicados.csv`: toca lo congelado, pide las etiquetas `metodo-v1.0.1` y `metodo-arbitros-v1.0.2` y repetir las dos ejecuciones, y la del 008 dura hora y cuarto | (b) quita la tarea 3 y deja la columna sin uso. (c) añade una corrección por etiqueta, con su prueba y su ejecución repetida, antes de la tarea 12 |
| D2 | Orden de los hilos | **(a) recomendada:** reglas, confirmatorio, secundario, cotejo de terceros, árbitros; el barrido, cuando acabe el 6b. El nulo confirmatorio es el resultado principal. El cotejo responde a la objeción que llegará enseguida («pero los 33 a 3…»). Los árbitros, que son exploratorios, van detrás. (b) Árbitros antes que el cotejo, por el orden del protocolo | (b) solo cambia el índice y las referencias de cada hilo al siguiente |
| D2 bis | Cuándo sale el secundario. La sección 14 dice que el control europeo «se publica […] junto a los contrastes primarios» | **(a) recomendada:** el 001 y el 002 salen el mismo día, uno detrás de otro, cada uno en su hilo. (b) Días distintos | (b) añade al 001 un tuit que dice cuándo saldrá el control europeo |
| D3 | Cuántos hilos salen del 006. El protocolo no deja mezclar confirmatorio y secundario en un hilo | **(a) recomendada:** dos, confirmatorio y secundario. Las secundarias de liga y el control europeo van en el mismo hilo, en dos partes, cada una con su familia de corrección. (b) Tres: el control europeo aparte | (b) añade el hilo `002b-control-europeo.md` y una tarea de borrador |
| D4 | Cómo se cita a los terceros en el hilo del 007 | **(a) recomendada:** con su nombre y el enlace a su publicación, sin mencionarlos con @: así se puede comprobar sin buscar respuesta. (b) Con mención (@). (c) Sin nombre: nadie podría comprobar la cifra | (b) o (c) solo cambian el texto del hilo 003 |
| D5 | Gráficos | **(a) recomendada:** solo los que salen de tablas ya publicadas, con un script versionado (`publicaciones/graficos.py`) que no calcula nada. Del 006, una imagen con las seis filas confirmatorias completas y otra con el efecto y su intervalo de cada contraste, con la línea del cero; del control europeo, la diferencia de cada club comparable con el club entre ellos (`descriptivo_europa.csv`); del 008, el efecto de los 15 colectivos. El eje empieza en cero cuando se comparan cantidades. Un gráfico que pidiera una cifra que no está en las tablas no se hace; por ejemplo, el estadístico de los comparables de A y B, que no se publica. (b) Sin gráficos: la fila completa del confirmatorio iría como enlace | (b) quita la tarea 5 |
| D6 | Si el hilo de las reglas anuncia el barrido | **(a) recomendada:** sí. Dice que el barrido de la sección 8 está pendiente, que se congelará con etiqueta propia antes de ver ninguna celda y que se publicará salga como salga. Es lo único del protocolo que aún puede anunciarse antes de calcularse. (b) No lo menciona | (b) quita un tuit del hilo 000 |
| D7 | Si el hilo del 007, que es fuera de protocolo, puede repetir la tabla de los cuatro contrastes de A y B con que abre su README. La sección 11 no deja mezclar bloques | **(a) recomendada:** no. Abre diciendo que ningún contraste rechaza, con el enlace al hilo 001 y a `RESULTADOS.md`, sin repetir sus cifras. (b) Sí, porque es lo que su lectura fijada ya pone | (b) añade la tabla al hilo 003 y la excepción a la precisión 8 |

## Precisiones

Lo que el protocolo y la skill dejan a quien escribe. Luis las aprueba con el plan.

1. **Un fichero por hilo,** `publicaciones/NNN-titulo.md`, con una cabecera fija y después los tuits. La cabecera lleva: `bloque` (reglas, confirmatorio, secundario, fuera de protocolo o exploratorio); `fuentes` (los ficheros de los que sale cada cifra del hilo); `respaldo` (el commit de la ejecución que escribió esas cifras y la etiqueta del método); `auditoria` (dónde está y su veredicto); `salvedades` (las de esa auditoría, por su número en el anexo); `estado` (borrador, aprobado o publicado); `url`, vacío hasta que Luis lo publique. Los tuits van numerados, separados por una línea `---`.
2. **Números de los hilos:** `000-las-reglas.md` (el nombre que fijó el plan 1), `001-contrastes-confirmatorios.md`, `002-contrastes-secundarios.md`, `003-cotejo-de-terceros.md`, `004-arbitros.md`. El `005` queda para el barrido (plan 6b).
3. **Largo.** Cada tuit cabe en 280 caracteres, contando cada enlace como 23, que es lo que cuenta X. Lo comprueba `comprobar.py`.
4. **Toda cifra está en sus fuentes.** `comprobar.py` saca del texto cada número (enteros, decimales con coma, porcentajes, temporadas) y exige que esté en alguno de los ficheros de `fuentes`: escrito igual en un Markdown, o, en un CSV, un valor que redondeado a los decimales del hilo y escrito con coma dé lo mismo. No cuenta los números de los enlaces ni de los commits, ni los enteros de 0 a 10, que casarían con cualquier tabla; esos los repasa el revisor. Una cifra que no esté detiene la comprobación: se corrige el texto, nunca la tabla.
5. **La prosa que afirma algo de una tabla lleva su comprobación** (la regla de la fe de erratas del 006). Cada frase así lleva al final del fichero, en «Comprobaciones», la fila o la columna que la sostiene. El revisor de la tarea 10 las repasa una a una.
6. **Lo que todo hilo lleva,** según `hilo-arbitraje`: el dato con su denominador; los comparables, frente a quién y por qué; la probabilidad corregida, dicha en llano; lo que el dato no demuestra; el enlace al commit y a la carpeta del análisis; en el confirmatorio, la fila completa de cada contraste (D5).
7. **Primer tuit.** Dice el resultado, no lo anuncia. El secundario empieza por «Secundario.», el exploratorio por «Exploratorio.» y el del 007 por «Fuera de protocolo.»; lo comprueba `comprobar.py`. El confirmatorio dice lo primero que ningún contraste rechaza (regla 7).
8. **Los bloques no se mezclan.** Un hilo no cita cifras de otro bloque. Puede remitir al veredicto de otro, con su enlace y diciendo de qué bloque es (D7).
9. **Salvedades dentro del hilo,** no en una nota final: las de la auditoría de su análisis, todas, con las palabras de su README o más llanas, nunca más suaves. Las de cada hilo están en el anexo. Van además, donde tocan: que la lista de «Lo ya visto» estaba incompleta (sección 8 de `docs/hechos-verificados.md`), en el 001, el 002 y el 003; la Corrección 1 (árbitros), en el 004; y que quien lea el repositorio no puede repetir los contrastes porque las tablas cegadas no están en git (están sus huellas), en el 000 y el 001.
10. **Árbitros.** Seudónimo y la fórmula «desviación estadística en los partidos que dirigió». Ningún nombre de árbitro. Claude no calcula ni busca la correspondencia entre un seudónimo y un nombre (plan 5, precisión 18).
11. **Enlaces.** `https://github.com/luissancho/datos-arbitraje/commit/<sha>` para el commit de la ejecución y `…/tree/<sha>/<carpeta>` para la carpeta. El commit tiene que estar en `master` en GitHub: lo comprueba `comprobar.py` con `git merge-base --is-ancestor <sha> origin/master` tras un `git fetch`. Los commits de respaldo son `4a0f7ec` (006, con la etiqueta `metodo-v1.0`), `d0f5c71` (007, con el código de `ca6763e`) y `1d3fef9` (008, con la etiqueta `metodo-arbitros-v1.0.1`). Si un README cambió después (la fe de erratas del 006 o la auditoría del 008), el hilo enlaza también el commit de esa versión.
12. **Horas de servidor** (para el hilo de las reglas). Las fechas de un commit las pone quien lo hace; las de una fusión en GitHub las pone el servidor. `publicaciones/fechas.py` lee con `gh` las fusiones de `dev` en `master` (número, título y hora de fusión) y escribe `publicaciones/fechas.csv`, junto con el commit al que apunta cada etiqueta y la fusión que la contiene. El hilo enseña el orden: protocolo v1.6 y método congelado, después la sal y después los resultados. Dice también sus límites: no hubo anuncio público antes de los resultados; y las horas prueban que el método era público antes que la sal, no que nadie calculara con nombres antes, porque el autor tenía la sal en su ordenador.
13. **Voz.** Manda `hilo-arbitraje`; la voz es la de `estilo-luis-sancho` mientras no choque con `CLAUDE.md`, que vale más que cualquier skill. Español. Sin adjetivos sobre personas ni clubes.
14. **Vocabulario.** La prueba congelada `tests/test_estructura.py` ya lee `publicaciones/*.md` con `arbitraje.contiene_vetado`, también `publicaciones/README.md` y las «Comprobaciones»: ninguno puede citar una palabra vetada, ni para decir que no está. `comprobar.py` lo comprueba también, y además que ninguna frase lleve un verbo de intención de una lista que fija su prueba y que «no se rechaza» nunca se escriba como «no ocurrió».
15. **Qué marca cada hilo (D1).** El 001 marca las seis filas confirmatorias y sus repeticiones del bloque confirmatorio; el 002, las secundarias de liga, las del control europeo y sus repeticiones; el 004, todas las filas de `colectivo.csv`, `parejas.csv` y `robustez.csv`, porque el hilo publica el resultado entero. El 000 y el 003 no tienen columna `publicado`: se anotan solo en `publicados.csv`.
18. **Las pruebas no usan hilos reales.** Las de `comprobar.py` usan un repositorio de git de prueba, porque la copia de GitHub es superficial y `git merge-base` fallaría allí. Los hilos reales se comprueban en local.
16. **Claude no publica.** No usa ningún conector de redes sociales ni programa ningún envío, aunque los tenga a mano. El texto lo copia y lo publica Luis.
17. **Un error en un hilo ya publicado** se anota en una «Fe de erratas» de su fichero, con su comprobación. Luis decide si lo corrige en X. No cambia ningún resultado; si el error está en una tabla, se aplican las reglas de corrección de `DESVIACIONES.md`.

## Restricciones globales

- No se calcula ninguna cifra. No se mira ningún dato con nombre que no esté en `RESULTADOS.md`, `RESULTADOS-ARBITROS.md` o las tablas de los análisis 006, 007 y 008.
- Lo congelado no se toca. `python -m arbitraje.congelado comprobar` señala `PROTOCOLO.md` y `PROTOCOLO.sha256`, y solo esos, como hasta ahora; `python exploratorio/008-arbitros/congelado_arbitros.py comprobar` sigue en verde.
- Las pruebas nuevas van en `publicaciones/test_*.py` y se ejecutan con `pytest publicaciones`; `.github/workflows/pruebas.yml`, que no está congelado, gana ese paso.
- Primero la prueba que falla. Identificadores en español sin tildes; textos y commits en español; `ruff check .` limpio.
- Commits locales en `dev`, por ruta, nunca `git add -A`. `git push`, fusiones y etiquetas, solo con el visto bueno expreso de Luis cada vez.
- Órdenes con `.venv/bin/python` y `.venv/bin/pytest`.

## Focos de revisión

1. **Una cifra que no está en la tabla** o que está en otra fila. `comprobar.py` ve la primera; la segunda solo la ve el revisor.
2. **Una salvedad que falta o que sale más suave** que en su auditoría.
3. **Un hilo que mezcla bloques,** incluido un resumen que junte el confirmatorio y el secundario.
4. **`marcar.py` toca algo más que la columna `publicado`,** o una fila que no es del hilo. Prueba en la tarea 3.
5. **La reproducción deja de salir idéntica** después de marcar. Prueba en la tarea 3.

## Mapa de ficheros

| Fichero | Responsabilidad |
|---|---|
| `publicaciones/README.md` | Índice de los hilos con su bloque, su estado y su URL; las reglas de esta carpeta |
| `publicaciones/publicados.csv` | Registro de lo publicado: `hilo, fecha, url, filas` |
| `publicaciones/comprobar.py` | Comprueba un hilo: cabecera, largo, cifras, vocabulario y enlaces |
| `publicaciones/marcar.py` | Pone «sí» en la columna `publicado` de las filas de un hilo; `--aplicar` lo rehace todo desde `publicados.csv`; `--deshacer` lo devuelve a «no» |
| `publicaciones/fechas.py` y `fechas.csv` | Fusiones y etiquetas con la hora del servidor |
| `publicaciones/graficos.py` y `graficos/` | Gráficos de tablas ya publicadas (D5) |
| `publicaciones/test_*.py` | Pruebas de los tres scripts y de los gráficos |
| `publicaciones/000…004-*.md` | Los cinco hilos |
| `analisis/006-contrastes/README.md`, `fuera-de-protocolo/007-cotejo-de-terceros/README.md`, `exploratorio/008-arbitros/README.md` | El orden de reproducción de D1: en «Cómo se ejecuta» del 006 y en una sección nueva, «Cómo se reproduce», del 007 y del 008 |
| `.github/workflows/pruebas.yml` | El paso `pytest -v publicaciones` |
| `CLAUDE.md` | Estado y comandos |

---

# Parte I: andamiaje y comprobaciones

### Tarea 1: andamiaje

- [ ] **Paso 1:** `git status` y `git log -3`: nada de otra sesión a medias.
- [ ] **Paso 2:** prueba que falla: `publicaciones/README.md` existe y lista los cinco hilos; `publicados.csv` tiene su cabecera.
- [ ] **Paso 3:** escribir los dos ficheros y el paso de `pytest -v publicaciones` en `.github/workflows/pruebas.yml`. Commit `Publicaciones: andamiaje`.

### Tarea 2: comprobador

- [ ] **Paso 1:** pruebas que fallan, con hilos inventados: cabecera incompleta; tuit de 281 caracteres, contando un enlace como 23; cifra que no está en las fuentes; cifra que está; número dentro de un enlace, que no cuenta; palabra vetada; primer tuit sin «Exploratorio.» en un hilo exploratorio o sin «Secundario.» en el secundario; una cifra de un CSV con punto y toda su precisión que, redondeada y con coma, es la del hilo; enlace a un commit que no está en `origin/master`.
- [ ] **Paso 2:** `publicaciones/comprobar.py NNN`, que dice qué falla y dónde, sin cifras de resultados más allá de las del propio hilo.
- [ ] **Paso 3:** commit `Publicaciones: comprobador de hilos`.

### Tarea 3: marcador

- [ ] **Paso 1:** pruebas que fallan, sobre copias sintéticas de `RESULTADOS.md`, `resultados.csv` y las tablas del 008: solo cambia la columna `publicado` y solo en las filas del hilo; `--aplicar` dos veces da lo mismo que una; una fila que no existe detiene el script sin escribir nada; `--deshacer` deja la tabla como la escribió la ejecución; el Markdown y el CSV quedan iguales entre sí.
- [ ] **Paso 2:** `publicaciones/marcar.py --hilo NNN --fecha AAAA-MM-DD --url URL` y `--aplicar`.
- [ ] **Paso 3:** comprobación de punta a punta en la copia de trabajo, sin commit. Se marca un hilo de prueba en un `publicados.csv` temporal. Con el protocolo v1.6 puesto, se reproduce el 006 (`contrastes.py --fecha 2026-12-11`), después el 007 (`cotejo_de_terceros.py --fecha 2026-12-11 --commit ca6763e`) y al final se aplica la marca: `git status` enseña solo la marca, y `pytest -q`, `pytest fuera-de-protocolo` y `pytest exploratorio` pasan con la tabla marcada, por si alguna prueba congelada exige «no». Se comprueba también que reproducir el 007 con la tabla ya marcada cambia su `entradas.csv`: es lo que obliga al orden. Después se deshace todo y se vuelve al protocolo vigente. La reproducción del 008, de hora y cuarto, no se repite: usa la misma columna y la cubre la prueba sintética.
- [ ] **Paso 4:** si alguna prueba congelada exige «no», se para y se lleva a Luis: sería D1 (c).
- [ ] **Paso 5:** el orden de reproducción de D1 en los README del 006, el 007 y el 008 y en los comandos de `CLAUDE.md`. Commit `Publicaciones: marcador de lo publicado`.

### Tarea 4: horas de servidor

- [ ] **Paso 1:** prueba que falla, con una respuesta de `gh` inventada: `fechas.py` escribe una fila por fusión y una por etiqueta, y la etiqueta lleva la fusión que la contiene.
- [ ] **Paso 2:** `.venv/bin/python publicaciones/fechas.py`, que lee con `gh pr list --state merged --base master --json number,title,mergedAt,mergeCommit` y `git tag`. Esperado: `fechas.csv`.
- [ ] **Paso 3:** comprobar en `fechas.csv` que la fusión que contiene `protocolo-v1.6` y `metodo-v1.0` es anterior a la que contiene `datos/sal.txt` (`a81c829`), y que esta es anterior a la de los resultados (`4a0f7ec`). Si no lo es, se para y se dice a Luis antes de escribir el hilo 000. Commit `Publicaciones: horas de servidor`.

### Tarea 5: gráficos

- [ ] **Paso 1:** pruebas que fallan, con tablas sintéticas: cada gráfico lee solo los ficheros publicados que le corresponden (D5); el eje empieza en cero cuando se comparan cantidades; el club se ve junto a todos sus comparables cuando la tabla los trae; un valor que no está en la tabla detiene el script.
- [ ] **Paso 2:** `publicaciones/graficos.py`, que escribe en `publicaciones/graficos/` y no calcula nada; antes de dibujar, la skill `dataviz`. Commit `Publicaciones: gráficos`.

# Parte II: borradores

Cada borrador se escribe con `hilo-arbitraje` y `estilo-luis-sancho`, sale limpio de `comprobar.py` y se guarda con `estado: borrador`. Commit local por hilo, `Publicaciones: borrador NNN`.

### Tarea 6: `000-las-reglas.md`

- [ ] **Paso 1:** qué se contrastó y por qué (la pregunta de la sección 1, las hipótesis A, B y C, las dos medidas principales y sus periodos); qué lo desmentiría (la tabla «Cómo se leerá cada resultado» de la sección 3 y lo que indicaría que no hay persistencia); el método en llano (modelo, comparables, corrección); el control europeo como secundario; los árbitros y el barrido como exploratorios; las reglas de publicación de la sección 11.
- [ ] **Paso 2:** el orden en el tiempo, con `fechas.csv` (precisión 12), y la frase que lo dice sin rodeos: este hilo sale después de los resultados, y la prueba de que las reglas son anteriores son las etiquetas y las fusiones de GitHub, no un anuncio. Huella del protocolo vigente y de la sal.
- [ ] **Paso 3:** el anuncio del barrido (D6) y los límites que valen para todo: los primeros años de los pagos sin dato; no hay fuente del árbitro de VAR ni de xG; las tablas cegadas no están en git.

### Tarea 7: `001-contrastes-confirmatorios.md`

- [ ] **Paso 1:** primer tuit: ninguno de los seis contrastes confirmatorios rechaza, ni antes ni después de corregir, con su denominador.
- [ ] **Paso 2:** las seis filas completas (D5), el efecto detectable de cada uno y la nota de nivel, todo de `RESULTADOS.md`.
- [ ] **Paso 3:** las salvedades del anexo, 001; el enlace a `RESULTADOS.md`, al README del 006 y a los commits (precisión 11).

### Tarea 8: `002-contrastes-secundarios.md`

- [ ] **Paso 1:** primer tuit: «Secundario.» y que ninguna secundaria de liga ni del control europeo rechaza una vez corregidas, diciendo que sin corregir dos tienen el valor p que decide por debajo de 0,05, uno en cada sentido.
- [ ] **Paso 2:** parte 1, las secundarias de liga, con su familia, la nota de faltas y las cuatro marcadas como optimistas, que no podían rechazar en ningún sentido. Parte 2, el control europeo, con su familia, su nota y el gráfico de D5. Las afirmaciones 15 y 17 de «Lo ya visto» se presentan como comprobación de algo que ya circulaba.
- [ ] **Paso 3:** las salvedades del anexo, 002.

### Tarea 9: `003-cotejo-de-terceros.md`

- [ ] **Paso 1:** primer tuit: «Fuera de protocolo.», que no es un contraste y que ningún contraste rechaza, con el enlace al hilo 001 y sin sus cifras (D7); después, que las cifras en bruto de los terceros son casi todas nuestros recuentos.
- [ ] **Paso 2:** el detalle por fuente, con su denominador, citando a cada tercero según D4; las cuatro cifras distintas sin decir quién se equivoca; el vídeo de expulsiones sin veredicto.
- [ ] **Paso 3:** las salvedades del anexo, 003.

### Tarea 10: `004-arbitros.md`

- [ ] **Paso 1:** primer tuit: «Exploratorio.» y lo que no respalda la sospecha: en La Liga ningún test colectivo se rechaza y ninguna pareja del FC Barcelona se destaca; en las cinco ligas no se destaca ninguna pareja.
- [ ] **Paso 2:** el único rechazo, el colectivo de amarillas por falta de la Bundesliga, con su explicación inocente (la asignación y el modelo); la potencia, que es baja; el seudónimo.
- [ ] **Paso 3:** las salvedades del anexo, 004.

# Parte III: revisión

### Tarea 11: revisión aparte de los textos

- [ ] **Paso 1:** un revisor aparte, que no ha escrito los hilos, recibe cada hilo con sus fuentes, la auditoría de su análisis, la sección 11 del protocolo, la skill `hilo-arbitraje` y el anexo de este plan, y nada más. Lee como el lector hostil de `auditoria-anomalia`: cifras mal leídas o de otra fila, salvedades que faltan o salen más suaves, bloques mezclados, intención atribuida, lo ya visto presentado como hallazgo, y la objeción más fuerte que recibirá cada hilo en las respuestas.
- [ ] **Paso 2:** cada hallazgo se arregla en el texto o se anota como límite en «Comprobaciones». Ningún arreglo cambia una tabla.
- [ ] **Paso 3:** `comprobar.py` en los cinco, `pytest publicaciones`, `pytest -q`, `ruff check .` y las dos comprobaciones de congelado. Commit `Publicaciones: arreglos de la revisión`.

## Puerta 2 (Luis): los textos

Luis lee los cinco hilos y sus gráficos. El 001 y el 002 se aprueban juntos (D2 bis). Claude le pregunta, por separado y nombrando cada cosa:

1. Si da por bueno el texto de cada hilo, uno a uno. Los que apruebe pasan a `estado: aprobado`; los demás vuelven a la parte II con lo que diga.
2. Si se sube `publicaciones/` a `dev` y se fusiona en `master`, para que el texto y sus comprobaciones estén en GitHub antes de que salga el primer hilo.

# Parte IV: subida

### Tarea 12: subida

- [ ] **Paso 1:** con el visto bueno de Luis, `git push origin dev`, petición de fusión y fusión en `master`, con las pruebas de GitHub en verde, el paso nuevo incluido.
- [ ] **Paso 2:** comprobar contra GitHub que `publicaciones/` publicado es el local y que las etiquetas siguen donde estaban (`metodo-v1.0` en `afd7120`, `protocolo-v1.7` en `00e9e97`, `metodo-arbitros-v1.0.1` en `809e6e3`).

# Parte V: cada hilo publicado

### Tarea 13: anotar un hilo publicado

Se repite cada vez que Luis dice que un hilo ha salido y da su URL. Hasta entonces nada cambia.

- [ ] **Paso 1:** `marcar.py --hilo NNN --fecha AAAA-MM-DD --url URL`. En el fichero del hilo, `estado: publicado` y la URL; en el índice, lo mismo.
- [ ] **Paso 2:** `pytest publicaciones`, `pytest -q` y la reproducción en el orden de D1, si el hilo marca filas del 006.
- [ ] **Paso 3:** estado en `CLAUDE.md`. Commit `Publicaciones: NNN publicado`. Subida y fusión solo con el visto bueno de Luis, esa vez.

### Tarea 14: cierre

- [ ] **Paso 1:** cuando los cinco hilos hayan salido, o cuando Luis dé el plan por cerrado, estado en `CLAUDE.md` y adenda de este plan. Commit `Publicaciones: cierre del plan 6`, con su subida si Luis la aprueba.

---

## Anexo: las salvedades de cada hilo

Salen de la auditoría y el veredicto de cada análisis. Cada hilo las lleva todas, dentro del texto.

**000, las reglas.**

1. Este hilo sale después de los resultados. La prueba de que las reglas son anteriores son las etiquetas y las horas de fusión de GitHub; no hubo anuncio público antes. Esas horas prueban que el método era público antes que la sal, no que nadie calculara con nombres antes: el autor tenía la sal en su ordenador.
2. Los primeros años de los pagos no se pueden analizar: ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07.
3. No hay fuente autorizada del árbitro de VAR ni de xG.
4. Quien lea el repositorio no puede repetir los contrastes: las tablas cegadas no están en git; están sus huellas.
5. Una anomalía estadística no prueba intención ni delito, y la causa judicial sigue abierta.

**001, confirmatorio** (README del 006, «Veredicto»).

1. No rechazar no es descartar: pasaría inadvertido un efecto menor que el detectable, que en A y B va de multiplicar por 1,40 a multiplicar por 1,75.
2. Los primeros años de los pagos no se han podido analizar.
3. C dice muy poco.
4. Los contrastes confirmatorios son solo de penaltis y de expulsiones, en liga: es una parte del arbitraje, no todo.
5. El nivel de un club concreto puede no ser 0,05 (nota «Nivel» de `RESULTADOS.md`).
6. La lista de «Lo ya visto» estaba incompleta: el autor conocía antes de empezar cuatro fuentes que añadió después del desvelado (sección 8 de `docs/hechos-verificados.md`).
7. Las tablas cegadas no están en git.
8. El Elo sale de los resultados: si el trato arbitral hubiera movido resultados, parte de ese efecto estaría ya dentro de lo que el modelo espera.
9. El valor p de las expulsiones de A (0,0698) está cerca de 0,05 sin cruzarlo; su intervalo no contiene el cero, y el que decide es el valor p frente a los comparables.

**002, secundario** (README del 006, «Veredicto» y «Límites que se ven con el resultado delante»).

1. Es secundario: nada de este hilo confirma ni descarta nada.
2. El control europeo dice muy poco.
3. Los puestos extremos se cuentan en los dos sentidos y ninguno como hallazgo: el primero de 18 en faltas de A y el primero de 36 en expulsiones del control europeo de B, favorables; el último de 18 en amarillas por falta de B y el último de 19 en penaltis por tiro de B, desfavorables.
4. En las cuatro secundarias marcadas como optimistas decide el valor p por clubes, que con 17 clubes comparables no baja de 0,0556: no podían rechazar en ningún sentido.
5. En faltas, la cifra de efecto detectable es optimista.
6. Lo que reproduce las afirmaciones 15 y 17 de «Lo ya visto» es comprobación de algo que ya circulaba.
7. La lista de «Lo ya visto» estaba incompleta.

**003, cotejo de terceros** (README del 007, «Veredicto»).

1. Coincidir en el recuento no es respaldar la sospecha. Ningún contraste rechaza, y eso va lo primero.
2. No es un contraste: no hay modelo, ni comparables, ni probabilidad.
3. El autor conocía las cuatro fuentes antes de empezar y no estaban en «Lo ya visto». Todo el cotejo es comprobación de datos ya publicados.
4. No sabemos de dónde sacan sus datos los terceros.
5. Las cuatro cifras distintas no corrigen nada ni dicen quién se equivoca.
6. El vídeo de expulsiones queda sin veredicto: su ventana no es la nuestra.
7. El cotejo no dice por qué una cifra en bruto así no se convierte en rechazo; eso pediría otro plan, exploratorio.

**004, árbitros** (README del 008, «Veredicto»).

1. Es exploratorio por protocolo: nada de aquí confirma ni descarta nada.
2. No rechazar no es descartar: la potencia es baja, y el nulo de las parejas dice muy poco.
3. El rechazo de la Bundesliga no dice qué árbitros ni qué equipos, ni indica causa ni intención, y puede deberse a la asignación de los árbitros o a lo que el modelo no recoge.
4. Las parejas más extremas se dan en los dos sentidos y ninguna como hallazgo.
5. Es el árbitro de campo: no hay fuente del árbitro de VAR, y la Premier League entra desde 2009/10.
6. Tres frases del texto se corrigieron después de ver el resultado (Corrección 1 (árbitros)), sin cambiar ninguna cifra ni ningún veredicto.
7. El seudónimo no protege a nadie. El paso a nombre real y el ofrecimiento de réplica son de Luis y quedan fuera.

## Después de este plan

El hilo del barrido sale con el plan 6b, con las mismas herramientas de esta carpeta (`comprobar.py`, `marcar.py` si su tabla lleva la columna) y la misma revisión aparte.

## Adenda: parte I, ejecutada el 16 de diciembre de 2026

Tareas 1 a 5 hechas, en commits locales de `dev` (`ba7549e` a `afffe7d`), sin push. 88 pruebas con `pytest publicaciones`; las 693, las 82 de `fuera-de-protocolo` y las 185 de `exploratorio` pasan; `congelado comprobar` señala solo `PROTOCOLO.md` y `PROTOCOLO.sha256`, y `congelado_arbitros.py comprobar` está en verde.

**Comprobación de punta a punta (tarea 3, paso 3), en la copia de trabajo y sin commit.** Con un hilo de prueba marcado, el 006 y el 007 se reproducen sin cambiar nada, `marcar.py --aplicar` deja en `git status` solo la marca, y las tres baterías de pruebas pasan con la tabla marcada: ninguna prueba congelada exige «no», así que el paso 4 no se dispara y D1 (a) se mantiene. Marcar también el 004 deja en verde `congelado_arbitros.py comprobar`. Reproducir el 007 sobre la tabla ya marcada cambia la huella de `resultados.csv` en su `entradas.csv`: de ahí el orden. Después se deshizo todo y la copia quedó limpia.

**Horas de servidor (tarea 4).** El orden se cumple: `protocolo-v1.6` llega a `master` en la fusión #5 (10 de diciembre, 19:16, hora de Madrid) y `metodo-v1.0` en la #6 (11 de diciembre, 09:17), antes que la sal (#7, 10:21; su primera subida, 10:19), y esta antes que los resultados del 006 (#8, 10:51). `fechas.csv` hay que rehacerlo antes de escribir el hilo 000.

**Lo que Claude decidió al ejecutar, y Luis tiene que ver en la puerta 2:**

1. **El 004 marca solo `colectivo.csv`.** `parejas.csv` y `robustez.csv` no tienen columna `publicado` (`seudonimos.TABLAS`), así que la precisión 15 no se puede cumplir en ellas sin tocar lo congelado (sería D1 c). El hilo las publica igual y quedan anotadas por su hilo en `publicados.csv`. Tampoco se marca `colectivo-metodo-arbitros-v1.0.csv`, la tabla anterior a la Corrección 1.
2. **El gráfico del control europeo usa la diferencia tipificada,** no la diferencia por partido que decía D5: es el estadístico del que salen el valor p y el puesto (Desviación 6), y así el puesto del hilo y el gráfico casan. Cambiarlo es cambiar una columna.
3. **Gráficos en SVG escritos a mano,** sin matplotlib: no está instalado y `pyproject.toml` está congelado, así que añadirlo rompería `congelado comprobar`. Los PNG que acepta X los hace `rsvg-convert` con `graficos.py --png` y no se versionan.
4. **El efecto se dibuja en un panel por medida,** cada uno con su escala, porque las medidas no comparten escala. La imagen de las filas confirmatorias no lleva la columna `publicado`, que diría «no» en el hilo que la publica.
5. **`publicados.csv` guarda los ids de las filas** («ruta:id1;id2»), escritos al registrar, para que `--aplicar` rehaga exactamente lo publicado aunque una tabla gane filas después.
6. **`comprobar.py`:** el primer tuit del confirmatorio tiene que decir que ningún contraste rechaza; las fechas («11 de diciembre de 2026»), las horas, las temporadas, los años, las versiones y las etiquetas se comprueban también; un entero solo casa con una celda entera o escrito igual en un Markdown, y no con un trozo de temporada, hora o fecha; un porcentaje, con su fracción o escrito igual; lo que lleva dígitos y no se puede leer como cifra («0.0698», «1/99», «1,40-1,99») falla y se escribe de otro modo; lo que solo casa redondeando una celda sale como aviso para el revisor; un enlace al repositorio tiene que ir por commit, y un fichero de `publicaciones/` no puede ser fuente, salvo `fechas.csv`.
7. **Las horas de `fechas.csv` son cotas superiores.** `en_master` es la hora de la primera fusión en `master` que contiene el commit (para una etiqueta, la de su contenido, no la de la etiqueta); `primera_subida`, la de la prueba de GitHub más antigua de ese commit, que puede venir de la subida de una etiqueta. El hilo 000 tiene que decirlo así y usar, para cada cosa, la menor de las dos.

**Revisión aparte de la parte I:** «listo con arreglos», ningún crítico. Arreglado, cada cosa con su prueba primero: el signo en un Markdown, las cifras que no se leían, el redondeo demasiado permisivo, lo que `fechas.csv` afirmaba de más, la puntuación tras un enlace, los enlaces por rama, los ficheros de `publicaciones/` como fuente y la columna `publicado` en la imagen. Se quedan como límite, para el revisor de la tarea 11: un commit mal escrito sin enlace no se señala; del `respaldo` solo se mira el primer commit; `comprobar.py` no ve bloques mezclados ni comprueba que `salvedades` nombre todas las del anexo ni que exista «Comprobaciones»; una fecha sin año casa con cualquier año; un `git fetch` fallido no avisa; y `marcar.py` no valida el formato de `--fecha` ni de `--url`.

## Adenda: partes II y III, ejecutadas el 16 de diciembre de 2026

Tareas 6 a 11 hechas, en commits locales de `dev` (`639ba7d` a `cdcf081`), sin push. Los cinco hilos están en `publicaciones/` en estado «borrador» y `comprobar.py --todos` los da limpios: cabecera, largo, cifras contra sus fuentes, vocabulario y enlaces. Pasan las 693 pruebas, las 88 de `publicaciones`, las 82 de `fuera-de-protocolo` y las 185 de `exploratorio`. `congelado comprobar` señala solo `PROTOCOLO.md` y `PROTOCOLO.sha256`, y `congelado_arbitros.py comprobar` está en verde. `fechas.csv` se rehizo antes de escribir el 000 y no cambió. No se ha calculado ninguna cifra: todas están en las tablas y los README publicados.

**Revisión aparte (tarea 11).** El revisor no había escrito los hilos. Cotejó cada cifra con su fila y no encontró ninguna de otra fila o columna, ni ninguna salvedad del anexo que faltara. Su veredicto fue «listo con arreglos» en los cinco: un hallazgo crítico, 12 importantes y 15 menores, todos de prosa. Se arreglaron en el texto todos menos el enlace a `fechas.csv`, que espera a que esté en `master`. Ninguna tabla cambia. Lo más importante:

- En el 003, la frase final («no me faltan datos que otros tengan») contradecía el tuit 12 («No tengo esos datos»). Ahora dice «en penaltis y expulsiones no me faltan recuentos que otros tengan».
- En el 000, el hilo contesta ya la objeción del cambio de estadístico: las desviaciones 1 a 6 se decidieron antes de ver ningún resultado por equipo.
- En el 001, las repeticiones de las expulsiones de A se dan en los dos sentidos (con los tiros y con el modelo ajustado sin el club). «Ni B ni C rechazan» lleva su cláusula de potencia en el mismo tuit.
- En el 002, la afirmación 17 se presenta como añadida después del desvelado, y el intervalo de las expulsiones europeas de B se dice tal cual: ancho y sin el cero.
- En el 004, «69 parejas» pasa a ser «23 parejas en ninguna medida» y «7.607 parejas», «7.607 pruebas de pareja y medida». La pareja del Barcelona en penaltis lleva su efecto y su réplica en las dos mitades. La potencia del colectivo se dice con la frase entera de su lectura.

**Lo que Claude decidió al escribir, y Luis tiene que ver en la puerta 2:**

1. **004, tuit 16.** Dice la regla de la sección 9 del protocolo: el nombre real solo se usa con una pareja que se destaque y después de ofrecerle réplica, y ninguna se destaca. La salvedad 004-7 del anexo y el README del 008 dicen «el paso a nombre real y el ofrecimiento de réplica son de Luis y quedan fuera». El revisor advirtió que, en un hilo, eso se leería como una amenaza de nombrar. El anexo y el README no se tocan.
2. **Las huellas del protocolo y de la sal no van escritas.** El tuit 11 del 000 enlaza el README por commit, porque `comprobar.py` no puede leer una huella de 64 caracteres. Por la misma razón, el tuit del 004 sobre las parejas del Barcelona no lleva su seudónimo.
3. **Las horas del 000 enlazan los commits de fusión** (#5 a #8), que firma GitHub con la hora de su servidor. `fechas.csv` va nombrado sin enlace hasta que esté en `master`.
4. **El 003 enlaza `RESULTADOS.md` por commit, no el hilo 001** (D7), porque el 001 todavía no tiene dirección. Al publicarlo, se puede sacar como respuesta al 001 o añadirle su dirección.
5. **Imágenes.** Cada imagen va como una línea «[Imagen: NNN-nombre]» en su tuit. No es texto que se publique, y su PNG se hace con `graficos.py --png`.
6. **En las secundarias optimistas, el hilo da el valor p por clubes,** que es el que decide. El optimista queda en la tabla, y el hilo dice dónde. En C se da solo la p corregida.
7. **«Sólo» con tilde en los tuits,** por la voz de `estilo-luis-sancho`. Fuera de los tuits, «solo», como en el resto del repositorio.
8. **Las explicaciones inocentes** se presentan como «una explicación inocente posible», no como la explicación.

**Límites del comprobador que se vieron al escribir:**

- No lee una cifra seguida de dos puntos («0,0556:», «3:»), así que esas frases se reescribieron.
- `pytest` con `publicaciones` y `exploratorio` en la misma orden choca por el nombre `test_andamiaje.py`. Por separado, como en GitHub, pasan.
