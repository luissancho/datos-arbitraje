# 008 · Árbitros

Plan 5 (`docs/planes/plan-05.md`). Todo lo que hay por encima de «Resultado» se escribe antes de ver ningún resultado por árbitro o por pareja, y es lo que lleva la etiqueta `metodo-arbitros-v1.0`. Después solo se rellenan «Resultado», «Auditoría» y «Veredicto».

## Pregunta

Las dos de la sección 9 del protocolo v1.7, en las cinco ligas:

- **Test colectivo.** Para cada liga y cada medida: ¿varía el trato a un mismo equipo entre árbitros más de lo que produce el azar?
- **Análisis individual.** ¿Hay alguna pareja de árbitro y equipo con una desviación estadística en los partidos que dirigió que supere la corrección entre todas las parejas y medidas y la réplica en las dos mitades de sus partidos?

## Clasificación

Exploratorio, por protocolo: la sección 9 lo dice así. Ningún resultado de este análisis se presenta como confirmación, y cada salida lo dice: toda tabla lleva la columna `tipo` con el valor `exploratorio` y todo texto empieza por «Exploratorio.». Las medidas, el modelo y el método son los del protocolo: no es fuera de protocolo.

Se decide después de la ejecución única de los contrastes (11 de diciembre de 2026), cuya hipótesis C ya usa los árbitros de La Liga. Esa hipótesis y `RESULTADOS.md` ya están vistos.

Las filas van en `RESULTADOS-ARBITROS.md`, en la raíz, que escribe entero el código de esta carpeta. `RESULTADOS.md` no se toca.

## Datos

Solo entradas ya congeladas en la fase 4; no se ajusta ningún modelo:

| Entrada | Qué es |
|---|---|
| `datos/modelo/saldos_liga_{medida}_{variante}.parquet` | La anomalía del saldo de cada equipo en cada partido, con lo que espera el modelo, su varianza y el código del árbitro (análisis 004) |
| `analisis/004-elo-y-modelo/modelo.csv` | Familia y dispersión de cada recuento, para simular |
| `analisis/003-tasas-base/tasas.csv` | Las ligas y temporadas que entran en cada medida |
| `datos/ciego/partidos.parquet` | Árbitro, liga, temporada y fecha de cada partido, con códigos |
| `exploratorio/008-arbitros/fusiones.csv` | Las claves que Luis decida que son un mismo árbitro (vacío: en la puerta 2 no vio ninguna) |
| `exploratorio/008-arbitros/ya_visto.csv` | Las cifras sobre árbitros concretos que Luis conocía (vacío: en la puerta 2 dijo que ninguna) |

Es el árbitro de campo: no hay fuente del árbitro de VAR. Ninguna de las tablas de `datos/` está en git; la ejecución anota las huellas de las que lee.

## Método

Lo que el protocolo deja a quien construye. Luis lo aprobó con el plan el 12 de diciembre de 2026 y no se retoca después de la etiqueta.

