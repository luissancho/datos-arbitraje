# 009 · Barrido

Plan 6b (`docs/planes/plan-06b.md`). Todo lo que hay por encima de «Resultado» se escribe antes de ver ninguna celda, y es lo que lleva la etiqueta `metodo-barrido-v1.0`. Después solo se rellenan «Resultado», «Auditoría» y «Veredicto».

## Pregunta

La de la sección 8 del protocolo: en todo club de las cinco ligas, cada medida principal y secundaria y toda ventana de 1, 3 y 5 temporadas consecutivas, ¿se aparta el trato de lo esperable para un equipo de su nivel más de lo que produce el azar, una vez corregido por todas las celdas de la rejilla? Y, al lado, cuántas celdas superarían la corrección por azar, según la calibración con datos simulados sin ningún efecto.

## Clasificación

Exploratorio, por protocolo: la sección 8 dice que ningún hallazgo del barrido se presenta como confirmación. Cada salida lo dice: toda tabla lleva la columna `tipo` con el valor `exploratorio` y todo texto empieza por «Exploratorio.». La rejilla, el método, la corrección y la calibración son los de la sección 8: no es fuera de protocolo.

Se decide después de ver los contrastes A, B y C (`RESULTADOS.md`, 11 de diciembre de 2026), el control europeo, el cotejo de terceros (007) y el análisis de árbitros (008, `RESULTADOS-ARBITROS.md`), y antes de ver ninguna celda. «Ciego» quiere decir aquí fijado antes de ver ninguna celda (decisión D5): el método no es ciego a los nombres, porque la sal es pública desde el 11 de diciembre de 2026 y los resultados con nombre de las fases 4 y 5 ya se conocían. Todo el cálculo va con los códigos de la capa ciega y los nombres de los clubes solo se ponen al escribir.

El FC Barcelona entra en la rejilla como cualquier club, sin ranking ni sección propios (decisión D4). El resumen empieza por sus celdas, en los dos sentidos, y dice que usan los mismos partidos que los contrastes A y B y que no los sustituyen.

Las filas van en `RESULTADOS-BARRIDO.md`, en la raíz, que escribe entero el código de esta carpeta (decisión D2). `RESULTADOS.md` y `RESULTADOS-ARBITROS.md` no se tocan. Se publican todas las celdas, destacadas o no (decisión D3).

## Datos

Solo entradas ya congeladas en la fase 4; no se ajusta ningún modelo:

| Entrada | Qué es |
|---|---|
| `datos/modelo/saldos_liga_{medida}_{variante}.parquet` | La anomalía del saldo de cada equipo en cada partido, con lo que espera el modelo y su varianza (análisis 004) |
| `datos/modelo/dominio.parquet` | El dominio de cada club en cada temporada: su Elo medio menos el de su liga |
| `analisis/004-elo-y-modelo/modelo.csv` | Familia y dispersión de cada recuento, para simular |
| `analisis/003-tasas-base/tasas.csv` | Las ligas y temporadas que entran en cada medida |
| `datos/equivalencias/equipos.csv` | El nombre de cada club, que con la sal publicada se casa con su código al escribir |
| `barrido/009-barrido/ya_visto.csv` | Las celdas que tocan una cifra que el autor ya conocía (decisión D6) |
| `datos/barrido/decide.parquet` | Qué valor p decide en cada celda, calculado antes de la etiqueta y fuera de git (precisión 13) |
| `barrido/009-barrido/calibracion.csv` | La calibración con 1.000 conjuntos simulados sin efecto (precisión 12) |
| `barrido/009-barrido/nivel.csv` | Cuántas veces queda una celda por debajo de 0,05 sin ningún efecto (precisión 15) |
| `barrido/009-barrido/potencia.csv` | El efecto detectable por medida, ventana, liga y sentido (precisión 16) |

Ninguna de las tablas de `datos/` está en git. Antes de la etiqueta, `congelado_barrido.py anotar` escribe en `entradas.csv` las huellas de todo lo que lee la ejecución, y la ejecución se detiene si alguna cambia. `calibracion.csv`, `nivel.csv` y `potencia.csv` dicen con qué opciones se hicieron (`n`, `puesto_en_una`, `sin_icc_en_una`): la ejecución se detiene si no son las suyas o si la calibración no tiene en total las celdas con valor p.

## Método

Lo que el protocolo deja a quien construye. Luis lo aprobó con el plan el 16 de diciembre de 2026 y no se retoca después de la etiqueta. Son las precisiones del plan 6b.

