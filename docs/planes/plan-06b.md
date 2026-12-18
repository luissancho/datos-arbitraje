# Plan 6b: barrido (sección 8, exploratorio)

> **Para quien lo ejecute:** en la propia sesión, tarea a tarea, con la skill superpowers:executing-plans o superpowers:subagent-driven-development. Los pasos llevan casilla (`- [ ]`). Lee antes las decisiones de Luis y las precisiones: ninguna tarea las repite.

**Estado:** escrito el 16 de diciembre de 2026 y aprobado por Luis ese mismo día, con la opción recomendada en todas sus decisiones (puerta 1). Antes de escribirlo, Luis decidió con la opción recomendada tres cosas que el plan ya no pregunta: la fase 6 se parte en dos planes (este y el 6, de publicaciones); «ciego» quiere decir aquí «fijado antes de ver ninguna celda» (D5); y el FC Barcelona entra en la rejilla como cualquier club (D4). La desviación que se propone aparte se decide en la puerta 2, con los recuentos delante. Lo que cambie al ejecutar va en las adendas.

**Objetivo:** ejecutar, en una sola ejecución de código congelado con etiqueta propia, el barrido de la sección 8 del protocolo: todo club de las cinco ligas, cada medida principal y secundaria y toda ventana de 1, 3 y 5 temporadas consecutivas, con el método de la sección 7, Benjamini-Hochberg sobre la rejilla completa y la calibración con 1.000 conjuntos simulados sin efecto. El texto lo escribe el código, y nada de lo congelado con `metodo-v1.0` ni con `metodo-arbitros-v1.0.1` se toca. Después, su hilo.

**Arquitectura:** una carpeta nueva en la raíz, `barrido/009-barrido/`, fuera de las dos etiquetas (D1), con módulos pequeños de funciones puras, cuatro scripts (comprobaciones a ciegas, calibración, ensayo mudo y ejecución única) y sus pruebas. Lee solo entradas ya congeladas de la fase 4 (`datos/modelo`, `datos/ciego` y las tablas de los análisis 003 y 004), no ajusta ningún modelo y calcula cada celda con las funciones congeladas de `arbitraje.placebos`, sin cambiarlas. La congela una etiqueta propia, `metodo-barrido-v1.0`, que se pone antes de ver ninguna celda.

**Herramientas:** Python ≥ 3.11, pandas, numpy, statsmodels, pyarrow, pytest y ruff. Ninguna dependencia nueva.

**Especificación:** `PROTOCOLO.md` v1.7 (secciones 4 a 8 y 10 a 13), `DESVIACIONES.md`, `CLAUDE.md`, los planes 4, 4b y 5 con sus adendas, y los README de `analisis/005-potencia-real/`, `analisis/006-contrastes/` y `exploratorio/008-arbitros/`. El diseño está en la sección 8: este plan no lo cambia, lo ejecuta.

**Clasificación:** exploratoria por protocolo (sección 8: «Exploratorio. […] Ningún hallazgo del barrido se presenta como confirmación»). Así lo dice cada salida: la columna `tipo` vale `exploratorio` en toda tabla y todo texto empieza por «Exploratorio.». No es fuera de protocolo: la rejilla, el método, la corrección y la calibración son los de la sección 8. No cambia `PROTOCOLO.md`, salvo la desviación que se propone aparte, que solo entra si Luis la aprueba con versión nueva del protocolo. Se decide después de ver los contrastes A, B y C, el control europeo, el cotejo de terceros y el análisis de árbitros, y antes de ver ninguna celda.

**Alcance:** seis partes y cuatro puertas de Luis.

| Parte | Tareas | Qué | Datos | Puerta que la abre |
|---|---|---|---|---|
| I | 1 a 10 | Código y pruebas | Sintéticos | Puerta 1: este plan |
| II | 11 a 16 | Rejilla, suelo, calibración, nivel, potencia, ensayo mudo y revisión | Reales, solo recuentos, agregados y simulaciones | Puerta 1 |
| III | 17 y 18 | Etiqueta `metodo-barrido-v1.0` y comprobación | Reales, solo agregados | Puerta 2 |
| IV | 19 | Ejecución única | Con nombre | Puerta 3 |
| V | 20 y 21 | Lectura y auditoría | Con nombre, en local | — |
| VI | 22 y 23 | Subida, cierre e hilo | — | Puerta 4 |

**Fuera:** las publicaciones de lo ya auditado (plan 6); descargas nuevas; el control europeo, que la sección 8 no incluye; el paso de seudónimo a nombre real y la réplica a árbitros, que no entran en el barrido; el plan exploratorio que salió del cotejo de terceros; ajustar ningún modelo, incluido el modelo sin cada club; cualquier cambio en `src/`, `tests/`, `analisis/`, `exploratorio/`, `RESULTADOS.md` o `RESULTADOS-ARBITROS.md`.

## Lo que se ha encontrado antes de escribir

Leyendo el protocolo y el código congelado, sin ningún dato. Pesa en las decisiones y en la desviación que se propone aparte.

1. **La carpeta `exploratorio/` entera está congelada** con `metodo-arbitros-v1.0.1`. `congelado_arbitros.CONGELADO` es `("exploratorio", "PROTOCOLO.md", "PROTOCOLO.sha256")` y cuenta también los ficheros que no están en la etiqueta. Una carpeta `exploratorio/009-…` haría fallar `congelado_arbitros.py comprobar` y, con ella, la reproducción del 008, que empieza por esa comprobación. De ahí D1.
2. **Suelo de los conjuntos.** Con 10.000 conjuntos, el valor p de una celda no baja de 1/10.001, y Benjamini-Hochberg solo deja pasar una celda aislada si su valor p es menor que 0,05/m, con m las celdas de la rejilla. Las dos cosas solo caben si m es 500 o menos, y casi seguro m será mucho mayor. Es el caso de la Desviación 7.
3. **Resolución de los comparables.** En una ventana de una temporada, el conjunto es una sola club-temporada comparable: basta con que la celda sea más extrema que todas sus comparables para que su valor p caiga al suelo, por pocas que sean. Sin ningún efecto, eso pasa con una frecuencia del orden de uno entre el número de comparables, mucho mayor que el suelo. Con la corrección sobre toda la rejilla, podrían destacarse celdas sin ningún efecto. Más conjuntos no lo arreglan. La calibración, que solo usa datos simulados, lo mide antes de la etiqueta.
4. **Donde decide el valor p por clubes,** que es cuando la correlación intraclase de los comparables supera 0,2, el valor p no baja de 1/(clubes comparables + 1). En el 006 fue el caso de las faltas y las amarillas por falta, con 17 clubes y un mínimo de 0,0556: esas celdas no pueden destacarse en ningún sentido.
5. **Coste.** `placebos.conjuntos` saca los conjuntos de uno en uno. Para la ejecución real basta; para 1.000 calibraciones de la rejilla entera, no. La calibración necesita una versión vectorizada del mismo procedimiento, con su prueba de equivalencia.
6. **«Lo ya visto» coincide con celdas de la rejilla.** Varias cifras de las secciones 7 y 8 de `docs/hechos-verificados.md` hablan, según parece al leerlas, de un club, una clase de recuento y una ventana que son exactamente una celda: las afirmaciones 1 y 2 (el Barcelona en 2015/16–2017/18 y en las cinco temporadas siguientes), la 3 (Barcelona y Real Madrid en 2012/13–2016/17), la 7 (el Barcelona en 2021/22), la 11 (el Real Madrid en 2024/25), quizá la 9 («desde 2022/23») y la 18 (las dos hojas de penaltis de Mister Chip; sus 28 y 15 clubes están en `fuera-de-protocolo/007-cotejo-de-terceros/objetivos.csv`). Hay que marcarlas antes de ejecutar, y la lectura de cada una la aprueba Luis (D6).

## Decisiones que son de Luis

El plan está escrito con la recomendada. D4 y D5 ya están decididas. Si Luis elige otra en las demás, se cambia lo que dice la última columna antes de empezar.

