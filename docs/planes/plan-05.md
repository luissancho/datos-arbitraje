# Plan 5: árbitros, test colectivo y parejas con seudónimo (sección 9, exploratorio)

> **Para quien lo ejecute:** en la propia sesión, tarea a tarea, con la skill superpowers:executing-plans o superpowers:subagent-driven-development. Los pasos llevan casilla (`- [ ]`). Lee antes las decisiones de Luis y las precisiones: ninguna tarea las repite.

**Estado:** escrito el 12 de diciembre de 2026 y aprobado por Luis ese mismo día, con la opción recomendada en las seis decisiones (puerta 1). La desviación que se propone aparte se decide en la puerta 2. Lo que cambie al ejecutar va en las adendas.

**Objetivo:** ejecutar, en una sola ejecución de código congelado con etiqueta propia, el análisis de árbitros de la sección 9 del protocolo v1.6: el test colectivo por liga y medida y el análisis individual de las parejas de árbitro y equipo, con su texto escrito por el código y sin tocar nada de lo congelado en `metodo-v1.0`.

**Arquitectura:** una carpeta nueva fuera de lo congelado, `exploratorio/008-arbitros/`, con módulos pequeños de funciones puras, tres scripts (comprobaciones a ciegas, ensayo mudo y ejecución única) y sus pruebas. Lee solo las entradas ya congeladas de la fase 4 (`datos/ciego`, `datos/modelo` y las tablas de los análisis 003 y 004) y no ajusta ningún modelo. La congela una etiqueta propia, `metodo-arbitros-v1.0`, que se pone antes de ver ningún resultado por árbitro o por pareja.

**Herramientas:** Python ≥ 3.11, pandas, numpy, statsmodels, pyarrow, pytest y ruff. Ninguna dependencia nueva.

**Especificación:** `PROTOCOLO.md` v1.6 (secciones 4 a 7, 9 a 13), `DESVIACIONES.md`, `CLAUDE.md`, los planes 4 y 4b con sus adendas, `analisis/000-potencia-simulada/README.md` (potencia de las parejas), `analisis/005-potencia-real/README.md` y `analisis/006-contrastes/README.md`. El diseño está en la sección 9: este plan no lo cambia, lo ejecuta.

**Clasificación:** exploratoria por protocolo (sección 9: «Exploratorio»). Ningún resultado de este plan se presenta como confirmación, y así lo dice cada salida: columna `tipo` con el valor `exploratorio` en toda tabla, y la primera frase de todo texto. No es fuera de protocolo: las medidas, el modelo y el método son los del protocolo. No cambia `PROTOCOLO.md`, salvo la desviación que se propone aparte (sección «Desviación que se propone aparte»), que solo entra si Luis la aprueba con versión nueva del protocolo.

**Alcance:** seis partes y cuatro puertas de Luis.

| Parte | Tareas | Qué | Datos | Puerta que la abre |
|---|---|---|---|---|
| I | 1 a 11 | Código y pruebas | Sintéticos | Puerta 1: este plan |
| II | 12 a 16 | Cobertura, identidades, nivel, potencia, ensayo mudo y revisión | Reales, solo agregados y simulaciones | Puerta 1 |
| III | 17 y 18 | Etiqueta `metodo-arbitros-v1.0` y comprobación | Reales, solo agregados | Puerta 2 |
| IV | 19 | Ejecución única | Con seudónimo | Puerta 3 |
| V | 20 y 21 | Lectura y auditoría | Con seudónimo, en local | — |
| VI | 22 | Subida y cierre | — | Puerta 4 |

**Fuera:** el barrido y las publicaciones (fase 6); el hilo de resultados; el árbitro de VAR, porque no hay fuente; cualquier descarga nueva; el plan exploratorio que salió del cotejo de terceros; el paso de seudónimo a nombre real y el ofrecimiento de réplica al árbitro o a su comité, que son de Luis; cualquier cambio en `src/`, `tests/`, `analisis/`, `RESULTADOS.md` o las equivalencias congeladas.

## Decisiones que son de Luis

El plan está escrito con la recomendada. Si Luis elige otra, se cambia lo que dice la última columna antes de empezar.

| | Decisión | Opciones | Si no es la recomendada |
|---|---|---|---|
| D1 | Cómo convive el código nuevo con lo congelado. `congelado comprobar` exige que `src`, `tests` y `analisis` sean los de `metodo-v1.0`, y la ejecución de la fase 4 tiene que seguir reproduciéndose byte a byte | **(a) recomendada:** carpeta nueva `exploratorio/008-arbitros/`, fuera de `congelado.CONGELADO`; importa `arbitraje` sin cambiarlo; etiqueta propia `metodo-arbitros-v1.0` que congela `exploratorio/`, y un `congelado_arbitros` propio que exige las dos etiquetas. `congelado comprobar` sigue en verde y el 006 se reproduce tal cual. (b) Código en `src/arbitraje/` y `analisis/008-…`, con `congelado` cambiado para comprobar cada ruta contra su etiqueta y etiqueta `metodo-v1.1`: toca código congelado, que `DESVIACIONES.md` solo permite tocar en una corrección, y la fase 4 solo se reproduciría desde una copia de trabajo de `metodo-v1.0`. (c) Como el 4b, en `fuera-de-protocolo/`: el análisis es del protocolo y la carpeta diría lo contrario | (b) añade una tarea para cambiar `congelado`, una anotación en `DESVIACIONES.md` y otra forma de reproducir el 006. (c) solo cambia rutas |
| D2 | Dónde van las filas de árbitros. `RESULTADOS.md` lo escribe entero el código congelado: cualquier línea añadida desaparece al reproducir el 006 | **(a) recomendada:** `RESULTADOS.md` no se toca. Un fichero aparte en la raíz, `RESULTADOS-ARBITROS.md`, escrito entero por el código del 008, con el título «Resultados exploratorios: árbitros» y la frase de que los confirmatorios están en `RESULTADOS.md`. El `README.md` de la raíz enlaza los dos. (b) Un bloque «Exploratorio: árbitros» al final de `RESULTADOS.md`, que añade el código del 008 tras la parte congelada; reproducir la fase 4 pasa a ser ejecutar el 006 y después el 008, con sus fechas. (c) Solo en el README y las tablas del 008 | (b) cambia lo que el README del 006 dice de su reproducción y pide una fe de erratas allí. (c) quita la tarea que escribe el fichero de la raíz |
| D3 | Un mismo árbitro con dos claves, si aparece en la tarea 12. Las equivalencias y `datos/ciego` están congelados: arreglarlos cambia las entradas de la fase 4 | **(a) recomendada:** no se toca nada congelado. La fusión va en `exploratorio/008-arbitros/fusiones.csv`, con códigos, y la aplica el código del 008 antes de formar las parejas. Si el duplicado es de La Liga y toca la clasificación de la hipótesis C, se anota en `DESVIACIONES.md` como dato de las fuentes que resultó estar mal: C no se repite (sería el caso 3 y lo decide Luis aparte). (b) Corregir las equivalencias y rehacer la capa ciega | (b) rompe la reproducción de la fase 4 y pide una corrección de `DESVIACIONES.md` antes de seguir |
| D4 | Cómo se deriva el seudónimo | **(a) recomendada:** `{liga}-{nn}`, por ejemplo `ES1-07`: el número de orden del código del árbitro entre los árbitros de esa liga que entran en el análisis, ordenados por código. Cualquiera puede repetirlo con la sal publicada, y por eso no protege a nadie: lo único que garantiza es que no depende de ningún resultado. (b) Una huella con una sal nueva y secreta: obliga a guardar otro secreto y el árbitro sigue siendo identificable por sus partidos. (c) El propio código de la capa ciega: la guardia de salida lo rechaza y parece un dato a ciegas que ya no lo es | (b) añade una sal, su huella sellada y la decisión de si se publica algún día |
| D5 | Qué parejas salen en la tabla publicada | **(a) recomendada:** todas las parejas con 10 partidos o más, con su efecto, su valor p, su p corregida y su réplica, destacadas o no: no publicar las demás sería elegir. (b) Solo las destacadas y, de las demás, recuentos por liga y medida | (b) cambia las columnas de `parejas.csv` y su lectura |
| D6 | «Lo ya visto» sobre árbitros. La sección 12 pide presentar como comprobación la cifra ya vista; la sección 9 pide no usar el nombre antes del listón y la réplica, y marcar la fila de una pareja junto a una cifra con nombre la identifica | **(a) recomendada:** las cifras que Luis diga se anotan con su fuente en una sección 9 nueva de `docs/hechos-verificados.md` y en `ya_visto.csv`, con las claves. El texto dice cuántas parejas destacadas y cuántas no destacadas tocan una cifra ya vista, sin decir cuáles; la marca por pareja solo va en un fichero fuera de git, para Luis. (b) La fila de cada pareja lleva el número de «Lo ya visto» | (b) añade la columna `ya_visto` a `parejas.csv` |

Y un dato que solo sabe Luis, en la puerta 2: qué cifras sobre árbitros concretos conoce (precisión 20).

## Precisiones

Lo que el protocolo deja a quien construye. Luis las aprueba con el plan y no se retocan después de la etiqueta.

