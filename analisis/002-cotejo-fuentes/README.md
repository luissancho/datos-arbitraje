# 002 · Cotejo entre fuentes

Tarea 10 del plan 2. Análisis de la fase 2, a ciegas: nada va por equipo ni por árbitro.

## Pregunta

¿Dan dos fuentes el mismo recuento por equipo y partido? El protocolo (sección 4) obliga a cotejar cada recuento con una segunda fuente donde exista y a publicar las discrepancias.

## Método

- `python analisis/002-cotejo-fuentes/cotejo.py` cruza, por partido y equipo, los recuentos de dos fuentes ya llevadas al esquema común (`arbitraje.cotejo`).
- La **concordancia** de una liga y temporada es la proporción de los recuentos que dan las dos fuentes en que coinciden. Un recuento que da una sola fuente no cuenta como discrepancia.
- Umbral fijado en el plan 2, antes de mirar ningún dato: una liga y temporada por debajo del 97 % se investiga antes de seguir.
- Pares cotejados: las expulsiones y las amarillas de football-data.co.uk, la fuente principal, con las de Sportmonks y las del volcado de Transfermarkt; y los goles de penalti de Sportmonks, la fuente principal de los penaltis, con los del volcado, que no anota los fallados. Los dos conjuntos de Kaggle no están en el esquema común: con ellos se cotejan solo los totales por liga y temporada, de 2008/09 a 2015/16, y son la única segunda fuente de los penaltis fallados.
- **Regla añadida el 10 de diciembre de 2026,** vistas las tablas de este cotejo por liga y temporada y antes de ver ningún resultado: en penaltis y expulsiones, donde casi todos los recuentos son cero, falla la fuente que cuenta al menos un 10 % menos que la otra en una liga y temporada (`arbitraje.cotejo.fallan`). Vale igual partido a partido que en los totales.
- Ficheros: `cotejo.csv` (por liga y temporada), `por_temporada.csv` (las cinco ligas juntas), `por_debajo.csv` (lo que no llega al 97 %), `totales.csv` (los totales frente a los conjuntos de Kaggle), `no_aptas.csv` (lo que falla la regla del 10 %, y qué fuente falla) y `discrepancias_cegadas.csv` (cada recuento discrepante de las medidas principales, con el partido y el equipo en código).

## Resultado

| Medida | Fuentes | Ligas y temporadas | Recuentos comunes | Concordancia | Mínima | Por debajo del 97 % |
|---|---|---|---|---|---|---|
| Expulsiones | football-data.co.uk y Sportmonks | 107 | 76.764 | 99,35 % | 94,46 % | 4 |
| Expulsiones | football-data.co.uk y volcado | 70 | 50.474 | 99,78 % | 99,08 % | 0 |
| Goles de penalti | Sportmonks y volcado | 70 | 50.476 | 99,46 % | 94,93 % | 3 |
| Amarillas | football-data.co.uk y Sportmonks | 107 | 76.763 | 89,52 % | 54,66 % | 101 |
| Amarillas | football-data.co.uk y volcado | 70 | 50.473 | 93,53 % | 85,26 % | 66 |

### Penaltis

Goles de penalti de las cinco ligas juntas, por temporada (`por_temporada.csv`):

| Temporada | 12/13 | 13/14 | 14/15 | 15/16 | 16/17 | 17/18 | 18/19 | 19/20 | 20/21 | 21/22 | 22/23 | 23/24 | 24/25 | 25/26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Recuentos discrepantes | 8 | 12 | 23 | 13 | 9 | 17 | 15 | 9 | 13 | 8 | 9 | 11 | **118** | 7 |
| Sportmonks | 385 | 384 | 381 | 365 | 436 | 393 | 463 | 472 | 553 | 471 | 441 | 441 | **290** | 426 |
| Volcado | 393 | 397 | 402 | 378 | 443 | 410 | 470 | 479 | 566 | 479 | 450 | 452 | **420** | 433 |

- **En 2024/25 a los eventos de Sportmonks les faltan goles de penalti en las cinco ligas,** no solo en La Liga: Bundesliga, 41 frente a 63 del volcado; Premier League, 49 y 70; La Liga, 78 y 109; Ligue 1, 64 y 96; Serie A, 58 y 82.
- **El umbral del 97 % solo detecta tres de las cinco:** Bundesliga (96,56 %), La Liga (96,18 %) y Ligue 1 (94,93 %). La Premier League (97,76 %) y la Serie A (97,37 %) lo pasan con el mismo defecto. Casi todos los recuentos de penaltis son cero, así que una concordancia del 97 % es compatible con que falte una parte grande de los goles.
- Fuera de 2024/25, la única liga y temporada por debajo del 99 % es la Bundesliga 2014/15 (97,88 %): 47 goles frente a 60.
- En todas las temporadas Sportmonks da algo menos que el volcado.
- La temporada 2025/26 no tiene el defecto.

### Expulsiones

