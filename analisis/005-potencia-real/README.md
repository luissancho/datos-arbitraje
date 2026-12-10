# 005 · Potencia con el método real y falsos positivos

Tarea 14 del plan 3. Análisis de la fase 3, a ciegas: solo rangos entre tres clubes o más. No muestra ni guarda el estadístico de ningún club y no calcula ningún contraste: el de los comparables solo se usa en memoria, para fijar el umbral. No añade fila a `RESULTADOS.md`.

## Pregunta

Dos, antes de mirar ningún resultado con nombre:

1. Si no hay ningún efecto, ¿rechaza el contraste por placebos el 5 % de las veces, como debe?
2. Con los partidos, las tasas y los comparables reales, ¿qué tamaño de efecto detectaría cada contraste? Es lo que dice qué significa un resultado nulo.

## Datos

Las anomalías del análisis 004, variante principal, en `datos/modelo/` (fuera de git): lo esperado, la anomalía del saldo y su varianza esperada en cada partido, y el dominio de cada club y temporada. Para la hipótesis C, los partidos de La Liga desde 2018/19 con su árbitro, de `datos/ciego/`.

Los contrastados son ficticios: en A y B, los clubes de La Liga presentes en todas las temporadas del periodo, 7 en A y 11 en B; en el control europeo, todos los clubes con 30 partidos europeos o más en el periodo, de cualquier liga. En la columna `periodo`, 2006-2017 quiere decir de 2006/07 a 2017/18.

## Método

- **Estadístico.** El de la versión 1.5 del protocolo (Desviación 5): la anomalía tipificada, que es la suma de las anomalías del saldo entre la raíz de la suma de sus varianzas esperadas. En C y en el control europeo sigue siendo la anomalía media por partido.
- **Simulación.** Los recuentos de cada partido de un club se simulan con lo que espera el modelo y con su familia (Poisson, o binomial negativa en faltas), multiplicando por una razón el recuento que favorece al club: el suyo en los penaltis a favor y el del rival en las medidas cuyo saldo es el del rival menos el propio, como las expulsiones. Con una razón de 1,40 ese recuento sube un 40 %.
- **Rechazo.** En A y B, cuando el estadístico simulado supera el umbral que dejan los 10.000 conjuntos de club-temporadas comparables, con la semilla 2026. En C, por permutación de las etiquetas dentro de cada temporada, con el efecto solo en los partidos con árbitro veterano. En el control europeo, frente a los demás clubes con 30 partidos europeos o más.
- **Falsos positivos.** La proporción de rechazos con razón 1: 200 simulaciones por club en A y B, 500 en C y 2.000 en el control europeo.
- **Efecto detectable.** La menor razón, de 1,05 a 3,00 de 0,05 en 0,05, con la que el contraste rechaza la mitad de las veces y 8 de cada 10. Se da el rango entre clubes.
- **Correlación intraclase** de las anomalías tipificadas de temporada dentro de cada club, por medida, con todas las club-temporadas que entran.
- **Causa.** `causa.py` es una comprobación exploratoria: repite la tasa sin efecto en A y B con el estadístico de la versión 1.4 y con el de la 1.5, con 2.000 simulaciones por club, y mide dos cosas. La razón de escala es la varianza esperada de la anomalía media de un club entre la de un conjunto típico de sus comparables. La dispersión es la media de la anomalía de temporada al cuadrado entre su varianza esperada, con todas las club-temporadas: vale uno si el ruido real es el que espera el modelo.

`potencia.py` tarda unos siete minutos y deja `potencia.csv`, `falsos_positivos.csv`, `icc.csv` y `mecanismo.csv`. `causa.py` deja `causa.csv`.

## Resultado

Lo que no cuadra, primero.