1. **Partidos que entran.** Los de las tablas de saldos congeladas del análisis 004 (`datos/modelo/saldos_liga_{medida}_{variante}.parquet`): partidos jugados de las ligas y temporadas que entran en la medida según `tasas.csv`, con el dato de los dos equipos. De ellos, los que tienen árbitro de campo. En la Premier League, solo desde 2009/10 (`arbitraje.arbitros.INICIO_ARBITRO`), aunque la tabla traiga árbitro antes. Un partido sin árbitro queda fuera y se cuenta, por liga, temporada y medida. No hay umbral de cobertura por temporada: la permutación es dentro de cada equipo y temporada y no necesita la temporada entera.
2. **Medidas.** Penaltis, expulsiones y amarillas por falta, con el modelo y la anomalía del saldo del 004. No se ajusta ningún modelo. La familia y la dispersión de cada recuento, para simular, salen de `analisis/004-elo-y-modelo/modelo.csv`. El signo positivo es el favorable al equipo, como en `RESULTADOS.md`.
3. **Periodo.** Todas las temporadas en que entran la medida y el árbitro, sin partir en A y B: la sección 9 no los parte. Cada fila dice sus temporadas. Una pareja reúne todos sus partidos de la liga en ese periodo.
4. **Pareja.** Un árbitro de campo, por su código de la capa ciega tras aplicar `fusiones.csv` (D3), y un equipo, en una liga. Sus partidos son las filas de ese equipo dirigidas por ese árbitro. Cada partido entra dos veces, una por equipo, con anomalías de signo contrario: es lo que hace la tabla de saldos.
5. **Estadístico colectivo.** Para una liga y una medida: la media, entre las parejas con 5 partidos o más, de (anomalía media de la pareja − anomalía media del equipo)². La del equipo es la de todos sus partidos con árbitro en esa liga y medida. Es la lectura literal de la sección 9: sin ponderar ni tipificar. Si la tarea 13 muestra que no mantiene el nivel, es una desviación y se propone aparte.
6. **Valor p colectivo.** 10.000 permutaciones de los árbitros entre los partidos de cada equipo y temporada, para cada equipo por separado, con la semilla 2026. Es de una cola: proporción de permutaciones con una dispersión igual o mayor que la observada, sumando uno arriba y abajo. La pregunta del protocolo es si varía más de lo que produce el azar. La permutación conserva cuántos partidos dirige cada árbitro a cada equipo en cada temporada, así que el conjunto de parejas con 5 partidos o más es el mismo en todas.
7. **Efecto colectivo.** La dispersión observada entre la media de las permutadas: vale uno si es la del azar.
8. **Corrección colectiva.** Benjamini-Hochberg, q = 0,05, entre los contrastes con valor p de todas las ligas y medidas (hasta 15). Se rechaza si la p corregida es menor que 0,05, estricto. Una liga y medida sin ninguna pareja de 5 partidos queda «sin contraste» y no entra.
9. **Valor p individual.** Para cada pareja con 10 partidos o más: |anomalía media de la pareja − su centro|, con el centro igual a lo que esa media vale en promedio bajo la permutación (la media, ponderada por los partidos de la pareja en cada temporada, de la anomalía media del equipo en cada una). Bilateral, con la misma permutación que el colectivo (dentro de cada equipo y temporada) y la semilla 2026, y `metodo.N_INDIVIDUAL` permutaciones: 10.000 mientras no se apruebe la desviación.
10. **Contracción.** Bayes empírico por liga y medida. Con d, la diferencia entre la media de la pareja y su centro, y v, la varianza que el modelo espera de esa media (la suma de las varianzas esperadas de sus partidos entre el cuadrado de sus partidos): τ² = máx(0, media de d² − media de v) entre las parejas de 10 partidos o más de esa liga y medida, y el efecto contraído es d·τ²/(τ² + v). Se publican los dos, contraído y sin contraer. Con τ² = 0 todo efecto contraído es cero, y el texto lo dice.
11. **Réplica.** Los partidos de la pareja, por fecha, en dos mitades: la primera con la mitad redondeada hacia abajo y la segunda con el resto. En cada mitad, su media menos su centro (precisión 9, con los partidos de esa mitad). Hay réplica si las dos tienen el mismo signo y ninguna es cero.
12. **Corrección individual.** Una sola familia de Benjamini-Hochberg, q = 0,05, con todas las parejas y medidas de las cinco ligas. Se destaca una pareja, y solo ella, si su p corregida es menor que 0,05 y tiene réplica. Sentido: el signo del efecto.
13. **Robustez.** El colectivo se repite con las variantes de la sección 4 que existen para su medida en `modelo.csv` (`sin_recambio`, `sin_publico`, `sin_completadas` y `con_estadisticas`) y, en penaltis y expulsiones, con los tiros en el modelo (`principal_con_tiros`). Cada repetición rehace su familia con ella donde existe y con el principal en el resto, como en el plan 4 (precisión 9). Las parejas destacadas, y solo ellas, se repiten igual. Veredicto: «se mantiene» o «cambia». Nunca sustituyen al principal. `sin_club` no aplica: no hay club contrastado.
14. **Nivel y potencia, antes de la etiqueta y sin ningún resultado.** Se simulan los recuentos de cada partido con lo que espera el modelo congelado y su familia, con los árbitros reales en sus partidos reales. Se simula una vez por partido y la fila del otro equipo lleva la anomalía con el signo contrario. Con eso:
    - **Tasa sin efecto del colectivo**, por liga y medida: 200 conjuntos simulados y 1.000 permutaciones cada uno. Se para si alguna queda fuera de 0,02 a 0,10, el margen del plan 3.
    - **Tasa sin efecto del individual**, por liga, medida y tramo de partidos (10 a 14, 15 a 24, 25 o más): la proporción de parejas con un valor p sin corregir menor que 0,05, y la de conjuntos simulados en que alguna pareja se destacaría. Se para si la primera queda fuera de 0,02 a 0,10 en algún tramo.
    - **Efecto detectable del colectivo**, al 50 % y al 80 %, en dos escenarios: una sola pareja con efecto, o el 10 % de las parejas de 5 partidos o más, elegidas al azar con la semilla 2026. El efecto multiplica por una razón el recuento que favorece al equipo, como en el 005. Se busca en la rejilla de 1,25 a 5 de 0,25 en 0,25, con 200 simulaciones por punto, y el umbral es 0,05 entre los contrastes con valor p, como si fuera el único que rechaza.
    - **Efecto detectable del individual**, al 50 % y al 80 %, por tramo de partidos y en los dos sentidos: razones de 1,25 a 10 y de 0,8 a 0,1. Hasta 20 parejas reales por tramo, liga y medida, elegidas por su código con la semilla 2026, sin mirar ninguna medida. Se destaca si su valor p queda por debajo de 0,05 entre el número de pruebas de la familia y tiene réplica. Como simular un millón de permutaciones por punto no cabe, aquí el valor p sale de la aproximación normal de la distribución de permutación, con su media y su varianza exactas; el contraste real usa las permutaciones. Se dice como límite.
    - **Suelo.** El número m de pruebas de la familia individual (parejas de 10 partidos o más, por medida, en las cinco ligas) es un recuento sin resultados. Con N permutaciones el valor p no baja de 1/(N + 1), y una pareja aislada solo puede superar la corrección si 1/(N + 1) ≤ 0,05/m. Se calcula para N = 10.000 y se escribe cuántas parejas tendrían que estar a la vez en el valor p mínimo para que se destaque alguna.
15. **Equilibrio de la asignación,** a ciegas y sin resultados. El estadístico colectivo, con su permutación, aplicado no a la anomalía sino a lo que el modelo espera del saldo en cada partido, que depende solo del Elo, del campo y de la temporada. Dice, por liga y medida, si a unos árbitros les tocan con un mismo equipo partidos de otra clase que a otros. El análisis 004 vio que el modelo no acierta en los partidos muy desiguales: si la asignación no es al azar, un colectivo que rechace puede deberse a eso. Va como nota fija, con su cifra, y no cambia el método.
16. **Identidades,** antes de la etiqueta. Por liga: árbitros y partidos por temporada; árbitros con menos de 20 partidos en la liga; y parejas de claves que nunca dirigen la misma semana natural y cuyas carreras se tocan (una empieza menos de un año después de que acabe la otra) o se solapan. A git solo van recuentos. La lista con nombres, con los nombres más parecidos de su liga, va a `.superpowers/arbitros_candidatos.csv`, fuera de git; Claude la escribe sin leerla y Luis decide. El parecido solo sirve para que Luis mire: ninguna clave se casa por el nombre.
17. **Seudónimo,** según D4. Con nombre de equipo y seudónimo de árbitro salen solo `RESULTADOS-ARBITROS.md`, `colectivo.csv`, `parejas.csv` y `robustez.csv`. Ningún código de la capa ciega, ninguna clave y ningún nombre de árbitro en ninguna salida, mensaje ni terminal: una guardia lo comprueba contra todas las claves y nombres de `datos/equivalencias/arbitros.csv`.
18. **Qué se enseña en el chat.** Antes de la etiqueta, solo los agregados de las tareas 12 a 14. Después, lo que dicen las cuatro salidas: seudónimos y nombres de equipo. Claude no calcula, no muestra y no busca la correspondencia entre un seudónimo y un nombre, tampoco si Luis lo pide: es el paso a nombre real, que queda fuera.
19. **El texto lo escribe el código,** con las frases del anexo, fijadas antes de ver nada. Empieza por «Exploratorio.» y, después, el resumen en este orden: lo que no respalda la sospecha que motiva el trabajo; lo que la respaldaría; lo demás, en cualquier sentido y con cualquier club; lo que no se puede concluir. Una desviación desfavorable se publica igual que una favorable, y la de un club cualquiera igual que la del FC Barcelona.
20. **Lo ya visto.** En la puerta 2, antes de la etiqueta, Claude pregunta a Luis qué cifras sobre árbitros concretos conoce. Cada una, con su fuente, va a la sección 9 nueva de `docs/hechos-verificados.md`, «Lo ya visto sobre árbitros»: toda fila de una tabla de ese documento tiene que llevar dirección (`tests/test_hechos.py`), así que la que no tenga fuente va en una lista aparte, debajo. Y a `ya_visto.csv`: `numero, liga, clave_arbitro, clave_equipo, medida`. Lo ya sabido entra por su número; lo que reproduzca una cifra de esa lista se presenta como comprobación, no como hallazgo (D6). La hipótesis C y `RESULTADOS.md` ya están vistos: el texto lo dice.
21. **Una sola ejecución,** todo o nada, como en la fase 4: calcula en memoria, escribe en ficheros temporales y renombra al final. La precede un ensayo mudo sobre los datos reales con árbitros de mentira: los códigos de árbitro barajados dentro de cada liga y temporada con la semilla 1. Del ensayo solo salen recuentos: si termina, errores por nombre de excepción, filas incoherentes (un valor p fuera de (0, 1], un valor no finito, una p corregida menor que la suya sin corregir), parejas por tramo y segundos.
22. **Terminal.** Hasta la etiqueta, solo agregados por `agregados.decir`. En la ejecución, líneas de avance sin cifras.
23. **Fallo después de ejecutar.** Las reglas de «Correcciones posteriores al desvelado» de `DESVIACIONES.md`, con las cuatro clases, aplicadas a este análisis: la etiqueta nueva es `metodo-arbitros-v1.0.N`, el fichero que conserva las filas sustituidas es `RESULTADOS-ARBITROS.md` y la entrada se titula «Corrección N (árbitros)». Un cambio de método convierte en exploratorio lo que ya lo es: se dice que se decidió después de ver resultados.

