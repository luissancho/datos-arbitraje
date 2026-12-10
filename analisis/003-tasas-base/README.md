# 003 · Tasas base

Tarea 12 del plan 2. Análisis de la fase 2, descriptivo y a ciegas: solo agregados por liga y temporada. No es un contraste y no añade fila a `RESULTADOS.md`.

## Pregunta

¿Cuántos penaltis y cuántas expulsiones hay por partido en cada liga y temporada, y qué temporadas entran en cada medida? Sustituye a los rangos publicados que usó el análisis 000; la tabla de potencia se rehace con estas tasas en la fase 3.

## Datos

La capa ciega, `datos/ciego/`: las cinco ligas y las tres competiciones europeas. Los penaltis son los señalados, marcados o fallados; las expulsiones, la roja directa y la doble amarilla. En las ligas los penaltis salen de Sportmonks y las expulsiones de football-data.co.uk; en Europa, las dos de Sportmonks.

## Método

`python analisis/003-tasas-base/tasas.py` (`arbitraje.viabilidad.tasas`). La tasa es el total de los dos equipos dividido entre los partidos jugados que traen el dato de ambos. Una temporada entra en una medida si:

- el 98 % de sus partidos trae el dato;
- en los penaltis, la fuente anota ese año los fallados;
- la fuente principal no falla el cotejo del análisis 002. En Europa, donde no hay segunda fuente, falla la temporada en que Sportmonks falla en tres o más de las cinco ligas. Este último criterio es una propuesta: lo fija la enmienda de datos pendiente.

Ficheros: `tasas.csv`, con todas las ligas y temporadas, entren o no, y el motivo; y `excluidos.csv`.

## Resultado

Por partido, sumando los dos equipos, en las temporadas que entran:

| Competición | Penaltis: temporadas | Por partido | Mínima y máxima | Expulsiones: temporadas | Por partido | Mínima y máxima |
|---|---|---|---|---|---|---|
| Bundesliga | 19 | 0,27 | 0,15 a 0,37 | 25 | 0,17 | 0,08 a 0,29 |
| Premier League | 18 | 0,26 | 0,21 a 0,33 | 25 | 0,15 | 0,07 a 0,20 |
| La Liga | 18 | 0,30 | 0,21 a 0,39 | 21 | 0,30 | 0,19 a 0,41 |
| Ligue 1 | 17 | 0,30 | 0,16 a 0,42 | 21 | 0,24 | 0,16 a 0,31 |
| Serie A | 19 | 0,34 | 0,27 a 0,49 | 21 | 0,27 | 0,17 a 0,38 |
| Liga de Campeones | 20 | 0,30 | 0,14 a 0,47 | 20 | 0,18 | 0,13 a 0,22 |
| Liga Europa | 17 | 0,27 | 0,18 a 0,41 | 17 | 0,22 | 0,09 a 0,29 |
| Liga Conferencia | 4 | 0,27 | 0,18 a 0,35 | 5 | 0,20 | 0,18 a 0,25 |

Temporadas desde 2005/06 que no entran:

| Medida | Motivo | Ligas y temporadas |
|---|---|---|
| Penaltis | La fuente no anota los fallados | Premier League, La Liga y Serie A 2005/06; Ligue 1 2007/08 |
| Penaltis | Sin dato en el 98 % de los partidos | Ligue 1 2005/06 y 2006/07; Liga Europa 2005/06 a 2007/08 |
| Penaltis | Falla el cotejo | Las cinco ligas y las tres competiciones europeas en 2024/25; Bundesliga 2014/15; Premier League 2008/09; La Liga 2023/24 |
| Expulsiones | Sin dato en el 98 % de los partidos | Liga Europa 2005/06 a 2007/08 |
| Expulsiones | Falla el cotejo | Premier League 2025/26; Liga de Campeones y Liga Europa 2017/18 |

Partidos excluidos en las temporadas que entran (`excluidos.csv`): uno resuelto en los despachos en la Bundesliga 2024/25 y otro en la Ligue 1 2025/26; uno sin el dato de las expulsiones en la Ligue 1 2016/17, y uno sin ninguno de los dos datos en la Serie A 2012/13. La Ligue 1 2019/20 no se completó: tiene 279 partidos.

## Lectura

- Las tasas de liga son estables y verosímiles, entre 0,15 y 0,49 penaltis y entre 0,07 y 0,41 expulsiones por partido. Las diferencias entre ligas son grandes, y por eso el modelo lleva la liga y la temporada como efecto fijo.
- La tasa sirvió de control de calidad: la Premier League 2008/09 traía 4 penaltis en toda la temporada, y eso llevó a cotejar los totales con los conjuntos de Kaggle.

## Limitaciones

- En Europa no hay segunda fuente. La Liga Europa 2008/09 entra con 0,09 expulsiones por partido, la mitad o menos que cualquier temporada posterior: puede que a la fuente le falten sucesos y no hay con qué comprobarlo.
- Los penaltis de 2005/06 a 2007/08 tampoco tienen segunda fuente.
- Las temporadas que fallan el cotejo están fuera a la espera de la enmienda de datos, que les cambiará la fuente: el análisis 002 tiene ya una que pasa el cotejo para casi todas. Entonces la tabla cambia.

## Veredicto

Tasas base calculadas, a 10 de diciembre de 2026. La capa ciega está al día: volver a consolidar y a cegar da las mismas huellas. La fase 2 queda cerrada salvo la enmienda de datos.