1. **Clubes.** Todo club con al menos una temporada que entre en la medida en alguna de las cinco ligas, según las tablas de saldos congeladas del 004.
2. **Medidas.** Las cinco de la sección 5: saldo de penaltis y saldo de expulsiones (principales); amarillas por falta, faltas y penaltis por tiro (secundarias). Con la anomalía y la varianza esperada del 004, variante principal. El signo positivo es el favorable al club.
3. **Temporadas.** Las que entran en la medida para su liga según `tasas.csv`. No se parte en los periodos A y B.
4. **Ventana.** 1, 3 o 5 temporadas consecutivas del calendario, todas del club en esa liga y todas dentro de la medida. Un descenso o una temporada que no entra en la medida cortan la ventana: no se salta. Se toman todas, deslizando de una en una, así que se solapan.
5. **Celda.** Un club, una medida y una ventana. Es la unidad de la rejilla y de la corrección.
6. **Método de cada celda.** El de la sección 7, con las funciones congeladas de `arbitraje.placebos`, sin cambiarlas: el estadístico tipificado; las club-temporadas comparables de los demás clubes, de cualquier temporada, en la banda de dominio en torno al dominio medio del club en la ventana, ensanchada hasta 100; 10.000 conjuntos de tantas club-temporadas como tenga la ventana, sin reemplazo y con la semilla 2026; el valor p bilateral; el puesto y el valor p entre clubes comparables; y la correlación intraclase. Decide el valor p de los conjuntos o, si la correlación supera 0,2 o no está definida, el de clubes. Los partidos del club entran en sus comparables por la fila del rival: el protocolo solo excluye sus club-temporadas, todas. Por eso, antes de la etiqueta, la correlación intraclase de `decide.parquet` (precisión 13) y el umbral de la potencia (precisión 16) también leen esos partidos, por la fila del rival; nunca la fila del club.
7. **Efecto.** La anomalía media del saldo por partido, con su intervalo de confianza del 95 % por remuestreo de las temporadas del club, 10.000 veces. Con una temporada no hay intervalo; con tres, es tosco.
8. **Sin contraste.** Una celda con menos comparables que temporadas lleva «sin contraste», con su motivo, y no entra en la corrección. Cualquier otro error detiene la ejecución sin escribir nada.
9. **Corrección.** Una sola familia de Benjamini-Hochberg, q = 0,05, con todas las celdas con valor p de las cinco medidas, las tres ventanas y las cinco ligas. Se destaca una celda si su p corregida es menor que 0,05. El sentido es el signo del efecto.
10. **Suelo.** Cada celda lleva su valor p mínimo posible (1/10.001 con los conjuntos, o 1/(clubes comparables + 1) si decide el de clubes) y si una celda aislada podría destacarse con él: `podia_destacar`, sí si el mínimo es menor que 0,05/m, con m las celdas con valor p.
11. **Calibración.** Se simulan 1.000 conjuntos de datos con el modelo congelado y sin ningún efecto: cada partido una vez, con lo que espera el modelo y la familia y la dispersión de `modelo.csv`; en las medidas con saldo, el rival lleva el signo contrario. El Elo, el dominio y los comparables de cada celda quedan fijos. Cada conjunto pasa por la rejilla entera y por su corrección, con el mismo valor p que decide en cada celda. Se publica, por medida y ventana y en total, la media de celdas que superan la corrección, los percentiles 5 y 95 y la proporción de conjuntos en que se destaca alguna. La simulación usa la semilla 2026 en una corriente distinta de la de los conjuntos.
12. **Antes de la etiqueta.** La calibración solo usa datos simulados y se hace antes de la etiqueta; `calibracion.csv` es una entrada de la ejecución. Qué valor p decide en cada celda se calcula también antes, con la correlación intraclase de sus comparables, sin el club; se guarda como sí o no, fuera de git, y en git solo van recuentos (`decide.csv`).
13. **Nivel.** Por medida y ventana, la proporción de celdas sin efecto con un valor p sin corregir menor que 0,05, contada donde deciden los conjuntos (margen de 0,02 a 0,10), y la proporción de conjuntos simulados en que se destaca alguna celda (no más de 0,07).
14. **Potencia.** Hasta 20 celdas por medida, ventana y liga, elegidas por su código con la semilla 2026. Se multiplica por una razón, de 1,25 a 5 en pasos de 0,25 y con 200 simulaciones por punto, el recuento que favorece al club y, aparte, el que lo perjudica. Se destaca si su valor p queda por debajo de 0,05/m, como si fuera la única celda. Se publica el rango de la menor razón que llega a 8 de cada 10 veces entre tres celdas o más.
15. **Repeticiones** (decisión D7). Las variantes de la sección 4 (`sin_publico`, `sin_recambio`, `sin_completadas` y `con_estadisticas`) en toda celda cuya ventana tenga una temporada afectada; la especificación con los tiros (`con_tiros`), en penaltis y expulsiones, solo en las celdas destacadas. Cada repetición rehace la familia con ella en lugar de la principal y nunca la sustituye.
16. **Lo ya visto** (decisión D6). Una celda toca una cifra de las secciones 7, 8 o 10 de `docs/hechos-verificados.md` si coinciden el club, la clase de recuento y exactamente las temporadas. Va en `ya_visto.csv`, con la clave del club, y se presenta como comprobación de datos ya publicados.
17. **Nombres.** Con nombre salen solo `RESULTADOS-BARRIDO.md`, `celdas.csv` y `robustez.csv`, y ninguna lleva un código de la capa ciega. Las dos tablas llevan la columna `publicado`, en «no».
18. **Una sola ejecución,** todo o nada, precedida de un ensayo mudo con un conjunto simulado de la calibración en lugar de las anomalías reales, que solo escribe recuentos.

## Lectura fijada

El texto de `RESULTADOS-BARRIDO.md` lo escribe el código (`lectura.py`) con las frases del anexo del plan 6b, fijadas antes de ver ninguna celda. Empieza por «Exploratorio.», sigue con los hallazgos y la calibración, juntos, y después el resumen en este orden: lo que no respalda la sospecha que motiva el trabajo; lo que la respaldaría; lo demás, en cualquier sentido y con cualquier club; lo que no se puede concluir. Una lista vacía dice «Ninguna.». Las celdas van en el orden de la rejilla (liga, club, medida, ventana), nunca por resultado. Una desviación desfavorable se publica igual que una favorable, y la de un club cualquiera igual que la del FC Barcelona.

