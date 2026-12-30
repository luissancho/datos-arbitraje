# 011 — De la cifra al contraste

Fuera de protocolo 3 (`DESVIACIONES.md`), exploratorio. Plan: `docs/planes/plan-06c.md`, que Luis aprobó el 30 de diciembre de 2026.

## Pregunta

Los análisis 007 y 010 pusieron nuestros recuentos al lado de las cifras en bruto del FC Barcelona que publican tres terceros: Mister Chip, Maketo Lari y Real Madrid TV. Los contrastes prerregistrados, que usan esos mismos partidos, no rechazan (`RESULTADOS.md`). Luis preguntó por qué una cosa no lleva a la otra.

La pregunta de este análisis es descriptiva: ¿qué le pasa a cada una de siete cifras en bruto, paso a paso, cuando pasa por el método del protocolo? Cuánto del saldo es lo que se espera de un equipo de su fuerza, dónde queda entre sus comparables, qué dice el contraste de su periodo y cuánto depende la corrección por comparaciones múltiples de entre cuántas celdas se elija.

No pregunta si esas cifras son una anomalía. Eso lo contestan los contrastes, y este análisis no cambia ninguno.

## Clasificación

Fuera de protocolo, y exploratorio en el sentido de que no puede confirmar nada. Usa las medidas y el modelo del protocolo, pero:

- las ventanas las fijan terceros;
- la media de la liga no es un paso del método;
- las familias de corrección que se comparan se escriben después de ver los resultados.

No es un contraste. No calcula el valor p de ninguno nuevo: copia los publicados y, en una tabla de familias, los corrige de varias maneras sin elegir ninguna. No cambia `PROTOCOLO.md`, `RESULTADOS.md`, `RESULTADOS-ARBITROS.md`, `RESULTADOS-BARRIDO.md` ni ninguna tabla publicada.

## Lo que se sabía antes de diseñarlo

Este análisis no es ciego a nada.

1. **Todo lo publicado.** Los contrastes A, B y C (11 de diciembre de 2026), los árbitros (15 de diciembre), el barrido (18 de diciembre) y los dos cotejos (11 y 30 de diciembre).
2. **Las celdas del FC Barcelona en el barrido.** El 30 de diciembre de 2026, para contestar a Luis, Claude leyó en `barrido/009-barrido/celdas.csv` las 70 celdas del FC Barcelona de penaltis y de expulsiones en ventanas de tres y de cinco temporadas, y le dio las cifras de dos. Quien diseñó el análisis sabía, por tanto, el puesto y el valor p de las dos celdas que entran aquí y que varias ventanas vecinas tienen un valor p sin corregir bajo.
3. **El sentido de la tabla de familias.** Sola, la celda de los penaltis de 2015/16 a 2017/18 queda por debajo de 0,05 (su valor p sin corregir es 0,0032); en la rejilla entera, no (su p corregida es 0,3476). Las dos cifras estaban publicadas. Con familias intermedias la p corregida queda entre una y otra. Al diseñar, Claude estimó de cabeza por dónde caerían algunas; esas cuentas no son cifras del proyecto y no están escritas en ningún sitio. Por eso la tabla no da un veredicto.
4. **Lo que no se había visto.** Ningún valor de `datos/modelo`: ni lo esperado por cada lado ni la anomalía de ningún partido. Ninguna media de liga. Ninguna celda de otro club, más allá de lo que resume el README del 009. Ninguna familia calculada con código.
5. **Lo que el modelo no acierta, y ya constaba.** En los partidos muy desiguales hay menos expulsiones de las que espera, para los dos equipos, y lo mismo, con desvíos menores, en las amarillas por falta; solo se compensa en el saldo (`analisis/004-elo-y-modelo/README.md`). Y en el barrido ninguna celda podía destacarse sola (`barrido/009-barrido/README.md`).

Lo que Luis decidió, todo con la opción recomendada: antes de escribir el plan, que entran las siete cifras ya cotejadas, en lista cerrada; que solo se mira el FC Barcelona; y que el paso de elegir después de mirar se da como tabla de familias, sin veredicto. Con el plan escrito, que se quedan la media de la liga, lo esperado por lado en penaltis y el efecto con los tiros; y que en las tres cifras sin referencia se da la diferencia con el modelo sin comparables ni probabilidad, con su aviso.

## Datos

Doce ficheros, cuya huella queda en `entradas.csv`:

- `datos/ciego/partidos.parquet` y `datos/ciego/recuentos.parquet`: los partidos y los recuentos de los contrastes.
- `datos/modelo/saldos_liga_<medida>_principal.parquet`, de penaltis, expulsiones y amarillas por falta: por partido y equipo, lo que espera el modelo congelado para cada lado y la anomalía del saldo. Y la variante `_principal_con_tiros` de penaltis y de expulsiones. Están fuera de git; son entradas de la ejecución única de los contrastes.
- `barrido/009-barrido/celdas.csv` y `analisis/006-contrastes/resultados.csv`: las dos tablas publicadas de las que se copia todo lo que lleva probabilidad.
- `fuera-de-protocolo/007-cotejo-de-terceros/celdas.csv` y `fuera-de-protocolo/010-cotejo-real-madrid-tv/celdas.csv`: los recuentos en bruto ya cotejados, para comprobar que aquí salen los mismos.
- `hechos.csv`: las siete cifras, que aquí se llaman hechos.

| Hecho | Tercero | Medida | Ventana | Referencia |
|---|---|---|---|---|
| `mc_penaltis_2015_2017` | Mister Chip | penaltis | 2015/16 a 2017/18 | celda del barrido |
| `mc_penaltis_2018_2020` | Mister Chip | penaltis | 2018/19 a 2020/21 | celda del barrido |
| `ml_penaltis_2013_2020` | Maketo Lari | penaltis | 2013/14 a 2019/20, hasta el 3 de febrero de 2020 | ninguna |
| `ml_expulsiones_2013_2020` | Maketo Lari | expulsiones | la misma | ninguna |
| `mc_expulsiones_2016_2025` | Mister Chip | expulsiones | 2016/17 a 2025/26, aproximada | ninguna |
| `rmtv_expulsiones_2005_2017` | Real Madrid TV | expulsiones | 2005/06 a 2017/18 | contraste `A-expulsiones-principal` |
| `rmtv_amarillas_2005_2017` | Real Madrid TV | amarillas por falta | 2005/06 a 2017/18 | contraste `A-amarillas_por_falta-principal` |