| | Decisión | Opciones | Si no es la recomendada |
|---|---|---|---|
| D1 | Dónde vive el código. Luis pidió `exploratorio/009-…`, pero esa carpeta está congelada entera (hallazgo 1) | **(a) recomendada:** carpeta nueva en la raíz, `barrido/009-barrido/`, fuera de las dos etiquetas, con un `barrido/README.md` como el de `exploratorio/`. Nada congelado cambia, y `congelado comprobar` y `congelado_arbitros.py comprobar` siguen como están. (b) `exploratorio/009-barrido/` con una corrección de mantenimiento (caso 4) para que `congelado_arbitros` vigile solo `exploratorio/008-arbitros/` y `exploratorio/README.md`: toca código congelado, pide la etiqueta `metodo-arbitros-v1.0.2` y repetir la ejecución del 008 (hora y cuarto), que tiene que salir idéntica salvo el commit. (c) `exploratorio/009-barrido/` sin tocar nada, aceptando que `congelado_arbitros.py comprobar` señale la carpeta nueva y que el 008 solo se reproduzca desde una copia de trabajo de su etiqueta (`git worktree`), como el 006 con el protocolo v1.6 | (b) añade una corrección antes de la tarea 1. (c) cambia los comandos de reproducción del 008 en `CLAUDE.md` y en su README |
| D2 | Dónde van las filas | **(a) recomendada:** `RESULTADOS-BARRIDO.md` en la raíz, escrito entero por el código del 009, con el título «Resultados exploratorios: barrido» y la frase de que los confirmatorios están en `RESULTADOS.md`; y las tablas en la carpeta del 009. `RESULTADOS.md` y `RESULTADOS-ARBITROS.md` no se tocan; el `README.md` de la raíz enlaza los tres. (b) Solo en el README y las tablas del 009 | (b) quita la tarea que escribe el fichero de la raíz |
| D3 | Qué celdas salen en la tabla publicada | **(a) recomendada:** todas, destacadas o no, con su efecto, su valor p, su p corregida, su puesto y su suelo: no publicarlas sería elegir. (b) Solo las destacadas y, de las demás, recuentos por medida y ventana | (b) cambia las columnas de `celdas.csv` y su lectura |
| D4 | El FC Barcelona en la rejilla. **Decidida:** como cualquier club, sin ranking ni sección propios. El resumen empieza por sus celdas, en los dos sentidos, y dice que usan los mismos partidos que A y B y no los sustituyen. Sus celdas de «Lo ya visto» se marcan como comprobación | — | — |
| D5 | Qué es «ciego». **Decidida:** fijado antes de ver ninguna celda. Todo el cálculo va con códigos de la capa ciega y los nombres solo se ponen al escribir; antes de la etiqueta solo hay recuentos, agregados y simulaciones. Todo texto dice que no es ciego a los nombres: la sal es pública desde el 11 de diciembre de 2026 y los resultados con nombre de las fases 4 y 5 ya se conocían | — | — |
| D6 | «Lo ya visto» en la rejilla | **(a) recomendada:** una celda toca una cifra de las secciones 7, 8 o 10 de `docs/hechos-verificados.md` si coinciden el club, la clase de recuento (penaltis o expulsiones, sean a favor, en contra o el saldo) y exactamente las temporadas. La correspondencia la propone Claude con esas secciones y con `fuera-de-protocolo/007-cotejo-de-terceros/objetivos.csv`, que son cifras de terceros, y la aprueba Luis en la puerta 2. Va en `ya_visto.csv`, con la clave de cada club en `datos/equivalencias/equipos.csv` (que es su nombre, no su código cegado), y la tabla marca cada celda con su número: aquí los clubes van con nombre y no hay seudónimo que proteger. (b) Marcar también las celdas que solapan en parte con una cifra ya vista | (b) cambia la regla de `ya_visto.csv` y multiplica las marcas |
| D7 | Repeticiones de robustez. La sección 4 dice que todo contraste que use 2019/20 o 2020/21, una liga y temporada con fuente de recambio o la completada a mano se repite sin ellas, y que el que use los penaltis de La Liga 2023/24 se repite con las estadísticas. Es una lectura del protocolo, y la decide Luis | **(a) recomendada:** las variantes de la sección 4 (`sin_publico`, `sin_recambio`, `sin_completadas` y `con_estadisticas`) en toda celda cuya ventana tenga una temporada afectada: es la lectura literal de «todo contraste», y las demás celdas no cambian con ellas. La especificación de la sección 6 con los tiros (`con_tiros`), en penaltis y expulsiones, solo en las celdas destacadas. Cada repetición rehace la familia con ella en el lugar de la principal, como en el 006, y nunca la sustituye. `sin_club` no se aplica porque la ejecución no ajusta ningún modelo. (b) Todas las repeticiones, solo en las destacadas: más barato, pero deja sin la sensibilidad que pide la sección 4 a las celdas no destacadas | (b) quita la tabla de repeticiones de la rejilla y su nota |

## Precisiones

Lo que el protocolo deja a quien construye. Luis las aprueba con el plan y no se retocan después de la etiqueta.

