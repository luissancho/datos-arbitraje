# 004 · Elo y modelo de lo esperable

Tarea 13 del plan 3. Análisis de la fase 3, descriptivo y a ciegas: solo agregados por liga y temporada, por campo y por decil de la diferencia de Elo. No calcula el estadístico de ningún club ni ningún contraste, y no añade fila a `RESULTADOS.md`.

## Pregunta

¿Se comporta el modelo de lo esperable del protocolo como debe sobre los datos reales, antes de usar sus anomalías en los placebos y en la potencia? El plan 3 fija tres comprobaciones: que la media del Elo quede cerca de 1500 salvo por los ascensos, que jugar en casa dé más penaltis a favor y menos expulsiones propias, y que lo observado y lo esperado vayan parejos en todos los deciles de la diferencia de Elo.

## Datos

La capa ciega, `datos/ciego/`, rehecha el 10 de diciembre de 2026 tras la revisión independiente: 59.079 partidos y 484.779 recuentos de liga, y 8.107 partidos y 50.032 recuentos europeos. La huella vigente de cada tabla es su última fila en `datos/ciego/HUELLAS.csv`. Qué temporadas entran en cada medida lo dice la columna `entra` de `analisis/003-tasas-base/tasas.csv`, también en Europa; por ella quedan fuera del control europeo las expulsiones de 2017/18 y los penaltis de 2024/25.

En la variante principal entran, por medida:

| Ámbito | Medida | Filas de equipo y partido | Ligas o competiciones y temporadas | Partidos fuera |
|---|---|---|---|---|
| Liga | Penaltis | 71.478 | 99 | 4 no jugados |
| Liga | Expulsiones | 82.286 | 114 | 4 no jugados |
| Liga | Amarillas por falta | 79.370 | 110 | 4 no jugados, 3 sin dato y 9 sin faltas |
| Liga | Faltas | 79.390 | 110 | 4 no jugados y 2 sin dato |
| Liga | Penaltis por tiro | 71.460 | 99 | 4 no jugados y 18 sin tiros |
| Europa | Penaltis | 12.670 | 41 | ninguno |
| Europa | Expulsiones | 13.072 | 42 | ninguno |
| Europa | Amarillas por falta | 7.916 | 26 | 1 sin dato y 1 sin faltas |

## Método

- **Elo.** El del protocolo: 1500 de partida, K de 20, 60 puntos de ventaja en casa y escala de 400, desde 1993/94; el ascendido entra con la media final de los tres últimos de la temporada anterior. El europeo es uno solo para las tres competiciones, sin ventaja en campo neutral. Solo cuentan los partidos jugados.
- **Modelo.** Un modelo de conteo por equipo y partido, con un efecto fijo por liga y temporada, el campo, y el Elo del equipo y el del rival, en centenares de puntos. En Europa lleva además la fase. Las amarillas por falta llevan las faltas como exposición, y los penaltis por tiro, los tiros. Se elige entre Poisson y binomial negativa con un contraste de razón de verosimilitudes al 0,05; si la binomial negativa no converge, queda Poisson (precisión 3 del plan).
- **Anomalía.** Lo observado menos lo esperado. La del saldo de un equipo en un partido es la diferencia entre la suya y la de su rival, en el sentido de cada medida.
- **Variantes y especificaciones.** 31 ajustes: la variante principal y las que quitan las ligas y temporadas con fuente de recambio, las temporadas sin público y la temporada completada a mano, más la que toma de las estadísticas los penaltis de La Liga 2023/24. En la principal, además, el modelo con los tiros de los dos equipos y, en Europa, sin Elo y solo con la fase de grupos.
- **Calibración.** En la variante principal, lo observado y lo esperado por campo y por decil de la diferencia de Elo entre el equipo y su rival. `resumen.py` la resume y calcula además la anomalía media del saldo en cada celda, que es lo que usa el contraste.

`ajuste.py` tarda varios minutos y escribe lo que va por club o por partido en `datos/modelo/`, que no se sube. Aquí deja `elo.csv`, `dominio.csv`, `modelo.csv`, `excluidos.csv` y `calibracion.csv`. `resumen.py` lee esos ficheros y deja `resumen_elo.csv`, `resumen_modelo.csv`, `calibracion_saldo.csv` y `resumen_calibracion.csv`.