Los dos de Real Madrid TV no son la cifra del vídeo, que no se puede reproducir, sino nuestro recuento de las trece temporadas que tenemos, tal como lo fijó el 010. No se prueba ninguna otra ventana ni se añade ningún hecho, salga lo que salga.

## Método

Fijado antes de leer ningún dato. Nada se ajusta, no se saca ningún conjunto de comparables y no se simula nada.

1. **Club y liga.** El FC Barcelona en La Liga. Su código sale de su clave y de la sal publicada, como en el 007.

2. **Partidos de un hecho.** Los partidos jugados del club en la ventana, con las reglas del 007: el corte de fecha es inclusivo y solo toca a la última temporada. Tienen que ser los que contó el cotejo: si no, la ejecución se detiene. Las sumas se hacen sobre los de esos que tienen fila en la tabla del modelo de su medida. Si son menos, se publican los dos números y el texto lo dice.

3. **Los dos lados.** «A favor» es el recuento que favorece al club y «en contra» el que lo perjudica, según el sentido del saldo de la medida en el protocolo: en penaltis, a favor y en contra; en expulsiones y en amarillas, las del rival y las propias. El saldo es a favor menos en contra. Ningún lado lleva probabilidad: el saldo es la medida del protocolo.

4. **En bruto.** La suma de lo observado en esos partidos. Si los partidos son todos los del cotejo, las dos cifras tienen que ser las del cotejo: si no, la ejecución se detiene.

5. **La media de la liga.** Lo que habría tenido un equipo medio en esos mismos partidos. Para cada liga, temporada y campo (local o visitante), la media del recuento entre todas las filas de la tabla del modelo de esa medida, las del club incluidas. Al club se le asigna la media de su campo y a su rival la del campo contrario. En amarillas es la media de amarillas por equipo y partido, sin contar las faltas. No es un paso del protocolo: se da para separar lo que explica la fuerza del equipo de lo que es de cualquier equipo.

6. **Lo que espera el modelo.** La suma de lo que el modelo congelado espera para el club y para su rival en esos partidos. Por lado se da solo en penaltis. En expulsiones y en amarillas por falta se da solo el saldo esperado, porque en esas dos el modelo falla por lado en los partidos muy desiguales y solo se compensa en el saldo. La diferencia entre el saldo y el saldo esperado tiene que ser la suma de las anomalías que guardó el modelo, con una tolerancia de 1e-6: si no, la ejecución se detiene. El efecto es esa diferencia entre los partidos que tienen fila en el modelo. En penaltis y en expulsiones se da además el efecto con los tiros de los dos equipos en el modelo, con los partidos que tenga esa variante. Si en los partidos del hecho la tabla del modelo trae un valor que no es un número, la ejecución se detiene.

7. **Entre sus comparables y con su corrección.** Se copia, no se calcula. Si el hecho es una celda del barrido, de su fila de `celdas.csv`; si su ventana es la de un contraste, de su fila de `resultados.csv`. Los partidos y el efecto de la fila copiada tienen que ser los del paso anterior (tolerancia 1e-6 en el efecto): si no, la ejecución se detiene. Si no es ni una cosa ni la otra, no se da ninguna probabilidad: no hay familia fijada sobre la que corregirla. En esos tres hechos la diferencia con el modelo se da sin comparables, como excepción a la regla 5 que Luis aprobó, y el texto dice que sola no dice si es mucha o poca.

8. **El periodo prerregistrado.** El texto empieza por los cinco contrastes del FC Barcelona que cubren estos años y estas medidas, copiados de `resultados.csv`: `A-penaltis-principal`, `A-expulsiones-principal`, `B-penaltis-principal`, `B-expulsiones-principal` y `A-amarillas_por_falta-principal`. Si alguna fila de esa tabla, citada o no, tiene un veredicto que no es no rechazar, la ejecución se detiene. Las cinco filas del texto se comprueban contra `RESULTADOS.md`.

9. **Según entre cuántas se elija.** Solo para los dos hechos que son una celda del barrido. Las nueve familias de abajo, cada una con sus celdas, la p corregida de la celda con Benjamini-Hochberg y con Holm (`arbitraje.correccion`), si cada una queda por debajo de 0,05 y si la celda, ella sola, podía quedar por debajo en esa familia: si su valor p mínimo posible es menor que 0,05 dividido entre las celdas de la familia, la misma cuenta que hace el barrido. La familia de la rejilla entera tiene que reproducir lo que el barrido publicó de esa celda: cuántas celdas tiene la rejilla, su p corregida y si podía destacarse. Si no, la ejecución se detiene.

10. **Clubes con alguna ventana igual de extrema.** Para cada una de esas dos celdas, entre las celdas de su misma medida y longitud: cuántos clubes tienen al menos una con un valor p igual o menor, y de ellos cuántos la tienen con el efecto a favor y cuántos en contra. Un club es una pareja de liga y club, y un club puede estar en los dos sentidos. El FC Barcelona no cuenta en ningún recuento ni en ningún denominador. El denominador son los clubes que tienen alguna celda con valor p de esa medida y longitud. Se da en La Liga y en las cinco ligas, y entre todos los clubes y entre los que tienen tantas ventanas de esas como el club que más tiene en su liga. Es un recuento, no una probabilidad.

11. **El texto lo escribe el código** (`relato.py`), con frases fijadas antes de ver nada, entre las dos marcas de «Resultado». Ninguna cifra ni ninguna afirmación sobre las tablas se escribe a mano. Recuentos sin decimales y con punto en los millares; medias, esperados y anomalía con un decimal; efectos con cuatro decimales y signo; probabilidades con cuatro decimales, o con los que hagan falta para que escritas queden al mismo lado de 0,05 que sin redondear; el valor p mínimo de una celda, como «1 entre N». Un número que falte o que no sea finito detiene el texto.

12. **Guardias.** Antes de leer nada: el código y las entradas de la fase 4 son los de `metodo-v1.0`, salvo `PROTOCOLO.md` y `PROTOCOLO.sha256`, y no hay cambios sin commit en `fuera-de-protocolo`, `DESVIACIONES.md` ni `docs/hechos-verificados.md`, salvo las cuatro tablas de salida. Antes de escribir: ningún código de la capa ciega en ninguna salida y ninguna palabra vetada en el texto. Todo o nada.