1. **Clubes.** Todo club con al menos una temporada que entre en la medida en alguna de las cinco ligas, según las tablas de saldos congeladas del 004 (`datos/modelo/saldos_liga_{medida}_principal.parquet`).
2. **Medidas.** Las cinco de la sección 5: saldo de penaltis y saldo de expulsiones (principales); amarillas por falta, faltas y penaltis por tiro (secundarias). Con la anomalía y la varianza esperada del 004, variante principal. No se ajusta ningún modelo. El signo positivo es el favorable al club.
3. **Temporadas.** Las que entran en la medida para su liga según `analisis/003-tasas-base/tasas.csv`, como en el 006. No se parte en los periodos A y B.
4. **Ventana.** k = 1, 3 o 5 temporadas consecutivas del calendario, todas del club en esa liga y todas dentro de la medida. Un descenso o una temporada que no entra en la medida cortan la ventana: no se salta. Es una lectura de «consecutivas»; la otra sería contar las temporadas del club en la liga saltando sus ausencias. Se toman todas, deslizando de una en una, así que se solapan: una temporada extrema puede estar en una celda de 1, tres de 3 y cinco de 5.
5. **Celda.** Un club, una medida y una ventana. Es la unidad de la rejilla y de la corrección.
6. **Método de cada celda.** El de la sección 7 con las funciones congeladas de `arbitraje.placebos`, sin cambiarlas: el estadístico tipificado; las club-temporadas comparables de los demás clubes, de cualquier temporada, en la banda de dominio en torno al dominio medio del club en la ventana, ensanchada hasta 100; 10.000 conjuntos de k club-temporadas sin reemplazo, con la semilla 2026; el valor p bilateral; el puesto y el valor p entre clubes comparables; y la correlación intraclase. El valor p que decide, y que entra en la corrección, es el de los conjuntos, o el de clubes si la correlación supera 0,2 o no está definida (plan 4, precisión 8). Los partidos del club entran en sus comparables por la fila del rival, como en el 006. Con k = 1 y la correlación por encima de 0,2, el valor p por clubes compara una temporada con el total de varias temporadas de cada club comparable: es fiel al protocolo, pero la razón de la salvaguarda, que las temporadas de un club se parecen, no toca a una sola. Lo dice una nota y es la opción (iv) de la desviación que se propone aparte.
7. **Efecto.** La anomalía media del saldo por partido, con su intervalo de confianza del 95 % por remuestreo de las temporadas del club, 10.000 veces. Con k = 1 no hay intervalo: el remuestreo de una sola temporada da siempre lo mismo, y la celda lleva «—». Con k = 3, el intervalo sale de solo tres temporadas y es tosco: lo dice una nota.
8. **Sin contraste.** Si una celda tiene menos comparables que temporadas, su fila lleva «sin contraste», con su motivo, y no entra en la corrección. Cualquier otro error detiene la ejecución sin escribir nada.
9. **Corrección.** Una sola familia de Benjamini-Hochberg, q = 0,05, con todas las celdas con valor p: cinco medidas, tres ventanas y cinco ligas, como dice la sección 8 («sobre la rejilla completa»). Se destaca una celda si su p corregida es menor que 0,05, estricto. El sentido es el signo del efecto.
10. **Suelo de cada celda.** Cada fila lleva su valor p mínimo posible (1/10.001 con los conjuntos, o 1/(clubes comparables + 1) si decide el valor p por clubes; los clubes comparables no cuentan el propio) y si una celda aislada podría destacarse con ese mínimo: `podia_destacar`, que vale sí si el mínimo es menor que 0,05/m, por la regla estricta de la precisión 9. El texto dice cuántas no podían.
11. **Calibración** (sección 8). Se simulan 1.000 conjuntos de datos con el modelo congelado y sin ningún efecto. Los recuentos de cada partido salen de lo que espera el modelo y de la familia y la dispersión de `modelo.csv`, como en el 005 y el 008: cada partido se simula una vez y, en las medidas con saldo, el del rival lleva el signo contrario; los penaltis por tiro no tienen saldo y se simula el recuento de cada equipo. La anomalía es lo simulado menos lo esperado; la varianza esperada no cambia. El Elo, el dominio y, por tanto, los comparables de cada celda quedan fijos. Cada conjunto pasa por la rejilla entera y por su corrección. Se publica, por medida y ventana y en total: la media de celdas que superan la corrección, los percentiles 5 y 95, y la proporción de conjuntos en que se destaca alguna. La simulación usa la semilla 2026, en una corriente distinta de la de los conjuntos (`numpy.random.SeedSequence(2026).spawn`).
12. **La calibración se hace antes de la etiqueta.** Solo usa datos simulados, como el nivel del 008, así que es a ciegas. Su tabla, `calibracion.csv`, es una entrada de la ejecución, como `por_club.csv` lo fue en el 006, y la lectura fijada la pone junto a los hallazgos.
13. **Qué valor p decide, en la calibración.** En los datos simulados los clubes no se parecen de una temporada a otra, así que la correlación intraclase no superaría 0,2 y siempre decidiría el valor p de los conjuntos. Para que la calibración siga el mismo camino que la ejecución, antes de la etiqueta se calcula la correlación intraclase de los comparables de cada celda con las anomalías reales de los demás clubes: es la de la sección 7, de los comparables y sin el club, la misma clase de agregado que el 005 miró a ciegas. De cada celda solo se guarda si decide el valor p por clubes, sí o no, nunca el valor de la correlación, y fuera de git: `datos/barrido/decide.parquet`, con su huella entre las entradas (`datos/barrido/` se añade a `.gitignore`; no va en `datos/modelo/`, cuyas tablas vigila `congelado`). A git y al chat solo van recuentos por medida y ventana (`decide.csv`). La calibración usa la decisión de cada celda. Ningún estadístico de ninguna celda se calcula. Con la sal pública, quien viera la correlación de muchas celdas a la vez podría deducir la de un club concreto: por eso no se guarda (D5).
14. **Implementación vectorizada para la calibración.** La calibración saca los conjuntos con una versión vectorizada del mismo procedimiento: mismos tamaños, sin reemplazo, 10.000 por celda, y los mismos índices en los 1.000 conjuntos simulados. Una prueba sintética comprueba que da el mismo valor p que `placebos.valor_p` cuando el resultado no depende del azar (el conjunto es el de todas las comparables, o el estadístico queda por encima o por debajo de todas) y la misma distribución en los demás casos. La ejecución real usa `placebos` sin cambiar nada, salvo que la desviación aprobada pida más conjuntos y el coste medido no quepa; entonces se decide en la puerta 2.
15. **Nivel.** De la calibración salen, por medida y ventana, la proporción de celdas sin efecto con un valor p sin corregir menor que 0,05, contada solo en las celdas en que deciden los conjuntos (donde decide el valor p por clubes con 19 clubes comparables o menos no puede bajar de 0,05, y su tasa se da aparte, sin margen), y la proporción de conjuntos simulados en que se destaca alguna celda. La primera no ve el problema de la cola en las ventanas de una temporada (hallazgo 3); lo ve la segunda. Benjamini-Hochberg sin ningún efecto solo deja destacar alguna en una proporción de conjuntos no mayor que q = 0,05. Se para si la primera queda fuera de 0,02 a 0,10 en alguna medida y ventana, o si la segunda pasa de 0,07: q = 0,05, con un margen para el error de simular solo 1.000 veces. Que sea q sale de que, sin ningún efecto y con dependencia positiva entre celdas, que es la de ventanas que se solapan, Benjamini-Hochberg no deja destacar ninguna más que una proporción q de las veces. Lo que salga va a la puerta 2 como desviación aparte.
16. **Potencia.** Como en el 005 y el 008. Hasta 20 celdas por medida, ventana y liga, elegidas por su código con la semilla 2026 y sin mirar ninguna medida. A cada una se le multiplica por una razón el recuento que favorece al club y, aparte, el que lo perjudica (el sentido «contra» que Luis pidió en el plan 5), con la rejilla de 1,25 a 5 de 0,25 en 0,25 y 200 simulaciones por punto. Los comparables son los reales, reunidos en un umbral, como en el 005: por conjuntos o, donde decide el valor p por clubes, por clubes. Se destaca si su valor p queda por debajo de 0,05/m, como si fuera la única celda. Con el suelo de 10.000 conjuntos, si m pasa de 500 la potencia es nula: se dice así, y se calcula también con la desviación, si Luis la aprueba.
17. **Lo ya visto,** según D6. En la puerta 2, Claude pregunta a Luis si conoce otras cifras de clubes de las cinco ligas que no estén en las secciones 7 y 8. Las que diga van a una sección 10 nueva de `docs/hechos-verificados.md`, «Lo ya visto del barrido», con su fuente (la que no la tenga, en una lista aparte, debajo, porque `tests/test_hechos.py` exige dirección en toda fila de tabla), y a `ya_visto.csv`: `numero, liga, clave_equipo, medida, temporadas`.
18. **Nombres.** Todo el cálculo va con los códigos de la capa ciega. Los nombres de los clubes salen de `datos/equivalencias/equipos.csv` con la sal publicada, solo al escribir las salidas (`arbitraje.desvelado`, como en el 006). Con nombre salen solo `RESULTADOS-BARRIDO.md`, `celdas.csv` y `robustez.csv`. Ningún código de la capa ciega en una salida con nombre. `celdas.csv` y `robustez.csv` llevan la columna `publicado`, en «no», como las demás tablas, y su marca sigue el plan 6 (D1).
19. **Qué se enseña en el chat.** Antes de la etiqueta, solo los agregados de las tareas 11 a 14: recuentos de la rejilla por liga, medida y ventana, suelo, decisiones de `decide.csv` por medida y ventana, calibración, nivel, rangos de potencia entre tres celdas o más, tiempos y memoria, y la correspondencia de «Lo ya visto», que sale de cifras de terceros. Ningún estadístico, valor p, puesto ni efecto de ninguna celda real. Después de la ejecución, lo que dicen las tres salidas.
20. **El texto lo escribe el código,** con las frases del anexo, fijadas antes de ver nada. Empieza por «Exploratorio.» y, después, el resumen en este orden: lo que no respalda la sospecha que motiva el trabajo; lo que la respaldaría; lo demás, en cualquier sentido y con cualquier club; lo que no se puede concluir. La calibración va junto al número de celdas destacadas, antes de la lista. Una desviación desfavorable se publica igual que una favorable, y la de un club cualquiera igual que la del FC Barcelona. Las celdas van en el orden de la rejilla (liga, club, medida, ventana), nunca por resultado.
21. **Una sola ejecución,** todo o nada, como en las fases 4 y 5: calcula en memoria, escribe en ficheros temporales y renombra al final. La precede un ensayo mudo sobre la capa ciega con un conjunto simulado de la calibración en lugar de las anomalías reales, que solo escribe recuentos: si termina, errores por nombre de excepción, filas incoherentes (un valor p fuera de (0, 1], un valor no finito, una p corregida menor que su p sin corregir), celdas por medida y ventana, segundos y memoria máxima (medida con `/usr/bin/time -l`, fuera del código, como en el 008).
22. **Terminal.** Hasta la etiqueta, solo agregados, con `agregados.decir`. En la ejecución, líneas de avance sin cifras.
23. **Fallo después de ejecutar.** Las reglas de «Correcciones posteriores al desvelado» de `DESVIACIONES.md`, con sus cuatro clases, aplicadas al barrido como se hizo con los árbitros: la etiqueta nueva es `metodo-barrido-v1.0.N` y la que cambia es `congelado_barrido.ETIQUETA`; las filas sustituidas se conservan en `RESULTADOS-BARRIDO.md` y `celdas.csv` original se guarda con el nombre de su etiqueta; la entrada se titula «Corrección N (barrido)» y se numera aparte. Las reglas se escriben en `DESVIACIONES.md` en la tarea 10, antes de la etiqueta. Como el análisis ya es exploratorio, en el caso 3 se dice que el cambio se decidió después de ver resultados y se publican los dos.

## Desviación que se propone aparte

La sección 8 se puede ejecutar como está escrita. Pero los hallazgos 2 a 4 pueden hacer que lo que promete, «cuántas celdas superarían el umbral por azar», salga muy distinto de lo que dice q = 0,05, o que ninguna celda pueda destacarse. Los recuentos que lo deciden salen de la parte II sin mirar ninguna celda: m y el suelo (tarea 11); qué valor p decide en cada celda (tarea 12); y la calibración y el nivel (tarea 12).

**Si hace falta, Desviación 8 (protocolo v1.8),** con una o varias de estas opciones. Se redacta en la puerta 2, con las cifras delante:

- **(i) No cambiar nada** y publicar la calibración al lado, que es lo que pide la sección 8. Vale si la calibración sale dentro de lo que dice q.
- **(ii) Más conjuntos,** como la Desviación 7, para que una celda aislada pueda destacarse. Arregla el hallazgo 2 y empeora el 3: con un millón de conjuntos, una celda de una temporada que sea la más extrema de sus comparables, cosa que pasa por azar, caería a una millonésima y se destacaría ella sola. **Solo es admisible junto con (iii).** El coste lo mide el ensayo; si no cabe con `placebos`, la ejecución usaría la versión vectorizada de la precisión 14.
- **(iii) En las ventanas de una temporada, el valor p por puesto entre las club-temporadas comparables,** uno más las comparables tan extremas o más, entre las comparables más uno. No baja de lo que esas comparables permiten saber. Arregla el hallazgo 3 en la ventana en que más pesa.
- **(iv) En las ventanas de una temporada, sin la regla de la correlación intraclase** (precisión 6): decide siempre el valor p de los conjuntos, o el de (iii) si se aprueba.

El hallazgo 4 no es un fallo de nivel sino de potencia. No se cambia: el texto dice cuántas celdas no podían destacarse.

**Se calibra antes de sellar.** La calibración es a ciegas, así que cada opción candidata se calibra con el código de la parte I, detrás de un parámetro que solo existe hasta la puerta 2, y Luis tiene delante la calibración y el nivel de cada una. Así no hace falta una versión 1.9 si la elegida sale mal. Si Luis aprueba una desviación, se anota en `DESVIACIONES.md` y se sella la versión 1.8 con su etiqueta (con su visto bueno, como las anteriores); el código queda solo con la opción elegida, con su prueba, y se repiten las tareas 11 a 14. La entrada dirá que se decidió después de ver los resultados de las fases 4 y 5 y antes de ver ninguna celda. Con el protocolo v1.8, `congelado_arbitros.py comprobar` señalará `PROTOCOLO.md` y `PROTOCOLO.sha256`, y solo esos, y el 008 se reproducirá con el protocolo v1.7 puesto (`git checkout metodo-arbitros-v1.0.1 -- PROTOCOLO.md PROTOCOLO.sha256`, y después `git checkout HEAD --` de los dos), como el 006 con el v1.6. Lo dirán su README y los comandos de `CLAUDE.md`.

## Restricciones globales