1. **Partidos que entran.** Los de las tablas de saldos congeladas del análisis 004: partidos jugados de las ligas y temporadas que entran en la medida según `tasas.csv`, con el dato de los dos equipos. De ellos, los que tienen árbitro de campo. En la Premier League, solo desde 2009/10 (sección 9 del protocolo). Un partido sin árbitro queda fuera y se cuenta, por liga, temporada y medida. No hay umbral de cobertura por temporada.
2. **Medidas.** Saldo de penaltis, saldo de expulsiones y saldo de amarillas por falta, con el modelo y la anomalía del 004. El signo positivo es el favorable al equipo.
3. **Periodo.** Todas las temporadas en que entran la medida y el árbitro, sin partir en los periodos A y B. Cada fila dice sus temporadas.
4. **Pareja.** Un árbitro de campo, por su código tras aplicar `fusiones.csv`, y un equipo, en una liga. Cada partido entra dos veces, una por equipo, con anomalías de signo contrario.
5. **Estadístico colectivo.** Para una liga y una medida: la media, entre las parejas con 5 partidos o más, de (anomalía media de la pareja − anomalía media del equipo)². La del equipo es la de todos sus partidos con árbitro en esa liga y medida. Sin ponderar ni tipificar.
6. **Valor p colectivo.** 10.000 permutaciones de los árbitros entre los partidos de cada equipo y temporada, para cada equipo por separado, con la semilla 2026. De una cola: la proporción de permutaciones con una dispersión igual o mayor que la observada, sumando uno arriba y abajo.
7. **Efecto colectivo.** La dispersión observada entre la media de las permutadas: vale uno si es la del azar.
8. **Corrección colectiva.** Benjamini-Hochberg, q = 0,05, entre los contrastes con valor p de todas las ligas y medidas. Se rechaza si la p corregida es menor que 0,05. Una liga y medida sin ninguna pareja de 5 partidos queda «sin contraste».
9. **Valor p individual.** Para cada pareja con 10 partidos o más: |anomalía media de la pareja − su centro|, con el centro igual a lo que esa media vale en promedio bajo la permutación (la media, ponderada por los partidos de la pareja en cada temporada, de la anomalía media del equipo en cada una). Bilateral, con la misma permutación que el colectivo y la semilla 2026; 1.000.000 de permutaciones, por la Desviación 7 (protocolo v1.7).
10. **Contracción.** Bayes empírico por liga y medida. Con d, la diferencia entre la media de la pareja y su centro, y v, la varianza que el modelo espera de esa media: τ² = máx(0, media de d² − media de v) entre las parejas de 10 partidos o más, y el efecto contraído es d·τ²/(τ² + v). Se publican los dos, contraído y sin contraer.
11. **Réplica.** Los partidos de la pareja, por fecha, en dos mitades: la primera con la mitad redondeada hacia abajo y la segunda con el resto. En cada mitad, su media menos su centro. Hay réplica si las dos tienen el mismo signo y ninguna es cero.
12. **Corrección individual.** Una sola familia de Benjamini-Hochberg, q = 0,05, con todas las parejas y medidas de las cinco ligas. Se destaca una pareja, y solo ella, si su p corregida es menor que 0,05 y tiene réplica. Sentido: el signo del efecto.
13. **Robustez.** El colectivo se repite con las variantes de la sección 4 del protocolo que existen para su medida y, en penaltis y expulsiones, con los tiros en el modelo. Las parejas destacadas, y solo ellas, se repiten igual. Veredicto: «se mantiene» o «cambia». Nunca sustituyen al principal.
14. **Nivel y potencia, antes de la etiqueta.** Se simulan los recuentos de cada partido con lo que espera el modelo congelado y su familia, con los árbitros reales en sus partidos reales, una vez por partido. Con eso se miden la tasa sin efecto del colectivo (200 conjuntos y 1.000 permutaciones; margen de 0,02 a 0,10), la del individual por tramo de partidos (10 a 14, 15 a 24, 25 o más), el efecto detectable del colectivo con una pareja con efecto o con el 10 % de ellas, el del individual en los dos sentidos, y el suelo del valor p: con N permutaciones no baja de 1/(N + 1), y una pareja aislada solo supera la corrección si 1/(N + 1) ≤ 0,05/m, con m las pruebas de la familia.
15. **Equilibrio de la asignación.** El estadístico colectivo, con su permutación, aplicado a lo que el modelo espera del saldo en cada partido, que no depende del árbitro. Dice si a unos árbitros les tocan con un mismo equipo partidos de otra clase que a otros. Va como nota fija y no cambia el método.
16. **Identidades.** Por liga: árbitros y partidos por temporada; árbitros con menos de 20 partidos; y parejas de claves que nunca dirigen la misma semana y cuyas carreras se tocan o se solapan. En git solo van recuentos; la lista con nombres la mira Luis fuera de git, y ninguna clave se casa por el nombre.

Los árbitros van con un seudónimo, `{liga}-{nn}`: el número de orden de su código entre los árbitros de esa liga que entran en el análisis, ordenados por código. Cualquiera puede repetirlo con la sal publicada; no protege a nadie y solo garantiza que no depende de ningún resultado. Todo texto se escribe como si llevara el nombre. Se publican todas las parejas de 10 partidos o más, destacadas o no.

## Lectura fijada

El texto de `RESULTADOS-ARBITROS.md` lo escribe el código con estas frases, fijadas antes de ver nada. Empieza por la entrada y sigue con el resumen en este orden: lo que no respalda la sospecha que motiva el trabajo; lo que la respaldaría; lo demás, en cualquier sentido y con cualquier club; lo que no se puede concluir. Una lista vacía dice «Ninguna.».

**Entrada.** «Exploratorio. El análisis de árbitros es exploratorio por protocolo (sección 9): ningún resultado de esta tabla se presenta como confirmación. Los contrastes confirmatorios están en `RESULTADOS.md`. Los árbitros van con seudónimo, y el seudónimo no impide identificarlos: este texto está escrito como si llevara su nombre. La fórmula es «desviación estadística en los partidos que dirigió» y no indica causa ni intención.»

**Test colectivo.**