13. **Una sola ejecución,** precedida de un ensayo mudo que solo dice recuentos y que pasa por las mismas guardias y comprobaciones que ella. Lo que salga se publica entero. De las dos tablas publicadas que se copian, la huella de `entradas.csv` es la del contenido sin la columna `publicado`, celda a celda, para que marcar un hilo no cambie la reproducción; tampoco la cambia otro entrecomillado ni otro fin de línea.

14. **Fallos posteriores.** Si después de ejecutar aparece un fallo del código, se arregla con su prueba, la salida anterior queda en el historial de git y este README lleva su fe de erratas.

## Las familias

Sobre las celdas del barrido que tienen valor p. Para la celda de un hecho, de un club, una liga, una medida, una longitud y una ventana:

| Familia | Celdas |
|---|---|
| Sola, como si fuera la única prevista | La celda |
| Las ventanas del club de esa medida y longitud dentro del periodo de su hipótesis | Las que caen enteras en el periodo A (hasta 2017/18) o en el B (desde 2018/19), el que contenga la del hecho. No existe si la del hecho va a caballo de los dos |
| Las ventanas del club de esa medida y longitud | Todas, de cualquier periodo |
| Las ventanas del club de esa medida | Las de una, tres y cinco temporadas |
| Las ventanas del club de penaltis y de expulsiones | Las dos medidas principales, de cualquier longitud. Solo existe si la celda es de una de las dos |
| Todas las celdas del club | Todas sus medidas y longitudes |
| Las ventanas de esa medida y longitud de todos los clubes de su liga | Las de La Liga |
| Todas las celdas de su liga | Las de La Liga |
| Toda la rejilla del barrido | Todas |

Solo la última se fijó antes de ver ninguna celda. Las otras ocho se fijan aquí, con las cifras a la vista: enseñan cuánto depende el resultado de la familia, y ninguna da un veredicto. Las celdas de una familia no son independientes: las ventanas de un club comparten temporadas, las de una temporada tienen un valor p optimista y los penaltis por tiro usan el mismo recuento que los penaltis.

## Límites

- No puede confirmar nada ni dar un hallazgo: se diseñó con todos los resultados publicados y con las celdas del FC Barcelona en el barrido a la vista.
- El modelo saca la fuerza de cada equipo de sus resultados: si el arbitraje hubiera movido resultados, parte estaría ya dentro de lo que espera.
- El modelo no sabe cuánto pisa el área un equipo ni cuánto tiene el balón: de eso solo tiene los tiros, y en una variante.
- Un trato común a todos los clubes dominantes quedaría dentro de los comparables.
- No hay dato de expulsiones de antes de 2005/06 ni de penaltis de antes de 2006/07.
- Un saldo cerca de lo esperado no indica que el trato sea normal: pasaría inadvertido un efecto menor que el detectable.
- Tres de los siete hechos se quedan sin probabilidad.
- Solo el FC Barcelona. Del Real Madrid, con el que comparan los tres terceros, no hay contraste.
- Quedan fuera la racha sin penalti en contra, los minutos en superioridad, los goles anulados, los penaltis proyectados por toques en el área, las copas y lo anterior a 2005/06.

## Resultado

Lo escribe el código en la ejecución única, entre las dos marcas.

<!-- escalera:inicio -->
Exploratorio y fuera de protocolo. No es un contraste y no cambia ninguno: ninguno rechaza (`RESULTADOS.md`). Este análisis se diseñó el 30 de diciembre de 2026, con todos los resultados publicados y las celdas del FC Barcelona en el barrido a la vista: no puede confirmar nada ni dar un hallazgo. Describe qué le pasa a una cifra en bruto cuando pasa por cada paso del método. Los contrastes prerregistrados que cubren estos años:

| Contraste | Tipo | Periodo | Efecto en el saldo, por partido | Partidos | Comparables | Puesto | p corregida | Veredicto |
|---|---|---|---|---|---|---|---|---|
| A-penaltis-principal | confirmatorio | 2006/07–2017/18 | +0,0201 | 456 | 109 club-temporadas de 17 clubes | 6 de 18 | 1,0000 | no se rechaza |
| A-expulsiones-principal | confirmatorio | 2005/06–2017/18 | +0,0427 | 494 | 110 club-temporadas de 18 clubes | 2 de 19 | 0,3492 | no se rechaza |
| B-penaltis-principal | confirmatorio | 2018/19–2025/26 | -0,0219 | 304 | 104 club-temporadas de 18 clubes | 15 de 19 | 1,0000 | no se rechaza |
| B-expulsiones-principal | confirmatorio | 2018/19–2025/26 | +0,0239 | 304 | 112 club-temporadas de 18 clubes | 3 de 19 | 1,0000 | no se rechaza |
| A-amarillas_por_falta-principal | secundario | 2005/06–2017/18 | -0,0899 | 494 | 106 club-temporadas de 17 clubes | 13 de 18 | 0,7500 | no se rechaza |

El efecto es por partido y su signo positivo es el favorable al club; el puesto se cuenta desde el más favorable. `A-amarillas_por_falta-principal` no podía rechazar en ningún sentido: decide el valor p por clubes, que con 17 comparables no baja de 0,0556.

Lo que sigue son sumas sobre los partidos de cada cifra: lo que hubo, lo que habría tenido un equipo medio de su liga y lo que espera el modelo para un equipo de su fuerza. Las sumas no llevan probabilidad. Las probabilidades que aparecen están copiadas de `RESULTADOS.md` y de la tabla del barrido, salvo las p corregidas de las tablas de familias, que se calculan aquí sobre valores p ya publicados, en familias escritas después de verlos.