## Desviación que se propone aparte

La sección 9 se puede ejecutar como está escrita. Pero hay una cuenta que hace casi imposible lo que promete, «se destaca una pareja que supere la corrección y la réplica», y no se arregla en este plan.

Con 10.000 permutaciones el valor p de una pareja no baja de 1/10.001. Benjamini-Hochberg sobre m pruebas solo rechaza una prueba aislada si su valor p no pasa de 0,05/m. Las dos cosas solo caben si m es 500 o menos. Con tres medidas y las parejas de 10 partidos o más de cinco ligas, m será casi seguro mayor: entonces ninguna pareja puede destacarse sola, haga lo que haga su árbitro, y solo se destacaría alguna si m/500 o más parejas quedan a la vez en el valor p mínimo. El número exacto sale de la tarea 13, que cuenta m sin mirar ningún resultado. El colectivo no tiene el problema: son 15 pruebas como mucho.

**Propuesta, si m sale mayor que 500 (Desviación 7, protocolo v1.7):** en el análisis individual, 1.000.000 de permutaciones en lugar de 10.000, con la misma semilla. Alcanza mientras m no pase de 50.000 (0,05 por 1.000.001), y la tarea 13 lo comprueba. El colectivo sigue con 10.000. Cuesta tiempo de cálculo, que mide el ensayo mudo, y no cambia nada más. La alternativa es no cambiar nada y que el texto fijado diga que el análisis individual no podía destacar una pareja aislada.

Se decide en la puerta 2, con m delante y antes de la etiqueta. Si Luis la aprueba, se anota en `DESVIACIONES.md`, se sella la versión 1.7 con su etiqueta, `metodo.N_INDIVIDUAL` pasa a 1.000.000 con su prueba y se repiten las tareas 13 y 14. La entrada dirá que se decidió antes de ver ningún resultado por árbitro o por pareja.

## Restricciones globales

- **Antes de la etiqueta `metodo-arbitros-v1.0`, ningún resultado por árbitro ni por pareja,** ni con código ni con seudónimo ni con nombre: ni en una tabla, ni en el terminal, ni en un mensaje, ni en un fichero fuera de git. Agregados por liga, temporada, medida y tramo, o rangos entre tres parejas o más. Ningún guion de usar y tirar lee anomalías por árbitro.
- **Lo congelado no se toca:** nada de `congelado.CONGELADO` ni `RESULTADOS.md`. Al acabar cada tarea, `.venv/bin/python -m arbitraje.congelado comprobar` dice que todo es idéntico a `metodo-v1.0`.
- Las pruebas usan datos sintéticos y la sal `sal-de-prueba`. Ninguna prueba lee `datos/ciego/`, `datos/modelo/` ni `datos/intermedio/`. Se ejecutan con `pytest exploratorio`; `pytest` sin argumentos sigue ejecutando solo `tests/`.
- Valores del protocolo, sin cambios: 5 partidos para el colectivo y 10 para el individual; 10.000 permutaciones; semilla 2026; Benjamini-Hochberg con q = 0,05; Premier League desde 2009/10.
- Toda cifra sale de código versionado. Ninguna se escribe a mano en `RESULTADOS-ARBITROS.md` ni en un README. La prosa que afirma algo de una tabla lleva su comprobación.
- Ningún texto usa las palabras de `arbitraje.VOCABULARIO_VETADO` ni atribuye intención. La fórmula es «desviación estadística en los partidos que dirigió».
- Identificadores en español sin tildes; textos y commits en español; primero la prueba que falla; `ruff check .` limpio.
- Commits locales en `dev`, por ruta, nunca `git add -A`. `git push`, etiquetas y fusiones, solo con el visto bueno expreso de Luis cada vez.
- Durante la parte IV no hay otra sesión de Claude abierta en la carpeta.
- Órdenes con `.venv/bin/python` y `.venv/bin/pytest`.

## Focos de revisión

1. **Una permutación que mezcla equipos o temporadas.** Tiene que barajar solo dentro de cada equipo y temporada y conservar el tamaño de cada pareja por temporada. Prueba en la tarea 3.
2. **La fila del rival.** Un partido entra dos veces con signo contrario; la simulación tiene que respetarlo y no simular dos veces el mismo partido. Prueba en la tarea 6.
3. **Un nombre o una clave de árbitro en una salida,** también en un mensaje de error. Prueba en la tarea 7.
4. **Se ejecuta con código o entradas que no son los congelados,** de cualquiera de las dos etiquetas. La ejecución se detiene y lo dice. Prueba en la tarea 9.
5. **Una pareja con todos sus partidos en una sola temporada,** o un equipo con un solo árbitro en una temporada: la permutación no cambia nada y el valor p tiene que salir 1, sin error. Prueba en las tareas 3 y 4.

## Mapa de ficheros

| Fichero | Responsabilidad |
|---|---|
| `exploratorio/README.md` (nuevo) | Qué entra en la carpeta y por qué está fuera de lo congelado |
| `exploratorio/008-arbitros/README.md` (nuevo) | Pregunta, clasificación, datos, método y lectura fijada; después, resultado, auditoría y veredicto |
| `exploratorio/008-arbitros/metodo.py` | Constantes, partidos que entran, parejas, permutaciones, estadísticos, valores p, contracción, réplica y corrección |
| `exploratorio/008-arbitros/nivel.py` | Simulación sin efecto y con efecto, tasas, efecto detectable, suelo y equilibrio de la asignación |
| `exploratorio/008-arbitros/identidad.py` | Cobertura, parejas por tamaño, candidatos a duplicado y la lista para Luis fuera de git |
| `exploratorio/008-arbitros/seudonimos.py` | Seudónimos y la guardia de salida |
| `exploratorio/008-arbitros/lectura.py` | Frases fijadas y texto de `RESULTADOS-ARBITROS.md` |
| `exploratorio/008-arbitros/congelado_arbitros.py` | Las dos etiquetas: el método de la fase 4 intacto y el del 008 idéntico al suyo |
| `exploratorio/008-arbitros/comprobaciones.py` | Script de la parte II: cobertura, identidades, equilibrio, nivel, potencia y suelo |
| `exploratorio/008-arbitros/ensayo.py` | Ensayo mudo con árbitros de mentira |
| `exploratorio/008-arbitros/ejecucion.py` | La ejecución única |
| `exploratorio/008-arbitros/fusiones.csv`, `ya_visto.csv` | Lo que decide Luis en la puerta 2 (vacíos con su cabecera hasta entonces) |
| `exploratorio/008-arbitros/test_*.py` | Pruebas |
| `RESULTADOS-ARBITROS.md` (nuevo, D2) | La tabla exploratoria de árbitros |
| `.github/workflows/pruebas.yml`, `README.md`, `CLAUDE.md` | Paso de pruebas nuevo, estructura y comandos |

---

# Parte I: código y pruebas, con datos sintéticos

Las pruebas que necesitan una capa entera usan `sintetico.capa` de `tests/sintetico.py` (importable porque `pyproject.toml` pone `tests` en la ruta) y el ajuste del 004 sobre ella, como `tests/test_contrastes_script.py`. Su capa trae 6 árbitros por liga, tres con debut en 2019. Ningún fichero de `tests/` cambia.

### Tarea 1: andamiaje

**Ficheros:** crear `exploratorio/README.md`, `exploratorio/008-arbitros/README.md`, `fusiones.csv` y `ya_visto.csv` (solo cabecera), `exploratorio/008-arbitros/test_andamiaje.py`; modificar `.github/workflows/pruebas.yml` (`- run: pytest -v exploratorio`), y la «Estructura» de `README.md` y de `CLAUDE.md` (`exploratorio/   análisis exploratorios del protocolo; método congelado con etiqueta propia`).

- [ ] **Paso 1: pruebas que fallan**

```python
SECCIONES = ("## Pregunta", "## Clasificación", "## Datos", "## Método", "## Lectura fijada", "## Resultado")

def test_el_readme_fija_el_metodo_antes_del_resultado():      # secciones en orden y sin vocabulario vetado
def test_el_readme_dice_que_es_exploratorio():
    assert "Exploratorio" in texto.split("## Clasificación")[1].split("\n## ")[0]
def test_exploratorio_no_esta_en_lo_congelado():
    assert not any(ruta.startswith("exploratorio") for ruta in congelado.CONGELADO)
def test_fusiones_y_ya_visto_tienen_su_cabecera():
    assert FUSIONES.read_text().splitlines()[0] == "liga,codigo,codigo_al_que_se_une,motivo"
    assert YA_VISTO.read_text().splitlines()[0] == "numero,liga,clave_arbitro,clave_equipo,medida"
```