| Veredicto | Frase |
|---|---|
| se rechaza | Se rechaza: en {liga}, el trato a un mismo equipo varía entre árbitros más de lo que produce el azar. No dice qué árbitros ni qué equipos, ni indica causa ni intención: puede deberse también a cómo se asignan los árbitros a los partidos o a lo que el modelo no recoge. |
| no se rechaza | No se rechaza: los datos de {liga} son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. |
| sin contraste | Sin contraste: no pudo calcularse, por el motivo que se indica. |

Un nulo añade el efecto detectable 8 de cada 10 veces, con una sola pareja y con el 10 % de las parejas.

**Parejas.**

| Caso | Frase |
|---|---|
| destacada | Desviación estadística en los partidos que dirigió: la pareja supera la corrección entre todas las parejas y medidas y la réplica en las dos mitades de sus partidos. No indica causa ni intención. |
| ninguna destacada | Ninguna pareja supera la corrección y la réplica. No indica que el trato de cada pareja sea normal: con {tramo} partidos solo se vería que {recuento} se multiplican por {mas} o más, y un defecto solo si se multiplican por {menos} o menos. |
| las demás | Las demás parejas, destacadas o no, están en `parejas.csv`. Que una pareja no se destaque no indica que su trato sea normal. |

**Notas,** antes de las cifras: cobertura, asignación de los árbitros, suelo del valor p (si una pareja aislada no puede destacarse), contracción, lo ya visto y nivel. Sus frases exactas están en el anexo del plan 5 y en `lectura.py`.

## Comprobaciones a ciegas

Parte II del plan 5, sobre los datos reales y sin ningún resultado por árbitro ni por pareja: solo recuentos por liga, temporada y medida, y simulaciones con la anomalía puesta a cero. Las tablas están en esta carpeta y las escribe `comprobaciones.py`.

### Cobertura e identidades

**Lo primero: en 14 ligas y temporadas falta el árbitro en más del 2 % de los partidos de alguna medida** (`cobertura.csv`; entre paréntesis, la parte de los partidos sin árbitro en la medida en que más falta): La Liga, 2005/06 (87 %), 2006/07 (78 %), 2007/08 (77 %), 2009/10 (61 %) y 2011/12 (43 %); Bundesliga, 2000/01 (100 %), 2001/02 (100 %), 2003/04 (100 %) y 2004/05 (100 %); Serie A, 2009/10 (4 %); Ligue 1, 2005/06 (100 %), 2006/07 (100 %), 2007/08 (5 %) y 2008/09 (100 %). En La Liga ya se sabía: el análisis 001 dice que el árbitro de campo está completo desde 2012/13. Esas temporadas entran solo con los partidos que tienen árbitro, porque la permutación es dentro de cada equipo y temporada (precisión 1), y las que no tienen ninguno no aportan nada. La nota de cobertura de `RESULTADOS-ARBITROS.md` las nombra.

En penaltis entran 33.201 partidos con árbitro de 34.599; en expulsiones, 33.993 de 37.723; en amarillas por falta, 33.604 de 36.266.

Parejas de árbitro y equipo (`por_tamano.csv`): con 10 partidos o más, entre 481 y 533 por liga y medida, 7.607 en total; con 25 o más, entre 48 y 112.

Identidades (`candidatos.csv`, precisión 16): 128 claves tienen menos de 20 partidos en su liga (17 en La Liga, 11 en Premier League, 6 en Bundesliga, 69 en Serie A y 25 en Ligue 1), y 2.599 parejas de claves nunca dirigen la misma semana natural con carreras que se tocan o se solapan (184 en La Liga, 129 en Premier League, 129 en Bundesliga, 1.660 en Serie A y 497 en Ligue 1). La lista es larga sobre todo en la Serie A, que es también la liga con más claves de menos de 20 partidos. La lista con nombres, 2.727 filas, está fuera de git (`.superpowers/arbitros_candidatos.csv`) y va ordenada en cada liga por lo que se parecen los dos nombres; Claude no la ha leído. Luis decide en la puerta 2 qué parejas de claves son un mismo árbitro.

### Suelo, equilibrio de la asignación, nivel y potencia