**Mister Chip, penaltis de 2015/16 a 2017/18.** En 114 partidos: 33 penaltis a favor y 3 penaltis en contra; saldo, +30. Un equipo medio de su liga y temporada, en esos mismos partidos y en el mismo campo, habría tenido 16,6 y 16,6. El modelo, que cuenta además con la fuerza de los dos equipos, espera 24,3 y 10,7; saldo, +13,7. La diferencia entre el saldo y lo que espera el modelo es +16,3: +0,1433 por partido. Con los tiros de los dos equipos en el modelo, +0,1508 por partido (114 partidos). Es una celda del barrido: entre sus comparables (104 club-temporadas de 17 clubes) es el 1 de 18, con un valor p sin corregir de 0,0032 y una p corregida entre las 22.816 celdas de 0,3476: no se destaca. En el barrido esa celda no podía destacarse sola: su valor p no baja de 1 entre 10.001, y sola habría necesitado uno menor que 0,05 dividido entre 22.816. Que no se destaque no dice que el trato sea normal. Su ventana estaba en «Lo ya visto» (n.º 1, 18): se conocía antes de calcular.

Según entre cuántas celdas se elija, la p corregida de esa celda:

| Familia | Celdas | Benjamini-Hochberg | Holm | ¿Podía quedar por debajo de 0,05 ella sola? |
|---|---|---|---|---|
| Sola, como si fuera la única prevista | 1 | 0,0032 | 0,0032 | sí |
| Las ventanas del club de esa medida y longitud dentro del periodo de su hipótesis | 10 | 0,0173 | 0,0320 | sí |
| Las ventanas del club de esa medida y longitud | 18 | 0,0312 | 0,0576 | sí |
| Las ventanas del club de esa medida | 54 | 0,0702 | 0,1696 | sí |
| Las ventanas del club de penaltis y de expulsiones | 111 | 0,0592 | 0,3392 | sí |
| Todas las celdas del club | 279 | 0,0992 | 0,8671 | sí |
| Las ventanas de esa medida y longitud de todos los clubes de su liga | 268 | 0,3484 | 0,8575 | sí |
| Todas las celdas de su liga | 4.429 | 0,2674 | 1,0000 | no |
| Toda la rejilla del barrido | 22.816 | 0,3476 | 1,0000 | no |

Con Benjamini-Hochberg queda por debajo de 0,05 en 3 de las 9 familias; con Holm, en 2. Solo la última, la rejilla entera, se fijó antes de ver ninguna celda. Las demás se escriben aquí con las cifras ya a la vista: enseñan cuánto depende el resultado de la familia, y ninguna da un veredicto. Las celdas de una familia no son independientes: las ventanas de un club comparten temporadas y las de una temporada tienen un valor p optimista (`barrido/009-barrido/README.md`), y los penaltis por tiro usan el mismo recuento que los penaltis. Con Benjamini-Hochberg, varias celdas con valores p bajos se rebajan unas a otras la p corregida; con Holm también, pero menos. Por eso se dan las dos.

Clubes con alguna ventana de 3 temporadas de penaltis con un valor p igual o menor, sin contar al FC Barcelona: en La Liga, 0 de 31 (0 con el efecto a favor y 0 en contra); en las cinco ligas, 7 de 148 (5 y 2). Entre los clubes que tienen tantas ventanas de esas como el que más de su liga: 0 de 5 en La Liga y 3 de 28 en las cinco. Es un recuento, no una probabilidad: la medida y la longitud vienen de la cifra del tercero, no de un criterio fijado antes, y las ventanas de un mismo club comparten temporadas.

**Mister Chip, penaltis de 2018/19 a 2020/21.** En 114 partidos: 23 penaltis a favor y 14 penaltis en contra; saldo, +9. Un equipo medio de su liga y temporada, en esos mismos partidos y en el mismo campo, habría tenido 21,0 y 21,0. El modelo, que cuenta además con la fuerza de los dos equipos, espera 29,4 y 14,4; saldo, +15,0. La diferencia entre el saldo y lo que espera el modelo es -6,0: -0,0525 por partido. Con los tiros de los dos equipos en el modelo, -0,0412 por partido (114 partidos). Es una celda del barrido: entre sus comparables (103 club-temporadas de 17 clubes) es el 17 de 18, con un valor p sin corregir de 0,3935 y una p corregida entre las 22.816 celdas de 0,9502: no se destaca. En el barrido esa celda no podía destacarse sola: su valor p no baja de 1 entre 10.001, y sola habría necesitado uno menor que 0,05 dividido entre 22.816. Que no se destaque no dice que el trato sea normal. Su ventana estaba en «Lo ya visto» (n.º 18): se conocía antes de calcular.

Según entre cuántas celdas se elija, la p corregida de esa celda:

| Familia | Celdas | Benjamini-Hochberg | Holm | ¿Podía quedar por debajo de 0,05 ella sola? |
|---|---|---|---|---|
| Sola, como si fuera la única prevista | 1 | 0,3935 | 0,3935 | sí |
| Las ventanas del club de esa medida y longitud dentro del periodo de su hipótesis | 6 | 0,8140 | 1,0000 | sí |
| Las ventanas del club de esa medida y longitud | 18 | 0,7873 | 1,0000 | sí |
| Las ventanas del club de esa medida | 54 | 0,8810 | 1,0000 | sí |
| Las ventanas del club de penaltis y de expulsiones | 111 | 0,9473 | 1,0000 | sí |
| Todas las celdas del club | 279 | 0,7971 | 1,0000 | sí |
| Las ventanas de esa medida y longitud de todos los clubes de su liga | 268 | 0,8535 | 1,0000 | sí |
| Todas las celdas de su liga | 4.429 | 0,8744 | 1,0000 | no |
| Toda la rejilla del barrido | 22.816 | 0,9502 | 1,0000 | no |

Con Benjamini-Hochberg queda por debajo de 0,05 en 0 de las 9 familias; con Holm, en 0. Solo la última, la rejilla entera, se fijó antes de ver ninguna celda. Las demás se escriben aquí con las cifras ya a la vista: enseñan cuánto depende el resultado de la familia, y ninguna da un veredicto. Las celdas de una familia no son independientes: las ventanas de un club comparten temporadas y las de una temporada tienen un valor p optimista (`barrido/009-barrido/README.md`), y los penaltis por tiro usan el mismo recuento que los penaltis. Con Benjamini-Hochberg, varias celdas con valores p bajos se rebajan unas a otras la p corregida; con Holm también, pero menos. Por eso se dan las dos.