## Comprobaciones a ciegas

Parte II del plan 6b, sobre los datos reales y sin ningún resultado de ninguna celda: solo recuentos por medida, ventana y liga, y simulaciones con el modelo congelado y sin ningún efecto. Las tablas están en esta carpeta y las escribe `comprobaciones.py`. Las que llevan sufijo (`suelo_n1000000.csv`, `calibracion_iii.csv`, `nivel_iii.csv`, `calibracion_iii_iv.csv`, `nivel_iii_iv.csv`, `calibracion_ii_iii.csv` y `nivel_ii_iii.csv`) son de las opciones candidatas de la Desviación 8 (sección «Desviación que se propone aparte» del plan), que se decide en la puerta 2: (ii) un millón de conjuntos; (iii) en las ventanas de una temporada, el valor p por puesto entre las club-temporadas comparables; (iv) en esas ventanas, sin la regla de la correlación intraclase. Las demás son del protocolo tal como está.

### Lo que no cuadra

**Con el protocolo tal como está, ninguna celda puede destacarse sola** (`suelo.csv`). La rejilla tiene m = 22.816 celdas, todas con contraste. Con 10.000 conjuntos el valor p de una celda no baja de 1/10.001, y una celda aislada solo superaría la corrección con un valor p menor que 0,05/m, unas 2,19 millonésimas. Para que Benjamini-Hochberg destaque alguna tendrían que quedar a la vez 46 celdas en el mínimo. Era el hallazgo 2 del plan: con 10.000 conjuntos, una celda aislada solo puede destacarse si la rejilla no pasa de 500 celdas.

Las otras dos tablas lo confirman. En los 1.000 conjuntos simulados sin ningún efecto no se destaca ninguna celda en ninguna medida ni ventana: la media, los percentiles 5 y 95 y la proporción de conjuntos con alguna destacada son cero en todas las filas (`calibracion.csv`). Y ninguna de las 2.700 celdas de la potencia se destaca 8 de cada 10 veces, ni multiplicando por 5 el recuento que favorece al club ni el que lo perjudica (`potencia.csv`). La calibración no dice, por tanto, que la corrección mantenga lo que promete q = 0,05, sino que no puede fallar porque no puede destacar nada. Con el protocolo tal como está, un barrido sin celdas destacadas no diría nada de ninguna celda en particular.

**Las opciones (iii) y (iii) con (iv) no cambian eso.** Con las dos, la calibración vuelve a dar cero en todas las filas (`calibracion_iii.csv` y `calibracion_iii_iv.csv`). Las ventanas de 3 y 5 temporadas siguen con 10.000 conjuntos. En la de una temporada, con la (iii), el valor p no baja de 1/(comparables + 1), y la banda se ensancha hasta reunir al menos 100 comparables (precisión 6), así que queda muy por encima de 0,05/m. Solo la (ii) deja que una celda aislada se destaque: con un millón de conjuntos, bastaría con 1 celda en el mínimo (`suelo_n1000000.csv`); y, junto con la (iii), destaca celdas sin efecto demasiadas veces (arriba). La (ii) sola no se calibra: el plan solo la admite junto con la (iii) (hallazgo 3).

**La única opción calibrada que deja destacarse una celda aislada, la (ii) con la (iii), destaca celdas sin ningún efecto más veces de lo que permite la precisión 15** (`nivel_ii_iii.csv` y `calibracion_ii_iii.csv`). En los 1.000 conjuntos simulados sin ningún efecto se destaca alguna celda en 0,119 de ellos, por encima del 0,07 que fija la precisión 15 y del 0,05 que promete q; de media, 0,186 celdas por conjunto, y el percentil 95 es 1. Las celdas que se destacan sin efecto son de las ventanas de 3 temporadas, sobre todo, y de las de 5: en penaltis, 0,037 de los conjuntos en las de 3 y 0,015 en las de 5; en penaltis por tiro, 0,037 y 0,013; en expulsiones, 0,024 y 0,010; en amarillas por falta, 0,010 y 0,002; en faltas, 0,006 y 0,003. En las de una temporada, que con la (iii) deciden por puesto, ninguna. Por celda, el nivel sin corregir sigue dentro del margen en todas las medidas y ventanas: lo que falla es la cola, la de los valores p de una millonésima, que es la única que cuenta con m = 22.816.

La causa no se ha comprobado. Lo más probable es el hallazgo 3 del plan, que se creía propio de las ventanas de una temporada, en las de tres: con unas 100 comparables, los conjuntos distintos de tres club-temporadas son muchos menos que un millón y se solapan mucho, así que basta con que la celda sea más extrema que unos pocos conjuntos para caer al mínimo; con cinco, los conjuntos distintos son muchos más. Encaja con que falle más en las ventanas de 3 que en las de 5, pero no lo demuestra. Con el plan, la (ii) con la (iii) no se puede proponer tal como está.