## Resultado

Lo que no cuadra, primero.

1. **El modelo no acierta las expulsiones de los partidos muy desiguales.** En liga, 11 de las 20 celdas se alejan de lo esperado más de dos desviaciones típicas, y el desvío llega al 24,9 %. Hay menos expulsiones de las esperadas en los dos extremos y más en el centro: el local del decil 9 recibe 263 donde el modelo espera 350,2; el del decil 10, 249 donde espera 315,95; el visitante del decil 1, 456 donde espera 561,98; y el local del decil 3, 487 donde espera 419,01. Con las faltas pasa lo mismo, con desvíos menores (hasta el 8,5 %), y con las amarillas por falta (hasta el 10,6 %).
2. **Ese desajuste no llega al saldo de las expulsiones, y sí al de las faltas.** En el saldo de expulsiones ninguna de las 20 celdas pasa de dos errores: en el decil 10 la anomalía media es de −0,0095 por partido en casa y de 0,0096 fuera, con un error de 0,007. Tampoco pasa ninguna en penaltis ni en amarillas por falta. En el saldo de faltas pasan 6 de 20: en el decil 10, −0,355 por partido en casa y 0,299 fuera, con un error de 0,081.
3. **La media del Elo se aleja de 1500 en tres ligas.** En la Serie A baja hasta 1434,53; en la Bundesliga sube hasta 1519,79 y en la Ligue 1 hasta 1518,52. La Liga queda entre 1491,29 y 1500,06, y la Premier entre 1500,26 y 1510,69.
4. **Con los tiros en el modelo, jugar en casa deja de dar menos expulsiones.** El coeficiente pasa de −0,268 a 0,074, y los de los dos Elo también cambian de signo. En los otros tres ajustes de expulsiones de liga y en los cuatro de Europa es negativo.
5. **En la primera ejecución la binomial negativa no convergía en 5 de los 31 ajustes, por un fallo numérico.** Lo encontró la revisión final del plan 3: la alternancia entre la dispersión y los coeficientes paraba por un criterio más fino que el optimizador, la verosimilitud perdía precisión con la dispersión cerca de cero y el ajuste con una dispersión así no es fiable. Arreglado el mismo 10 de diciembre, convergen los 31 y no cambia ninguna familia ni ningún coeficiente: queda binomial negativa en los 2 ajustes de faltas de liga y Poisson en los otros 29.

### Modelo, variante principal

Coeficientes en escala logarítmica, con su error típico entre paréntesis. El Elo va en centenares de puntos.

| Ámbito | Medida | Familia | Jugar en casa | Elo propio | Elo del rival |
|---|---|---|---|---|---|
| Liga | Penaltis | Poisson | 0,372 (0,020) | 0,135 (0,009) | −0,141 (0,010) |
| Liga | Expulsiones | Poisson | −0,268 (0,021) | −0,085 (0,011) | 0,034 (0,011) |
| Liga | Amarillas por falta | Poisson | −0,122 (0,005) | −0,010 (0,003) | 0,040 (0,002) |
| Liga | Faltas | Binomial negativa, α = 0,0159 | −0,031 (0,002) | −0,045 (0,001) | −0,002 (0,001) |
| Liga | Penaltis por tiro | Poisson | 0,164 (0,020) | 0,027 (0,009) | −0,046 (0,010) |
| Europa | Penaltis | Poisson | 0,379 (0,048) | 0,173 (0,033) | −0,191 (0,034) |
| Europa | Expulsiones | Poisson | −0,340 (0,056) | −0,196 (0,042) | −0,003 (0,041) |
| Europa | Amarillas por falta | Poisson | −0,129 (0,016) | −0,049 (0,010) | 0,042 (0,010) |

Jugar en casa da más penaltis a favor en los 6 ajustes de liga (entre 0,283 y 0,406) y en los 4 de Europa (entre 0,372 y 0,424). Todos los ajustes están en `modelo.csv`.

### Calibración