- **Antes de la etiqueta `metodo-barrido-v1.0`, ningún resultado de ninguna celda real:** ni estadístico, ni valor p, ni puesto, ni efecto, con código o con nombre; ni en una tabla, ni en el terminal, ni en un mensaje, ni en un fichero fuera de git. Ningún guion de usar y tirar lee anomalías por club. Las anomalías reales solo se leen de dos formas, y ninguna usa los partidos del club de la celda: la correlación intraclase de sus comparables (precisión 13), que se guarda como sí o no fuera de git y sale como recuento; y los comparables reales reunidos en un umbral para la potencia (precisión 16), como en el 005.
- **Lo congelado no se toca.** Al acabar cada tarea, `python -m arbitraje.congelado comprobar` señala `PROTOCOLO.md` y `PROTOCOLO.sha256`, y solo esos, y `python exploratorio/008-arbitros/congelado_arbitros.py comprobar` sigue en verde; si se sella la versión 1.8, también este señala esos dos, y solo esos.
- Las pruebas usan datos sintéticos y la sal `sal-de-prueba`. Ninguna prueba lee `datos/ciego/`, `datos/modelo/` ni `datos/intermedio/`. Se ejecutan con `pytest barrido`; `.github/workflows/pruebas.yml` gana ese paso.
- Valores del protocolo, sin cambios: ventanas de 1, 3 y 5 temporadas; banda de 0,5 desviaciones típicas, en pasos de 0,1, hasta 100 comparables; 10.000 conjuntos; semilla 2026; correlación intraclase límite de 0,2; Benjamini-Hochberg con q = 0,05; 1.000 conjuntos simulados en la calibración.
- Toda cifra sale de código versionado. Ninguna se escribe a mano en `RESULTADOS-BARRIDO.md` ni en un README. La prosa que afirma algo de una tabla lleva su comprobación.
- Ningún texto usa las palabras de `arbitraje.VOCABULARIO_VETADO` ni atribuye intención.
- Identificadores en español sin tildes; textos y commits en español; primero la prueba que falla; `ruff check .` limpio.
- Commits locales en `dev`, por ruta, nunca `git add -A`. `git push`, etiquetas y fusiones, solo con el visto bueno expreso de Luis cada vez.
- Durante la parte IV no hay otra sesión de Claude abierta en la carpeta.
- Órdenes con `.venv/bin/python` y `.venv/bin/pytest`.

## Focos de revisión

1. **Una ventana que salta un descenso** o una temporada fuera de la medida. Prueba en la tarea 2.
2. **El club entre sus propias comparables,** en alguna temporada. Tienen que quedar fuera todas las suyas, no solo las de la ventana. Prueba en la tarea 3.
3. **La calibración y la ejecución siguen caminos distintos:** otro valor p que decide, otra familia u otro umbral. Prueba en la tarea 4.
4. **La corriente de la simulación y la de los conjuntos comparten estado,** y el resultado depende del orden de las celdas. Prueba en la tarea 4.
5. **Un código de la capa ciega en una salida con nombre,** también en un mensaje de error. Prueba en la tarea 6.
6. **Se ejecuta con código o entradas que no son los congelados,** de cualquiera de las tres etiquetas. La ejecución se detiene y lo dice. Prueba en la tarea 8.

## Mapa de ficheros

| Fichero | Responsabilidad |
|---|---|
| `barrido/README.md` (nuevo) | Qué entra en la carpeta y por qué está fuera de `exploratorio/` (D1) |
| `barrido/009-barrido/README.md` (nuevo) | Pregunta, clasificación, datos, método y lectura fijada; después, resultado, auditoría y veredicto |
| `barrido/009-barrido/rejilla.py` | Clubes, temporadas que entran y ventanas de cada club y medida |
| `barrido/009-barrido/metodo.py` | Una celda con `arbitraje.placebos`, el valor p que decide, el suelo y la corrección sobre la rejilla |
| `barrido/009-barrido/calibracion.py` | Simulación sin efecto, conjuntos vectorizados, decisión por celda, calibración y nivel |
| `barrido/009-barrido/potencia.py` | Efecto detectable por medida, ventana y liga, en los dos sentidos |
| `barrido/009-barrido/lectura.py` | Frases fijadas y texto de `RESULTADOS-BARRIDO.md` |
| `barrido/009-barrido/congelado_barrido.py` | Las tres etiquetas: fase 4 y árbitros intactos, y el método del barrido idéntico al suyo |
| `barrido/009-barrido/comprobaciones.py` | Los agregados de la parte II: rejilla, suelo, decisión, calibración, nivel y potencia |
| `barrido/009-barrido/ensayo.py` | El ensayo mudo, con un conjunto simulado |
| `barrido/009-barrido/ejecucion.py` | La ejecución única, todo o nada |
| `barrido/009-barrido/ya_visto.csv` | Las celdas que tocan una cifra ya vista (D6) |
| `barrido/009-barrido/test_*.py`, `datos_de_prueba.py`, `conftest.py` | Pruebas con datos sintéticos |
| `barrido/009-barrido/rejilla.csv`, `suelo.csv`, `decide.csv`, `calibracion.csv`, `nivel.csv`, `potencia.csv`, `ensayo.csv`, `entradas.csv` | Lo que se escribe antes de la etiqueta |
| `barrido/009-barrido/celdas.csv`, `robustez.csv` y `RESULTADOS-BARRIDO.md` en la raíz | Lo que escribe la ejecución única |
| `DESVIACIONES.md` | Las reglas de corrección del barrido (tarea 10) y, si se aprueba, la Desviación 8 |
| `docs/hechos-verificados.md` | La sección 10, «Lo ya visto del barrido» (puerta 2) |
| `.github/workflows/pruebas.yml` | El paso `pytest -v barrido` |
| `.gitignore` | `datos/barrido/`, donde va `decide.parquet` (precisión 13) |
| `README.md`, `CLAUDE.md` | Enlace a `RESULTADOS-BARRIDO.md` (D2), estado y comandos |

---

# Parte I: código y pruebas, con datos sintéticos

### Tarea 1: andamiaje

- [ ] **Paso 1:** `git status` y `git log -3`: nada de otra sesión a medias.
- [ ] **Paso 2:** prueba que falla: la carpeta existe, `pytest barrido` encuentra sus pruebas y `congelado comprobar` y `congelado_arbitros.py comprobar` no cambian con ella.
- [ ] **Paso 3:** `barrido/README.md`, `barrido/009-barrido/README.md` con «Pregunta», «Clasificación», «Datos» y «Método» (las precisiones), `datos_de_prueba.py` (una capa sintética de dos ligas, con descensos y temporadas fuera de la medida) y el paso de GitHub. Commit `Barrido: andamiaje`.

### Tarea 2: la rejilla

- [ ] **Paso 1:** pruebas que fallan: una ventana de 3 no salta un descenso; una temporada fuera de la medida corta la ventana; un club con cuatro temporadas seguidas tiene cuatro ventanas de 1, dos de 3 y ninguna de 5; cada medida usa sus temporadas de `tasas.csv`.
- [ ] **Paso 2:** `rejilla.py`. Commit `Barrido: rejilla de clubes, medidas y ventanas`.

### Tarea 3: una celda y la corrección

- [ ] **Paso 1:** pruebas que fallan: con los mismos datos, una celda de k temporadas da el mismo estadístico, valor p, puesto, valor p por clubes y correlación que `placebos.contraste` del 006 con ese club y esas temporadas; las club-temporadas del club quedan fuera de sus comparables, todas; decide el valor p por clubes si la correlación pasa de 0,2 o no está definida; con k = 1 no hay intervalo; menos comparables que temporadas da «sin contraste»; el suelo y `podia_destacar` salen de m; Benjamini-Hochberg con `arbitraje.correccion` sobre todas las celdas con valor p.
- [ ] **Paso 2:** `metodo.py`. Commit `Barrido: celda, suelo y corrección`.

### Tarea 4: calibración y nivel

- [ ] **Paso 1:** pruebas que fallan: la versión vectorizada da el mismo valor p que `placebos.valor_p` en los casos que no dependen del azar y la misma distribución en los demás (precisión 14); cada partido se simula una vez y el rival lleva el signo contrario; la simulación y los conjuntos no comparten estado, y cambiar el orden de las celdas no cambia nada; la calibración usa la decisión de `decide.csv`, la misma familia y el mismo umbral que la ejecución; las salidas son las de la precisión 11 y las tasas de la 15.
- [ ] **Paso 2:** `calibracion.py`. Commit `Barrido: calibración y nivel`.

### Tarea 5: potencia

- [ ] **Paso 1:** pruebas que fallan: el efecto multiplica solo el recuento que se pide; las celdas se eligen por su código, sin mirar ninguna medida; la razón detectable es la primera de la rejilla que llega a 0,8; sin ninguna razón que llegue, la fila lo dice.
- [ ] **Paso 2:** `potencia.py`. Commit `Barrido: potencia`.

### Tarea 6: nombres, guardia y «Lo ya visto»

- [ ] **Paso 1:** pruebas que fallan: las salidas llevan el nombre de cada club y ningún código de la capa ciega, tampoco en un mensaje de error; una celda que coincide en club, medida y temporadas con una fila de `ya_visto.csv` lleva su número, y una que solo solapa, no.
- [ ] **Paso 2:** el código. Commit `Barrido: nombres y lo ya visto`.

### Tarea 7: lectura fijada y `RESULTADOS-BARRIDO.md`

