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

Todavía no hay resultado: la ejecución única no se ha hecho.