- [ ] **Paso 2:** `.venv/bin/pytest exploratorio -v`. Esperado: FALLA.
- [ ] **Paso 3:** escribir los README. El del 008 lleva ya pregunta, clasificación, datos, método (las precisiones 1 a 16) y la lectura fijada del anexo; «Resultado», «Auditoría» y «Veredicto» dicen «Sin ejecutar».
- [ ] **Paso 4:** `.venv/bin/pytest exploratorio -v`, `.venv/bin/pytest -q`, `ruff check .` y `congelado comprobar`. Esperado: PASA y en verde.
- [ ] **Paso 5:** commit `Árbitros: andamiaje del análisis exploratorio 008`.

### Tarea 2: partidos que entran y parejas

**Ficheros:** crear `exploratorio/008-arbitros/metodo.py`, `test_metodo.py`.

**Produce:**
- `MEDIDAS = ("penaltis", "expulsiones", "amarillas_por_falta")`, `MIN_COLECTIVO = 5`, `MIN_INDIVIDUAL = 10`, `N = 10_000`, `N_INDIVIDUAL = 10_000`, `SEMILLA = 2026`, `Q = 0.05`, `ALFA = 0.05`, `INICIO = arbitros.INICIO_ARBITRO`.
- `cargar_fusiones(ruta: Path) -> dict[tuple[str, str], str]`: de (liga, código) al código al que se une. Lanza `FusionInvalida` si un código se une a sí mismo, si se encadena o si falta un campo.
- `de_la_liga(saldos: pd.DataFrame, liga: str, fusiones: Mapping[tuple[str, str], str]) -> tuple[pd.DataFrame, dict[str, int]]`: las filas de la liga con árbitro, desde `INICIO`, con las fusiones aplicadas, y los recuentos `filas`, `sin_arbitro`, `antes_del_inicio`.
- `parejas(filas: pd.DataFrame, minimo: int) -> pd.DataFrame`: `arbitro, equipo, partidos, temporadas, suma, varianza, media`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_la_premier_empieza_en_2009():
    filas, cuenta = de_la_liga(saldos_en1_2008_y_2009, "EN1", {})
    assert set(filas["temporada"]) == {2009} and cuenta["antes_del_inicio"] == 2
def test_un_partido_sin_arbitro_queda_fuera_y_se_cuenta():
def test_la_fusion_une_las_dos_claves_antes_de_formar_parejas():
    filas, _ = de_la_liga(saldos, "ES1", {("ES1", "A-0000000002"): "A-0000000001"})
    assert parejas(filas, 1).query("equipo == 'E-0000000001'")["partidos"].tolist() == [6]
def test_una_fusion_encadenada_detiene(tmp_path):
def test_parejas_respeta_el_minimo():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Árbitros: partidos que entran y parejas`.

### Tarea 3: test colectivo

**Ficheros:** modificar `metodo.py`, `test_metodo.py`.

**Produce:**
- `permutaciones(filas: pd.DataFrame, n: int, semilla: int, bloque: int = 500) -> Iterator[np.ndarray]`: bloques de hasta `bloque` permutaciones, cada una el índice del árbitro de cada fila tras barajar dentro de cada (equipo, temporada).
- `dispersion(filas: pd.DataFrame, arbitro: np.ndarray | None = None, minimo: int = MIN_COLECTIVO) -> float` (precisión 5); con `arbitro`, la de esa asignación.
- `colectivo(filas: pd.DataFrame, *, n: int = N, semilla: int = SEMILLA) -> dict` con `partidos, parejas, equipos, arbitros, temporadas, dispersion, efecto, p`. Lanza `SinParejas` si ninguna pareja llega a `MIN_COLECTIVO`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_la_dispersion_a_mano():
    # equipo con media 0; parejas con medias 1 y -1, de 5 partidos cada una
    assert dispersion(filas) == pytest.approx(1.0)
def test_la_permutacion_solo_baraja_dentro_de_equipo_y_temporada():
    for bloque in permutaciones(filas, 50, 2026):
        for asignacion in bloque:
            assert tamanos_por_equipo_temporada(filas, asignacion) == tamanos_por_equipo_temporada(filas, None)
def test_cada_equipo_se_baraja_por_separado():
def test_una_temporada_con_un_solo_arbitro_no_cambia_y_p_es_uno():
    assert colectivo(un_arbitro_por_temporada, n=200)["p"] == 1.0
def test_sin_efecto_el_p_no_es_pequeno_y_con_efecto_si():
    assert colectivo(sinteticos_sin_efecto, n=500)["p"] > 0.05
    assert colectivo(con_una_pareja_muy_desviada, n=500)["p"] < 0.01
def test_misma_semilla_mismo_resultado():
def test_sin_parejas_de_cinco_lanza_sin_parejas():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Árbitros: test colectivo por permutación`.

### Tarea 4: análisis individual

**Ficheros:** modificar `metodo.py`, `test_metodo.py`.

**Produce:**
- `centro(filas: pd.DataFrame, mascara: np.ndarray) -> float` (precisión 9).
- `individual(filas: pd.DataFrame, *, n: int = N_INDIVIDUAL, semilla: int = SEMILLA) -> pd.DataFrame`: una fila por pareja con `MIN_INDIVIDUAL` partidos o más: `arbitro, equipo, partidos, temporadas, centro, efecto_sin_contraer, varianza_media, p, mitad_1, mitad_2, replica`.
- `contraer(tabla: pd.DataFrame) -> pd.DataFrame`: añade `tau2` y `efecto` (precisión 10).
- `corregir(tabla: pd.DataFrame) -> pd.DataFrame`: añade `p_corregida` (una sola familia con todas las filas) y `destacada`.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_el_centro_pondera_la_media_del_equipo_en_cada_temporada():
    # el equipo tiene media 1 en 2010 y -1 en 2011; la pareja, 3 partidos en 2010 y 1 en 2011
    assert centro(filas, de_la_pareja) == pytest.approx(0.5)
def test_el_valor_p_es_bilateral():          # la misma pareja con el signo cambiado da el mismo p
def test_replica_con_mitades_por_fecha():
    # 11 partidos: la primera mitad son los 5 primeros; positiva y negativa: sin réplica
def test_un_cero_en_una_mitad_no_es_replica():
def test_contraer_con_tau_cero_da_cero():
def test_contraer_acerca_mas_las_parejas_pequenas():
def test_destacada_pide_correccion_y_replica():
    t = corregir(tabla)                       # p 1e-5 sin réplica; p 1e-5 con réplica
    assert t["destacada"].tolist() == [False, True]
def test_todas_las_medidas_y_ligas_en_una_sola_familia():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Árbitros: análisis individual, contracción y réplica`.

### Tarea 5: cobertura e identidades

**Ficheros:** crear `exploratorio/008-arbitros/identidad.py`, `test_identidad.py`.

**Produce** (todo por la guardia `agregados`, salvo la lista):
- `cobertura(filas_por_medida: Mapping[str, pd.DataFrame], cuentas: Mapping[str, dict]) -> pd.DataFrame`: `liga, temporada, medida, partidos, con_arbitro, sin_arbitro, arbitros`.
- `por_tamano(filas_por_medida) -> pd.DataFrame`: `liga, medida, parejas_5, parejas_10, parejas_15, parejas_25, partidos_en_parejas_10`.
- `candidatos(partidos: pd.DataFrame, liga: str, minimo: int = 20) -> pd.DataFrame` (precisión 16), con códigos: `arbitro_1, arbitro_2, motivo`, y los de menos de `minimo` partidos con `arbitro_2` vacío. `recuento_de_candidatos(...) -> pd.DataFrame`: `liga, pocos_partidos, semanas_disjuntas`.
- Orden `python exploratorio/008-arbitros/identidad.py lista`: la misma búsqueda sobre los partidos consolidados, con claves; escribe `.superpowers/arbitros_candidatos.csv` con `liga, clave_1, clave_2, motivo, primer_partido, ultimo_partido, partidos, parecidos` y dice solo cuántas filas.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_dos_claves_que_se_relevan_y_nunca_coinciden_son_candidatas():
def test_dos_arbitros_que_coinciden_una_semana_no_lo_son():
def test_las_tablas_no_llevan_codigos():               # exigir_agregado
def test_la_orden_lista_no_imprime_ninguna_clave(tmp_path, capsys):
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Árbitros: cobertura e identidades, a ciegas`.

### Tarea 6: nivel, potencia, suelo y equilibrio

**Ficheros:** crear `exploratorio/008-arbitros/nivel.py`, `test_nivel.py`.

**Consume:** `potencia_real.simular` y `modelo.Ajuste` (solo `familia` y `alfa`), `metodo`.

**Produce:**
- `simular_liga(filas: pd.DataFrame, medida: str, familia: str, alfa: float, rng: np.random.Generator, *, con_efecto: pd.Series | None = None, razon: float = 1.0) -> pd.DataFrame`: las filas con `anomalia` simulada; una sola simulación por partido y la fila del otro equipo con el signo contrario; la razón solo en las filas de `con_efecto` y en el recuento que favorece a su equipo.
- `tasa_colectivo(filas, medida, familia, alfa, *, n_sim=200, n_perm=1_000, semilla=SEMILLA) -> float`.
- `tasas_individual(...) -> pd.DataFrame`: `tramo, parejas, tasa, alguna_destacada`.
- `detectable_colectivo(..., escenario: Literal["una", "diez_por_ciento"], umbral: float) -> tuple[float | None, float | None]` y `detectable_individual(..., tramo: str, sentido: Literal["mas", "menos"], m: int) -> tuple[float | None, float | None]`.
- `p_aproximado(filas, mascara) -> float`: valor p bilateral con la media y la varianza exactas de la media de la pareja bajo la permutación y la cola normal.
- `aislada_posible(m: int, n: int, q: float = Q) -> bool` y `en_el_suelo(m: int, n: int, q: float = Q) -> int`: el menor k con k·q/m ≥ 1/(n + 1).
- `equilibrio(filas, medida, *, n=N, semilla=SEMILLA) -> dict`: `metodo.colectivo` sobre lo esperado del saldo (precisión 15).