- [ ] **Paso 1:** pruebas que fallan, con resultados inventados: el orden del resumen; las celdas del FC Barcelona van primero, en los dos sentidos; la calibración va junto al número de destacadas; una lista vacía dice «Ninguna.»; las celdas van en el orden de la rejilla; ninguna palabra vetada.
- [ ] **Paso 2:** `lectura.py`, con las frases del anexo. Commit `Barrido: lectura fijada`.

### Tarea 8: congelado de las tres etiquetas

- [ ] **Paso 1:** pruebas que fallan: `congelado_barrido.exigir` se detiene si algo de la fase 4 difiere de `metodo-v1.0` (salvo el protocolo), si `exploratorio/` difiere de `metodo-arbitros-v1.0.1` (salvo el protocolo), o si `barrido/` y el protocolo difieren de `metodo-barrido-v1.0`; también si alguna entrada tiene otra huella que la anotada en `entradas.csv`. Quedan libres lo que escribe la ejecución (`celdas.csv`, `robustez.csv`) y el README del 009, que rellena la tarea 21; `RESULTADOS-BARRIDO.md` está fuera de la carpeta. `congelado_barrido.py anotar` escribe `entradas.csv` con las huellas de todo lo que lee la ejecución, incluidos `datos/barrido/decide.parquet` y `calibracion.csv`.
- [ ] **Paso 2:** `congelado_barrido.py`. Commit `Barrido: congelado`.

### Tarea 9: el cálculo entero, la ejecución única y el ensayo mudo

- [ ] **Paso 1:** pruebas que fallan, de punta a punta con la capa sintética y la sal de prueba: la ejecución escribe sus tres salidas o ninguna; un error a medias no deja nada; con `--fecha` se reproduce byte a byte; el ensayo solo escribe recuentos; y una celda desviada a propósito recorre el camino de las destacadas y de sus repeticiones, que el ensayo con datos simulados casi nunca recorre.
- [ ] **Paso 2:** `ejecucion.py` y `ensayo.py`. Commit `Barrido: ejecución única y ensayo mudo`.

### Tarea 10: reglas de corrección y cierre de la parte I

- [ ] **Paso 1:** las reglas de la precisión 23 en `DESVIACIONES.md`, en el párrafo que ya lleva las de los árbitros.
- [ ] **Paso 2:** `pytest barrido`, `pytest exploratorio`, `pytest fuera-de-protocolo`, `pytest -q`, `ruff check .` y las dos comprobaciones de congelado. Estado en `CLAUDE.md` y adenda. Commit `Barrido: parte I`.

# Parte II: sobre los datos reales, solo recuentos, agregados y simulaciones

Se abre con la puerta 1. Ningún paso calcula ni muestra el estadístico, el valor p, el puesto ni el efecto de ninguna celda real.

### Tarea 11: rejilla y suelo

- [ ] **Paso 1:** `git status` y `git log -3`: nada de otra sesión a medias.
- [ ] **Paso 2:** `.venv/bin/python barrido/009-barrido/comprobaciones.py --solo rejilla` y `--solo suelo`. Esperado: `rejilla.csv` (celdas por liga, medida y ventana) y `suelo.csv` (m y cuántas celdas tendrían que estar a la vez en el mínimo para que se destaque alguna). Claude dice a Luis m y si cabe una celda aislada.
- [ ] **Paso 3:** commit `Barrido: rejilla y suelo sobre los datos`.

### Tarea 12: decisión, calibración, nivel y potencia

- [ ] **Paso 1:** `--solo decide` (precisión 13). Esperado: `datos/barrido/decide.parquet`, fuera de git, y `decide.csv`, con cuántas celdas tendrían decidiendo el valor p por clubes, por medida y ventana.
- [ ] **Paso 2:** `--solo calibracion` con 10 conjuntos simulados, para medir el tiempo; con él, Claude dice a Luis lo que tardarían los 1.000. Si pasa de un día, se para y se lleva a Luis antes de seguir.
- [ ] **Paso 3:** `--solo calibracion` con 1.000 conjuntos y `--solo potencia`. Esperado: `calibracion.csv`, `nivel.csv` y `potencia.csv`, con lo que tardan.
- [ ] **Paso 4:** si el nivel sale fuera de la precisión 15, se para. Una comprobación exploratoria y a ciegas, como `causa.py` del 005, busca la causa con agregados y simulaciones, sin usar las anomalías del club de ninguna celda; lo que salga va a la puerta 2 como desviación aparte, y el método no se toca sin ella.
- [ ] **Paso 5:** README del 009: las tablas y su lectura, con lo que no cuadre lo primero. Commit `Barrido: decisión, calibración, nivel y potencia`.

### Tarea 13: ensayo mudo

- [ ] **Paso 1:** `/usr/bin/time -l .venv/bin/python barrido/009-barrido/ensayo.py`. Esperado: todo termina, sin errores ni incoherencias.
- [ ] **Paso 2:** si algo falla, se arregla con su prueba sintética y se repite. Para ver el motivo solo se usa el nombre de la excepción.
- [ ] **Paso 3:** anotar en el README cuánto tarda la ejecución y la memoria máxima. Commit `Barrido: ensayo mudo`.

### Tarea 14: «Lo ya visto»

- [ ] **Paso 1:** Claude propone `ya_visto.csv` con las secciones 7 y 8 de `docs/hechos-verificados.md` y `objetivos.csv` del 007, según D6: número, liga, club, medida y temporadas, solo de cifras de terceros. No se cruza con ningún resultado.
- [ ] **Paso 2:** commit `Barrido: lo ya visto, propuesta`. Luis la revisa en la puerta 2.

### Tarea 15: revisión independiente

- [ ] **Paso 1:** un revisor aparte, que no ha escrito el código, recibe este plan, las secciones 7 y 8 del protocolo y la carpeta `barrido/`, sin los datos. Mira los focos de revisión y que el código haga lo que dicen las precisiones. Se le pide un veredicto y hallazgos con fichero y línea.
- [ ] **Paso 2:** cada hallazgo se arregla con su prueba o se anota como límite. Si un arreglo toca un cálculo, se repiten las tareas 11 a 13.
- [ ] **Paso 3:** commit `Barrido: arreglos de la revisión independiente`.

### Tarea 16: cierre de la parte II

- [ ] **Paso 1:** todas las pruebas, `ruff check .` y las dos comprobaciones de congelado, como dice la restricción global.
- [ ] **Paso 2:** `.venv/bin/python barrido/009-barrido/congelado_barrido.py anotar`: `entradas.csv` con las huellas de las entradas. Si después cambia alguna, se anota de nuevo y se dice por qué.
- [ ] **Paso 3:** estado en `CLAUDE.md` y adenda de este plan. Commit `Barrido: listo para la puerta 2`.

## Puerta 2 (Luis): antes de la etiqueta

Luis tiene delante el README del 009 con la rejilla, el suelo, la decisión por celda, la calibración, el nivel, la potencia, el ensayo, el veredicto de la revisión, la lectura fijada y la propuesta de «Lo ya visto». Claude le pregunta, por separado y nombrando cada cosa:

1. Si la correspondencia de `ya_visto.csv` es correcta (D6).
2. Si conoce otras cifras de clubes de las cinco ligas que no estén en las secciones 7 y 8, con su fuente si la tiene (precisión 17).
3. Si se propone la Desviación 8, y con qué opción, con m, el suelo, la calibración y el nivel delante. Si sí: `DESVIACIONES.md`, protocolo v1.8 sellado con su etiqueta (con su visto bueno), el código con su prueba y repetición de las tareas 11 a 14.
4. Si da por buenas las frases de la lectura fijada que escribió Claude.
5. El visto bueno a la etiqueta `metodo-barrido-v1.0`.

# Parte III: la etiqueta

### Tarea 17: etiqueta `metodo-barrido-v1.0`

Cada paso con el visto bueno expreso de Luis.

- [ ] **Paso 1:** `git push origin dev` y esperar a las pruebas de GitHub en verde, con el paso nuevo.
- [ ] **Paso 2:** fusión de `dev` en `master`.
- [ ] **Paso 3:** `git tag -a metodo-barrido-v1.0 -m "Método del barrido congelado antes de ver ninguna celda"` sobre el último commit de `dev` y `git push origin metodo-barrido-v1.0`.
- [ ] **Paso 4:** comprobar contra GitHub que la etiqueta apunta a ese commit y está dentro de `origin/master`, y que `metodo-v1.0`, `metodo-arbitros-v1.0.1` y las etiquetas del protocolo siguen donde estaban.

### Tarea 18: comprobación con el código etiquetado

- [ ] **Paso 1:** `congelado_barrido.py comprobar`, `congelado_arbitros.py comprobar` y `python -m arbitraje.congelado comprobar`. Esperado: el primero en verde; el tercero señalando solo el protocolo; el segundo en verde, o, si se selló la versión 1.8, señalando solo el protocolo.
- [ ] **Paso 2:** el 006 y el 007 se siguen reproduciendo: con el protocolo v1.6 puesto, `contrastes.py --fecha 2026-12-11`, después `cotejo_de_terceros.py --fecha 2026-12-11 --commit ca6763e` y, si ya hay hilos marcados, al final `publicaciones/marcar.py --aplicar` (plan 6, D1); `git status` sin cambios. La reproducción del 008, de hora y cuarto, no se repite: `congelado_arbitros.py comprobar` dice que nada de lo que lee ha cambiado.
- [ ] **Paso 3:** si algo cambia, no hay ejecución: se informa a Luis y la etiqueta se rehace con su visto bueno.