1. **Con el estadístico que tenía el protocolo hasta la versión 1.4, el contraste rechazaba de más.** Sin ningún efecto rechazaba 0,1007 de las veces en expulsiones de A, que es un contraste primario, y 0,0703 en penaltis de B. La causa es la escala: los comparables salen de todas las ligas y temporadas, y la varianza esperada de la anomalía media de un club de La Liga era entre 1,418 y 1,602 veces la de un conjunto típico de sus comparables en expulsiones de A. De ahí sale la Desviación 5, que Luis aprobó el 10 de diciembre de 2026, antes de ver ningún resultado por equipo. Con el estadístico tipificado las dos tasas quedan en 0,0471 y 0,0512.
2. **En faltas el contraste casi nunca rechaza en la simulación:** 0,0007 en A y 0,0005 en B. La varianza de las anomalías de temporada de las faltas es 3,495 veces la que espera el modelo, así que el umbral, que sale de los datos reales, queda muy ancho para el ruido simulado. Su efecto detectable, de 1,10 a 1,15, es optimista. Es una medida secundaria.
3. **El control europeo detecta menos de lo que decía el protocolo.** El protocolo cita aumentos de entre +52 % y +145 % con 100 a 150 partidos. Con el método real, al 80 % hace falta que los penaltis se multipliquen por entre 2,00 y 2,95 en el periodo A; en el B, por 1,95 o más, y algún club no llega ni multiplicando por 3. En expulsiones, por 1,90 o más en A y por 2,40 o más en B, y tampoco llegan todos.
4. **La hipótesis C solo detecta efectos muy grandes:** al 80 %, que los penaltis a favor con árbitros veteranos se multipliquen por entre 2,05 y 2,50, y las expulsiones del rival por entre 2,60 y 2,80.
5. **En las amarillas por falta del control europeo, el periodo A no se puede contrastar:** solo 9 clubes llegan a 30 partidos europeos entre 2013/14 y 2017/18, cada uno con 8 comparables, y el protocolo pide 20. Queda como dato descriptivo, como preveía el protocolo. En el periodo B su tasa sin efecto es 0,0174, por debajo del margen.
6. **En el control europeo, dos tasas sin efecto quedan por encima de su nivel.** Con 35 comparables el contraste solo puede rechazar si el club es el más extremo de los 36, así que sin ningún efecto debería rechazar una vez de cada 36, y no una de cada 20; con 33 comparables, una de cada 34. Los penaltis del periodo B rechazan 0,0693 de las veces y las expulsiones del A, 0,058. El control europeo conserva el estadístico por partido, porque la Desviación 5 no toca la sección 14, y sus clubes tienen entre 30 y 138 partidos europeos: lo más probable es que sea el mismo problema de escala, pero no se ha comprobado.

### Falsos positivos

Proporción de rechazos sin ningún efecto. El plan pedía entre 0,02 y 0,10 en cada fila.

| Contraste | Penaltis | Expulsiones | Amarillas por falta | Faltas | Penaltis por tiro |
|---|---|---|---|---|---|
| A | 0,0443 | 0,0457 | 0,0357 | 0,0007 | 0,0521 |
| B | 0,0491 | 0,0432 | 0,0427 | 0,0005 | 0,0473 |
| C | 0,0498 | 0,0513 | 0,0509 | 0,05 | 0,05 |
| Control europeo, A | 0,0323 | 0,058 | 0 | | |
| Control europeo, B | 0,0693 | 0,0277 | 0,0174 | | |

Del margen del plan quedan fuera cuatro, todas por abajo: las dos de faltas y las dos de amarillas por falta del control europeo. Ese margen no vale para el control europeo, que debería rechazar una vez de cada 36, o de cada 34: contra eso rechazan de más los penaltis del periodo B y las expulsiones del A, y las otras tres tasas quedan cerca o por debajo.

### Por qué se cambió el estadístico

De `causa.csv`, con 2.000 simulaciones por club. La tasa a escala es la del estadístico por partido llevando el ruido simulado del club al tamaño del de sus comparables.

| Contraste | Medida | Razón de escala | Tasa por partido (v1.4) | Tasa a escala | Tasa tipificada (v1.5) | Dispersión |
|---|---|---|---|---|---|---|
| A | Penaltis | 0,924 a 0,934 | 0,0444 | 0,0533 | 0,0536 | 0,997 |
| B | Penaltis | 1,139 a 1,167 | 0,0703 | 0,0515 | 0,0512 | 0,997 |
| A | Expulsiones | 1,418 a 1,602 | 0,1007 | 0,0471 | 0,0471 | 1,009 |
| B | Expulsiones | 1,037 a 1,172 | 0,0511 | 0,0429 | 0,0435 | 1,009 |
| A | Amarillas por falta | 1,271 a 1,373 | 0,0598 | 0,0324 | 0,0325 | 1,107 |
| B | Amarillas por falta | 1,119 a 1,337 | 0,0546 | 0,0355 | 0,036 | 1,107 |
| A | Faltas | 1,079 a 1,228 | 0,0005 | 0,0002 | 0,0003 | 3,495 |
| B | Faltas | 0,877 a 1,004 | 0,0001 | 0,0002 | 0,0002 | 3,495 |
| A | Penaltis por tiro | 0,87 a 1,039 | 0,0428 | 0,0528 | 0,0528 | 1,038 |
| B | Penaltis por tiro | 1,023 a 1,243 | 0,069 | 0,0507 | 0,0505 | 1,038 |