Clubes con alguna ventana de 3 temporadas de penaltis con un valor p igual o menor, sin contar al FC Barcelona: en La Liga, 25 de 31 (19 con el efecto a favor y 20 en contra); en las cinco ligas, 125 de 148 (88 y 92). Entre los clubes que tienen tantas ventanas de esas como el que más de su liga: 5 de 5 en La Liga y 28 de 28 en las cinco. Es un recuento, no una probabilidad: la medida y la longitud vienen de la cifra del tercero, no de un criterio fijado antes, y las ventanas de un mismo club comparten temporadas.

**Maketo Lari, penaltis de 2013/14 al 3 de febrero de 2020.** En 250 partidos: 64 penaltis a favor y 17 penaltis en contra; saldo, +47. Un equipo medio de su liga y temporada, en esos mismos partidos y en el mismo campo, habría tenido 38,6 y 38,6. El modelo, que cuenta además con la fuerza de los dos equipos, espera 56,8 y 24,9; saldo, +31,9. La diferencia entre el saldo y lo que espera el modelo es +15,1: +0,0605 por partido. Con los tiros de los dos equipos en el modelo, +0,0694 por partido (250 partidos). Su ventana no es la de ningún contraste ni una celda del barrido: no hay ninguna familia fijada sobre la que corregir un valor p, y no se da ninguno. Sin comparables, esa diferencia no dice si es mucha o poca para un equipo de su nivel: eso lo miden los contrastes de sus periodos, en la tabla de arriba.

**Maketo Lari, expulsiones de 2013/14 al 3 de febrero de 2020.** En 250 partidos: 40 expulsiones del rival y 14 expulsiones propias; saldo, +26. Un equipo medio de su liga y temporada, en esos mismos partidos y en el mismo campo, habría tenido 30,7 y 30,7. El modelo, que cuenta además con la fuerza de los dos equipos, espera un saldo de +10,4. De cada lado por separado no se da lo que espera: en esta medida falla por lado en los partidos muy desiguales y solo se compensa en el saldo (`analisis/004-elo-y-modelo/README.md`). La diferencia entre el saldo y lo que espera el modelo es +15,6: +0,0626 por partido. Con los tiros de los dos equipos en el modelo, +0,0778 por partido (250 partidos). Su ventana no es la de ningún contraste ni una celda del barrido: no hay ninguna familia fijada sobre la que corregir un valor p, y no se da ninguno. Sin comparables, esa diferencia no dice si es mucha o poca para un equipo de su nivel: eso lo miden los contrastes de sus periodos, en la tabla de arriba.

**Mister Chip, expulsiones de 2016/17 a 2025/26 (su «última década», que no podemos reproducir con exactitud).** En 380 partidos: 59 expulsiones del rival y 31 expulsiones propias; saldo, +28. Un equipo medio de su liga y temporada, en esos mismos partidos y en el mismo campo, habría tenido 44,6 y 44,6. El modelo, que cuenta además con la fuerza de los dos equipos, espera un saldo de +12,4. De cada lado por separado no se da lo que espera: en esta medida falla por lado en los partidos muy desiguales y solo se compensa en el saldo (`analisis/004-elo-y-modelo/README.md`). La diferencia entre el saldo y lo que espera el modelo es +15,6: +0,0411 por partido. Con los tiros de los dos equipos en el modelo, +0,0396 por partido (380 partidos). Su ventana no es la de ningún contraste ni una celda del barrido: no hay ninguna familia fijada sobre la que corregir un valor p, y no se da ninguno. Sin comparables, esa diferencia no dice si es mucha o poca para un equipo de su nivel: eso lo miden los contrastes de sus periodos, en la tabla de arriba.

**Real Madrid TV, expulsiones en Liga de 2005/06 a 2017/18 (su gráfico cuenta desde 2001/02 y más competiciones).** En 494 partidos: 90 expulsiones del rival y 46 expulsiones propias; saldo, +44. Un equipo medio de su liga y temporada, en esos mismos partidos y en el mismo campo, habría tenido 81,1 y 81,1. El modelo, que cuenta además con la fuerza de los dos equipos, espera un saldo de +22,9. De cada lado por separado no se da lo que espera: en esta medida falla por lado en los partidos muy desiguales y solo se compensa en el saldo (`analisis/004-elo-y-modelo/README.md`). La diferencia entre el saldo y lo que espera el modelo es +21,1: +0,0427 por partido. Con los tiros de los dos equipos en el modelo, +0,0196 por partido (494 partidos). Es la ventana del contraste `A-expulsiones-principal`, que está en la tabla de arriba.

**Real Madrid TV, amarillas en Liga de 2005/06 a 2017/18 (su gráfico cuenta desde 2001/02).** En 494 partidos: 1.391 amarillas del rival y 909 amarillas propias; saldo, +482. Un equipo medio de su liga y temporada, en esos mismos partidos y en el mismo campo, habría tenido 1.272,4 y 1.272,4. El modelo, que cuenta además con la fuerza de los dos equipos y con las faltas que comete cada uno, espera un saldo de +526,4. De cada lado por separado no se da lo que espera: en esta medida falla por lado en los partidos muy desiguales y solo se compensa en el saldo (`analisis/004-elo-y-modelo/README.md`). La diferencia entre el saldo y lo que espera el modelo es -44,4: -0,0899 por partido. Es la ventana del contraste `A-amarillas_por_falta-principal`, que está en la tabla de arriba.

Lo que esta escalera no mide. El modelo saca la fuerza de cada equipo de sus resultados: si el arbitraje hubiera movido resultados, parte estaría ya dentro de lo que espera. No sabe cuánto pisa el área un equipo ni cuánto tiene el balón: de eso solo tiene los tiros, y en una variante. Un trato común a todos los clubes dominantes quedaría dentro de los comparables. No hay dato de expulsiones de antes de 2005/06 ni de penaltis de antes de 2006/07. Y un saldo cerca de lo esperado no indica que el trato sea normal: pasaría inadvertido un efecto menor que el detectable (`RESULTADOS.md`).
<!-- escalera:fin -->

## Ejecución

Una sola, el 30 de diciembre de 2026, de 17:35:52 a 17:35:54, con el código del commit `8337a72` y sin errores. Antes, ese mismo día, `dev` se subió a GitHub con lo fijado (ese commit) y el ensayo mudo salió limpio: 7 hechos, 2 con celda, 2 con contraste, 3 sin referencia, 0 con menos partidos que la ventana, 6 con tiros, 18 familias, 8 filas de clubes y 12 entradas. Se reproduce byte a byte con `--fecha 2026-12-30 --commit 8337a72`: comprobado ese día, con las salidas ya en un commit (`69b151d`), sin que cambie ningún fichero.