## Puerta 3 (Luis): la ejecución

Un visto bueno expreso. Ninguna otra sesión abierta en la carpeta.

# Parte IV: la ejecución única

### Tarea 19: la ejecución única

- [ ] **Paso 1:** `.venv/bin/python barrido/009-barrido/ejecucion.py`, una vez. Esperado: líneas de avance sin cifras y, al terminar, `RESULTADOS-BARRIDO.md`, `celdas.csv` y `robustez.csv`.
- [ ] **Paso 2:** si se detiene antes de escribir, no se ha visto nada: precisión 23, caso 1.
- [ ] **Paso 3:** repetirla con `--fecha` igual a la de la ejecución: `git status` no enseña ningún cambio nuevo. Las pruebas y las tres comprobaciones de congelado, en verde.
- [ ] **Paso 4:** commit local, por ruta, `Barrido: resultado de la ejecución única`. Sin push.

# Parte V: lectura y auditoría, en local

### Tarea 20: lectura

- [ ] **Paso 1:** Claude lee a Luis `RESULTADOS-BARRIDO.md` en el orden de su resumen. Cada cifra con su denominador (partidos y temporadas), sus comparables (club-temporadas y clubes, con su banda) y su probabilidad corregida sobre la rejilla, y la calibración al lado.
- [ ] **Paso 2:** ningún cálculo nuevo. Lo que Luis pida fuera de las salidas se clasifica antes y espera a su propio plan.

### Tarea 21: auditoría y «Lo ya visto»

- [ ] **Paso 1:** skill `auditoria-anomalia`, con sus comprobaciones anotadas en el README del 009: reproducción; segunda fuente (en las celdas destacadas, cuántos de sus partidos están en `analisis/002-cotejo-fuentes/discrepancias_cegadas.csv` y en qué sentido, por medida, sin listar partidos); comparaciones múltiples (la rejilla entera, m, el suelo y la calibración); robustez (D7); la explicación inocente más fuerte para cada celda destacada, en los dos sentidos; vocabulario.
- [ ] **Paso 2:** cotejo con `ya_visto.csv` (D6): lo que reproduzca una cifra ya vista se presenta como comprobación.
- [ ] **Paso 3:** «Resultado», «Auditoría» y «Veredicto» del README del 009, con lo que no respalde la sospecha lo primero, escritos con un script de usar y tirar que copia cada cifra de las salidas y se detiene si alguna no está. Commit local `Barrido: auditoría y veredicto`.

## Puerta 4 (Luis)

Luis lee `RESULTADOS-BARRIDO.md`, el README del 009 y el veredicto, y da el visto bueno a subir. El repositorio es público y las celdas llevan el nombre de los clubes.

# Parte VI: subida, cierre e hilo

### Tarea 22: subida y estado

- [ ] **Paso 1:** `README.md` de la raíz con el enlace a `RESULTADOS-BARRIDO.md` (D2) y estado en `CLAUDE.md`. Commit `Barrido: cierre del plan 6b`.
- [ ] **Paso 2:** con el visto bueno de Luis, `git push origin dev` y fusión en `master`. Comprobar contra GitHub que las salidas son las locales y que las etiquetas siguen donde estaban.

### Tarea 23: el hilo del barrido

- [ ] **Paso 1:** `publicaciones/005-barrido.md`, con `hilo-arbitraje` y las herramientas y reglas del plan 6: «Exploratorio.» en el primer tuit, la calibración junto a cada hallazgo, las salvedades de la auditoría del 009 dentro del hilo, y que no es ciego a los nombres (D5).
- [ ] **Paso 2:** `publicaciones/comprobar.py 005`, revisión aparte como en el plan 6, y Luis lee el texto. La subida, con su visto bueno. El hilo lo publica Luis; la anotación sigue la tarea 13 del plan 6.

---

## Anexo: la lectura fijada

Texto exacto de `lectura.py`. Los huecos van entre llaves. «{recuento}» es el de `arbitraje.lectura.RECUENTO_FAVORABLE`.

**Entrada.**

> Exploratorio. El barrido es exploratorio por protocolo (sección 8): mira, en todo club de las cinco ligas, cada medida y toda ventana de 1, 3 y 5 temporadas, si el trato se aparta de lo esperable para un equipo de su nivel. Ningún hallazgo se presenta como confirmación: es una hipótesis que habría que confirmar con partidos que no se hayan usado para encontrarla. El método se fijó antes de ver ninguna celda, pero no es ciego a los nombres: la sal es pública desde el 11 de diciembre de 2026, y los contrastes A, B y C y el análisis de árbitros ya se conocían. Los contrastes confirmatorios están en `RESULTADOS.md`.

**Hallazgos y calibración,** juntos y antes del resumen:

> De {m} celdas con valor p, superan la corrección {destacadas}, de {pares} parejas distintas de club y medida. Sin ningún efecto, en {n_sim} conjuntos simulados superaron la corrección {media} celdas de media (entre {p5} y {p95} en el 90 % central), y en {proporcion} de los conjuntos se destacó alguna.

**Títulos del resumen,** en este orden:

1. «Lo que no respalda la sospecha que motiva el trabajo»: «FC Barcelona: {n} celdas con valor p, {sin_destacar} sin destacar.», por medida; y las celdas del FC Barcelona destacadas con efecto desfavorable.
2. «Lo que la respaldaría»: las celdas del FC Barcelona destacadas con efecto favorable.
3. «Lo demás, en cualquier sentido y con cualquier club»: las celdas destacadas de los demás clubes, en los dos sentidos.
4. «Lo que no se puede concluir»: lo que queda sin contraste, las celdas que no podían destacarse y el efecto detectable.

Una lista vacía dice «Ninguna.». Bajo el primer título va siempre: «Las celdas del FC Barcelona usan los mismos partidos que los contrastes A y B de `RESULTADOS.md`: no son una comprobación independiente y no los sustituyen.»

**Cada celda destacada.**

| Sentido | Frase |
|---|---|
| favorable | Se destaca: {club}, {medida}, {temporadas}. Trato más favorable que el esperable para un equipo de su nivel: {efecto} por partido en {partidos} partidos; p corregida {p_corregida} sobre {m} celdas; puesto {puesto} de {clubes}. Exploratorio: no indica causa ni intención y habría que confirmarlo con otros partidos. |
| desfavorable | Se destaca: {club}, {medida}, {temporadas}. Trato menos favorable que el esperable para un equipo de su nivel: {efecto} por partido en {partidos} partidos; p corregida {p_corregida} sobre {m} celdas; puesto {puesto} de {clubes}. Exploratorio: no indica causa ni intención y habría que confirmarlo con otros partidos. |

**Sin destacadas.** «Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con {ventana} temporadas solo se vería que {recuento} se multiplican por {mas} o más, y en contra, solo que {contra} se multiplican por {mas_contra} o más.» Si no hay razón detectable en la rejilla: «…ni multiplicándose por 5.» La razón va por su extremo alto entre ligas, y lo que dice de qué ligas se trata va detrás de «o más» (Corrección 1 (árbitros)).

**Las demás.** «Las demás celdas, destacadas o no, están en `celdas.csv`. Que una celda no se destaque no indica que el trato sea normal.»

**Notas,** antes de las cifras:

- **Suelo.** Solo si una celda aislada no puede destacarse: «Con {n} conjuntos el valor p de una celda no baja de {minimo}, y con {m} celdas una sola se destaca si al menos {a_la_vez} quedan a la vez en ese valor: una celda aislada no podía destacarse.»
- **Por clubes.** «En {n_clubes} celdas decide el valor p por clubes, porque las temporadas de un mismo club se parecen entre sí; con entre {c_min} y {c_max} clubes comparables no baja de {p_min}: esas celdas no podían destacarse en ningún sentido.» Si todas tienen los mismos clubes comparables, «con {c} clubes comparables» (puerta 2).
- **Calibración.** «La calibración simula con el modelo, que por construcción acierta: no recoge lo que el modelo no capta, como el estilo de juego, ni que las temporadas de un mismo club se parezcan entre sí. Donde se parecen poco, con la correlación entre 0 y 0,2, el valor p de los conjuntos sigue siendo algo optimista.»
- **Solape.** «Las ventanas se solapan: una sola temporada extrema puede hacer destacar una celda de una temporada, varias de tres y varias de cinco del mismo club y medida. Por eso se dan también las parejas distintas de club y medida.»
- **Una temporada y por clubes.** Solo si alguna celda de una temporada decide por clubes: «En {n_una} celdas de una temporada decide el valor p por clubes, que compara esa temporada con el total de varias temporadas de cada club comparable: es una comparación conservadora.»
- **Comparables.** «Los partidos del club entran en sus comparables por la fila del rival: el protocolo solo excluye sus club-temporadas.»
- **Intervalo.** «Con una temporada no hay intervalo; con tres, sale de solo tres temporadas.»
- **Lo ya visto.** «De las cifras de clubes que el autor conocía (secciones 7, 8 y 10 de `docs/hechos-verificados.md`), {k_destacadas} coinciden con una celda destacada y {k_otras} con una que no lo está: se presentan como comprobación de datos ya publicados, no como hallazgo. Los contrastes A, B y C y el análisis de árbitros ya estaban vistos.»
- **Nivel.** «Sin ningún efecto, una celda quedó por debajo de 0,05 sin corregir entre {min} y {max} de las veces, según la medida y la ventana.»