Una celda es un campo y un decil de la diferencia de Elo. Queda fuera si se aleja de lo esperado más de dos desviaciones típicas de un recuento de Poisson. Las celdas del saldo van por parejas: la de un equipo y la de su rival reúnen los mismos partidos con el signo cambiado.

| Ámbito | Medida | Celdas | Mayor desvío del recuento | Celdas del recuento fuera | Mayor anomalía del saldo, por partido | Celdas del saldo fuera |
|---|---|---|---|---|---|---|
| Liga | Penaltis | 20 | 14,0 % | 1 | 0,014 | 0 |
| Liga | Expulsiones | 20 | 24,9 % | 11 | 0,011 | 0 |
| Liga | Amarillas por falta | 20 | 10,6 % | 7 | 0,060 | 0 |
| Liga | Faltas | 20 | 8,5 % | 18 | 0,355 | 6 |
| Liga | Penaltis por tiro | 20 | 12,7 % | 1 | 0,013 | 1 |
| Europa | Penaltis | 30 | 143,9 % | 1 | 0,354 | 2 |
| Europa | Expulsiones | 30 | 426,3 % | 4 | 0,269 | 4 |
| Europa | Amarillas por falta | 30 | 23,9 % | 3 | 0,956 | 0 |

En Europa los desvíos mayores son de las celdas de campo neutral, que tienen entre 5 y 21 filas de equipo y partido cada una. Fuera de ellas, en el saldo de expulsiones se sale una pareja de celdas, la del local del decil 5 y el visitante del decil 6 (−0,047 y 0,048 por partido, con un error de 0,018).

## Lectura

- En penaltis, la medida principal con más peso, el modelo se comporta como se esperaba: el signo de jugar en casa, el de los dos Elo y la calibración, en el recuento y en el saldo.
- En expulsiones el modelo es lineal en el Elo y los datos no: en los partidos muy desiguales hay menos expulsiones de las esperadas para los dos equipos. Como falla a la vez para el equipo y para su rival, en el saldo se compensa. El contraste usa el saldo y compara cada club con otros de dominio parecido, que juegan partidos igual de desiguales.
- En faltas no se compensa: el saldo de un equipo muy superior queda por debajo de lo esperado en casa y por encima fuera, con tamaños parecidos. Es una medida secundaria.
- La media del Elo de una liga no afecta al modelo, que lleva un efecto fijo por liga y temporada, ni al dominio, que se mide contra la media de la liga en esa temporada.
- El modelo con tiros es una especificación de robustez del protocolo. Que cambie el signo en expulsiones dice que los tiros recogen el dominio del partido; no se usa para la anomalía principal.

## Limitaciones

- La calibración se mira solo en la variante principal y solo contra la diferencia de Elo. No se ha mirado por liga ni por temporada.
- El error de las celdas es el de un recuento de Poisson. En faltas, donde el modelo es binomial negativo, se queda corto, y por eso salen fuera más celdas de las que saldrían con el suyo.
- No se ha comprobado temporada a temporada qué mueve la media del Elo. La regla de los ascendidos la mueve cuando los que bajan no son los tres últimos o cuando la liga cambia de tamaño; la Serie A pasó de 18 a 20 clubes en 2004/05.
- Si la dispersión estimada cae en su límite inferior, el ajuste es el de Poisson y el contraste de dispersión da 0,5 por construcción.
- En expulsiones de liga el contraste de dispersión da 0,089 en la variante principal: queda Poisson, sin mucho margen.
- El control europeo tiene pocas celdas con muchos partidos: las de campo neutral no dicen nada.

## Veredicto

Ejecutado el 10 de diciembre de 2026 sobre la capa ciega rehecha ese día. El modelo cumple en penaltis. En expulsiones no acierta los recuentos de los partidos muy desiguales, pero sí su saldo. En faltas, medida secundaria, tampoco acierta el saldo en los extremos.

Cambiar el modelo sería una desviación del protocolo. Luis pasó la puerta 2 ese día y las anomalías de este modelo son las que usa el análisis 005. El ajuste se repitió después por dos motivos: con la varianza esperada de cada saldo, que pide la Desviación 5, y con el arreglo numérico de la binomial negativa. Los agregados de esta carpeta solo cambian en el valor p del contraste de dispersión y en la columna que dice si el ajuste converge.