**Lo primero: el reparto de los árbitros no es al azar con lo que el modelo espera de cada partido** (`equilibrio.csv`, precisión 15). Con 10.000 permutaciones, el test colectivo aplicado a lo esperado del saldo, que no depende del árbitro, queda por debajo de 0,05 en 8 de las 15 ligas y medidas: penaltis en Premier League, Bundesliga, Serie A y Ligue 1, expulsiones en Premier League, Serie A y Ligue 1 y amarillas por falta en Bundesliga. El valor p más bajo es 0,0001, el mínimo posible. Dicho de otro modo: con un mismo equipo y en una misma temporada, a unos árbitros les tocan partidos de otra clase que a otros. El análisis 004 vio que el modelo no acierta en los partidos muy desiguales, así que en esas ligas y medidas un colectivo que rechace puede deberse al reparto y no a los árbitros. La nota de asignación de `RESULTADOS-ARBITROS.md` lo dirá así; el método no cambia. En las expulsiones de La Liga sale al revés: lo esperado varía entre árbitros menos que en cualquiera de las permutaciones (razón 0,75, valor p 1,0).

**Con la Desviación 7, una pareja aislada puede destacarse** (`suelo.csv`). La familia del test individual tiene m = 7.607 pruebas, una por pareja de 10 partidos o más y medida, en las tres medidas. Con las 10.000 permutaciones de la versión 1.6 del protocolo, el valor p de una pareja no bajaba de 1/10.001, y con Benjamini-Hochberg solo se habría destacado alguna si al menos 16 parejas quedaban a la vez en ese valor. Era el caso que preveía la desviación que el plan proponía aparte. Luis la aprobó en la puerta 2 y la versión 1.7, del 13 de diciembre de 2026, pasa el test individual a 1.000.000 de permutaciones. Con ellas, una pareja aislada puede superar la corrección mientras m no pase de 50.000; la tabla, repetida, lo dice con m = 7.607. El test colectivo sigue con 10.000.

**La potencia es baja** (`potencia.csv`; la razón por la que se multiplica el recuento que favorece al equipo, detectable 8 de cada 10 veces). En el test colectivo, si la razón toca al 10 % de las parejas de una liga: penaltis, de 3,00 a 3,50, expulsiones, de 3,25 a 4,50 y amarillas por falta, de 1,50 a 1,75. Si toca a una sola pareja, solo se vería, por 5 o menos, en amarillas por falta en La Liga (4,75) y amarillas por falta en Premier League (5,00); en las demás ligas y medidas, ni multiplicando por 5. En el test individual, la potencia supone que el valor p puede bajar de 0,05/m, es decir, que se aprueba la Desviación 7; con 10.000 permutaciones es nula para una pareja aislada. Así calculada, una pareja se destacaría en penaltis, con 10 a 14 partidos, de 8,75 a 9,50 (en 1 liga, ni por 10); con 15 a 24 partidos, de 6,75 a 8,25; con 25 o más partidos, de 5,00 a 6,25; en expulsiones, con 10 a 14 partidos, de 9,50 a 10,00 (en 3 ligas, ni por 10); con 15 a 24 partidos, de 7,25 a 10,00 (en 1 liga, ni por 10); con 25 o más partidos, de 5,75 a 8,50; en amarillas por falta, con 10 a 14 partidos, de 2,75 a 3,50; con 15 a 24 partidos, de 2,50 a 2,75; con 25 o más partidos, de 2,25. **Que baje el recuento que favorece al equipo no se vería en ninguna liga, medida ni tramo,** ni dividiéndolo por 10: con tan pocos penaltis o expulsiones por partido, bajarlos mueve poco el saldo. **En contra del equipo** (sentido «contra», decisión de Luis en la puerta 2), una pareja se destacaría si se multiplicaran por estas razones los penaltis en contra: con 10 a 14 partidos, de 8,50 a 9,75; con 15 a 24, de 7,00 a 8,25; con 25 o más, de 5,50 a 6,50; las expulsiones propias: con 10 a 14 partidos, de 9,25 a 10,00 (en 2 ligas, ni por 10); con 15 a 24, de 7,50 a 8,00 (en 2 ligas, ni por 10); con 25 o más, de 6,00 a 8,50; y las amarillas por falta propias: con 10 a 14 partidos, de 2,75 a 3,25; con 15 a 24, de 2,50 a 2,75; con 25 o más, de 2,25 a 2,50. Es una potencia parecida a la del sentido a favor. En el test colectivo, la razón sigue multiplicando solo el recuento que favorece al equipo. Un resultado nulo en las parejas dice muy poco, y un nulo en el colectivo solo descarta efectos grandes o muy repartidos.

**Nivel sin efecto** (`nivel.csv`): el test colectivo rechazó entre 0,035 y 0,085 de las veces, según la liga y la medida, con 200 simulaciones; una pareja sin efecto quedó por debajo de 0,05 sin corregir entre 0,047 y 0,054 de las veces, según la liga, la medida y el tramo. Todas las tasas están dentro del margen de 0,02 a 0,10 de la precisión 14. Que alguna pareja se destaque sin ningún efecto pasó, por liga, medida y tramo, entre 0,000 y 0,015 de las simulaciones.