### Efecto detectable, medidas principales

La razón por la que tendría que multiplicarse el recuento que favorece al club. La última columna es la del análisis 000, al 80 %, que daba el aumento sobre lo esperado de un recuento con la tasa conocida; una razón de 1,40 es un aumento del +40 %.

| Contraste | Medida | Clubes | Partidos | Comparables | Al 50 % | Al 80 % | Análisis 000, al 80 % |
|---|---|---|---|---|---|---|---|
| A | Penaltis | 7 | 456 | 109 a 865 | 1,25 a 1,40 | 1,40 a 1,55 | +37 % con la tasa de La Liga; de +30 % a +43 % |
| A | Expulsiones | 7 | 494 | 108 a 1.000 | 1,30 a 1,35 | 1,40 a 1,50 | de +27 % a +57 % |
| B | Penaltis | 11 | 304 | 104 a 884 | 1,35 a 1,45 | 1,45 a 1,65 | +46 % con la tasa de La Liga; de +37 % a +54 % |
| B | Expulsiones | 11 | 304 | 112 a 1.012 | 1,45 a 1,55 | 1,65 a 1,75 | de +36 % a +75 % |
| C | Penaltis | 11 | 303 a 304 | | 1,75 a 2,00 | 2,05 a 2,50 | sin cifra |
| C | Expulsiones | 11 | 303 a 304 | | 2,10 a 2,25 | 2,60 a 2,80 | sin cifra |
| Control europeo, A | Penaltis | 36 | 30 a 135 | 35 | 1,75 a 2,30 | 2,00 a 2,95 | +68 % con 150 partidos y +87 % con 100 |
| Control europeo, B | Penaltis | 34 | 32 a 83 | 33 | 1,65 a 2,30 | 1,95 o más | lo mismo |
| Control europeo, A | Expulsiones | 36 | 30 a 138 | 35 | 1,70 a 2,45 | 1,90 o más | de +52 % a +145 % |
| Control europeo, B | Expulsiones | 36 | 32 a 95 | 35 | 2,05 o más | 2,40 o más | lo mismo |

"O más" quiere decir que algún club no llega a esa potencia ni con una razón de 3. En el control europeo los partidos son los europeos de cada club. La banda de dominio se ensanchó hasta 0,7 desviaciones típicas en penaltis de A y hasta 0,6 en expulsiones de A, para reunir 100 club-temporadas comparables; en B bastó con 0,5.

### Efecto detectable, medidas secundarias

| Contraste | Medida | Clubes | Al 50 % | Al 80 % |
|---|---|---|---|---|
| A | Amarillas por falta | 7 | 1,10 | 1,15 |
| B | Amarillas por falta | 11 | 1,10 a 1,15 | 1,15 a 1,20 |
| C | Amarillas por falta | 11 | 1,25 | 1,30 a 1,40 |
| Control europeo, A | Amarillas por falta | 9 | sin contraste | sin contraste |
| Control europeo, B | Amarillas por falta | 36 | 1,30 a 1,45 | 1,35 a 1,65 |
| A | Faltas | 7 | 1,10 | 1,10 |
| B | Faltas | 11 | 1,10 | 1,15 |
| C | Faltas | 11 | 1,10 a 1,15 | 1,15 a 1,20 |
| A | Penaltis por tiro | 7 | 1,20 a 1,30 | 1,30 a 1,45 |
| B | Penaltis por tiro | 11 | 1,25 a 1,35 | 1,35 a 1,45 |
| C | Penaltis por tiro | 11 | 1,65 a 1,75 | 1,90 a 2,10 |

### Correlación intraclase

| Medida | Club-temporadas | Clubes | Correlación intraclase |
|---|---|---|---|
| Penaltis | 1.932 | 206 | 0,0296 |
| Expulsiones | 2.224 | 212 | 0,017 |
| Amarillas por falta | 2.146 | 210 | 0,12 |
| Faltas | 2.146 | 210 | 0,1896 |
| Penaltis por tiro | 1.932 | 206 | 0,0306 |

Ninguna supera 0,2.

### Árbitros de la hipótesis C