Repetida ese mismo día, de 18:24:05 a 18:24:08, con el código del commit `88245f6`, para corregir un fallo de redondeo del texto que la auditoría encontró después de ejecutar (ver «Fe de erratas»). Respecto a la primera salida, que queda en el commit `69b151d`, solo cambian una cifra de una frase y la columna del commit de `escalera.csv`. Desde entonces se reproduce byte a byte con `--fecha 2026-12-30 --commit 88245f6`: comprobado, con las salidas ya en un commit (`7ece3e7`), sin que cambie ningún fichero.

Antes de ejecutar, y sin leer ningún dato, un revisor aparte repasó el código y el texto fijado. No encontró ningún fallo de cálculo; lo que señaló se arregló con su prueba (adenda de `docs/planes/plan-06c.md`). Cuatro cosas del texto fijado cambiaron después de que Luis aprobara el plan y antes de leer ningún dato, y Luis las dio por buenas en la puerta 2: el valor p mínimo de una celda se escribe «1 entre N»; los recuentos llevan punto en los millares; una probabilidad pegada a 0,05 se escribe con los decimales que hagan falta para que no cambie de lado; y la frase de Holm dice «con Holm también, pero menos» donde decía «con Holm, no».

El texto de «Resultado» es lo que la ejecución dice. La auditoría va debajo.

## Auditoría

Skill `auditoria-anomalia`, 30 de diciembre de 2026, sobre la ejecución única: código del commit `8337a72`, salidas en el `69b151d`. Después de la fe de erratas se repitieron todas sus comparaciones contra la salida corregida, y siguen siendo ciertas. Sus cifras están en `escalera.csv`, en `familias.csv`, en `clubes.csv` o en la tabla que se cita, y las copió de ahí un script de usar y tirar, sin versionar, que se detiene si una comparación de las que aquí se afirman no es cierta. No calcula ninguna cifra nueva.

**Lo primero.** Nada de esto respalda la sospecha que motiva el trabajo, y nada de esto podía: el análisis se diseñó con todos los resultados a la vista y las siete cifras las eligieron terceros después de mirar. Los cinco contrastes prerregistrados que cubren estos años no rechazan. Las dos cifras que son una celda del barrido no se destacan (p corregida 0,3476 y 0,9502 entre las 22.816 celdas). Y dos de las siete quedan por debajo de lo que el modelo espera para un equipo de su fuerza: los penaltis de 2018/19 a 2020/21 (-6,0; puesto 17 de 18) y las amarillas de 2005/06 a 2017/18 (-44,4; puesto 13 de 18).

**Lo que alguien podría leer a favor de la sospecha,** dicho igual de claro. En las otras cinco el saldo queda por encima de lo que espera el modelo: +16,3 en los penaltis de 2015/16 a 2017/18, +15,1 en los penaltis de 2013/14 a febrero de 2020, +15,6 en las expulsiones de ese mismo tramo, +15,6 en las expulsiones de 2016/17 a 2025/26 y +21,1 en las expulsiones de 2005/06 a 2017/18. La de penaltis de 2015/16 a 2017/18 es además la más extrema de sus comparables (1 de 18; valor p sin corregir 0,0032), ningún otro club de La Liga tiene una ventana de tres temporadas de penaltis igual de extrema (0 de 31) y en las cinco ligas la tienen 7 de 148. Contando solo las 18 ventanas de tres temporadas de penaltis del club, su p corregida con Benjamini-Hochberg es 0,0312, por debajo de 0,05; con Holm, 0,0576, por encima.

Por qué nada de eso es un hallazgo:

- La ventana no la fijó nadie antes de mirar: la eligió un tercero porque la cifra llamaba la atención, y estaba en «Lo ya visto». Las tres temporadas siguientes, que da el mismo autor, quedan por debajo de lo esperado (-6,0; 17 de 18): es lo que cabe esperar detrás de un extremo elegido después de mirar.
- En la única familia fijada antes de ver ninguna celda, la rejilla entera, su p corregida es 0,3476, y en el barrido esa celda no podía destacarse sola.
- Las familias en que queda por debajo de 0,05 son las más pequeñas, y todas se escribieron con las cifras a la vista: las tres menores con Benjamini-Hochberg (1, 10 y 18 celdas) y las dos menores con Holm (1 y 10). En cuanto se cuentan las ventanas del club de esa medida de cualquier longitud (54 celdas) ya no baja de 0,05 con ninguna de las dos (0,0702 y 0,1696).
- El contraste prerregistrado del periodo que la contiene, `A-penaltis-principal` (2006/07–2017/18, 456 partidos), da +0,0201 por partido y el puesto 6 de 18.
- No son cinco indicios independientes: las ventanas se pisan. La de penaltis de 2013/14 a febrero de 2020 contiene la de 2015/16 a 2017/18, y su diferencia con el modelo (+15,1) es menor que la de esas tres temporadas solas (+16,3): fuera de ellas, el resto de esa ventana no suma a favor. La de expulsiones de 2005/06 a 2017/18 es la del contraste `A-expulsiones-principal`, que no rechaza (valor p sin corregir 0,0698; p corregida 0,3492; puesto 2 de 19), y las otras dos de expulsiones comparten temporadas con ella y entre sí.

**Lo que enseña la escalera,** que es lo que se preguntaba. En las siete cifras el saldo en bruto es positivo, y en las siete el modelo espera también un saldo positivo para un equipo de esa fuerza, mientras que un equipo medio de la liga tendría saldo cero. Saldo que hubo y saldo que espera el modelo, en el orden del texto: +30 y +13,7; +9 y +15,0; +47 y +31,9; +26 y +10,4; +28 y +12,4; +44 y +22,9; +482 y +526,4. En las siete, una parte de la cifra en bruto, o toda, es la fuerza del equipo. Lo que queda después se mide entre comparables y se corrige por todo lo que se miró, y ahí es donde ninguna se destaca ni rechaza. En la cifra más llamativa, la de penaltis de 2015/16 a 2017/18, lo que la separa de un hallazgo no es la fuerza del equipo ni los comparables, entre los que es la primera, sino que la ventana se eligió después de mirar y la corrección por todo lo que se miró.