Lo que tardan, sobre los datos reales y con el código arreglado tras la revisión: `--solo equilibrio`, 47 segundos; `--solo nivel`, 71 segundos; `--solo potencia`, 903 segundos (15 minutos, con los tres sentidos del individual; con bisección y dos sentidos, 291); las demás, menos de dos segundos. Repetidas tras los arreglos de la revisión, todas las tablas salen idénticas byte a byte, también `potencia.csv`: la bisección daba en cada caso la primera razón de la rejilla. Con el sentido en contra, `potencia.csv` gana 45 filas y las 120 de antes no cambian.

### Ensayo mudo

`ensayo.py` hace el cálculo entero de la ejecución única, con 10.000 permutaciones en el colectivo y 1.000.000 en el individual (Desviación 7), sobre los datos reales con los árbitros barajados dentro de cada liga y temporada, y escribe solo recuentos (`ensayo.csv`). Las tres medidas terminan en las cinco ligas, sin errores y sin filas incoherentes. Con los árbitros barajados, las parejas de 10 partidos o más no son las reales y su número cambia algo respecto de `suelo.csv`; `ensayo.csv` las da por tramo (precisión 21). El cálculo entero tardó 4.533,9 segundos, una hora y cuarto; con 10.000 permutaciones en el individual, antes de la Desviación 7, tardaba 229, y el número de parejas por tramo no cambia. Con los árbitros barajados no se destaca ninguna pareja, así que el ensayo no pasa por la robustez de las parejas; ese camino lo cubre una prueba sintética con un árbitro desviado a propósito (`test_el_camino_de_las_destacadas`).

La guardia de salida, con las 964 claves y nombres de árbitro reales, no choca con ningún texto que la ejecución escribe sin identidad: nombres de equipo, frases y cabeceras fijadas, nombres de liga, columnas y seudónimos (`guardia.csv`, `--solo guardia`). Si chocara, la guardia detendría la ejecución única después de la etiqueta.

Con la Desviación 7, el ensayo midió el coste real del millón de permutaciones: la hora y cuarto de arriba, con 1,08 GB de memoria como máximo, porque las permutaciones se hacen por bloques de 500. La memoria se midió con `/usr/bin/time -l`, fuera del código versionado: es un tiempo y una memoria, no un resultado. Si alguna pareja se destaca, cada repetición de robustez rehace el test individual de todas las parejas de su medida: son 45 cálculos más (nueve repeticiones de medida por cinco ligas) sobre los 15 del principal, y la ejecución única podría tardar varias horas. Es una extrapolación, no una medida.

### Revisión independiente

Un revisor aparte, que no escribió el código, recibió el plan, la sección 9 del protocolo y la carpeta `exploratorio/`, sin los datos, y ejecutó solo las pruebas sintéticas. **Veredicto: «Con arreglos», ningún hallazgo crítico.** El método hace lo que dicen las precisiones, la guardia y el congelado funcionan, y nada anterior a la etiqueta deja ver anomalías reales por árbitro ni por pareja.

Lo importante: el efecto detectable en contra solo bajaba el recuento que favorece al equipo y nunca subía el que lo perjudica. Luis decidió en la puerta 2 simular también ese sentido en el test individual, y no en el colectivo (arriba, en «La potencia es baja»).

Arreglado, con su prueba: un valor no finito detiene el cálculo en vez de dar el valor p mínimo; cada fila de robustez del colectivo dice sus temporadas; el camino de las parejas destacadas, que ninguna prueba recorría, y un fallo que esa prueba destapó (una pareja que baja de 10 partidos en una repetición rompía el texto); la guardia, comprobada con los nombres reales; un error de la ejecución o de la lista de candidatos solo dice el nombre de la excepción; el efecto detectable es la primera razón de la rejilla, recorriéndola en orden; los árbitros vacíos cuentan como sin árbitro en la nota de cobertura; el ensayo da las parejas por tramo; y una pareja destacada que cambia de signo en una repetición «cambia».

Queda como límite: la misma semilla arranca los recuentos simulados, las permutaciones y la elección de parejas, una dependencia despreciable que solo movería cifras de simulación; el nivel sin efecto se simula con el modelo, que por construcción acierta, así que no mide si el desajuste del modelo va con el reparto de árbitros, y ese riesgo solo lo recoge la nota de asignación; y la contracción no descuenta que el centro incluye los partidos de la propia pareja, como fija la precisión 10.

## Resultado

Sin ejecutar.

## Auditoría

Sin ejecutar.

## Veredicto

Sin ejecutar.