Partidos de La Liga según el árbitro de campo: veterano, si pitó en La Liga antes del 1 de julio de 2018, o nuevo.

| Temporada | Partidos | Con veterano | Con nuevo | Sin árbitro |
|---|---|---|---|---|
| 2018/19 | 380 | 343 | 37 | 0 |
| 2019/20 | 380 | 295 | 85 | 0 |
| 2020/21 | 380 | 263 | 113 | 4 |
| 2021/22 | 380 | 232 | 148 | 0 |
| 2022/23 | 380 | 213 | 167 | 0 |
| 2023/24 | 380 | 163 | 216 | 1 |
| 2024/25 | 380 | 172 | 208 | 0 |
| 2025/26 | 380 | 132 | 248 | 0 |

## Lectura

- **Hipótesis A.** Un efecto que suba los penaltis a favor o las expulsiones del rival menos de un 25 % pasaría inadvertido más de la mitad de las veces. Para verlo 8 de cada 10 tiene que subirlos entre un 40 % y un 55 %. Es algo peor que la cota del análisis 000 en penaltis y cae dentro de su rango en expulsiones.
- **Hipótesis B.** Hace falta un efecto mayor: del 45 % al 65 % en penaltis y del 65 % al 75 % en expulsiones. Si B sale nula, no distingue entre que no haya efecto y que haya uno menor que esos.
- **Hipótesis C.** Solo vería que los sucesos se duplican o más con los árbitros veteranos. Un resultado nulo en C dice muy poco.
- **Control europeo.** Solo vería efectos de ese tamaño, de cerca del doble en adelante. Las cifras del protocolo, sacadas del análisis 000, eran optimistas; el protocolo ya avisaba de que la tabla se recalcula antes del desvelado, y es esta.
- **Correlación intraclase.** Con todas las club-temporadas ninguna supera 0,2. La que decide en la fase 4 es la de cada contraste, calculada con sus comparables, y puede ser otra: si supera 0,2, la conclusión sale del puesto entre clubes. En faltas queda en 0,1896, cerca del límite.
- **Amarillas por falta.** Detectan efectos mucho menores, porque reúnen muchos más sucesos por partido, pero su contraste es algo conservador: la dispersión es 1,107 y la tasa sin efecto queda en 0,0357 en A y en 0,0427 en B.

## Limitaciones

- El efecto se inyecta en un solo recuento, el que favorece al club. Un efecto repartido entre los dos recuentos del saldo, o uno en contra del club, no se ha simulado.
- La simulación usa el ruido del modelo. En penaltis y expulsiones coincide con el real (dispersión de 0,997 y 1,009); en faltas no, y en amarillas por falta se queda algo corto.
- La tasa sin efecto de A y B en `falsos_positivos.csv` sale de 200 simulaciones por club. La de `causa.csv`, de 2.000, es más fina, y las dos coinciden en lo que dicen.
- Los contrastados ficticios son clubes de La Liga que estuvieron todas las temporadas del periodo, y no son una muestra cualquiera de los clubes.
- La correlación intraclase es la de todas las club-temporadas de cada medida. La de cada contraste, con sus comparables, se calcula en la fase 4 y puede ser otra.
- El control europeo no se ha repetido con un estadístico tipificado: sería otra desviación. Mientras siga por partido, un rechazo suyo en penaltis o en expulsiones vale menos de lo que dice su valor p.
- La dispersión es la de todas las club-temporadas de cada medida. No se ha medido por tramos de dominio, y el análisis 004 vio que en los partidos muy desiguales hay menos expulsiones de las esperadas.
- No se ha calculado la potencia de las variantes de robustez ni la del barrido.

## Veredicto

Ejecutado el 10 de diciembre de 2026 sobre las anomalías del análisis 004, a ciegas y antes del desvelado, con el estadístico de la versión 1.5 del protocolo.

En los seis contrastes primarios la tasa sin efecto queda entre 0,0432 y 0,0513. Las hipótesis A y B detectarían, 8 de cada 10 veces, aumentos de entre el 40 % y el 75 % según la medida y el periodo. La C y el control europeo, solo efectos de cerca del doble o mayores: un resultado nulo en ellos no indica que no haya diferencia. En el control europeo, además, dos tasas sin efecto quedan por encima de su nivel. Las faltas, medida secundaria, tienen un contraste que en la simulación casi nunca rechaza y un modelo que no recoge su dispersión.

Esta tabla sustituye a la del análisis 000 para leer los resultados de la fase 4.