## Si aparece un fallo después de ejecutar

Precisión 23. Se para, se anota antes de tocar nada y se clasifica con las cuatro clases de `DESVIACIONES.md`.

## Después de este plan

Con plan propio y con el visto bueno de Luis: confirmar un hallazgo con partidos que no se hayan usado para encontrarlo (temporadas desde 2026/27), y el plan exploratorio que salió del cotejo de terceros.

## Adenda: parte I, ejecutada el 17 de diciembre de 2026

Tareas 1 a 10, solo con datos sintéticos y la sal de prueba, en commits locales de `dev` (`5b6afd9` a «Barrido: parte I»), sin push. No se ha leído ningún dato real salvo, en la tarea 8, los nombres de los ficheros de `datos/modelo/` y la comprobación del congelado sobre el repositorio, que dice que la fase 4 y el 008 están en su sitio y que la etiqueta del barrido aún no existe. 173 pruebas con `pytest barrido`; las 693, 185, 82 y 88 de siempre pasan; `ruff` limpio; `congelado comprobar` señala solo `PROTOCOLO.md` y `PROTOCOLO.sha256`, y `congelado_arbitros.py comprobar` sigue en verde.

**Lo que Claude decidió al ejecutar.** Luis tiene que ver en la puerta 2 lo marcado con (P2).

1. Las opciones candidatas de la Desviación 8 van en `metodo.Opciones` (`n`, `puesto_en_una`, `sin_icc_en_una`), por defecto el protocolo v1.7; `comprobaciones.py` las calibra con `--n`, `--puesto-en-una`, `--sin-icc-en-una` y `--sufijo`. Tras la puerta 2, el código queda solo con la opción elegida.
2. Una repetición que deja una celda sin ninguna temporada (por ejemplo, `sin_publico` en una ventana de 2019/20) sale «sin contraste» con el motivo `SinTemporadas`, en lugar de detener la ejecución.
3. La versión vectorizada de la calibración usa los mismos índices que `placebos.conjuntos` y suma en su orden: da el mismo valor p bit a bit, no solo la misma distribución. Las sumas por club y temporada se hacen con el `groupby` de pandas, como `placebos.por_club_temporada`: con otra suma, los empates exactos se resolvían distinto (lo encontró la prueba que compara la calibración con el camino de la ejecución).
4. Cada conjunto simulado `i` de una medida tiene su corriente, `SeedSequence(2026, spawn_key=(1, medida, i))`. Así nada depende de cuántos conjuntos se simulan ni del orden de las celdas. En la potencia, solo la elección de las celdas usa la corriente 2; sus simulaciones usan `default_rng(2026)`, como el 005 y el 008. (Corregido tras la revisión final: decía que toda la potencia usaba la corriente 2.)
5. Los penaltis por tiro no tienen saldo: su potencia solo tiene el sentido a favor y su frase del nulo va sin la parte en contra.
6. El rango de la razón detectable solo sale con tres celdas o más que la tengan (precisión 19); si no, la fila dice cuántas.
7. Módulo `nombres.py`, que no estaba en el mapa: las columnas de `celdas.csv` y `robustez.csv`, la guardia contra códigos y la marca de lo ya visto. En `ya_visto.csv` las temporadas se escriben por el año en que empiezan («2015-2017» o «2021») y dos cifras de la misma celda van juntas («1, 18») (P2).
8. `metodo.corregir` pone el veredicto de cada celda: «se destaca», «no se destaca» o, si no tiene valor p, «sin contraste».
9. La columna `temporadas` de `celdas.csv` y de `robustez.csv` es el periodo en texto («2015/16–2017/18»): con él se casa cada repetición con su celda.
10. La lectura (P2): en el resumen, cada destacada va en corto, y la frase entera del anexo va en «Celdas destacadas», después de las notas; el FC Barcelona se cuenta así: «FC Barcelona, {medida}: {n} celdas con valor p, {sin_destacar} sin destacar.»; el puesto va «de {clubes + 1}», porque `clubes` no cuenta el propio y el puesto sí; la frase del nulo va por medida y ventana sin ninguna destacada, en «Lo que no se puede concluir», con «1 temporada» en singular, «, y en alguna liga ni eso» detrás de «o más» si a una liga le falta la razón, y «no se vería ni que … se multiplicaran por 5» si no hay ninguna. Frases de Claude que no están en el anexo: la línea de quién escribe el texto, la destacada en corto, las celdas sin contraste, las que «no podían destacarse solas», el suelo cuando ni todas a la vez bastarían, la nota por clubes cuando solo algunas no podían, la del puesto (la del 006), la de lo ya visto cuando no coincide ninguna cifra y la de robustez con su tabla.
11. Las entradas que anota `congelado_barrido.py anotar` son todas las tablas `datos/modelo/saldos_liga_*.parquet`, también la de `misma_fuente`, que no se lee, y una lista fija: el dominio, las tasas, las equivalencias, la sal, `decide.parquet` y las cuatro tablas de la parte II. `congelado_arbitros` se carga por su ruta, para seguir su etiqueta y sus ficheros libres sin copiarlos.
12. `comprobaciones.py`, que estaba en el mapa pero en ninguna tarea de la parte I, va en la tarea 9. `suelo.csv` cuenta las celdas sin contraste solo con los comparables, sin la correlación, para poder ir antes que la decisión, como pide la tarea 11.
13. Repeticiones (P2): las afectadas por una variante que quita temporadas son las ligas y temporadas que tiene la principal y le faltan a la variante; las de `con_estadisticas`, las de `consolidar.ALTERNATIVAS`; `con_tiros`, solo las destacadas. Cada repetición, por su nombre y en todas las medidas a la vez, rehace la corrección con sus filas en el lugar de las principales, como el 006. Su columna `robustez` dice «se mantiene» si el veredicto y el signo del efecto son los de la principal, y «cambia» si no.
14. El ensayo mudo simula también las tablas de las repeticiones, cada una con su simulador y el mismo conjunto; no comprueba `decide.parquet`, porque con datos simulados la correlación cambia, y pone a los clubes un nombre de mentira para que el texto pase la guardia. Así no lee ninguna anomalía real.
15. `ejecucion.cargar` acepta las medidas que se le pidan, por defecto las cinco, y se detiene si a alguna le falta su ajuste principal en `modelo.csv`. Las pruebas de punta a punta usan solo los penaltis, que tienen las cinco repeticiones, y 2.000 conjuntos, para caber en tiempo.

**Lo que se vio con la capa sintética y se arregló antes del commit:** la ejecución calculaba las celdas medida a medida y las dejaba en ese orden, no en el de la rejilla (prueba con las cinco medidas, que falla con el error y pasa con el arreglo); y el texto decía que 390 celdas «no podían destacarse» junto a 30 destacadas: el suelo impide destacarse sola, no en grupo, y así lo dice ahora.

**Revisión final de la parte I, 17 de diciembre de 2026.** Un revisor aparte, en el modelo más capaz, repasó todo el barrido contra el plan y el protocolo, sin abrir ningún dato real. Veredicto: «listo con arreglos», ningún hallazgo crítico. Lo arreglado, cada cosa con su prueba, que falla sin el arreglo; 193 pruebas con `pytest barrido`, y las 693, 185, 82 y 88 de siempre:

1. **Lo ya visto en el texto (P2).** Una destacada que coincide con una cifra ya vista lo dice detrás de su frase, en el resumen y en «Celdas destacadas»: «Coincide con la cifra ya vista n.º {n} de `ya_visto.csv`: es una comprobación de datos ya publicados, no un hallazgo.» (o «las cifras ya vistas n.º 1 y 18»). Antes solo iba en `celdas.csv` y en la nota, y una cifra conocida habría salido como hallazgo.
2. **Lo ya visto que no casa.** La ejecución se detiene, antes de calcular ninguna celda, si una fila de `ya_visto.csv` lleva una clave que no está en las equivalencias o no coincide con ninguna celda de la rejilla; el mensaje dice el número de la fila, nunca un código, y es el único, con el del congelado, que `main` deja salir entero.
3. **Robustez (P2).** La columna `robustez` dice «sin contraste» cuando la repetición se queda sin contraste y la principal no. El texto cuenta aparte las que cambian entre destacarse y no destacarse, las que cambian el signo de una destacada y las que quedan sin contraste, y su tabla solo lleva las que tocan una celda destacada, antes o después; todas están en `robustez.csv`. Con `sin_publico`, que vacía las ventanas de una temporada de 2019/20 y 2020/21, el texto habría dicho que unas mil repeticiones «cambian el veredicto».
4. **La media de la calibración** no se redondea a cero: si es positiva y no llega a 0,01, dice «menos de 0,01» (P2).
5. **Las tablas de la parte II** (`calibracion.csv`, `nivel.csv`, `potencia.csv`) llevan al final `n`, `puesto_en_una` y `sin_icc_en_una`, y la ejecución se detiene, antes de calcular, si no son las opciones con que se ejecuta y, después, si la fila total de la calibración o del nivel no tiene las m celdas con valor p. Así no se publica la calibración de una opción candidata ni la de otra familia.
6. **La nota «Por clubes» (P2)** dice «en ningún sentido» solo si el valor p mínimo de esas celdas, 1/(clubes + 1), pasa de 0,05; si no, «no podían destacarse solas». Si todas las que deciden por clubes podían destacarse, no hay nota.
7. **`comprobaciones.py`** solo dice por el terminal el nombre de un error, como la ejecución: un mensaje podía llevar un código.
8. **La frase del nulo (P2)** se detiene si a `potencia.csv` le falta la medida y ventana, o si una fila no cuadra (tres celdas o más que llegan y sin rango). Distingue la liga donde ninguna celda llega a 5 («, y en alguna liga ni eso») de la que solo tiene una o dos («, y en alguna liga ni eso salvo en una o dos celdas»; las dos a la vez: «, y en alguna liga ni eso, o solo en una o dos celdas»), y sin rango en ninguna liga pero con alguna celda que llega: «no se vería ni que … se multiplicaran por 5, salvo en una o dos celdas de alguna liga». Las ligas sin celdas con contraste no cuentan.
9. **Concordancia:** «1 celda … no podía», «esa celda no podía», «1 cambia», «1 queda»; lo vio Claude en el texto sintético.
10. El punto 4 de esta adenda decía que toda la potencia usaba la corriente 2; el README del 009 lista `nivel.csv` y `potencia.csv` entre las entradas, dice que las huellas las anota `congelado_barrido.py anotar` y no la ejecución, y dice que la correlación de `decide.parquet` y el umbral de la potencia leen los partidos del club por la fila del rival.