- football-data.co.uk y el volcado coinciden en las 70 ligas y temporadas que comparten: la más baja está en el 99,08 %.
- Con Sportmonks hay cuatro por debajo del 97 %: Premier League 2005/06 (94,46 %; 76 expulsiones en football-data.co.uk y 33 en Sportmonks), Ligue 1 2017/18 (95,00 %; 88 y 52), Ligue 1 2006/07 (96,05 %; 73 y 47) y Serie A 2017/18 (96,71 %; 89 y 69). En las cuatro es Sportmonks la que cuenta menos, y en las dos de 2017/18 el volcado coincide con football-data.co.uk.
- A Sportmonks le faltan expulsiones por temporadas enteras. Con las cinco ligas juntas: en 2017/18 da 227 frente a 331; en 2005/06, 360 frente a 407; en 2006/07, 458 frente a 491; en 2019/20, 331 frente a 354.
- La fuente principal de las expulsiones de liga sale bien del cotejo. **En el control europeo, en cambio, las expulsiones salen de Sportmonks y no hay segunda fuente:** si el defecto es de temporada, alcanza también a sus partidos europeos, y 2017/18 es la última temporada del periodo A.
- **Corregido de paso:** Sportmonks anota desde 2020/21 las tarjetas a los entrenadores y desde 2024/25 no las marca como de banquillo, así que el adaptador las contaba como tarjetas del equipo. Ya no las cuenta. Con la corrección, 2024/25 y 2025/26 cuadran con football-data.co.uk: 330 frente a 325 y 332 frente a 340.

### Amarillas

- No coinciden partido a partido: 89,52 % con Sportmonks y 93,53 % con el volcado. Los totales sí se parecen: 153.951 en football-data.co.uk frente a 157.579 en Sportmonks, y 102.535 frente a 102.772 en el volcado.
- Con Sportmonks, por liga: Premier League 94,77 %, Bundesliga 92,13 %, Ligue 1 88,40 %, Serie A 87,39 % y La Liga 84,82 %.
- Las notas de football-data.co.uk (`notes.txt`) dicen que en Inglaterra y Escocia la primera amarilla de un expulsado por doble amarilla no se cuenta como amarilla, y que en las demás ligas sí.
- Es una medida secundaria, la de las amarillas por falta. Queda por ver si las diferencias son de una tarjeta arriba o abajo y cuánto pesa el criterio con la doble amarilla.

### Con la regla del 10 %

`no_aptas.csv`. Los totales se cotejan además con el European Soccer Database (35 ligas y temporadas) y con Football Events (17).

| Medida | Fuente que falla | Ligas y temporadas |
|---|---|---|
| Penaltis | Sportmonks, la principal | Premier League 2008/09 (3 goles de penalti frente a 67 del European Soccer Database); Bundesliga 2014/15 (47 frente a 60 del volcado, 58 y 57 de los conjuntos de Kaggle); las cinco ligas en 2024/25 |
| Expulsiones | football-data.co.uk, la principal | Premier League 2025/26 (39 frente a 44 del volcado y 45 de Sportmonks) |
| Expulsiones | Sportmonks | Premier League 2004/05 y 2005/06, Ligue 1 2006/07, Serie A 2019/20 y las cinco ligas en 2017/18 |
| Penaltis | European Soccer Database | Bundesliga 2008/09 y Serie A 2009/10, donde cuenta menos que Sportmonks |

- La Premier League 2008/09 no la podía ver el cotejo partido a partido, que empieza en 2012/13: la sacaron las tasas base del análisis 003 y la confirman los totales del European Soccer Database.
- Las expulsiones de football-data.co.uk pasan también frente al European Soccer Database en sus 35 ligas y temporadas.
- Con los penaltis señalados, marcados más fallados, de 2008/09 a 2015/16 no falla ninguna liga y temporada de Sportmonks que no falle ya por los goles.

## Veredicto

Decidido por Luis el 10 de diciembre de 2026, antes de ver ningún resultado:

1. **Vale la regla del 10 %** para penaltis y expulsiones. Una liga y temporada en que falla la fuente principal no entra en esa medida.
2. **Los penaltis de 2024/25 siguen en cuarentena** mientras Luis reclama el arreglo a Sportmonks. Si no llega antes del desvelado, salen de la medida.
3. **El recorte se anota en una sola enmienda de datos,** la Desviación 4, cuando conteste Sportmonks. Hasta entonces nada usa las ligas y temporadas que fallan.

Pendiente de esa enmienda, con la propuesta de cada caso:

- Penaltis de la Premier League 2008/09 y de la Bundesliga 2014/15: fuera de la medida.
- Expulsiones de la Premier League 2025/26: fuera de la medida, o tomarlas del volcado.
- Control europeo, donde Sportmonks es la única fuente: fuera de una medida la temporada en que Sportmonks falla en tres o más de las cinco ligas, que son las expulsiones de 2017/18 y los penaltis de 2024/25.

Lo que el cotejo no cubre: los penaltis de 2005/06 a 2007/08, que no tienen segunda fuente; los penaltis fallados desde 2016/17; y las competiciones europeas enteras.