**Donde decide el valor p por clubes, una celda sin efecto queda por debajo de 0,05 menos veces de lo que dice ese umbral** (`nivel.csv`). En las amarillas por falta pasa 0,0109; 0,0100 y 0,0118 de las veces, en las ventanas de 1, 3 y 5 temporadas; en las faltas, 0,0416; 0,0402 y 0,0391. El margen de 0,02 a 0,10 de la precisión 15 solo se aplica donde deciden los conjuntos, y esta tasa se da aparte, sin margen, así que no se sale de lo fijado. Pero en esas celdas el contraste es más conservador de lo que dice su umbral, y su mínimo, 1/(clubes comparables + 1), las deja sin poder destacarse aisladas (hallazgo 4 del plan; la nota «Por clubes» de la lectura lo dice).

**La calibración simula cada medida por separado** (hallazgo 6 de la revisión independiente; queda como límite). Los penaltis y los penaltis por tiro comparten el recuento de penaltis, y las faltas son la exposición de las amarillas por falta: en los datos reales esas celdas se mueven juntas y en la simulación no. El revisor lo juzga probablemente conservador; no se ha medido. Con el protocolo tal como está no cambia nada, porque no se destaca ninguna celda.

### Rejilla y suelo

La rejilla (`rejilla.csv`) tiene 22.816 celdas: 4.429 en La Liga, 5.281 en la Premier League, 4.552 en la Bundesliga, 4.454 en la Serie A y 4.100 en la Ligue 1, con entre 20 y 46 clubes por liga, medida y ventana. Por medida, en las ventanas de 1, 3 y 5 temporadas: penaltis, 1.932, 1.331 y 982; expulsiones, 2.224, 1.525 y 1.149; amarillas por falta, 2.146, 1.468 y 1.100; faltas, 2.146, 1.468 y 1.100; penaltis por tiro, 1.932, 1.331 y 982. Ninguna celda queda sin contraste. El suelo (`suelo.csv`) es el de arriba: con 10.000 conjuntos, 46 celdas a la vez en el mínimo; con un millón, 1.

### Qué valor p decide

`decide.csv` (precisión 13; cada celda, como sí o no, en `datos/barrido/decide.parquet`, fuera de git). En penaltis, expulsiones y penaltis por tiro deciden los conjuntos en todas las celdas. Decide el valor p por clubes, porque la correlación intraclase de los comparables supera 0,2 o no está definida, en 128, 114 y 103 celdas de amarillas por falta y en 1.266, 842 y 570 de faltas, en las ventanas de 1, 3 y 5 temporadas: 3.023 en total. En las faltas de una temporada es más de la mitad (1.266 de 2.146). Ya se sabía por el análisis 005 que la correlación más alta es la de las faltas.

### Calibración y nivel

Con el protocolo, la calibración es la de arriba: ninguna celda destacada (`calibracion.csv`). Donde deciden los conjuntos, una celda sin efecto queda por debajo de 0,05 entre 0,0506 y 0,0514 de las veces, según la medida y la ventana, dentro del margen de 0,02 a 0,10; donde decide el de clubes, lo dicho en «Lo que no cuadra». En ningún conjunto simulado se destaca alguna celda (`nivel.csv`, fila total), por debajo del 0,07 de la precisión 15. El hallazgo 3 del plan, que en las ventanas de una temporada basta con ser la más extrema de las comparables para caer al suelo, no llega a notarse con 10.000 conjuntos, porque haría falta que 46 celdas cayeran a la vez; con un millón sí podría, y por eso el plan solo admite la (ii) junto con la (iii).

Con la (iii), en las ventanas de una temporada donde decidían los conjuntos decide el puesto, y una celda sin efecto queda por debajo de 0,05 entre 0,0488 y 0,0490 de las veces; siguen decidiendo por clubes las mismas celdas que con el protocolo, y las ventanas de 3 y 5 no cambian (`nivel_iii.csv`). Con la (iii) y la (iv), decide el puesto en todas las celdas de una temporada, también en las 128 de amarillas por falta y las 1.266 de faltas que decidían por clubes, y la tasa queda entre 0,0488 y 0,0489 (`nivel_iii_iv.csv`). Todas dentro del margen.

Con la (ii) y la (iii), las ventanas de una temporada son las mismas que con la (iii) sola, y en las de 3 y 5, con un millón de conjuntos, una celda sin efecto queda por debajo de 0,05 entre 0,0506 y 0,0514 de las veces, dentro del margen. Lo que se sale es la proporción de conjuntos simulados con alguna celda destacada, 0,119 (`nivel_ii_iii.csv`, fila total), como se dice en «Lo que no cuadra».

Lo que tardan, con 1.000 conjuntos simulados: la del protocolo, 499,7 segundos y 1,28 GB de memoria como máximo; repetida con la calibración reorganizada por combinación (commit `4ecd579`), sale idéntica byte a byte y tardó 702,6 segundos con 0,81 GB, con otros cálculos en la misma máquina; la (iii), 583,4 segundos y 0,96 GB; la (iii) con la (iv), 542,4 segundos y 1,05 GB. La (ii) con la (iii) tardó 48.656 segundos de cálculo, unas 13,5 horas, con 1,65 GB, porque cada celda de 3 y 5 temporadas pasa por un millón de conjuntos; de principio a fin pasaron 73.449 segundos, porque parte del tiempo el proceso no corrió, probablemente con la máquina en reposo. La memoria se midió con `/usr/bin/time -l`, fuera del código versionado: es un tiempo y una memoria, no un resultado.

### Potencia

