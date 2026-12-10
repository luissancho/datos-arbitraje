# 003 · Tasas base

Tarea 12 del plan 2. Análisis de la fase 2, descriptivo y a ciegas: solo agregados por liga y temporada. No es un contraste y no añade fila a `RESULTADOS.md`.

## Pregunta

¿Cuántos penaltis y cuántas expulsiones hay por partido en cada liga y temporada, y qué temporadas entran en cada medida? Sustituye a los rangos publicados que usó el análisis 000; la tabla de potencia se rehace con estas tasas en la fase 3.

## Datos

La capa ciega, `datos/ciego/`: las cinco ligas y las tres competiciones europeas. Los penaltis son los señalados, marcados o fallados; las expulsiones, la roja directa y la doble amarilla. En las ligas los penaltis salen de Sportmonks y las expulsiones de football-data.co.uk, salvo en las ocho ligas y temporadas con fuente de recambio de la versión 1.4 del protocolo (`consolidar.RECAMBIOS`); en Europa, las dos de Sportmonks.

## Método

`python analisis/003-tasas-base/tasas.py` (`arbitraje.viabilidad.tasas`). La tasa es el total de los dos equipos dividido entre los partidos jugados que traen el dato de ambos. Una temporada entra en una medida si:

- el 98 % de sus partidos trae el dato;
- en los penaltis, la fuente anota ese año los fallados;
- la fuente de la que sale el dato, la principal o la de recambio, no falla el cotejo del análisis 002 frente a otra de un proveedor distinto. En Europa, donde no hay segunda fuente de otro proveedor, sale de la medida la temporada en que los eventos de Sportmonks fallan en tres o más de las cinco ligas (protocolo v1.4, secciones 4 y 14).

Ficheros: `tasas.csv`, con todas las ligas y temporadas, entren o no, y el motivo; `excluidos.csv`; y, desde el plan 4, `tasas_misma_fuente.csv`.

## Resultado

Por partido, sumando los dos equipos, en las temporadas que entran:

| Competición | Penaltis: temporadas | Por partido | Mínima y máxima | Expulsiones: temporadas | Por partido | Mínima y máxima |
|---|---|---|---|---|---|---|
| Bundesliga | 21 | 0,27 | 0,15 a 0,36 | 25 | 0,17 | 0,08 a 0,29 |
| Premier League | 20 | 0,25 | 0,21 a 0,33 | 26 | 0,15 | 0,07 a 0,20 |
| La Liga | 20 | 0,30 | 0,21 a 0,39 | 21 | 0,30 | 0,19 a 0,41 |
| Ligue 1 | 18 | 0,30 | 0,16 a 0,42 | 21 | 0,24 | 0,16 a 0,31 |
| Serie A | 20 | 0,33 | 0,27 a 0,49 | 21 | 0,27 | 0,17 a 0,38 |
| Liga de Campeones | 20 | 0,30 | 0,14 a 0,47 | 20 | 0,18 | 0,13 a 0,22 |
| Liga Europa | 17 | 0,27 | 0,18 a 0,41 | 17 | 0,22 | 0,09 a 0,29 |
| Liga Conferencia | 4 | 0,26 | 0,18 a 0,35 | 5 | 0,20 | 0,18 a 0,25 |

Temporadas desde 2005/06 que no entran:

| Medida | Motivo | Ligas y temporadas |
|---|---|---|
| Penaltis | La fuente no anota los fallados | Premier League, La Liga y Serie A 2005/06; Ligue 1 2007/08 |
| Penaltis | Sin dato en el 98 % de los partidos | Ligue 1 2005/06 y 2006/07; Liga Europa 2005/06 a 2007/08 |
| Penaltis | Falla el cotejo | Las tres competiciones europeas en 2024/25 |
| Expulsiones | Sin dato en el 98 % de los partidos | Liga Europa 2005/06 a 2007/08 |
| Expulsiones | Falla el cotejo | Liga de Campeones y Liga Europa 2017/18 |

Partidos excluidos en las temporadas que entran (`excluidos.csv`): cuatro resueltos en los despachos, en la Bundesliga 2024/25, la Ligue 1 2016/17 y 2025/26 y la Serie A 2012/13. Los de 2016/17 y 2012/13 los da la fuente por jugados y están en `datos/despachos.csv`. La Ligue 1 2019/20 no se completó: tiene 279 partidos.

### Medidas secundarias

Añadidas el 10 de diciembre de 2026 (plan 3, tarea 12). `tasas.csv` trae también las amarillas, las faltas y los tiros, que no se cotejan: una temporada entra con el 98 % de sus partidos con dato y, en las faltas, si la media está entre 15 y 40 por partido. Las filas de penaltis y expulsiones no cambian. Temporadas que entran, por el año en que empiezan:

