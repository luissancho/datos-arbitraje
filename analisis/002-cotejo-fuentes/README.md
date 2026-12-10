# 002 · Cotejo entre fuentes

Tarea 10 del plan 2. Análisis de la fase 2, a ciegas: nada va por equipo ni por árbitro.

## Pregunta

¿Dan dos fuentes el mismo recuento por equipo y partido? Y donde la fuente principal falla, ¿hay otra que dé el dato? El protocolo (sección 4) obliga a cotejar cada recuento con una segunda fuente donde exista y a publicar las discrepancias.

## Método

- `python analisis/002-cotejo-fuentes/cotejo.py` cruza, por partido y equipo, los recuentos de dos fuentes ya llevadas al esquema común (`arbitraje.cotejo`).
- La **concordancia** de una liga y temporada es la proporción de los recuentos que dan las dos fuentes en que coinciden. Un recuento que da una sola fuente no cuenta como discrepancia. Umbral del plan 2, fijado antes de mirar ningún dato: por debajo del 97 % se investiga.
- **Regla añadida el 10 de diciembre de 2026,** vistas las tablas de este cotejo por liga y temporada y antes de ver ningún resultado: en penaltis y expulsiones, donde casi todos los recuentos son cero, falla la fuente que cuenta al menos un 10 % menos que la otra en una liga y temporada (`arbitraje.cotejo.fallan`). Desde la versión 1.4 del protocolo solo falla frente a otra de un proveedor distinto: `no_aptas.csv` lo dice en la columna `otro_proveedor`.
- **Fuentes.** Principales: football-data.co.uk para expulsiones y amarillas, y los eventos de Sportmonks para los penaltis. De contraste: el volcado de Transfermarkt (desde 2012/13; goles de penalti, sin los fallados), el European Soccer Database de Kaggle (2008/09 a 2015/16; penaltis con los fallados) y las estadísticas por equipo y partido de Sportmonks (penaltis y rojas), que son otro producto del mismo proveedor y no salen de los eventos. Football Events, el otro conjunto de Kaggle, no está en el esquema común: solo se cotejan sus totales.
- **Coherencia:** un gol de penalti es un penalti señalado, así que una fuente completa nunca da menos penaltis que goles de penalti da el volcado en el mismo equipo y partido.
- **Goles de penalti del volcado:** se lee la forma del gol, que va antes de "Assist:". Un gol tras el rechace de un penalti ("Penalty rebound") no es un gol de penalti, ni lo es un gol cuya asistencia menciona un penalti. Hasta la revisión independiente del 10 de diciembre contaban como tales: eran 145 goles de 2012/13 a 2025/26. Sin ellos fallan las mismas ligas y temporadas.
- **Eventos repetidos de Sportmonks:** desde esa misma revisión, un penalti anotado dos veces en el mismo minuto cuenta una, y también el penalti fallado al que sigue un gol de penalti del mismo equipo a dos minutos o menos, en el mismo periodo: es un penalti repetido. Un jugador expulsado cuenta una vez por partido. La regla es la misma para todas las ligas y temporadas y se fijó sin mirar equipos. En las cinco ligas son 28 penaltis, de 2010/11 a 2023/24, y 5 expulsiones; en las competiciones europeas, 2 penaltis y 8 expulsiones. De los 28 penaltis, 21 coinciden ahora con la segunda fuente en el mismo equipo y partido, 5 coincidían antes y 2 en ningún caso; las 5 expulsiones coinciden ahora con football-data.co.uk y con el volcado. Fallan las mismas ligas y temporadas. Los resúmenes por temporada del análisis 001 siguen contando los eventos tal como vienen.
- **Tarjetas sin jugador de Sportmonks:** una tarjeta de banquillo que no dice a qué jugador se muestra no cuenta. Desde 2024/25 llegan así, sin la marca de entrenador, muchas que no son de jugadores. La tarjeta sin jugador que no es de banquillo sí cuenta. La regla se eligió con las amarillas de liga, donde hay segunda fuente (`amarillas_sin_jugador.py` y `amarillas_sin_jugador.csv`). En 2024/25 football-data.co.uk da 7.017 amarillas en los recuentos comunes, y Sportmonks, 7.258 contándolas todas, 7.044 sin las de banquillo y 6.729 sin ninguna de las que no traen jugador; en 2025/26 son 6.816 frente a 6.897, 6.835 y 6.783. En la liga dejan de contar 287 amarillas, de 2020/21 a 2025/26; en las competiciones europeas, 64 en 2024/25 y 33 en 2025/26. No cambian los penaltis ni las expulsiones.
- **Partidos resueltos en los despachos:** Sportmonks da por terminados dos partidos que no se jugaron enteros: uno de la Ligue 1 2016/17, suspendido en el descanso, y uno de la Serie A 2012/13, que no empezó. Los dos constan con 0-3. Están en `datos/despachos.csv`, por su identificador en la fuente y con el documento de cada uno, y el adaptador los trata igual que al que la fuente marca como resuelto en los despachos: fila de partido y ningún recuento. De lo consolidado salen dos filas de penaltis, las dos con cero, y fallan las mismas ligas y temporadas.
- Ficheros: `cotejo.csv` (por liga y temporada), `por_temporada.csv` (las cinco ligas juntas), `por_debajo.csv` (lo que no llega al 97 %), `totales.csv` (frente a Football Events), `coherencia.csv`, `no_aptas.csv` (lo que falla la regla del 10 %, y qué fuente falla) y `discrepancias_cegadas.csv` (cada recuento discrepante de las medidas principales, con el partido y el equipo en código).