`potencia.csv` (precisión 16), con el protocolo: 135 filas de medida, ventana, liga y sentido, con 20 celdas cada una, 2.700 en total. Ninguna se destaca 8 de cada 10 veces con ninguna razón hasta 5, a favor ni en contra del club: con un valor p que no baja de 1/10.001, una celda aislada no puede quedar por debajo de 0,05/m por grande que sea el efecto. Con la (iii) o la (iii) con la (iv) pasaría lo mismo, por el suelo de arriba, y no se ha calculado. Con la (ii) y la (iii), las ventanas de 3 y 5 temporadas sí pueden destacarse, pero esa opción no pasa la calibración (arriba), y su potencia no se ha calculado.

### Ensayo mudo

`ensayo.py` hace el cálculo entero de la ejecución única con un conjunto simulado de la calibración en lugar de las anomalías reales, y solo escribe recuentos (`ensayo.csv`). Las 15 medidas y ventanas terminan, sin errores ni filas incoherentes: las 22.816 celdas tienen valor p, ninguna queda sin contraste y no se destaca ninguna, como se espera sin efecto. Las repeticiones de la decisión D7 que tocan alguna temporada afectada son 6.168 en total. Como no se destaca ninguna celda, el ensayo no pasa por las repeticiones con los tiros; ese camino lo cubren dos pruebas sintéticas con una celda desviada a propósito (`test_la_celda_desviada_se_destaca_y_es_favorable` y `test_las_destacadas_se_repiten_con_los_tiros`).

El cálculo tardó 1.137,6 segundos (1.139,5 en total, contando la carga) con 0,52 GB de memoria como máximo, medidos con `/usr/bin/time -l`. Corrió a la vez que la calibración del protocolo y la de la (iii), en una máquina de 10 núcleos. Es lo que tardaría la ejecución única con el protocolo. Con la (ii), las celdas de 3 y 5 temporadas pasarían por un millón de conjuntos y tardaría mucho más; se medirá con otro ensayo si se elige.

El ensayo corrió con el código anterior a los arreglos de la revisión (commit `cf6adba`) y no se repite: con las opciones del protocolo ninguno de los tres arreglos cambia ningún valor (la comprobación del número de conjuntos simulados, que pasa; el texto de la nota «Por clubes»; y la potencia con la (iv)).

Lo que tardan las demás, sobre los datos reales: `--solo rejilla`, 1,6 segundos; `--solo suelo`, 24,0; `--solo decide`, 35,5; `--solo potencia`, 48,8. Ninguna pasa de 0,50 GB.

### Lo ya visto: propuesta

`ya_visto.csv` (decisión D6) lleva 100 filas, de las cifras n.º 1, 2, 3, 7, 11 y 18 de `docs/hechos-verificados.md`; caen en 98 celdas de la rejilla, 2 de ellas con dos cifras. La n.º 18 son 86 filas, en penaltis y penaltis por tiro: los 28 clubes de las temporadas 2015/16 a 2017/18 y los 15 de 2018/19 a 2020/21 de `objetivos.csv` del 007, 34 distintos. Las cifras n.º 4, 5, 6, 8, 9, 10, 12, 13, 14, 15, 16, 17 y 19 se quedan sin celda: su periodo no es una ventana de 1, 3 o 5 temporadas de la rejilla, no dice temporadas o no es un recuento de penaltis ni de expulsiones. Luis la revisa en la puerta 2, con cuatro decisiones de Claude:

1. Las cifras de penaltis marcan también los penaltis por tiro (49 filas), porque D6 habla de la misma clase de recuento.
2. La n.º 2 va en 2018/19 a 2022/23, con 2022/23 a medias: el artículo es de febrero de 2023 y habla de las cinco últimas ligas.
3. Las n.º 7 y 11 son de una temporada a medias y se marcan con la temporada entera.
4. La n.º 9 se queda sin celda: habla de cinco temporadas desde 2022/23, pero el artículo es de agosto de 2026 y son cuatro completas.

Coinciden las temporadas, no los partidos: en las n.º 2, 7 y 11 la celda tiene más partidos que la cifra.

### Revisión independiente

Un revisor aparte, que no escribió el código, recibió el plan, las secciones 7 y 8 del protocolo y la carpeta `barrido/`, sin los datos. **Veredicto: «Listo con arreglos», ningún hallazgo crítico.** Confirmó `ya_visto.csv` y que reorganizar la calibración (commit `4ecd579`) no cambia ningún valor p.

Arreglado con su prueba (commit `cf6adba`): con la opción (iv), la potencia no seguía la decisión de la ejecución; la ejecución no comprobaba que la calibración tuviera los 1.000 conjuntos simulados; y con 19 clubes comparables, cuyo mínimo es justo 0,05, la nota «Por clubes» decía que la celda podía destacarse.

A la puerta 2: con la opción (iii), la frase de las celdas que no podían destacarse remite a unas notas que no salen, y falta la nota del suelo por puesto; se escribe, con su prueba, solo si se elige la (iii). Con la (ii), la ejecución con `placebos` y un millón de conjuntos tardaría mucho más, y con la (iii) las celdas de una temporada no necesitarían los conjuntos; se decide con la desviación. Queda como límite que la calibración simula cada medida por separado (arriba).

## Resultado

Ejecución única del 18 de diciembre de 2026, con el código de la etiqueta `metodo-barrido-v1.0` (commit `ed74568`): de 12:22:46 a 12:39:48, sin errores, 1.021,94 segundos y 0,50 GB de memoria como máximo, medidos con `/usr/bin/time -l`. Todo está en `RESULTADOS-BARRIDO.md`, `celdas.csv` y `robustez.csv`.