- [ ] **Paso 1: pruebas que fallan**

```python
def test_el_partido_se_simula_una_vez_y_el_rival_lleva_el_signo_contrario():
    s = simular_liga(filas, "penaltis", "poisson", 0.0, rng)
    assert (s.groupby("id_partido")["anomalia"].sum().abs() < 1e-12).all()
def test_sin_efecto_la_tasa_del_colectivo_esta_cerca_de_cinco_por_ciento():   # capa sintética, n_sim=400
    assert 0.02 <= tasa_colectivo(...) <= 0.10
def test_con_un_efecto_enorme_el_colectivo_rechaza_casi_siempre():
def test_el_p_aproximado_se_parece_al_de_las_permutaciones():
    assert p_aproximado(filas, m) == pytest.approx(p_permutado, abs=0.02)
def test_el_suelo():
    assert aislada_posible(500, 10_000) and not aislada_posible(501, 10_000)
    assert en_el_suelo(9_000, 10_000) == 18
    assert aislada_posible(50_000, 1_000_000) and not aislada_posible(50_001, 1_000_000)
def test_el_equilibrio_ve_una_asignacion_que_no_es_al_azar():
    # un árbitro dirige siempre los partidos del equipo como visitante: lo esperado difiere
    assert equilibrio(sesgada, "penaltis", n=500)["p"] < 0.01
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Árbitros: nivel, potencia, suelo y equilibrio de la asignación`.

### Tarea 7: seudónimos y guardia de salida

**Ficheros:** crear `exploratorio/008-arbitros/seudonimos.py`, `test_seudonimos.py`.

**Produce:**
- `seudonimos(codigos_por_liga: Mapping[str, Iterable[str]]) -> dict[tuple[str, str], str]`: de (liga, código) a `{liga}-{nn}` (D4), con dos cifras o tres si la liga pasa de 99.
- `TABLAS: dict[str, tuple[str, ...]]` con las columnas exactas:
  - `colectivo`: `id, fecha, tipo, liga, medida, repeticion, periodo, partidos, parejas, equipos, arbitros, efecto, p, p_corregida, detectable_una, detectable_diez, veredicto, robustez, motivo, commit, publicado`
  - `parejas`: `tipo, liga, medida, seudonimo, equipo, partidos, temporadas, veterano, efecto, efecto_sin_contraer, p, p_corregida, mitad_1, mitad_2, replica, destacada, commit`
  - `robustez`: `tipo, liga, medida, seudonimo, equipo, repeticion, partidos, efecto, p, p_corregida, replica, destacada, robustez, commit`
- `class LlevaIdentidad(Exception)`.
- `escribir(tabla: pd.DataFrame | str, ruta: Path, tipo: str | None, prohibidos: frozenset[str]) -> None`: lanza `LlevaIdentidad` si las columnas no son las de `tipo`, si aparece un código de la capa ciega o si aparece alguna de `prohibidos` (todas las claves y nombres de `arbitros.csv`). El mensaje de error no repite lo que encontró.

`veterano` solo se rellena en La Liga, con `mecanismo.veteranos`: es descriptivo y no entra en ningún contraste.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_el_seudonimo_no_depende_de_ningun_resultado():   # mismo diccionario con dos anomalías distintas
def test_el_seudonimo_sigue_el_orden_del_codigo():
    assert seudonimos({"ES1": ["A-ffffffffff", "A-0000000000"]})[("ES1", "A-0000000000")] == "ES1-01"
def test_un_nombre_de_arbitro_detiene_y_no_sale_en_el_error(tmp_path):
    with pytest.raises(LlevaIdentidad) as error: escribir("texto con Pepe Pérez", ruta, None, frozenset({"Pepe Pérez"}))
    assert "Pepe" not in str(error.value) and not ruta.exists()
def test_un_codigo_detiene(tmp_path):
def test_columnas_de_mas_detienen(tmp_path):
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Árbitros: seudónimos y guardia de salida`.

### Tarea 8: lectura fijada y `RESULTADOS-ARBITROS.md`

**Ficheros:** crear `exploratorio/008-arbitros/lectura.py`, `test_lectura.py`.

**Produce:**
- `FRASES`, `NOTAS`, `TITULOS` y `DETECTABLE`, con el texto exacto del anexo.
- `resumen(colectivo: pd.DataFrame, parejas: pd.DataFrame, club: str = "FC Barcelona") -> str` (precisión 19).
- `texto(colectivo, parejas, robustez, potencia, nivel, equilibrio, suelo, ya_visto: tuple[int, int]) -> str`: «Exploratorio.» y la nota de clasificación; resumen; bloque «Test colectivo», con sus notas y su tabla; bloque «Parejas», con las destacadas en una tabla y las demás remitidas a `parejas.csv`; bloque «Robustez». Filas en el orden de las ligas de `esquema.LIGAS` y de `metodo.MEDIDAS`, nunca por resultado. Decimales con coma.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_empieza_por_exploratorio():
def test_el_resumen_empieza_por_lo_que_no_respalda_la_sospecha():
    # colectivo de ES1 que no rechaza; una pareja del club destacada a favor
    assert t.index(TITULOS[0]) < t.index(TITULOS[1]) and "ES1" in t.split(TITULOS[1])[0]
def test_una_desviacion_desfavorable_va_en_la_primera_lista():
def test_las_destacadas_de_otros_clubes_van_en_la_tercera_en_los_dos_sentidos():
def test_una_lista_vacia_dice_ninguna():
def test_ninguna_destacada_lleva_la_frase_del_nulo_con_el_detectable():
def test_la_nota_del_suelo_sale_si_no_cabe_una_pareja_aislada():
def test_lo_ya_visto_va_en_recuento_sin_decir_que_pareja():
def test_ningun_texto_fijado_usa_vocabulario_vetado():
def test_las_filas_van_en_el_orden_fijado_y_no_por_resultado():
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Árbitros: lectura fijada de antemano`.

### Tarea 9: congelado de las dos etiquetas

**Ficheros:** crear `exploratorio/008-arbitros/congelado_arbitros.py`, `test_congelado_arbitros.py`.

**Produce:**
- `ETIQUETA = "metodo-arbitros-v1.0"`, `CONGELADO = ("exploratorio",)`, `LIBRES`: el README del 008 y las salidas `colectivo.csv`, `parejas.csv`, `robustez.csv` y `entradas.csv`; `RESULTADOS-ARBITROS.md` está fuera de `exploratorio/` y no hace falta liberarlo.
- `exigir(raiz: Path = RAIZ) -> tuple[str, str]`: primero `congelado.exigir(raiz)` (método de la fase 4 y entradas intactos); después, las rutas de `CONGELADO`, menos `LIBRES`, que difieren de `ETIQUETA` o no están versionadas. Lanza `congelado.NoCongelado` con la lista. Devuelve los dos commits abreviados.
- Orden `python exploratorio/008-arbitros/congelado_arbitros.py comprobar`.

- [ ] **Paso 1: pruebas que fallan** (el accesorio crea en `tmp_path` un repositorio con las dos etiquetas, como `tests/test_congelado.py`)

```python
def test_con_todo_igual_pasa_y_da_los_dos_commits(repo):
def test_un_cambio_en_src_detiene_aunque_el_008_este_igual(repo):
def test_un_cambio_en_el_008_detiene(repo):
def test_un_fichero_nuevo_en_exploratorio_detiene(repo):
def test_las_salidas_escritas_no_detienen(repo):
def test_sin_la_etiqueta_de_arbitros_detiene(repo):
```

- [ ] **Pasos 2 a 4:** ejecutar (FALLA), implementar, ejecutar (PASA).
- [ ] **Paso 5:** commit `Árbitros: congelado de las dos etiquetas`.

### Tarea 10: el cálculo entero, la ejecución única y el ensayo mudo

**Ficheros:** crear `exploratorio/008-arbitros/ejecucion.py`, `ensayo.py`, `comprobaciones.py`, `test_ejecucion.py`; modificar `CLAUDE.md` (órdenes nuevas en «Comandos»).

**Produce:**
- En `ejecucion.py`: `Datos` (dataclass congelada: saldos por medida y repetición, `modelo.csv`, partidos, equivalencias de equipos y de árbitros, fusiones, `ya_visto`, y las tablas de la parte II: `potencia.csv`, `nivel.csv`, `equilibrio.csv`, `suelo.csv`); `cargar(raiz: Path) -> Datos`; `calcular(datos: Datos, sal: str, *, commit: str, fecha: str, n: int = N, n_individual: int = N_INDIVIDUAL) -> dict[str, pd.DataFrame | str]`, con las claves `colectivo`, `parejas`, `robustez`, `entradas` y `texto`; `escribir_todo(salidas: Mapping[Path, pd.DataFrame | str], tipos: Mapping[Path, str | None], prohibidos: frozenset[str]) -> None`, todo o nada; y `main(argv)`, con `--fecha` y, antes de nada, `congelado_arbitros.exigir()` y `ciego.cargar_sal()`. Escribe `RESULTADOS-ARBITROS.md` y, en su carpeta, las tres tablas y `entradas.csv`. Por el terminal, «paso i de n».
- `ensayo.py`: `ensayar(datos: Datos, *, semilla: int = 1, n: int, n_individual: int) -> pd.DataFrame` con `medida, ligas, terminan, errores, incoherencias, parejas_10, segundos` (precisión 21). No exige la etiqueta ni lee la sal. Escribe `ensayo.csv` por la guardia.
- `comprobaciones.py`: escribe por la guardia `cobertura.csv`, `por_tamano.csv`, `candidatos.csv`, `equilibrio.csv`, `nivel.csv`, `potencia.csv` y `suelo.csv` (`medida, parejas_10, m, n, aislada_posible, en_el_suelo`, con una fila por medida y otra con el total de la familia). Opción `--solo` para repetir una de ellas.