## Resultado

| Medida | Fuentes | Ligas y temporadas | Recuentos comunes | Concordancia | Mínima | Por debajo del 97 % |
|---|---|---|---|---|---|---|
| Expulsiones | football-data.co.uk y eventos de Sportmonks | 107 | 76.764 | 99,35 % | 94,46 % | 4 |
| Expulsiones | football-data.co.uk y volcado | 70 | 50.474 | 99,78 % | 99,08 % | 0 |
| Expulsiones | football-data.co.uk y European Soccer Database | 38 | 27.134 | 99,79 % | 99,16 % | 0 |
| Expulsiones | football-data.co.uk y estadísticas de Sportmonks | 53 | 38.000 | 99,26 % | 92,24 % | 3 |
| Goles de penalti | eventos de Sportmonks y volcado | 70 | 50.474 | 99,74 % | 95,42 % | 2 |
| Goles de penalti | eventos de Sportmonks y European Soccer Database | 38 | 27.134 | 99,51 % | 91,84 % | 1 |
| Penaltis | eventos de Sportmonks y European Soccer Database | 38 | 27.134 | 98,90 % | 89,87 % | 2 |
| Penaltis | eventos y estadísticas de Sportmonks | 50 | 35.868 | 99,02 % | 87,63 % | 3 |
| Amarillas | football-data.co.uk y eventos de Sportmonks | 107 | 76.763 | 89,72 % | 54,66 % | 101 |
| Amarillas | football-data.co.uk y volcado | 70 | 50.473 | 93,53 % | 85,26 % | 66 |

### Penaltis

Goles de penalti de las cinco ligas juntas, eventos de Sportmonks y volcado (`por_temporada.csv`):

| Temporada | 12/13 | 13/14 | 14/15 | 15/16 | 16/17 | 17/18 | 18/19 | 19/20 | 20/21 | 21/22 | 22/23 | 23/24 | 24/25 | 25/26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Recuentos discrepantes | 1 | 1 | 13 | 5 | 1 | 1 | 5 | 1 | 0 | 0 | 0 | 0 | **104** | 0 |
| Eventos de Sportmonks | 385 | 384 | 381 | 365 | 436 | 393 | 463 | 472 | 553 | 471 | 441 | 441 | **290** | 426 |
| Volcado | 386 | 385 | 390 | 370 | 435 | 392 | 460 | 471 | 553 | 471 | 441 | 441 | **406** | 426 |

Penaltis señalados, marcados más fallados, de las cinco ligas juntas, eventos y estadísticas de Sportmonks:

| Temporada | 16/17 | 17/18 | 18/19 | 19/20 | 20/21 | 21/22 | 22/23 | 23/24 | 24/25 | 25/26 |
|---|---|---|---|---|---|---|---|---|---|---|
| Recuentos discrepantes | 134 | 13 | 2 | 4 | 18 | 6 | 16 | 39 | **114** | 4 |
| Eventos | 587 | 540 | 586 | 590 | 687 | 586 | 578 | 551 | **402** | 552 |
| Estadísticas | 447 | 537 | 584 | 588 | 692 | 580 | 574 | 590 | **514** | 550 |

- **En 2024/25 a los eventos de Sportmonks les faltan penaltis en las cinco ligas.** Goles de penalti frente al volcado: Bundesliga 41 y 58; Premier League 49 y 69; La Liga 78 y 106; Ligue 1 64 y 93; Serie A 58 y 80. El 97 % solo detecta dos de las cinco.
- **Las estadísticas de Sportmonks sí los traen ese año:** Bundesliga 83, Premier League 82, La Liga 130, Ligue 1 114 y Serie A 105. Quedan por debajo de los goles del volcado en 5 de 3.502 recuentos; los eventos, en 102.
- **De 2017/18 a 2022/23 y en 2025/26 eventos y estadísticas coinciden casi al penalti.** Es la primera comprobación de los penaltis fallados posterior a 2015/16. Las estadísticas no sirven en 2014/15, donde no traen penaltis, ni en 2016/17, donde les faltan.
- **De 2008/09 a 2015/16 los eventos coinciden con el European Soccer Database,** salvo en la Premier League 2008/09 (4 penaltis frente a 84) y la Bundesliga 2014/15 (60 frente a 71). Donde el conjunto de Kaggle cuenta menos es porque no anota los fallados: Ligue 1 de 2010/11 a 2012/13 y La Liga 2012/13; también queda por debajo en la Bundesliga 2008/09 y la Serie A 2009/10.
- **La Liga 2023/24:** 107 penaltis en los eventos y 123 en las estadísticas, un 13,0 % menos. Los goles coinciden con el volcado (80 y 80), así que la diferencia está en los fallados y no hay una tercera fuente que diga quién acierta. Como solo los contradice otro producto del mismo proveedor, los eventos no fallan: la temporada sigue saliendo de ellos y todo contraste que la use se repite con las estadísticas (protocolo v1.4).