**1. Reproducción.** Repetida con `--fecha 2026-12-30 --commit 8337a72`: las cuatro tablas y el texto de «Resultado» salen idénticos. Tras la fe de erratas, lo mismo con `--commit 88245f6`. Las siete tablas de `datos/` que lee tienen la huella que anotó `analisis/006-contrastes/entradas.csv` antes de la etiqueta `metodo-v1.0`. `python -m arbitraje.congelado comprobar` señala solo `PROTOCOLO.md` y `PROTOCOLO.sha256`, como se espera desde la versión 1.7 del protocolo. Límite: quien lea el repositorio no puede repetirla, porque esas tablas no están en git. Están sus huellas, en `entradas.csv`.

**2. Segunda fuente.** Lo que hubo en cada cifra es lo que ya cotejaron el 007 y el 010: la ejecución se detiene si los partidos o los dos lados no son los de esos cotejos. Por fuente (`por_fuente.csv` de las dos carpetas):

- Penaltis de 2015/16 a 2017/18 (33 y 3): salen de los eventos de Sportmonks, y no hay segunda fuente completa. Las estadísticas de Sportmonks traen 76 de los 114 partidos y el European Soccer Database, 38. La cifra del tercero es la misma.
- Penaltis de 2018/19 a 2020/21: las estadísticas de Sportmonks dan uno menos en cada lado (22 y 13 frente a 23 y 14), con lo que el saldo no cambia.
- Penaltis de 2013/14 a febrero de 2020: solo los eventos traen los 250 partidos (las estadísticas, 136; el European Soccer Database, 114).
- Expulsiones de 2013/14 a febrero de 2020: football-data.co.uk y el volcado de Transfermarkt dan 40 y 14; los eventos de Sportmonks, 39 y 14.
- Expulsiones de 2016/17 a 2025/26: aquí la cifra depende de la fuente. Las propias son 31 en las cuatro fuentes completas; las del rival, 59 en football-data.co.uk, de donde sale la nuestra, 58 en el volcado, 56 en las estadísticas de Sportmonks y 53 en sus eventos. El tercero dice 55 y 30 para una ventana que no se puede reproducir con exactitud, y el 007 dejó esa cifra sin veredicto. Con otra fuente el saldo sería menor que el nuestro.
- Expulsiones de 2005/06 a 2017/18: saldo de +44 con football-data.co.uk y +43 con Sportmonks.
- Amarillas de 2005/06 a 2017/18: saldo de +482 con football-data.co.uk y +525 con Sportmonks. Las dos fuentes no cuentan igual las amarillas (`analisis/002-cotejo-fuentes/README.md`); el contraste y esta cifra usan la primera.

**3. Comparaciones múltiples.** Es de lo que trata el análisis. Las probabilidades que cuentan son las publicadas: la p corregida de cada celda entre las 22.816 del barrido (0,3476 y 0,9502) y la de cada contraste dentro de su familia (0,3492 en expulsiones y 0,7500 en amarillas por falta). De las nueve familias de cada tabla, ocho se escribieron después de ver las cifras: enseñan cuánto cambia la p corregida con la familia y ninguna da un veredicto. La columna de Benjamini-Hochberg no crece siempre con la familia (0,0702 con 54 celdas y 0,0592 con 111): el texto dice por qué. Tres de las siete cifras no llevan ninguna probabilidad, porque su ventana no es la de ningún contraste ni una celda del barrido: es la excepción a la regla 5 que Luis aprobó (decisión D6 del plan), y el texto dice en cada una que la diferencia sola no dice si es mucha o poca. Y hay una selección que nada de esto corrige: las siete cifras son las que tres terceros decidieron enseñar.

**4. Especificaciones alternativas.** La variante que el análisis lleva es el modelo con los tiros de los dos equipos, en las seis cifras de penaltis y de expulsiones. El signo del efecto es el mismo en las seis.

- Expulsiones de 2005/06 a 2017/18: el efecto baja a menos de la mitad, de +0,0427 a +0,0196 por partido. Es la repetición `A-expulsiones-con_tiros` ya publicada (puesto 3 de 19; valor p sin corregir 0,4395).
- Penaltis de 2015/16 a 2017/18: no baja, de +0,1433 a +0,1508. Los tiros no explican esa diferencia.
- Las otras cuatro: penaltis de 2018/19 a 2020/21, de -0,0525 a -0,0412; penaltis de 2013/14 a febrero de 2020, de +0,0605 a +0,0694; expulsiones de ese tramo, de +0,0626 a +0,0778; expulsiones de 2016/17 a 2025/26, de +0,0411 a +0,0396.
- De los contrastes citados, ninguna de sus 21 repeticiones de robustez rechaza (`analisis/006-contrastes/resultados.csv`).
- No se ha probado ninguna otra ventana, medida ni club: las siete cifras estaban en lista cerrada antes de ejecutar.

**5. La explicación inocente más fuerte,** en los dos sentidos.

- De las diferencias a favor, la primera es la selección: quien enseña una cifra enseña la ventana en que más llama la atención. Entre 18 ventanas de tres temporadas de un club, la más extrema parecerá extrema, y la siguiente del mismo autor ya queda por debajo de lo esperado.
- La segunda es lo que el modelo no ve. Saca la fuerza de cada equipo de sus resultados, y no sabe cuánto pisa el área ni cuánto tiene el balón. Un equipo que ataca mucho por dentro puede recibir más penaltis, y uno que tiene más el balón, menos tarjetas, de lo que su fuerza sola hace esperar. Los tiros recogen parte de eso en las expulsiones de 2005/06 a 2017/18 y nada en los penaltis de 2015/16 a 2017/18: ahí la explicación tendría que venir de algo que los tiros no miden, y con estos datos no se puede comprobar.
- La tercera son los recuentos pequeños. En los penaltis de 2015/16 a 2017/18 el modelo espera 24,3 a favor y 10,7 en contra en 114 partidos, y hubo 33 y 3: unos pocos penaltis mueven mucho el saldo.
- De las diferencias en contra, las mismas tres. Que los penaltis de 2018/19 a 2020/21 y las amarillas queden por debajo de lo esperado no indica un trato desfavorable, igual que las otras no indican uno favorable.
- Y un trato común a todos los clubes dominantes quedaría dentro de los comparables: ni esta escalera ni los contrastes lo verían.