- [ ] **Paso 1: pruebas que fallan**

```python
def test_de_punta_a_punta_con_la_capa_sintetica(tmp_path, capa_ajustada):
    s = calcular(cargar(capa_ajustada), "sal-de-prueba", commit="abc1234", fecha="2026-12-12", n=200, n_individual=200)
    assert list(s["colectivo"].columns) == list(TABLAS["colectivo"])
    assert set(s["colectivo"]["tipo"]) == set(s["parejas"]["tipo"]) == {"exploratorio"}
    assert s["texto"].startswith("# Resultados exploratorios: árbitros")
    assert contiene_vetado(s["texto"]) == []
def test_dos_ejecuciones_dan_lo_mismo_byte_a_byte(tmp_path, capa_ajustada):
def test_si_falla_la_ultima_escritura_no_queda_nada(tmp_path, monkeypatch):
def test_el_script_no_imprime_cifras_codigos_ni_nombres(tmp_path, capsys, capa_ajustada):
def test_el_script_se_detiene_si_no_es_lo_congelado(monkeypatch):
def test_el_ensayo_solo_escribe_recuentos_y_no_lee_la_sal():
def test_el_ensayo_baraja_los_arbitros_dentro_de_liga_y_temporada():
def test_las_comprobaciones_no_llevan_codigos():
```

- [ ] **Paso 2:** `.venv/bin/pytest exploratorio -v`. Esperado: FALLA.
- [ ] **Paso 3:** implementar.
- [ ] **Paso 4:** `.venv/bin/pytest exploratorio -v`, `.venv/bin/pytest -q`, `ruff check .`, `congelado comprobar`. Esperado: PASA y en verde.
- [ ] **Paso 5:** commit `Árbitros: ejecución única, ensayo mudo y comprobaciones`.

### Tarea 11: reglas de corrección y cierre de la parte I

**Ficheros:** modificar `DESVIACIONES.md` (un párrafo al final de «Correcciones posteriores al desvelado»: la precisión 23), `CLAUDE.md` (estado), y la adenda de este plan.

- [ ] **Paso 1:** prueba que falla en `test_andamiaje.py`: `"Corrección N (árbitros)"` está en `DESVIACIONES.md`.
- [ ] **Pasos 2 a 4:** ejecutar (FALLA), escribir, ejecutar (PASA); `tests/test_sellado.py` sigue en verde, porque una corrección no es una desviación.
- [ ] **Paso 5:** commit `Árbitros: reglas de corrección y cierre de la parte I`.

---

# Parte II: sobre los datos reales, solo agregados y simulaciones

Se abre con la puerta 1. Ningún paso calcula ni muestra el estadístico de ninguna pareja ni el colectivo observado de ninguna liga.

### Tarea 12: cobertura e identidades

- [ ] **Paso 1:** `git status` y `git log -3`: nada de otra sesión a medias.
- [ ] **Paso 2:** `.venv/bin/python exploratorio/008-arbitros/comprobaciones.py --solo cobertura` y `--solo candidatos`. Esperado: `cobertura.csv`, `por_tamano.csv` y `candidatos.csv`, solo con recuentos.
- [ ] **Paso 3:** `.venv/bin/python exploratorio/008-arbitros/identidad.py lista`. Claude no lee el fichero. Luis lo mira y decide, para la puerta 2, qué parejas de claves son un mismo árbitro (D3).
- [ ] **Paso 4:** si a una liga y temporada le falta el árbitro en más del 2 % de sus partidos, se dice en el README y en la nota de cobertura; no se para, porque la precisión 1 no pone umbral. Commit `Árbitros: cobertura e identidades sobre los datos`.

### Tarea 13: equilibrio, nivel, potencia y suelo

- [ ] **Paso 1:** `.venv/bin/python exploratorio/008-arbitros/comprobaciones.py --solo suelo`. Con `suelo.csv`, Claude dice a Luis m y si cabe una pareja aislada. Si no cabe, la desviación de arriba se lleva a la puerta 2, con m.
- [ ] **Paso 2:** `--solo equilibrio`, `--solo nivel` y `--solo potencia`. Anotar en el README lo que tardan.
- [ ] **Paso 3:** si alguna tasa sin efecto queda fuera de 0,02 a 0,10 (precisión 14), se para. Una comprobación exploratoria y a ciegas, como `causa.py` del 005, busca la causa con agregados; lo que salga se propone a Luis como desviación aparte, y no se toca el método sin ella.
- [ ] **Paso 4:** README del 008: las tablas y su lectura, con lo que no cuadre primero. Commit `Árbitros: nivel, potencia, suelo y equilibrio`.

### Tarea 14: ensayo mudo

- [ ] **Paso 1:** `.venv/bin/python exploratorio/008-arbitros/ensayo.py`. Esperado: todo termina, sin errores ni incoherencias.
- [ ] **Paso 2:** si algo falla, se arregla con su prueba sintética y se repite. Para ver el motivo solo se usa el nombre de la excepción.
- [ ] **Paso 3:** anotar en el README cuánto tarda la ejecución, que con la desviación aprobada puede ser de horas. Commit `Árbitros: ensayo mudo`.

### Tarea 15: revisión independiente

- [ ] **Paso 1:** un revisor aparte, que no ha escrito el código, recibe este plan, la sección 9 del protocolo y la carpeta `exploratorio/`, no los datos. Mira los focos de revisión y que el código haga lo que dicen las precisiones. Se le pide un veredicto y hallazgos con fichero y línea.
- [ ] **Paso 2:** cada hallazgo se arregla con su prueba o se anota como límite. Si un arreglo toca un cálculo, se repiten las tareas 13 y 14.
- [ ] **Paso 3:** commit `Árbitros: arreglos de la revisión independiente`.

### Tarea 16: cierre de la parte II

- [ ] **Paso 1:** `pytest exploratorio`, `pytest -q`, `ruff check .` y `congelado comprobar`, en verde.
- [ ] **Paso 2:** estado en `CLAUDE.md` y adenda de este plan. Commit `Árbitros: listo para la puerta 2`.

## Puerta 2 (Luis): antes de la etiqueta

Luis tiene delante el README del 008 con la cobertura, los recuentos de identidades, el equilibrio, el nivel, la potencia y el suelo, el veredicto de la revisión y la lectura fijada. Claude le pregunta, por separado y nombrando cada cosa:

1. Qué parejas de claves de la lista son un mismo árbitro: van a `fusiones.csv`, en códigos (D3). Si alguna cambia lo que entra, se repiten las tareas 12 a 14.
2. Qué cifras sobre árbitros concretos conoce, con su fuente si la tiene (precisión 20): van a la sección 9 de `docs/hechos-verificados.md` y a `ya_visto.csv`.
3. Si se propone la Desviación 7, en el caso de que una pareja aislada no quepa. Si sí: `DESVIACIONES.md`, protocolo v1.7 sellado con su etiqueta (con su visto bueno, como las anteriores), `N_INDIVIDUAL` y repetición de las tareas 13 y 14.
4. El visto bueno a la etiqueta `metodo-arbitros-v1.0`.

# Parte III: la etiqueta

### Tarea 17: etiqueta `metodo-arbitros-v1.0`

Cada paso con el visto bueno expreso de Luis.

- [ ] **Paso 1:** `git push origin dev` y esperar a las pruebas de GitHub en verde, con el paso nuevo.
- [ ] **Paso 2:** fusión de `dev` en `master`.
- [ ] **Paso 3:** `git tag -a metodo-arbitros-v1.0 -m "Método de árbitros congelado antes de ver ningún resultado por árbitro"` sobre el último commit de `dev` y `git push origin metodo-arbitros-v1.0`.
- [ ] **Paso 4:** comprobar contra GitHub que la etiqueta apunta a ese commit y está dentro de `origin/master`, y que `metodo-v1.0` sigue en `afd7120`.

### Tarea 18: comprobación con el código etiquetado

- [ ] **Paso 1:** `.venv/bin/python exploratorio/008-arbitros/congelado_arbitros.py comprobar` y `.venv/bin/python -m arbitraje.congelado comprobar`. Esperado: los dos en verde.
- [ ] **Paso 2:** la fase 4 se sigue reproduciendo: `.venv/bin/python analisis/006-contrastes/contrastes.py --fecha 2026-12-11` y `git status` sin cambios.
- [ ] **Paso 3:** si algo cambia, no hay ejecución: se informa a Luis y la etiqueta se rehace con su visto bueno.

## Puerta 3 (Luis): la ejecución

Un visto bueno expreso. Ninguna otra sesión abierta en la carpeta.

# Parte IV: la ejecución única

### Tarea 19: la ejecución única