**Lo que queda como está.** Con la opción (ii) de la Desviación 8, el intervalo usaría también los conjuntos de más (`metodo.celda` pasa `n` a `placebos.contraste`); se decide con la desviación, en la puerta 2. El revisor dejó sin juzgar, y Claude lo deja como está: que la variante cambia también los comparables de las demás celdas (D7, aprobada); el orden por código dentro de cada liga, que no es por resultado; `git rev-parse --short`, como en el 006 y el 008; el README entre los ficheros libres, como en el 008; lo que hacen por dentro las opciones (iii) y (iv), que se deciden en la puerta 2; el coste, que miden las tareas 12 y 13; el signo de las faltas, que es del protocolo; y que en una repetición decida el valor p por su propia correlación, porque la calibración solo cubre la principal.

## Adenda: parte II, ejecutada el 17 y el 18 de diciembre de 2026

Luis abrió la puerta 1 el 17 de diciembre de 2026 («Empieza la parte II del plan 6b.»). Las tareas 11 a 16 se hicieron sobre los datos reales, solo con recuentos, agregados y simulaciones: no se ha calculado ni mostrado el estadístico, el valor p, el puesto ni el efecto de ninguna celda real. Todo va en commits locales de `dev`, sin push. Las cifras están en «Comprobaciones a ciegas» del README del 009, copiadas de las tablas por un script de usar y tirar que se detiene si alguna no cuadra; aquí no se copia ninguna.

**Lo que no cuadra, primero.** Con el protocolo, ninguna celda puede destacarse sola: la calibración da cero porque no puede destacar nada y la potencia es nula. Las opciones (iii) y (iii) con (iv) no lo cambian. La (ii) con la (iii), la única calibrada que deja destacarse una celda aislada, destaca alguna celda sin efecto en más conjuntos simulados de lo que permite la precisión 15, sobre todo en las ventanas de tres temporadas; la causa no se ha comprobado. Ninguna opción calibrada consigue a la vez que una celda aislada pueda destacarse y que el nivel quede dentro: es lo que Luis decide en la puerta 2.

**Lo que Claude decidió al ejecutar:**

1. **El coste de la (ii).** Claude dio primero a Luis una cifra de unas 300 horas y un «atajo exacto» con una cota inferior; las dos estaban mal (la cota de los primeros 10.000 conjuntos era demasiado floja y el coste medido, de 13 a 14 horas), y se le corrigió antes de que eligiera. Luis eligió reorganizar el cálculo y hacerlo en serie: `calibracion.calibrar` saca los índices de cada combinación de comparables y tamaño una vez y los suelta (commit `4ecd579`, con su prueba). La calibración del protocolo, repetida con ese código, sale idéntica byte a byte.
2. **Qué se calibró.** El protocolo, la (iii), la (iii) con la (iv) y la (ii) con la (iii), con las opciones de `comprobaciones.py` y un sufijo en cada tabla. No se calibró la (ii) sola, que el plan solo admite con la (iii), ni la (ii) con la (iii) y la (iv): la (iv) solo cambia las ventanas de una temporada y la (ii) con la (iii) falla en las de tres y cinco.
3. **La potencia de las opciones candidatas** no se calculó: con la (iii) y con la (iii) y la (iv) es nula por el mismo suelo, y la (ii) con la (iii) no pasa la calibración.
4. **Lo ya visto (P2).** Las cifras de penaltis marcan también los penaltis por tiro; la n.º 2 va en 2018/19 a 2022/23, con 2022/23 a medias; las n.º 7 y 11 son de una temporada a medias y se marcan con la temporada entera; la n.º 9 se queda sin celda (cinco temporadas desde 2022/23, en un artículo de agosto de 2026, son cuatro completas).
5. **El ensayo mudo** corrió a la vez que dos calibraciones y con el código anterior a los arreglos de la revisión (commit `cf6adba`); no se repite, porque con las opciones del protocolo ningún arreglo cambia ningún valor.
6. **Las entradas** (`entradas.csv`) se anotaron con las tablas del protocolo. Si Luis aprueba una desviación, se repiten las tareas 11 a 14 y se anotan de nuevo.

**Revisión independiente (tarea 15).** Un revisor aparte, en el modelo más capaz y sin los datos: «listo con arreglos», ningún hallazgo crítico. Confirmó `ya_visto.csv` y que reorganizar la calibración no cambia ningún valor p. Arreglado con su prueba (commit `cf6adba`): la potencia con la (iv) sigue la decisión de la ejecución; la ejecución se detiene si la calibración no tiene los 1.000 conjuntos simulados; y la nota «Por clubes» trata 19 clubes, con un mínimo de 0,05 justo, como celdas que no pueden destacarse. Van a la puerta 2: con la (iii), la frase de las celdas que no podían destacarse remite a notas que no salen y falta la nota del suelo por puesto (se escribe, con su prueba, solo si se elige la (iii)); y, con la (ii), el coste de la ejecución con `placebos`. Queda como límite que la calibración simula cada medida por separado.

**Menores aplazados:** la nota «Por clubes» diría «entre 19 y 19 clubes» si el mínimo y el máximo coinciden (frase nueva, P2); y `potencia.csv` no anota sus 200 simulaciones ni su máximo de celdas.

**Comprobaciones del cierre.** 197 pruebas con `pytest barrido`, 185 con `pytest exploratorio`, 82 con `pytest fuera-de-protocolo`, 88 con `pytest publicaciones` y 693 con `pytest`; `ruff check .` limpio; `congelado comprobar` señala solo `PROTOCOLO.md` y `PROTOCOLO.sha256`, y `congelado_arbitros.py comprobar` está en verde.

**Luis tiene que ver en la puerta 2:** `ya_visto.csv`, con las cuatro decisiones del punto 4; si conoce otras cifras; la Desviación 8, con todo lo del README delante; las frases nuevas de las adendas de la parte I, marcadas con P2, y la del menor aplazado; y, después, el visto bueno a la etiqueta.

**Puerta 2, 18 de diciembre de 2026.** Claude preguntó por separado, con el README del 009 delante, y Luis contestó con la opción recomendada donde la había:

1. **Desviación 8: no se propone.** Luis eligió la opción (i), no cambiar nada: se ejecuta como dice la sección 8, con 10.000 conjuntos y la regla de la correlación intraclase en todas las ventanas, y la calibración se publica al lado. Ninguna celda puede destacarse sola, y el texto lo dice con la nota «Suelo» y en «Lo que no se puede concluir». No hay versión 1.8 del protocolo. Los parámetros de las opciones candidatas (`--n`, `--puesto-en-una` y `--sin-icc-en-una`) se quedan en el código, con sus valores del protocolo por defecto, y sus tablas con sufijo en la carpeta, como registro de lo calibrado: la ejecución exige que `calibracion.csv`, `nivel.csv` y `potencia.csv` sean las del protocolo.
2. **`ya_visto.csv`, tal como está,** con las cuatro decisiones de Claude.
3. **Otras cifras:** Luis no conoce otras. Lo dice la sección 10 nueva de `docs/hechos-verificados.md`.
4. **Frases de Claude (P2):** Luis las dio por buenas tal como están, y pidió arreglar el menor aplazado antes de la etiqueta: si todas las celdas que deciden por clubes tienen los mismos clubes comparables, la nota «Por clubes» dice «con 19 clubes comparables» y no «con entre 19 y 19» (`lectura._rango_de_clubes`, con su prueba, que falla sin el arreglo; 198 pruebas con `pytest barrido`). El anexo lo dice.

Queda el visto bueno a la etiqueta `metodo-barrido-v1.0` (parte III).

**Etiqueta, 18 de diciembre de 2026 (tareas 17 y 18).** Con el visto bueno expreso de Luis: `dev` subida hasta `ed74568`, con las pruebas de GitHub en verde; fusión #21 (commit `637978a`), con las pruebas en verde en la petición; y la etiqueta `metodo-barrido-v1.0` sobre `ed74568`, comprobada contra GitHub dentro de `master`, con las etiquetas anteriores donde estaban. Con el código etiquetado, las tres comprobaciones de congelado salen como se espera y el 006 y el 007 se reproducen sin cambiar ningún fichero.