**6. Vocabulario.** Las pruebas del README pasan con el resultado y con esta sección, y ninguna frase atribuye intención. El texto no presenta ninguna familia como veredicto ni ningún puesto como hallazgo; de las celdas dice que no destacarse no indica que el trato sea normal, y de los saldos, que quedar cerca de lo esperado tampoco.

**Lo que la auditoría encontró en el texto.** En los penaltis de 2018/19 a 2020/21 el texto decía que un equipo medio «habría tenido 20,9 y 21,0». Son la misma media, 20,95 (`escalera.csv`): las dos sumas se hacen en coma flotante y, al escribirlas con un decimal, cada una caía a un lado. En las otras seis cifras las dos medias salen escritas iguales, que es lo que tiene que pasar cuando el club juega los mismos partidos en casa que fuera. Es un fallo de redondeo del código, visto después de ejecutar; no cambia ninguna otra cifra ni ninguna tabla. El punto 14 del método dice cómo se corrige: con su prueba, con la salida anterior en el historial de git y con una fe de erratas aquí. Luis decidió ese día corregirlo así, y está corregido: ver «Fe de erratas».

**Lo ya visto.** Las dos ventanas de penaltis que son una celda del barrido estaban en «Lo ya visto» (n.º 1 y 18, y n.º 18), y el texto lo dice en cada una. Las siete cifras son, por diseño, recuentos que ya se conocían: los cotejaron el 007 y el 010. De los tres terceros, el autor conocía las cifras de dos antes de empezar, y el vídeo del tercero lo vio con las tres ejecuciones únicas ya hechas (secciones 8 y 11 de `docs/hechos-verificados.md`).

**Veredicto: publicable con salvedades.** Las cifras se reproducen, son las de sus tablas y el texto no les hace decir más. Lo que se publica es el análisis en el repositorio: no hay hilo. Las salvedades tienen que ir en lo que se publique:

- No es un contraste y no cambia ninguno: ningún contraste rechaza, y eso va lo primero.
- Es exploratorio y se diseñó con todos los resultados a la vista: no puede confirmar nada ni dar un hallazgo.
- Las siete cifras las eligieron terceros después de mirar, y nada corrige esa selección. Tres no llevan ninguna probabilidad.
- La cifra de penaltis de 2015/16 a 2017/18 es la más extrema de sus comparables y ningún otro club de La Liga tiene una ventana así. Se dice, y se dice a la vez por qué no es un hallazgo: la ventana estaba elegida y vista, su p corregida en la única familia fijada antes es 0,3476, en el barrido no podía destacarse sola y el contraste de su periodo deja al club en el puesto 6 de 18.
- Las tablas de familias no dan ningún veredicto: ocho de las nueve se escribieron después de ver las cifras, y solo en las más pequeñas baja de 0,05.
- Las ventanas se pisan: cinco cifras por encima de lo esperado no son cinco indicios.
- En las tres cifras sin referencia, la diferencia con el modelo no dice si es mucha o poca.
- En las expulsiones de 2016/17 a 2025/26 la cifra depende de la fuente y la ventana del tercero no se reproduce con exactitud.
- El modelo saca la fuerza de los resultados y no ve el área ni el balón; un trato común a los clubes dominantes no se vería.
- Solo el FC Barcelona: del Real Madrid, con el que comparan los tres terceros, no hay contraste.
- Una cifra del texto se corrigió después de ejecutar, por un fallo de redondeo: lo dice la fe de erratas.

## Fe de erratas

**30 de diciembre de 2026: dos sumas iguales, escritas distinto.** La auditoría encontró, después de la ejecución única, que en los penaltis de 2018/19 a 2020/21 el texto decía que un equipo medio «habría tenido 20,9 y 21,0». Las dos medias son la misma, 20,95 (`escalera.csv`): a favor y en contra se suman en distinto orden y, en coma flotante, una suma queda apenas por debajo de 20,95 y la otra apenas por encima, así que al escribirlas con un decimal cada una caía a un lado. Ni las pruebas ni la revisión aparte lo habían visto.

Luis decidió corregirlo como dice el punto 14 del método. El texto redondea ahora en decimal, después de quitar el ruido de la coma flotante, y en los empates se aleja del cero (`relato._decimal`, con su prueba, que falla sin el arreglo; commit `88245f6`). La ejecución se repitió con la misma fecha: la frase dice «21,0 y 21,0», y no cambia nada más que eso y la columna del commit de `escalera.csv`, comprobado comparando las dos salidas. Ningún cálculo, ninguna otra cifra del texto y ninguna de las otras tres tablas cambian. La salida original está en el commit `69b151d`.

## Cómo se reproduce

```bash
pytest fuera-de-protocolo
python fuera-de-protocolo/011-de-la-cifra-al-contraste/de_la_cifra.py --ensayo
python fuera-de-protocolo/011-de-la-cifra-al-contraste/de_la_cifra.py --fecha AAAA-MM-DD --commit XXXXXXX
```

El ensayo hace el cálculo entero y no escribe nada: solo dice nueve recuentos (hechos, con celda, con contraste, sin referencia, con menos partidos que su ventana, con tiros, familias, filas de clubes y entradas). Con la fecha y el commit de la ejecución, que están en `escalera.csv`, la tercera orden no debe cambiar ningún fichero: desde la fe de erratas son `--fecha 2026-12-30 --commit 88245f6`. Se reproduce con las salidas ya en un commit: con un cambio sin commit en el README, que lleva lo fijado, no se ejecuta. Hacen falta `datos/ciego/` y `datos/modelo/`, que no están en git.

No necesita el protocolo de la versión 1.6: admite, como el 010, que `PROTOCOLO.md` y `PROTOCOLO.sha256` difieran de la etiqueta `metodo-v1.0`. Lee las tablas publicadas del 006, del 007, del 009 y del 010, así que en el orden de reproducción va después de ellos. Marcar un hilo no la cambia: de `analisis/006-contrastes/resultados.csv` y de `barrido/009-barrido/celdas.csv` guarda en `entradas.csv` la huella del contenido sin la columna `publicado`.