- [ ] **Paso 1:** `.venv/bin/python exploratorio/008-arbitros/ejecucion.py`, una vez. Esperado: líneas de avance sin cifras y, al terminar, `RESULTADOS-ARBITROS.md` y las cuatro tablas del 008.
- [ ] **Paso 2:** si se detiene antes de escribir, no se ha visto nada: precisión 23, caso 1.
- [ ] **Paso 3:** repetirla con `--fecha` igual a la de la ejecución: `git status` no enseña ningún cambio nuevo. `pytest exploratorio`, `pytest -q` y las dos comprobaciones de congelado, en verde.
- [ ] **Paso 4:** commit local, por ruta, `Árbitros: resultado de la ejecución única`. Sin push.

# Parte V: lectura y auditoría, en local

### Tarea 20: lectura

- [ ] **Paso 1:** Claude lee a Luis `RESULTADOS-ARBITROS.md` en el orden de su resumen, solo con seudónimos y nombres de equipo. Cada cifra con su denominador (partidos y parejas), sus comparables (las permutaciones dentro de cada equipo y temporada) y su probabilidad corregida.
- [ ] **Paso 2:** ningún cálculo nuevo. Lo que Luis pida fuera de las salidas se clasifica antes y espera a su propio plan. El paso a nombre real no lo da Claude (precisión 18).

### Tarea 21: auditoría y «Lo ya visto»

- [ ] **Paso 1:** skill `auditoria-anomalia`, con sus comprobaciones anotadas en el README del 008: reproducción; segunda fuente (en las destacadas, cuántos de sus partidos están en `analisis/002-cotejo-fuentes/discrepancias_cegadas.csv`, por medida, sin listar partidos); comparaciones múltiples (las dos familias, como se fijaron, y el suelo); robustez; la explicación inocente más fuerte para el colectivo que rechace y para cada destacada, en los dos sentidos, con el equilibrio de la asignación entre ellas; vocabulario.
- [ ] **Paso 2:** cotejo con la sección 9 de `docs/hechos-verificados.md`, según D6.
- [ ] **Paso 3:** «Resultado», «Auditoría» y «Veredicto» del README del 008, con lo que no respalde la sospecha lo primero, escritos con un script de usar y tirar que copia cada cifra de las salidas y se detiene si alguna no está. Commit local `Árbitros: auditoría y veredicto`.

## Puerta 4 (Luis)

Luis lee `RESULTADOS-ARBITROS.md`, el README del 008 y el veredicto, y da el visto bueno a subir. El repositorio es público y el seudónimo no protege a nadie.

# Parte VI: subida y cierre

### Tarea 22: subida y estado

- [ ] **Paso 1:** `README.md` de la raíz con el enlace a `RESULTADOS-ARBITROS.md` (D2) y estado en `CLAUDE.md`. Commit `Árbitros: cierre del plan 5`.
- [ ] **Paso 2:** con el visto bueno de Luis, `git push origin dev` y fusión en `master`. Comprobar contra GitHub que las salidas son las locales y que las dos etiquetas siguen donde estaban.
- [ ] **Paso 3:** la columna `publicado` sigue en «no»: los hilos son de la fase 6 y los publica Luis.

---

## Anexo: la lectura fijada

Texto exacto de `lectura.py`. Los huecos van entre llaves. «{recuento}» es el de `arbitraje.lectura.RECUENTO_FAVORABLE`.

**Entrada.**

> Exploratorio. El análisis de árbitros es exploratorio por protocolo (sección 9): ningún resultado de esta tabla se presenta como confirmación. Los contrastes confirmatorios están en `RESULTADOS.md`. Los árbitros van con seudónimo, y el seudónimo no impide identificarlos: este texto está escrito como si llevara su nombre. La fórmula es «desviación estadística en los partidos que dirigió» y no indica causa ni intención.

**Títulos del resumen,** en este orden:

1. «Lo que no respalda la sospecha que motiva el trabajo»: el colectivo de La Liga de cada medida que no se rechaza; cuántas parejas del FC Barcelona hay y cuántas no se destacan, por medida; las del FC Barcelona destacadas con efecto desfavorable.
2. «Lo que la respaldaría»: las parejas del FC Barcelona destacadas con efecto favorable.
3. «Lo demás, en cualquier sentido y con cualquier club»: los colectivos que se rechazan, de cualquier liga, y los de las otras ligas que no; las parejas destacadas de los demás clubes, en los dos sentidos.
4. «Lo que no se puede concluir»: lo que queda sin contraste, el suelo y el efecto detectable.

Una lista vacía dice «Ninguna.».

**Test colectivo.**

| Veredicto | Frase |
|---|---|
| se rechaza | Se rechaza: en {liga}, el trato a un mismo equipo varía entre árbitros más de lo que produce el azar. No dice qué árbitros ni qué equipos, ni indica causa ni intención: puede deberse también a cómo se asignan los árbitros a los partidos o a lo que el modelo no recoge. |
| no se rechaza | No se rechaza: los datos de {liga} son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. |
| sin contraste | Sin contraste: no pudo calcularse, por el motivo que se indica. |

Un nulo añade: «Efecto detectable 8 de cada 10 veces: que {recuento} se multipliquen por {una} o más en una sola pareja, o por {diez} o más en el 10 % de las parejas.» Si falta una cifra: «…y con una sola pareja, ni multiplicándose por 5.».

**Parejas.**

| Caso | Frase |
|---|---|
| destacada | Desviación estadística en los partidos que dirigió: la pareja supera la corrección entre todas las parejas y medidas y la réplica en las dos mitades de sus partidos. No indica causa ni intención. |
| ninguna destacada | Ninguna pareja supera la corrección y la réplica. No indica que el trato de cada pareja sea normal: con {tramo} partidos solo se vería que {recuento} se multiplican por {mas} o más, y un defecto solo si se multiplican por {menos} o menos. |
| las demás | Las demás parejas, destacadas o no, están en `parejas.csv`. Que una pareja no se destaque no indica que su trato sea normal. |

Si el efecto detectable no existe en un sentido: «…y un defecto no se vería.».

**Notas,** antes de las cifras:

- **Cobertura.** «Entran {partidos} partidos con árbitro de las cinco ligas; {sin_arbitro} quedan fuera por no tenerlo. En la Premier League, desde 2009/10. Es el árbitro de campo: no hay fuente del árbitro de VAR.»
- **Asignación.** «Asignación de los árbitros. Con lo que el modelo espera de cada partido, que no depende del árbitro, el test colectivo da {p_min} como valor p más bajo entre ligas y medidas: {lectura}.» `{lectura}` es «a unos árbitros les tocan con un mismo equipo partidos de otra clase que a otros, y un colectivo que rechace puede deberse a eso» si alguno baja de 0,05, y «no se ve que a unos árbitros les toquen partidos de otra clase que a otros» si no.
- **Suelo.** Solo si una pareja aislada no cabe: «Con {n} permutaciones el valor p de una pareja no baja de {minimo}, y con {m} pruebas en la familia una pareja solo se destaca si al menos {k} quedan a la vez en ese valor: una pareja aislada no podía destacarse.»
- **Contracción.** «El efecto de cada pareja se acerca a cero tanto más cuanto menos partidos tiene. El valor p y la réplica se calculan sin contraer.» Y, si en alguna liga y medida τ² es cero: «En {lista}, la variación entre parejas no supera la del azar y todos los efectos contraídos son cero.»
- **Lo ya visto.** «De las cifras sobre árbitros que el autor conocía antes de ver este resultado (sección 9 de `docs/hechos-verificados.md`), {k_destacadas} tocan una pareja destacada y {k_otras} una que no lo está: se presentan como comprobación de datos ya publicados, no como hallazgo. La hipótesis C y `RESULTADOS.md` ya estaban vistos.»
- **Nivel.** «Sin ningún efecto, el test colectivo rechazó entre {min} y {max} de las veces en la simulación, según la liga y la medida, y una pareja sin efecto quedó por debajo de 0,05 sin corregir entre {min_i} y {max_i} de las veces.»

## Si aparece un fallo después de ejecutar

Precisión 23. Se para, se anota antes de tocar nada y se clasifica con las cuatro clases de `DESVIACIONES.md`.

## Después de este plan

Con plan propio y con el visto bueno de Luis: el paso a nombre real y la réplica, si alguna pareja supera el listón; el barrido y las publicaciones (fase 6); el hilo de resultados.

## Adenda: lo que Claude decidió al ejecutar la parte I (12 de diciembre de 2026)

La parte I (tareas 1 a 11) se hizo solo con datos sintéticos, en commits locales de `dev`, sin push. Nada se ejecutó sobre los datos reales. Lo que el plan dejaba a quien construye, o que cambió al construir:

**Para que Luis lo vea en la puerta 2:**

1. **Frases de la lectura fijada que escribió Claude** porque el anexo las deja abiertas: la del efecto detectable cuando falta una cifra o faltan las dos; «ninguna destacada» cuando no se vería un defecto o nada; la que dice qué no se puede concluir; y la que dice que las parejas no se repiten en las robusteces. La frase del nulo de parejas se da por medida, con el tramo de 10 a 14 partidos y la razón como rango entre ligas. El sentido de una pareja («a favor» o «en contra del equipo») es el signo del efecto sin contraer, porque con τ² igual a cero el contraído es cero. Están en `lectura.py`; si no le gustan, se cambian antes de la etiqueta.
2. **«Lo ya visto» por pareja:** la marca (seudónimo y número de la cifra) va a `.superpowers/ya_visto_parejas.csv`, fuera de git; el texto solo da el recuento. Si Luis la quiere en `parejas.csv`, es una columna más antes de la etiqueta.
3. **Un contraste sin datos** (una liga o una repetición sin parejas) da «sin contraste» y no detiene la ejecución.

**Lo demás:**