| Competición | Amarillas | Faltas | Tiros |
|---|---|---|---|
| Bundesliga | 2000 a 2001 y 2003 a 2025 | 2000 a 2001 y 2004 a 2025 | 2000 a 2001 y 2003 a 2025 |
| Premier League | 2000 a 2025 | 2000 a 2025 | 2000 a 2025 |
| La Liga | 2005 a 2025 | 2005 a 2025 | 2005 a 2025 |
| Ligue 1 | 2005 a 2025 | 2007 a 2025 | 2005 a 2025 |
| Serie A | 2005 a 2025 | 2006 a 2025 | 2006 a 2025 |
| Liga de Campeones | 2005 a 2025 | 2013 a 2014 y 2016 a 2025 | sin dato |
| Liga Europa | 2008 a 2025 | 2017 a 2025 | sin dato |
| Liga Conferencia | 2021 a 2025 | 2021 a 2025 | sin dato |

Las faltas europeas son las que fija la sección 14 del protocolo. Una medida con exposición, como las amarillas por falta o los penaltis por tiro, entra donde entran sus dos recuentos. `excluidos.csv` cuenta ahora también los partidos sin amarillas, sin faltas y sin tiros.

### Misma fuente en los dos lados

Añadido el 10 de diciembre de 2026 (plan 4, tarea 18). `tasas_misma_fuente.csv` da las amarillas y las faltas de liga tomadas de la fuente europea: las amarillas, de los eventos de Sportmonks; las faltas, de sus estadísticas por equipo y partido. Están en la capa ciega, en `recuentos_misma_fuente.parquet` (114.764 recuentos), y solo las usa la robustez «misma fuente» de las amarillas por falta del control europeo (protocolo, sección 14). Entran con los criterios de esa sección: el 98 % de los partidos con el dato de los dos equipos y, en las faltas, una media de entre 15 y 40 por partido. La temporada se nombra por su año de inicio:

| Competición | Amarillas | Faltas | Amarillas por falta |
|---|---|---|---|
| Bundesliga | 2005 a 2025 | 2014 y 2016 a 2025 | 2014 y 2016 a 2025 |
| Premier League | 2003 a 2019 y 2021 a 2025 | 2016 a 2025 | 2016 a 2019 y 2021 a 2025 |
| La Liga | 2005 a 2025 | 2014 y 2016 a 2025 | 2014 y 2016 a 2025 |
| Ligue 1 | 2007 a 2025 | 2016 a 2025 | 2016 a 2025 |
| Serie A | 2005 a 2025 | 2014 y 2016 a 2025 | 2014 y 2016 a 2025 |

Con esta fuente, el periodo A de las amarillas por falta de La Liga se queda en tres temporadas de cinco (2014/15, 2016/17 y 2017/18); el B conserva las ocho (`europa.periodo`).

## Lectura

- Las tasas de liga son estables y verosímiles, entre 0,15 y 0,49 penaltis y entre 0,07 y 0,41 expulsiones por partido. Las diferencias entre ligas son grandes, y por eso el modelo lleva la liga y la temporada como efecto fijo.
- La tasa sirvió de control de calidad: la Premier League 2008/09 traía 4 penaltis en toda la temporada, y eso llevó a cotejar los totales con los conjuntos de Kaggle.

## Limitaciones

- En Europa no hay segunda fuente. La Liga Europa 2008/09 entra con 0,09 expulsiones por partido, la mitad o menos que cualquier temporada posterior: puede que a la fuente le falten sucesos y no hay con qué comprobarlo.
- Los penaltis de 2005/06 a 2007/08 tampoco tienen segunda fuente.
- Ocho ligas y temporadas toman el dato de una fuente de recambio: los penaltis de 2024/25 en las cinco ligas, de la Premier League 2008/09 y de la Bundesliga 2014/15, y las expulsiones de la Premier League 2025/26. Todo contraste que las use se repite sin ellas. Los penaltis fallados de 2024/25 no tienen fuente de otro proveedor, y la Premier League 2008/09 no tiene tercera fuente.
- Los penaltis de La Liga 2023/24 salen de los eventos (107), aunque las estadísticas del mismo proveedor dan 123. Desde el plan 3 las estadísticas están en la capa ciega, en `recuentos_alternativos.parquet` (760 recuentos), para repetir con ellas todo contraste que use esa temporada.
- El criterio de verosimilitud de las faltas deja fuera la Bundesliga 2003/04, con 40,82 faltas por partido en sus 306 partidos, por encima del límite de 40. Es la única temporada de liga que excluye, y se queda fuera: el criterio se fijó antes de ver el dato. Afecta solo a las medidas secundarias con faltas.

## Veredicto

Tasas base recalculadas el 10 de diciembre de 2026 con las fuentes de recambio de la versión 1.4 del protocolo. La capa ciega se rehízo ese día; la huella vigente de cada tabla es su última fila en `datos/ciego/HUELLAS.csv`. La fase 2 queda cerrada. El 10 de diciembre se añadió, con el plan 4, `tasas_misma_fuente.csv`: `tasas.csv` y `excluidos.csv` no cambian.