**Lo primero: nada respalda la sospecha que motiva el trabajo, y nada la descarta.** De las 22.816 celdas de la rejilla no se destaca ninguna, en ninguna medida, ventana ni liga; tampoco ninguna de las 279 del FC Barcelona, en ningún sentido. Pero con el protocolo ninguna celda podía destacarse sola: para que Benjamini-Hochberg destacara alguna tenían que quedar a la vez 46 celdas en el valor p mínimo, 1/10.001. En los 1.000 conjuntos simulados sin ningún efecto no se destacó ninguna celda (`calibracion.csv`), y la potencia es nula (`potencia.csv`). Este nulo no dice que el trato sea normal en ninguna celda.

**Lo más cerca del umbral, que el texto fijado no dice.** La p corregida más baja de la rejilla es 0,0671. La comparten las 34 celdas cuyo valor p quedó en el mínimo, 1/10.001, de las 46 que habrían hecho falta; la siguiente p corregida es 0,1113. De esas 34 celdas, 24 van a favor del club y 10 en contra; son de 21 clubes, y 21 son de ventanas de una temporada, 5 de tres y 8 de cinco. En todas deciden los conjuntos. Tres son del FC Barcelona, las tres a su favor y de una temporada: penaltis en 2015/16 (38 partidos, +0,366 de saldo por partido), penaltis por tiro en 2015/16 (+0,316) y expulsiones en 2016/17 (38 partidos, +0,201). En las tres su estadístico es el más alto, frente a 111 club-temporadas de 17 clubes en penaltis y en penaltis por tiro y frente a 101 club-temporadas de 16 clubes en expulsiones, y su valor p por clubes es el mínimo que esos clubes permiten (0,0556 y 0,0588). Las ventanas de tres temporadas que contienen esas temporadas también lo dejan el primero de sus comparables, las nueve a su favor, y ninguna ventana de tres o cinco temporadas del FC Barcelona baja de una p corregida de 0,1573 (penaltis por tiro de 2013/14 a 2015/16).

Las 34 celdas, en el orden de la rejilla (efecto: anomalía media del saldo por partido; puesto: entre el club y sus clubes comparables, desde el más favorable):

| Liga | Club | Medida | Temporadas | Partidos | Comparables (club-temporadas / clubes) | Efecto | Puesto |
|---|---|---|---|---|---|---|---|
| La Liga | FC Barcelona | penaltis | 2015/16 | 38 | 111 / 17 | +0,366 | 1 de 18 |
| La Liga | FC Barcelona | expulsiones | 2016/17 | 38 | 101 / 16 | +0,201 | 1 de 17 |
| La Liga | FC Barcelona | penaltis por tiro | 2015/16 | 38 | 111 / 17 | +0,316 | 1 de 18 |
| La Liga | Las Palmas | faltas | 2017/18 | 38 | 343 / 151 | +6,409 | 1 de 152 |
| La Liga | Las Palmas | faltas | 2015/16–2017/18 | 114 | 635 / 177 | +5,224 | 1 de 178 |
| La Liga | Villareal | penaltis | 2009/10 | 38 | 414 / 76 | -0,255 | 77 de 77 |
| Premier League | Liverpool | expulsiones | 2008/09 | 38 | 168 / 26 | +0,245 | 1 de 27 |
| Premier League | Liverpool | expulsiones | 2004/05–2008/09 | 190 | 316 / 49 | +0,125 | 1 de 50 |
| Premier League | Aston Villa | expulsiones | 2019/20 | 38 | 218 / 123 | +0,170 | 1 de 124 |
| Premier League | Man City | faltas | 2010/11–2014/15 | 190 | 207 / 30 | -2,479 | 31 de 31 |
| Premier League | Leicester | penaltis por tiro | 2015/16 | 38 | 582 / 114 | +0,214 | 1 de 115 |
| Premier League | Burnley | amarillas por falta | 2017/18–2019/20 | 114 | 1.000 / 158 | -0,683 | 159 de 159 |
| Premier League | Burnley | amarillas por falta | 2017/18–2021/22 | 190 | 994 / 158 | -0,569 | 159 de 159 |
| Premier League | Man United | penaltis por tiro | 2019/20 | 38 | 361 / 58 | +0,225 | 1 de 59 |
| Premier League | Chelsea | amarillas por falta | 2000/01 | 38 | 421 / 68 | -0,817 | 69 de 69 |
| Premier League | Crystal Palace | penaltis | 2016/17–2018/19 | 114 | 851 / 169 | +0,194 | 1 de 170 |
| Bundesliga | Heidenheim | amarillas por falta | 2023/24 | 34 | 851 / 178 | +1,167 | 2 de 179 |
| Bundesliga | Bayern Munich | penaltis | 2022/23 | 34 | 104 / 17 | -0,263 | 18 de 18 |
| Bundesliga | Freiburg | amarillas por falta | 2021/22 | 34 | 697 / 126 | +0,958 | 4 de 127 |
| Bundesliga | Hoffenheim | penaltis | 2008/09 | 34 | 838 / 142 | +0,277 | 1 de 143 |
| Bundesliga | Hoffenheim | penaltis | 2013/14 | 34 | 875 / 160 | +0,291 | 2 de 161 |
| Bundesliga | Hoffenheim | penaltis por tiro | 2013/14 | 34 | 875 / 160 | +0,265 | 1 de 161 |
| Bundesliga | Hoffenheim | penaltis por tiro | 2011/12–2013/14 | 102 | 892 / 152 | +0,141 | 1 de 153 |
| Bundesliga | Hoffenheim | penaltis por tiro | 2009/10–2013/14 | 170 | 877 / 145 | +0,102 | 1 de 146 |
| Serie A | Lazio | faltas | 2011/12–2015/16 | 190 | 523 / 93 | -3,068 | 94 de 94 |
| Serie A | Lazio | faltas | 2012/13–2016/17 | 190 | 515 / 93 | -3,367 | 94 de 94 |
| Serie A | Sampdoria | faltas | 2009/10 | 38 | 627 / 113 | +7,089 | 2 de 114 |
| Serie A | Sampdoria | faltas | 2008/09–2010/11 | 114 | 649 / 119 | +4,807 | 2 de 120 |
| Serie A | Milan | penaltis | 2020/21 | 38 | 200 / 35 | +0,313 | 1 de 36 |
| Serie A | Milan | penaltis por tiro | 2020/21 | 38 | 200 / 35 | +0,285 | 1 de 36 |
| Serie A | Spal | amarillas por falta | 2017/18 | 38 | 312 / 146 | -1,256 | 147 de 147 |
| Ligue 1 | Lorient | faltas | 2007/08–2011/12 | 190 | 833 / 137 | +3,483 | 1 de 138 |
| Ligue 1 | Lorient | faltas | 2008/09–2012/13 | 190 | 844 / 137 | +3,632 | 1 de 138 |
| Ligue 1 | Monaco | expulsiones | 2019/20 | 28 | 761 / 129 | -0,358 | 130 de 130 |