### Expulsiones

- football-data.co.uk coincide con el volcado en sus 70 ligas y temporadas comunes (mínima, 99,08 %) y con el European Soccer Database en sus 38 (mínima, 99,16 %).
- La única que falla la regla del 10 % es la Premier League 2025/26: 39 en football-data.co.uk, 44 en el volcado, 45 en los eventos de Sportmonks y 44 en sus estadísticas.
- A los eventos de Sportmonks les faltan expulsiones en 2017/18 en las cinco ligas (227 frente a 331) y, en ligas sueltas, en la Premier League 2004/05 y 2005/06, la Ligue 1 2006/07 y la Serie A 2019/20. Sus estadísticas sí traen las de 2017/18 (321), pero fallan en 2014/15 y en la Serie A 2022/23.
- **Corregido de paso:** Sportmonks anota desde 2020/21 las tarjetas a los entrenadores y desde 2024/25 no las marca como de banquillo, así que el adaptador las contaba como tarjetas del equipo. Ya no las cuenta.

### Amarillas

- No coinciden partido a partido: 89,72 % con Sportmonks y 93,53 % con el volcado. Los totales sí se parecen: 153.951 en football-data.co.uk frente a 157.292 en Sportmonks, y 102.535 frente a 102.772 en el volcado.
- Con Sportmonks, por liga: Premier League 94,77 %, Bundesliga 92,13 %, Ligue 1 88,40 %, Serie A 87,39 % y La Liga 84,82 %.
- Las notas de football-data.co.uk (`notes.txt`) dicen que en Inglaterra y Escocia la primera amarilla de un expulsado por doble amarilla no se cuenta como amarilla, y que en las demás ligas sí.
- Es una medida secundaria, la de las amarillas por falta. Queda por ver si las diferencias son de una tarjeta arriba o abajo y cuánto pesa el criterio con la doble amarilla.

### Dónde falla la fuente principal y qué fuente da el dato

| Lo que falla en la fuente principal | Fuente de recambio | Por qué vale |
|---|---|---|
| Penaltis de 2024/25, las cinco ligas | Estadísticas por equipo de Sportmonks | Coinciden con los eventos de 2017/18 a 2022/23 y en 2025/26, y en 2024/25 son coherentes con los goles del volcado |
| Penaltis de la Premier League 2008/09 | European Soccer Database | 84 penaltis frente a 4; ninguna otra temporada de la Premier League falla frente a él |
| Penaltis de la Bundesliga 2014/15 | European Soccer Database | 71 frente a 60; Football Events da 69 |
| Expulsiones de la Premier League 2025/26 | Volcado de Transfermarkt | 44; los eventos de Sportmonks dan 45 y sus estadísticas, 44 |
| Penaltis de La Liga 2023/24 | Ninguna: siguen los eventos | Solo los contradicen las estadísticas del mismo proveedor; el contraste se repite con ellas |

## Veredicto

Decidido por Luis el 10 de diciembre de 2026, antes de ver ningún resultado: vale la regla del 10 %; una liga y temporada en que falla la fuente principal no entra en esa medida mientras no tenga otra fuente; y se buscan fuentes de recambio en lugar de recortar temporadas.

Aplicado el 10 de diciembre de 2026 con la versión 1.4 del protocolo (Desviación 4), que Luis aprobó a las 12:17, antes de ver ningún resultado:

- Una fuente solo falla frente a otra de un proveedor distinto.
- Las cuatro fuentes de recambio de la tabla están en `consolidar.RECAMBIOS`, lista cerrada. Todo contraste que use una de esas ligas y temporadas se repite sin ella.
- La Liga 2023/24 sigue saliendo de los eventos, y su contraste se repite con las estadísticas.
- Control europeo, donde no hay segunda fuente de otro proveedor: no se cambia de fuente. Salen de su medida las expulsiones de 2017/18 y los penaltis de 2024/25, las temporadas en que los eventos fallan en tres o más de las cinco ligas.

Lo que el cotejo no cubre: los penaltis de 2005/06 a 2007/08, que no tienen segunda fuente; las competiciones europeas, salvo por las propias estadísticas de Sportmonks; y que eventos y estadísticas son del mismo proveedor, de modo que su acuerdo no es el de dos fuentes independientes.