- Se trabaja en `dev`, sin copia de trabajo aparte, porque los datos, fuera de git, viven en esta carpeta.
- En `de_la_liga`, `filas` cuenta filas (dos por partido) y `antes_del_inicio` y `sin_arbitro` cuentan partidos. `cargar_fusiones` rechaza además una clave unida dos veces, una cadena de uniones y una cabecera distinta.
- Las permutaciones se sacan sobre un orden canónico de las filas y no dependen del orden en que lleguen. «Igual o mayor» lleva un margen relativo de 1e-12 para el redondeo. El efecto colectivo es NaN si la media permutada es cero. `colectivo` admite la columna, para el equilibrio de la precisión 15.
- En las mitades de la réplica, a igual fecha desempata el identificador del partido. Una liga y medida sin parejas de 10 da una tabla vacía en el individual y «sin contraste» en el colectivo.
- `cobertura` parte de los saldos enteros. `candidatos` cuenta solo partidos jugados. La lista para Luis lleva, por cada pareja de claves, sus fechas y partidos y los tres nombres de la liga más parecidos.
- La simulación sortea una vez por partido con `potencia_real._recuentos` y la familia y la dispersión del ajuste. Un motor genera una sola vez las permutaciones (las de `metodo`, con la misma semilla) y las aplica a todas las simulaciones; una prueba comprueba que da los mismos valores p y la misma réplica que `metodo`.
- Sin efecto, «alguna destacada» se mide con el valor p aproximado por debajo de 0,05/m y la réplica, porque con 1.000 permutaciones el valor p no baja de 0,05/m. El efecto detectable individual simula solo los partidos del equipo de la pareja. Las rejillas van de 1,25 a 5 en el colectivo y de 1,25 a 10 en el individual, de 0,25 en 0,25, y de 0,8 a 0,1, de 0,05 en 0,05, en el defecto. El 10 % de las parejas se redondea a la mitad hacia arriba, con un mínimo de una.
- La guardia de salida reúne las claves y los nombres de `arbitros.csv` y de `arbitros_a_mano.csv` y busca cada uno como subcadena exacta. Si un nombre coincide con un texto legítimo, la ejecución se para.
- `congelado_arbitros` repite las dos órdenes de git de `congelado`, porque la de la fase 4 no admite otras rutas sin tocar código congelado.
- `comprobaciones.py` pone la anomalía a cero antes de toda simulación y de todo equilibrio, y una prueba lo comprueba. El ensayo mudo hace un cálculo entero con los árbitros barajados dentro de cada liga y temporada y con nombres de identidad.
- Las reglas de corrección para los árbitros están en `DESVIACIONES.md`: la tabla con las filas sustituidas lleva también `colectivo.csv` y `parejas.csv` con el nombre de su etiqueta, y las correcciones de árbitros van numeradas aparte.
- En la tarea 10 el código se escribió antes que sus pruebas de punta a punta, que pasaron a la primera.

## Adenda: la parte II (12 y 13 de diciembre de 2026)

La parte II (tareas 12 a 16) se hizo sobre los datos reales, solo con recuentos y simulaciones y con la anomalía puesta a cero; en commits locales de `dev`, sin push. Nadie ha visto el estadístico de ninguna pareja ni el colectivo observado de ninguna liga. Lo que salió está en «Comprobaciones a ciegas» del README del 008; aquí, lo que Claude decidió y lo que Luis tiene que ver en la puerta 2.

**Lo que no cuadra, para la puerta 2:**

1. **El reparto de los árbitros no es al azar con lo que espera el modelo** en 8 de las 15 ligas y medidas (`equilibrio.csv`), y en las expulsiones de La Liga sale al revés. La precisión 15 lo deja como nota, sin cambiar el método; el nivel sin efecto no puede medir este riesgo, porque simula con el modelo, que por construcción acierta.
2. **Una pareja aislada no cabe con 10.000 permutaciones:** m = 7.607 (`suelo.csv`). Es el caso de la Desviación 7.
3. **El efecto detectable en contra solo bajaba el recuento que favorece al equipo** (precisión 14) y nunca subía el que lo perjudica: hallazgo importante de la revisión. **Decidido por Luis el 13 de diciembre, en la puerta 2:** en el test individual se simula también el sentido «contra», con las razones de 1,25 a 10 sobre el recuento que perjudica al equipo (penaltis en contra, expulsiones propias, amarillas por falta propias); en el colectivo, no. La frase del nulo de parejas dice «que bajen» donde decía «un defecto» y gana una cláusula para el sentido en contra (`PAREJAS["en contra"]` y `PAREJAS["en contra sin detectable"]`), que son de Claude. `potencia.csv` gana 45 filas y las 120 de antes no cambian.
4. **Catorce ligas y temporadas con más del 2 % sin árbitro;** la nota de cobertura las nombra con una frase nueva de Claude.
5. **La lista de candidatos a un mismo árbitro tiene 2.727 filas,** ordenadas en cada liga por lo que se parecen los dos nombres.

**Frases que escribió Claude y que Luis tiene que ver,** además de las de la adenda de la parte I: la de los huecos de cobertura (`lectura.NOTAS["huecos"]`), las frases compuestas del resumen (`_colectivo_corto`, `_pareja_corta`) y la de «Parejas, {medida}: …».

**Lo demás:**

- La lista de candidatos lleva el nombre de cada clave y lo que se parecen (de 0 a 1), y va ordenada por eso; solo ordena, nada se casa por el nombre.
- La potencia individual se calcula con la aproximación normal, sin el suelo de las permutaciones, es decir, suponiendo la Desviación 7; el README lo dice.
- Arreglos de la revisión, con su prueba, y repetidas las tareas 13 y 14: todas las tablas de las comprobaciones salen idénticas; el ensayo cuenta ahora las parejas por tramo. Nuevo `--solo guardia`: 0 choques de 964 claves y nombres.
- Quedan como límite la semilla compartida entre recuentos, permutaciones y elección de parejas, y los tiempos medidos con un guion sin versionar.

## Adenda: la Desviación 7 (13 de diciembre de 2026)

Luis aprobó en la puerta 2 proponer la Desviación 7 y, de las tres formas de meterla que Claude le planteó, eligió sellar la versión 1.7 del protocolo sin tocar nada congelado. El sello (`PROTOCOLO.md`, `PROTOCOLO.sha256`, `DESVIACIONES.md` y el `README.md` de la raíz) va en un commit propio; la etiqueta `protocolo-v1.7` y la subida esperan a su visto bueno.

- **`congelado comprobar` deja de estar en verde, y es lo correcto:** señala `PROTOCOLO.md` y `PROTOCOLO.sha256`, y solo esos dos. La regla global del plan («al acabar cada tarea, `congelado comprobar` en verde») se lee desde hoy como «sin más diferencias que esas dos».
- **El 006 y el 007 se reproducen con el protocolo v1.6 puesto** (`git checkout metodo-v1.0 -- PROTOCOLO.md PROTOCOLO.sha256` y, después, `git checkout HEAD -- …`). Comprobado el 13 de diciembre: las dos ejecuciones salen idénticas byte a byte.
- **Lo que Claude decidió:** `congelado_arbitros` exige el protocolo idéntico a `metodo-arbitros-v1.0`, no a `protocolo-v1.7`, para no depender de una etiqueta que aún no existe; como la del 008 irá después del sello, es el mismo protocolo. Si se equivoca, cuesta poco: una prueba y una línea.
- **`metodo.N_INDIVIDUAL` pasa a 1.000.000,** con su prueba. Repetidas las tareas 13 y 14: en la 13 solo `suelo.csv` depende de ese número (el nivel usa sus propias 1.000 permutaciones y la potencia individual ya usaba la aproximación normal); m sigue en 7.607 y una pareja aislada ya puede destacarse. El ensayo mudo termina igual, con las mismas parejas por tramo, en 4.533,9 segundos en lugar de 229, con 1,08 GB de memoria como máximo.

## Adenda: la puerta 2, sin fusiones (15 de diciembre de 2026)

Luis miró la lista de 2.727 candidatos a un mismo árbitro (`.superpowers/arbitros_candidatos.csv`, fuera de git; Claude no la ha leído) y decidió que no hay ninguna fusión. `fusiones.csv` se queda con su cabecera y no se repite ninguna tarea. Para el caso de que las hubiera, Claude escribió antes, con sus pruebas, la orden `identidad.py fusiones`, que pasa a códigos lo que Luis marca en la columna `une_a` de la lista; sobre la lista sin marcar da cero fusiones y deja `fusiones.csv` igual.

**«Lo ya visto» (15 de diciembre):** Luis dijo que no conoce ninguna cifra sobre árbitros concretos. La sección 9 de `docs/hechos-verificados.md` lo dice y `ya_visto.csv` se queda con su cabecera. Con la nota fijada de entonces, el texto habría dicho «De las cifras… 0 tocan una pareja destacada y 0 una que no lo está», como si hubiera alguna. Claude añadió, con su prueba, la frase `lectura.NOTAS["ya_visto ninguna"]` («El autor no conocía ninguna cifra sobre árbitros concretos antes de ver este resultado…»), que la ejecución usa cuando `ya_visto.csv` está vacío. Es otra frase de Claude que Luis tiene que ver en la puerta 2.

**Frases y decisiones de Claude (15 de diciembre):** Luis dio por buenas, sin cambiar ninguna, las catorce frases de la lectura fijada que escribió Claude (las dos del efecto detectable del colectivo cuando falta alguna cifra; la del nulo de parejas con «que bajen» y sus dos variantes; las dos del sentido en contra; la de qué no se puede concluir; «No hay parejas destacadas que repetir.»; la de los huecos de cobertura; las tres líneas del resumen; y la de «Lo ya visto» sin cifras) y las tres decisiones que van con ellas: el sentido de una pareja sale del signo del efecto sin contraer, la marca de «Lo ya visto» por pareja va fuera de git y un test sin datos da «sin contraste». Con eso la puerta 2 queda pasada salvo el visto bueno a la etiqueta.