Se reproduce con `python barrido/009-barrido/ejecucion.py --fecha 2026-12-18`.

## Auditoría

Skill `auditoria-anomalia`, el 18 de diciembre de 2026. Se audita un nulo que no podía ser otra cosa, así que el crítico puede venir de los dos lados: el que lee en las 34 celdas del mínimo, y en las tres del FC Barcelona, un efecto que el método no deja ver, y el que querría presentar el nulo como prueba de que no hubo nada.

1. **Reproducción.** `python barrido/009-barrido/ejecucion.py --fecha 2026-12-18` deja `RESULTADOS-BARRIDO.md`, `celdas.csv` y `robustez.csv` idénticos byte a byte. `congelado_barrido.py comprobar` dice que el barrido, el protocolo y las entradas son los de `metodo-barrido-v1.0`.
2. **Segunda fuente.** El plan la pide para las celdas destacadas, y no hay ninguna. De las tres del FC Barcelona en el mínimo: ninguna fila de `analisis/002-cotejo-fuentes/no_aptas.csv` frente a otro proveedor señala los penaltis ni las expulsiones de La Liga 2015/16 o 2016/17, y en el cotejo de terceros (007) los penaltis del FC Barcelona de 2015/16 a 2017/18 coinciden con la cifra publicada por otros. No se han contado partido a partido sus discrepancias entre fuentes.
3. **Comparaciones múltiples.** Nada se eligió: la familia es la rejilla entera, m = 22.816 celdas, con una sola corrección de Benjamini-Hochberg, fijada antes de la etiqueta. Con 10.000 conjuntos, una celda aislada no podía destacarse (46 a la vez en el mínimo). Sin ningún efecto, una celda quedó por debajo de 0,05 sin corregir entre 0,0506 y 0,0514 de las veces donde deciden los conjuntos (`nivel.csv`). La calibración no guarda cuántas celdas caen en el mínimo en cada conjunto simulado, así que con las salidas no se puede decir si 34 son más o menos de las que da el azar; saberlo pide un cálculo nuevo, que sería exploratorio y con su propio plan.
4. **Especificaciones alternativas.** De 6.168 repeticiones (decisión D7), ninguna cambia entre destacarse y no destacarse; 1.308 quedan sin contraste. 858 cambian el signo del efecto de una celda que no se destaca (columna `robustez` de `robustez.csv`), ninguna de las 34 del mínimo; 9 son del FC Barcelona, todas al quitar las temporadas sin público, en ventanas de entre 2016/17 y 2023/24. 7 tocan alguna de las 34 celdas del mínimo, de las que 5 quedan sin contraste, y ninguna toca las tres del FC Barcelona: 2015/16 y 2016/17 no tienen temporada sin público, fuente de recambio ni liga completada a mano. La especificación con los tiros solo se repite en las celdas destacadas, y no hay ninguna: esas celdas no tienen repetición con los tiros.
5. **La explicación inocente más fuerte.** No hay celdas destacadas; se escribe para las 34 del mínimo y, con más detalle, para las tres del FC Barcelona.
   - **El valor p de una temporada es optimista** (hallazgo 3 del plan). Con una temporada, cada conjunto es una sola club-temporada de las comparables, así que basta con tener el estadístico más alto (o más bajo) de todas ellas para caer en 1/10.001: el valor p no dice lo improbable que es la celda, sino que ninguna comparable la iguala. 21 de las 34 celdas del mínimo son de una temporada, entre ellas las tres del FC Barcelona. Con la opción (iii) de la Desviación 8, que Luis decidió no proponer en la puerta 2, el valor p de esas celdas no bajaría de uno entre las comparables más uno. Su valor p por clubes, que no tiene ese problema, es el mínimo posible con 17 y 16 clubes comparables, y ese mínimo no baja de 0,05 ni sin corregir.
   - **Una temporada empuja las ventanas que la contienen** (nota «Solape»). En las tres ventanas de tres temporadas de penaltis que contienen 2015/16, el extremo alto del intervalo es el valor de esa temporada. Las celdas del FC Barcelona en el mínimo y cerca de él son una o dos temporadas vistas en varias ventanas, no muchas independientes.
   - **Juego y dominio.** El FC Barcelona de 2015/16 y 2016/17 está entre las club-temporadas más dominantes de las cinco ligas: su banda de dominio se ensanchó desde 0,5 hasta 1,1 en penaltis y 0,7 en expulsiones para reunir al menos 100 comparables, así que entre ellas hay club-temporadas menos dominantes que la suya. El modelo ajusta por el Elo, no por cuánto juega un equipo cerca del área contraria ni por cuánto tiene el balón. Un equipo que entra más en el área recibe más penaltis a favor y concede menos en contra, y los penaltis por tiro no lo corrigen si los tiros no miden la presencia en el área; un rival que defiende más tiempo comete más faltas y se expone a más expulsiones. Si lo que el modelo no recoge crece con el dominio, el club más dominante de su banda sale el primero sin ningún trato distinto. Qué parte del efecto explica esto no se ha medido.
   - **Elegir la mejor temporada.** Estas celdas son la temporada más extrema de doce o trece del periodo A, y usan los mismos partidos que el contraste A de `RESULTADOS.md`, confirmatorio y con su corrección, que no rechaza ni en penaltis ni en expulsiones. Una temporada extrema dentro de un periodo que, entero, no se aparta, es lo que se espera al mirar muchas.
   - **Pasa con otros clubes, en los dos sentidos.** En el mínimo hay 24 celdas a favor y 10 en contra, de 21 clubes de las cinco ligas. 9 son de faltas, donde las anomalías de temporada se dispersan entre 3,419 y 3,600 veces lo que espera el modelo, según el tercio de dominio (análisis 005): encajan con un modelo que no recoge el estilo de juego.
