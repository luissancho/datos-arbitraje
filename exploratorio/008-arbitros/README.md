# 008 · Árbitros

Plan 5 (`docs/planes/plan-05.md`). Todo lo que hay por encima de «Resultado» se escribe antes de ver ningún resultado por árbitro o por pareja, y es lo que lleva la etiqueta `metodo-arbitros-v1.0`. Después solo se rellenan «Resultado», «Auditoría» y «Veredicto».

## Pregunta

Las dos de la sección 9 del protocolo v1.6, en las cinco ligas:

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
| `exploratorio/008-arbitros/fusiones.csv` | Las claves que Luis decida que son un mismo árbitro (vacío hasta la puerta 2) |
| `exploratorio/008-arbitros/ya_visto.csv` | Las cifras sobre árbitros concretos que Luis conocía (vacío hasta la puerta 2) |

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
9. **Valor p individual.** Para cada pareja con 10 partidos o más: |anomalía media de la pareja − su centro|, con el centro igual a lo que esa media vale en promedio bajo la permutación (la media, ponderada por los partidos de la pareja en cada temporada, de la anomalía media del equipo en cada una). Bilateral, con la misma permutación que el colectivo y la semilla 2026; 10.000 permutaciones, salvo que Luis apruebe antes de la etiqueta la desviación que propone el plan.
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

## Resultado

Sin ejecutar.

## Auditoría

Sin ejecutar.

## Veredicto

Sin ejecutar.