6. **Vocabulario.** `arbitraje.contiene_vetado` no encuentra nada en `RESULTADOS-BARRIDO.md` ni en este README, y ningún texto atribuye intención.

**«Lo ya visto».** De las 100 filas de `ya_visto.csv`, que caen en 98 celdas, ninguna está en una celda destacada ni en una del mínimo. 5 celdas del FC Barcelona de lo ya visto contienen las temporadas de arriba: los penaltis y los penaltis por tiro de 2015/16 a 2017/18 (cifras n.º 1 y 18 de `docs/hechos-verificados.md`) y de 2012/13 a 2016/17 (n.º 3), y las expulsiones de 2015/16 a 2017/18 (n.º 1). En todas es el primero de sus comparables, ninguna se destaca y la p corregida más baja es 0,3476. Se presentan como comprobación de cifras ya publicadas: el autor conocía esas cifras antes de empezar (secciones 7 y 8).

**Simetría.** `celdas.csv` publica las 22.816 celdas, de todos los clubes y en los dos sentidos, y la tabla de arriba, las 34 del mínimo, sin elegir.

## Veredicto

**Publicable con salvedades.** Contra la sospecha que motiva el trabajo: ninguna celda se destaca, tampoco del FC Barcelona. Pero el nulo no podía ser otra cosa, y lo más cerca del umbral son 34 celdas en el mínimo, tres del FC Barcelona a su favor en 2015/16 y 2016/17, que tienen explicaciones inocentes que no se pueden descartar.

Las salvedades tienen que ir en lo que se publique:

- es exploratorio por protocolo: nada de aquí confirma ni descarta nada, y el método no es ciego a los nombres;
- ninguna celda podía destacarse sola: el nulo no dice que el trato sea normal en ninguna celda, y la potencia es nula;
- la p corregida más baja, 0,0671, la comparten 34 celdas en el mínimo, 24 a favor y 10 en contra, tres del FC Barcelona a su favor; se dan todas, en los dos sentidos, ninguna como hallazgo, y con las salidas no se sabe si son más de las que da el azar;
- en las ventanas de una temporada el valor p de los conjuntos es optimista (hallazgo 3), y se dejó así por no proponer la Desviación 8;
- las celdas del FC Barcelona usan los partidos de los contrastes A y B y no los sustituyen: el contraste A, confirmatorio, no rechaza;
- el autor conocía antes de empezar cifras de penaltis y expulsiones del FC Barcelona de esas temporadas;
- la calibración simula cada medida por separado y con el modelo, que no recoge el estilo de juego.

## Fe de erratas

Corregido el 18 de diciembre de 2026, con este README ya en GitHub (commit `4efa07f`). El punto 4 de la auditoría decía cuántas repeticiones cambian entre destacarse y no destacarse, y cuántas quedan sin contraste, pero no cuántas cambian el signo del efecto: 858, según la columna `robustez` de `robustez.csv`, todas de celdas que no se destacan y ninguna de las 34 del mínimo. Lo vio la revisión aparte del hilo 005, y en el estado de `CLAUDE.md` y en los mensajes a Luis se había resumido como que ninguna repetición «cambia nada», que no es cierto. No cambia ninguna cifra, ningún veredicto ni ninguna salvedad; `RESULTADOS-BARRIDO.md` y las tablas no se tocan.
