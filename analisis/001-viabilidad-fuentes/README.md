# 001 · Viabilidad de las fuentes

## Pregunta

¿Qué fuente autorizada da cada medida del protocolo, en qué ligas y desde qué temporada? ¿Queda algún tramo de las hipótesis A, B y C sin datos?

## Clasificación

Trabajo preparatorio de la fase 2. No es un contraste confirmatorio ni exploratorio y no añade fila a `RESULTADOS.md`: solo cuenta partidos con dato, por fuente, liga y temporada. No se ha calculado ni mirado nada por equipo ni por árbitro.

## Datos

Los ficheros en bruto anotados en `datos/manifest.csv`, de las fuentes con veredicto favorable en `datos/fuentes.csv`:

| Fuente | Origen | Qué se midió |
|---|---|---|
| football-data.co.uk | propio | Las tablas ya ingeridas: resultados, tarjetas, faltas, tiros y árbitro |
| Sportmonks, plan Starter con histórico | licenciado | Todas las temporadas que ofrece de las cinco ligas: eventos, árbitros, equipos y marcador |
| API-Football, plan gratuito | licenciado | Árbitro de 2022/23 a 2024/25 y los eventos de una muestra de 88 partidos |
| Volcado `transfermarkt-datasets` | volcado de terceros | Partidos y eventos desde 2012/13 |
| Kaggle, European Soccer Database | volcado de terceros | Eventos de 2008/09 a 2015/16 |
| Kaggle, Football Events | volcado de terceros | Eventos de 2011/12 a 2016/17 |

Sin fuente autorizada quedan el xG (Understat no quedó permitido) y todo lo que dependa de las tres solicitudes de permiso de `docs/permisos/`, que no se han enviado.

## Método

Los criterios y la regla de elección se fijaron en el plan 2 (`docs/planes/plan-02.md`, tarea 7) antes de descargar ningún dato de partidos, y no se han retocado:

- **Cobertura.** Una medida es apta en una liga y temporada si la traen el 98 % de los partidos jugados.
- **Penaltis.** La fuente tiene que registrar los fallados: los goles de penalti deben quedar entre el 65 % y el 90 % de los señalados, por liga y bloque de cinco temporadas. Un 100 % indica que solo anota los marcados.
- **Árbitro.** Presente en el 98 % de los partidos.
- **Regla de elección.** Para cada medida, la fuente principal es la apta en más ligas y temporadas entre 2000/01 y 2025/26; a igualdad, antes la propia o licenciada que un volcado de terceros. Se prefiere una sola para las cinco ligas; si ninguna las cubre, se combinan por liga y se dice. Si dos fuentes discrepan en un partido, vale la principal. Una liga y temporada entra en el análisis de una medida solo si llega al 98 %.

Cómo se aplicaron, donde el criterio dejaba algo por concretar:

- En las fuentes de eventos, un partido sin ningún evento cuenta como partido sin dato. El denominador es el número de partidos que corresponde a la liga, salvo en la Ligue 1 2019/20, que no se completó.
- De una fuente ya llevada al esquema común el denominador es también el calendario de la liga, menos los partidos que la fuente da por suspendidos o resueltos en los despachos: una fuente a la que le faltan partidos no llega por eso al cien por cien. Las competiciones europeas no tienen calendario documentado y se miden contra los partidos jugados que trae la fuente.
- `sportmonks_estadisticas` y `sportmonks_europa` son tablas de la fuente Sportmonks: las estadísticas por equipo de las ligas y los eventos de las competiciones europeas.
- La fila `penaltis_fallados` es la que vale para la medida del protocolo, que cuenta el penalti señalado se convierta o no. Exige además que la temporada tenga al menos un penalti fallado anotado. La fila `penaltis_favor` solo indica que hay eventos, y por eso sale apta también donde la fuente anota únicamente los marcados.
- El bloque de cinco temporadas se nombra por la primera: 2005 es 2005/06 a 2009/10. Solo cuentan las temporadas con algún penalti anotado. Un bloque puede salir plausible aunque una de sus temporadas no tenga fallados; esa temporada la descarta el criterio anterior.
- En Sportmonks cuentan como partido jugado los estados que su documentación da por acabados: 5, 7 y 8. En liga no hay prórroga, pero trece partidos de La Liga 2016/17 llevan el estado 7 y traen eventos y marcador. Los adjudicados, aplazados y cancelados no cuentan.
- De API-Football solo hay eventos de una muestra, así que su conversión es orientativa.

**Regla añadida el 9 de diciembre de 2026,** después de ver la cobertura y antes de ver ningún resultado. La decidió Luis:

- Un partido jugado que falte en la fuente principal puede completarse a mano con un documento primario, como el acta o la crónica oficial.
- Cada dato se anota en `datos/correcciones.csv` con la dirección del documento y la fecha de consulta, también los ceros. El partido se identifica por su identificador en la fuente y por el lado, local o visitante, sin nombres.
- Un partido completado cuenta como partido con dato.
- Todo contraste que use una liga y temporada completada así se repite sin ella, y se publican los dos resultados.
- Hoy la regla tiene un solo caso: ocho partidos de la Premier 2020/21, jugados entre el 30 de diciembre de 2020 y el 4 de enero de 2021, que Sportmonks trae sin ningún evento. Pedidos uno a uno, tampoco los traen. Desde 2006/07 es la única temporada de Sportmonks a la que le faltan partidos sueltos.
- Luis consultó el mismo 9 de diciembre la ficha oficial de cada uno en la web de la Premier League: en los ocho partidos hubo un solo penalti, marcado por el equipo local. Están en `datos/correcciones.csv`, y las tablas de este informe ya los cuentan: la columna `completados` de `sportmonks_temporadas.csv` dice cuántos partidos de cada temporada se completaron a mano.
- Comprobación independiente con `cotejo_fechas.py`, que compara por fecha y lado los goles de penalti de Sportmonks, con las correcciones, y los del volcado de Transfermarkt: coinciden en las siete fechas del 28 de diciembre de 2020 al 4 de enero de 2021, y en las 135 fechas de la temporada. El volcado no anota los fallados, así que esa parte descansa solo en el documento primario.

Para reproducirlo, con los datos en bruto en su sitio:

```
python -m arbitraje.fuentes.sportmonks resumen
python -m arbitraje.fuentes.sportmonks enlace
python analisis/001-viabilidad-fuentes/matriz.py
python analisis/001-viabilidad-fuentes/resumen.py
python analisis/001-viabilidad-fuentes/cotejo_fechas.py EN1 2020
```

## Resultado

Las temporadas se nombran por el año en que empiezan: 2005 es 2005/06. Las ligas son ES1 (La Liga), EN1 (Premier League), DE1 (Bundesliga), IT1 (Serie A) y FR1 (Ligue 1). UCL, UEL y UECL son la Liga de Campeones, la Liga Europa y la Liga Conferencia. Una prueba automática comprueba que estas seis tablas son exactamente las que genera `resumen.py`.

### Tramo apto de cada fuente, medida y liga

| Fuente | Medida | Liga | Primera apta | Última apta | Aptas | No aptas | Huecos |
|---|---|---|---|---|---|---|---|
| api_football | arbitro | DE1 | 2022 | 2024 | 3 | 0 | — |
| api_football | arbitro | EN1 | 2022 | 2024 | 3 | 0 | — |
| api_football | arbitro | ES1 | 2022 | 2024 | 3 | 0 | — |
| api_football | arbitro | FR1 | 2022 | 2024 | 3 | 0 | — |
| api_football | arbitro | IT1 | 2022 | 2024 | 3 | 0 | — |
| football_data | amarillas | DE1 | 2000 | 2025 | 25 | 1 | 2002 |
| football_data | amarillas | EN1 | 2000 | 2025 | 26 | 0 | — |
| football_data | amarillas | ES1 | 2005 | 2025 | 21 | 5 | — |
| football_data | amarillas | FR1 | 2005 | 2025 | 21 | 5 | — |
| football_data | amarillas | IT1 | 2005 | 2025 | 21 | 5 | — |
| football_data | arbitro | DE1 | 2000 | 2001 | 2 | 24 | — |
| football_data | arbitro | EN1 | 2000 | 2025 | 26 | 0 | — |
| football_data | arbitro | ES1 | — | — | 0 | 26 | — |
| football_data | arbitro | FR1 | — | — | 0 | 26 | — |
| football_data | arbitro | IT1 | 2005 | 2006 | 2 | 24 | — |
| football_data | expulsiones | DE1 | 2000 | 2025 | 25 | 1 | 2002 |
| football_data | expulsiones | EN1 | 2000 | 2025 | 26 | 0 | — |
| football_data | expulsiones | ES1 | 2005 | 2025 | 21 | 5 | — |
| football_data | expulsiones | FR1 | 2005 | 2025 | 21 | 5 | — |
| football_data | expulsiones | IT1 | 2005 | 2025 | 21 | 5 | — |
| football_data | faltas | DE1 | 2000 | 2025 | 25 | 1 | 2002 |
| football_data | faltas | EN1 | 2000 | 2025 | 26 | 0 | — |
| football_data | faltas | ES1 | 2005 | 2025 | 21 | 5 | — |
| football_data | faltas | FR1 | 2007 | 2025 | 19 | 7 | — |
| football_data | faltas | IT1 | 2006 | 2025 | 20 | 6 | — |
| football_data | penaltis_favor | DE1 | — | — | 0 | 26 | — |
| football_data | penaltis_favor | EN1 | — | — | 0 | 26 | — |
| football_data | penaltis_favor | ES1 | — | — | 0 | 26 | — |
| football_data | penaltis_favor | FR1 | — | — | 0 | 26 | — |
| football_data | penaltis_favor | IT1 | — | — | 0 | 26 | — |
| football_data | tiros | DE1 | 2000 | 2025 | 25 | 1 | 2002 |
| football_data | tiros | EN1 | 2000 | 2025 | 26 | 0 | — |
| football_data | tiros | ES1 | 2005 | 2025 | 21 | 5 | — |
| football_data | tiros | FR1 | 2005 | 2025 | 21 | 5 | — |
| football_data | tiros | IT1 | 2006 | 2025 | 20 | 6 | — |
| football_data | tiros_puerta | DE1 | 2000 | 2025 | 22 | 4 | 2002 2003 2004 2005 |
| football_data | tiros_puerta | EN1 | 2000 | 2025 | 26 | 0 | — |
| football_data | tiros_puerta | ES1 | 2005 | 2025 | 21 | 5 | — |
| football_data | tiros_puerta | FR1 | 2005 | 2025 | 21 | 5 | — |
| football_data | tiros_puerta | IT1 | 2006 | 2025 | 20 | 6 | — |
| kaggle_esd | amarillas | DE1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | amarillas | EN1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | amarillas | ES1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | amarillas | FR1 | 2012 | 2015 | 4 | 4 | — |
| kaggle_esd | amarillas | IT1 | 2008 | 2015 | 7 | 1 | 2011 |
| kaggle_esd | arbitro | DE1 | — | — | 0 | 8 | — |
| kaggle_esd | arbitro | EN1 | — | — | 0 | 8 | — |
| kaggle_esd | arbitro | ES1 | — | — | 0 | 8 | — |
| kaggle_esd | arbitro | FR1 | — | — | 0 | 8 | — |
| kaggle_esd | arbitro | IT1 | — | — | 0 | 8 | — |
| kaggle_esd | expulsiones | DE1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | expulsiones | EN1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | expulsiones | ES1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | expulsiones | FR1 | 2012 | 2015 | 4 | 4 | — |
| kaggle_esd | expulsiones | IT1 | 2008 | 2015 | 7 | 1 | 2011 |
| kaggle_esd | faltas | DE1 | — | — | 0 | 8 | — |
| kaggle_esd | faltas | EN1 | — | — | 0 | 8 | — |
| kaggle_esd | faltas | ES1 | — | — | 0 | 8 | — |
| kaggle_esd | faltas | FR1 | — | — | 0 | 8 | — |
| kaggle_esd | faltas | IT1 | — | — | 0 | 8 | — |
| kaggle_esd | penaltis_fallados | DE1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | penaltis_fallados | EN1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | penaltis_fallados | ES1 | 2008 | 2015 | 7 | 1 | 2012 |
| kaggle_esd | penaltis_fallados | FR1 | 2013 | 2015 | 3 | 5 | — |
| kaggle_esd | penaltis_fallados | IT1 | 2008 | 2015 | 7 | 1 | 2011 |
| kaggle_esd | penaltis_favor | DE1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | penaltis_favor | EN1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | penaltis_favor | ES1 | 2008 | 2015 | 8 | 0 | — |
| kaggle_esd | penaltis_favor | FR1 | 2012 | 2015 | 4 | 4 | — |
| kaggle_esd | penaltis_favor | IT1 | 2008 | 2015 | 7 | 1 | 2011 |
| kaggle_esd | tiros | DE1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros | EN1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros | ES1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros | FR1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros | IT1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros_puerta | DE1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros_puerta | EN1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros_puerta | ES1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros_puerta | FR1 | — | — | 0 | 8 | — |
| kaggle_esd | tiros_puerta | IT1 | — | — | 0 | 8 | — |
| kaggle_football_events | expulsiones | DE1 | 2012 | 2015 | 3 | 3 | 2013 |
| kaggle_football_events | expulsiones | EN1 | 2014 | 2015 | 2 | 4 | — |
| kaggle_football_events | expulsiones | ES1 | 2012 | 2015 | 4 | 2 | — |
| kaggle_football_events | expulsiones | FR1 | 2012 | 2015 | 4 | 2 | — |
| kaggle_football_events | expulsiones | IT1 | 2012 | 2015 | 4 | 2 | — |
| kaggle_football_events | penaltis_fallados | DE1 | 2012 | 2015 | 3 | 3 | 2013 |
| kaggle_football_events | penaltis_fallados | EN1 | 2014 | 2015 | 2 | 4 | — |
| kaggle_football_events | penaltis_fallados | ES1 | 2012 | 2015 | 4 | 2 | — |
| kaggle_football_events | penaltis_fallados | FR1 | 2012 | 2015 | 4 | 2 | — |
| kaggle_football_events | penaltis_fallados | IT1 | 2012 | 2015 | 4 | 2 | — |
| kaggle_football_events | penaltis_favor | DE1 | 2012 | 2015 | 3 | 3 | 2013 |
| kaggle_football_events | penaltis_favor | EN1 | 2014 | 2015 | 2 | 4 | — |
| kaggle_football_events | penaltis_favor | ES1 | 2012 | 2015 | 4 | 2 | — |
| kaggle_football_events | penaltis_favor | FR1 | 2012 | 2015 | 4 | 2 | — |
| kaggle_football_events | penaltis_favor | IT1 | 2012 | 2015 | 4 | 2 | — |
| sportmonks | amarillas | DE1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | amarillas | EN1 | 2003 | 2025 | 22 | 4 | 2020 |
| sportmonks | amarillas | ES1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | amarillas | FR1 | 2007 | 2025 | 19 | 2 | — |
| sportmonks | amarillas | IT1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | arbitro | DE1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | arbitro | EN1 | 2009 | 2025 | 17 | 9 | — |
| sportmonks | arbitro | ES1 | 2008 | 2025 | 12 | 9 | 2009 2011 2012 2013 2014 2015 |
| sportmonks | arbitro | FR1 | 2009 | 2025 | 17 | 4 | — |
| sportmonks | arbitro | IT1 | 2005 | 2025 | 20 | 1 | 2009 |
| sportmonks | arbitro_var | DE1 | — | — | 0 | 21 | — |
| sportmonks | arbitro_var | EN1 | — | — | 0 | 26 | — |
| sportmonks | arbitro_var | ES1 | — | — | 0 | 21 | — |
| sportmonks | arbitro_var | FR1 | — | — | 0 | 21 | — |
| sportmonks | arbitro_var | IT1 | — | — | 0 | 21 | — |
| sportmonks | expulsiones | DE1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | expulsiones | EN1 | 2003 | 2025 | 22 | 4 | 2020 |
| sportmonks | expulsiones | ES1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | expulsiones | FR1 | 2007 | 2025 | 19 | 2 | — |
| sportmonks | expulsiones | IT1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | faltas | DE1 | — | — | 0 | 21 | — |
| sportmonks | faltas | EN1 | — | — | 0 | 26 | — |
| sportmonks | faltas | ES1 | — | — | 0 | 21 | — |
| sportmonks | faltas | FR1 | — | — | 0 | 21 | — |
| sportmonks | faltas | IT1 | — | — | 0 | 21 | — |
| sportmonks | penaltis_fallados | DE1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | penaltis_fallados | EN1 | 2006 | 2025 | 20 | 6 | — |
| sportmonks | penaltis_fallados | ES1 | 2006 | 2025 | 20 | 1 | — |
| sportmonks | penaltis_fallados | FR1 | 2008 | 2025 | 18 | 3 | — |
| sportmonks | penaltis_fallados | IT1 | 2006 | 2025 | 20 | 1 | — |
| sportmonks | penaltis_favor | DE1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | penaltis_favor | EN1 | 2003 | 2025 | 23 | 3 | — |
| sportmonks | penaltis_favor | ES1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | penaltis_favor | FR1 | 2007 | 2025 | 19 | 2 | — |
| sportmonks | penaltis_favor | IT1 | 2005 | 2025 | 21 | 0 | — |
| sportmonks | tiros | DE1 | — | — | 0 | 21 | — |
| sportmonks | tiros | EN1 | — | — | 0 | 26 | — |
| sportmonks | tiros | ES1 | — | — | 0 | 21 | — |
| sportmonks | tiros | FR1 | — | — | 0 | 21 | — |
| sportmonks | tiros | IT1 | — | — | 0 | 21 | — |
| sportmonks | tiros_puerta | DE1 | — | — | 0 | 21 | — |
| sportmonks | tiros_puerta | EN1 | — | — | 0 | 26 | — |
| sportmonks | tiros_puerta | ES1 | — | — | 0 | 21 | — |
| sportmonks | tiros_puerta | FR1 | — | — | 0 | 21 | — |
| sportmonks | tiros_puerta | IT1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | amarillas | DE1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | amarillas | EN1 | — | — | 0 | 26 | — |
| sportmonks_estadisticas | amarillas | ES1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | amarillas | FR1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | amarillas | IT1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | arbitro | DE1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | arbitro | EN1 | — | — | 0 | 26 | — |
| sportmonks_estadisticas | arbitro | ES1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | arbitro | FR1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | arbitro | IT1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | expulsiones | DE1 | 2014 | 2025 | 11 | 10 | 2015 |
| sportmonks_estadisticas | expulsiones | EN1 | 2016 | 2025 | 10 | 16 | — |
| sportmonks_estadisticas | expulsiones | ES1 | 2014 | 2025 | 11 | 10 | 2015 |
| sportmonks_estadisticas | expulsiones | FR1 | 2016 | 2025 | 10 | 11 | — |
| sportmonks_estadisticas | expulsiones | IT1 | 2014 | 2025 | 11 | 10 | 2015 |
| sportmonks_estadisticas | faltas | DE1 | 2014 | 2025 | 11 | 10 | 2015 |
| sportmonks_estadisticas | faltas | EN1 | 2016 | 2025 | 10 | 16 | — |
| sportmonks_estadisticas | faltas | ES1 | 2014 | 2025 | 11 | 10 | 2015 |
| sportmonks_estadisticas | faltas | FR1 | 2016 | 2025 | 10 | 11 | — |
| sportmonks_estadisticas | faltas | IT1 | 2014 | 2025 | 11 | 10 | 2015 |
| sportmonks_estadisticas | penaltis_favor | DE1 | 2016 | 2025 | 10 | 11 | — |
| sportmonks_estadisticas | penaltis_favor | EN1 | 2016 | 2025 | 10 | 16 | — |
| sportmonks_estadisticas | penaltis_favor | ES1 | 2016 | 2025 | 10 | 11 | — |
| sportmonks_estadisticas | penaltis_favor | FR1 | 2016 | 2025 | 10 | 11 | — |
| sportmonks_estadisticas | penaltis_favor | IT1 | 2016 | 2025 | 10 | 11 | — |
| sportmonks_estadisticas | tiros | DE1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | tiros | EN1 | — | — | 0 | 26 | — |
| sportmonks_estadisticas | tiros | ES1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | tiros | FR1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | tiros | IT1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | tiros_puerta | DE1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | tiros_puerta | EN1 | — | — | 0 | 26 | — |
| sportmonks_estadisticas | tiros_puerta | ES1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | tiros_puerta | FR1 | — | — | 0 | 21 | — |
| sportmonks_estadisticas | tiros_puerta | IT1 | — | — | 0 | 21 | — |
| sportmonks_europa | amarillas | UCL | 2005 | 2025 | 21 | 5 | — |
| sportmonks_europa | amarillas | UECL | 2021 | 2025 | 5 | 0 | — |
| sportmonks_europa | amarillas | UEL | 2008 | 2025 | 18 | 8 | — |
| sportmonks_europa | arbitro | UCL | — | — | 0 | 26 | — |
| sportmonks_europa | arbitro | UECL | — | — | 0 | 5 | — |
| sportmonks_europa | arbitro | UEL | — | — | 0 | 26 | — |
| sportmonks_europa | expulsiones | UCL | 2005 | 2025 | 21 | 5 | — |
| sportmonks_europa | expulsiones | UECL | 2021 | 2025 | 5 | 0 | — |
| sportmonks_europa | expulsiones | UEL | 2008 | 2025 | 18 | 8 | — |
| sportmonks_europa | faltas | UCL | 2013 | 2025 | 12 | 14 | 2015 |
| sportmonks_europa | faltas | UECL | 2021 | 2025 | 5 | 0 | — |
| sportmonks_europa | faltas | UEL | 2017 | 2025 | 9 | 17 | — |
| sportmonks_europa | penaltis_favor | UCL | 2005 | 2025 | 21 | 5 | — |
| sportmonks_europa | penaltis_favor | UECL | 2021 | 2025 | 5 | 0 | — |
| sportmonks_europa | penaltis_favor | UEL | 2008 | 2025 | 18 | 8 | — |
| sportmonks_europa | tiros | UCL | — | — | 0 | 26 | — |
| sportmonks_europa | tiros | UECL | — | — | 0 | 5 | — |
| sportmonks_europa | tiros | UEL | — | — | 0 | 26 | — |
| sportmonks_europa | tiros_puerta | UCL | — | — | 0 | 26 | — |
| sportmonks_europa | tiros_puerta | UECL | — | — | 0 | 5 | — |
| sportmonks_europa | tiros_puerta | UEL | — | — | 0 | 26 | — |
| transfermarkt_datasets | amarillas | DE1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | amarillas | EN1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | amarillas | ES1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | amarillas | FR1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | amarillas | IT1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | arbitro | DE1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | arbitro | EN1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | arbitro | ES1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | arbitro | FR1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | arbitro | IT1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | expulsiones | DE1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | expulsiones | EN1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | expulsiones | ES1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | expulsiones | FR1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | expulsiones | IT1 | 2012 | 2025 | 14 | 0 | — |
| transfermarkt_datasets | faltas | DE1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | faltas | EN1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | faltas | ES1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | faltas | FR1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | faltas | IT1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_fallados | DE1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_fallados | EN1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_fallados | ES1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_fallados | FR1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_fallados | IT1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_favor | DE1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_favor | EN1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_favor | ES1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_favor | FR1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | penaltis_favor | IT1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros | DE1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros | EN1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros | ES1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros | FR1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros | IT1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros_puerta | DE1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros_puerta | EN1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros_puerta | ES1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros_puerta | FR1 | — | — | 0 | 14 | — |
| transfermarkt_datasets | tiros_puerta | IT1 | — | — | 0 | 14 | — |

### Fuente principal de cada medida

| Medida | Fuente | Origen | Ligas y temporadas aptas | Ligas | Principal |
|---|---|---|---|---|---|
| amarillas | football_data | propio | 114 | 5 | sí |
| amarillas | sportmonks | licenciado | 104 | 5 | no |
| amarillas | transfermarkt_datasets | volcado de terceros | 70 | 5 | no |
| amarillas | sportmonks_europa | licenciado | 44 | 3 | no |
| amarillas | kaggle_esd | volcado de terceros | 35 | 5 | no |
| amarillas | sportmonks_estadisticas | licenciado | 0 | 0 | no |
| arbitro | sportmonks | licenciado | 87 | 5 | sí |
| arbitro | transfermarkt_datasets | volcado de terceros | 70 | 5 | no |
| arbitro | football_data | propio | 30 | 3 | no |
| arbitro | api_football | licenciado | 15 | 5 | no |
| arbitro | sportmonks_estadisticas | licenciado | 0 | 0 | no |
| arbitro | sportmonks_europa | licenciado | 0 | 0 | no |
| arbitro | kaggle_esd | volcado de terceros | 0 | 0 | no |
| arbitro_var | sportmonks | licenciado | 0 | 0 | no |
| expulsiones | football_data | propio | 114 | 5 | sí |
| expulsiones | sportmonks | licenciado | 104 | 5 | no |
| expulsiones | transfermarkt_datasets | volcado de terceros | 70 | 5 | no |
| expulsiones | sportmonks_estadisticas | licenciado | 53 | 5 | no |
| expulsiones | sportmonks_europa | licenciado | 44 | 3 | no |
| expulsiones | kaggle_esd | volcado de terceros | 35 | 5 | no |
| expulsiones | kaggle_football_events | volcado de terceros | 17 | 5 | no |
| faltas | football_data | propio | 111 | 5 | sí |
| faltas | sportmonks_estadisticas | licenciado | 53 | 5 | no |
| faltas | sportmonks_europa | licenciado | 26 | 3 | no |
| faltas | sportmonks | licenciado | 0 | 0 | no |
| faltas | kaggle_esd | volcado de terceros | 0 | 0 | no |
| faltas | transfermarkt_datasets | volcado de terceros | 0 | 0 | no |
| penaltis_fallados | sportmonks | licenciado | 99 | 5 | sí |
| penaltis_fallados | kaggle_esd | volcado de terceros | 33 | 5 | no |
| penaltis_fallados | kaggle_football_events | volcado de terceros | 17 | 5 | no |
| penaltis_fallados | transfermarkt_datasets | volcado de terceros | 0 | 0 | no |
| penaltis_favor | sportmonks | licenciado | 105 | 5 | sí |
| penaltis_favor | sportmonks_estadisticas | licenciado | 50 | 5 | no |
| penaltis_favor | sportmonks_europa | licenciado | 44 | 3 | no |
| penaltis_favor | kaggle_esd | volcado de terceros | 35 | 5 | no |
| penaltis_favor | kaggle_football_events | volcado de terceros | 17 | 5 | no |
| penaltis_favor | football_data | propio | 0 | 0 | no |
| penaltis_favor | transfermarkt_datasets | volcado de terceros | 0 | 0 | no |
| tiros | football_data | propio | 113 | 5 | sí |
| tiros | sportmonks | licenciado | 0 | 0 | no |
| tiros | sportmonks_estadisticas | licenciado | 0 | 0 | no |
| tiros | sportmonks_europa | licenciado | 0 | 0 | no |
| tiros | kaggle_esd | volcado de terceros | 0 | 0 | no |
| tiros | transfermarkt_datasets | volcado de terceros | 0 | 0 | no |
| tiros_puerta | football_data | propio | 110 | 5 | sí |
| tiros_puerta | sportmonks | licenciado | 0 | 0 | no |
| tiros_puerta | sportmonks_estadisticas | licenciado | 0 | 0 | no |
| tiros_puerta | sportmonks_europa | licenciado | 0 | 0 | no |
| tiros_puerta | kaggle_esd | volcado de terceros | 0 | 0 | no |
| tiros_puerta | transfermarkt_datasets | volcado de terceros | 0 | 0 | no |

### Conversión de penaltis por liga y bloque de cinco temporadas

| Fuente | Liga | Bloque | Temporadas | Goles de penalti | Fallados | Marcados | Entre 65 % y 90 % |
|---|---|---|---|---|---|---|---|
| api_football | ES1 | 2020 | 1 | 18 | 9 | 66,7 % | sí |
| kaggle_esd | DE1 | 2005 | 2 | 101 | 19 | 84,2 % | sí |
| kaggle_esd | DE1 | 2010 | 5 | 304 | 81 | 79,0 % | sí |
| kaggle_esd | DE1 | 2015 | 1 | 68 | 18 | 79,1 % | sí |
| kaggle_esd | EN1 | 2005 | 2 | 153 | 42 | 78,5 % | sí |
| kaggle_esd | EN1 | 2010 | 5 | 357 | 104 | 77,4 % | sí |
| kaggle_esd | EN1 | 2015 | 1 | 74 | 17 | 81,3 % | sí |
| kaggle_esd | ES1 | 2005 | 2 | 145 | 39 | 78,8 % | sí |
| kaggle_esd | ES1 | 2010 | 5 | 424 | 91 | 82,3 % | sí |
| kaggle_esd | ES1 | 2015 | 1 | 69 | 28 | 71,1 % | sí |
| kaggle_esd | FR1 | 2010 | 5 | 335 | 46 | 87,9 % | sí |
| kaggle_esd | FR1 | 2015 | 1 | 66 | 27 | 71,0 % | sí |
| kaggle_esd | IT1 | 2005 | 2 | 188 | 29 | 86,6 % | sí |
| kaggle_esd | IT1 | 2010 | 5 | 459 | 136 | 77,1 % | sí |
| kaggle_esd | IT1 | 2015 | 1 | 93 | 28 | 76,9 % | sí |
| kaggle_football_events | DE1 | 2010 | 4 | 231 | 60 | 79,4 % | sí |
| kaggle_football_events | DE1 | 2015 | 2 | 94 | 33 | 74,0 % | sí |
| kaggle_football_events | EN1 | 2010 | 2 | 126 | 30 | 80,8 % | sí |
| kaggle_football_events | EN1 | 2015 | 2 | 133 | 30 | 81,6 % | sí |
| kaggle_football_events | ES1 | 2010 | 4 | 325 | 94 | 77,6 % | sí |
| kaggle_football_events | ES1 | 2015 | 2 | 109 | 45 | 70,8 % | sí |
| kaggle_football_events | FR1 | 2010 | 4 | 325 | 98 | 76,8 % | sí |
| kaggle_football_events | FR1 | 2015 | 2 | 119 | 43 | 73,5 % | sí |
| kaggle_football_events | IT1 | 2010 | 4 | 382 | 125 | 75,3 % | sí |
| kaggle_football_events | IT1 | 2015 | 2 | 145 | 49 | 74,7 % | sí |
| sportmonks | DE1 | 2005 | 5 | 228 | 64 | 78,1 % | sí |
| sportmonks | DE1 | 2010 | 5 | 296 | 92 | 76,3 % | sí |
| sportmonks | DE1 | 2015 | 5 | 335 | 101 | 76,8 % | sí |
| sportmonks | DE1 | 2020 | 5 | 360 | 114 | 75,9 % | sí |
| sportmonks | DE1 | 2025 | 1 | 86 | 23 | 78,9 % | sí |
| sportmonks | EN1 | 2000 | 3 | 136 | 0 | 100,0 % | no |
| sportmonks | EN1 | 2005 | 5 | 297 | 60 | 83,2 % | sí |
| sportmonks | EN1 | 2010 | 5 | 357 | 103 | 77,6 % | sí |
| sportmonks | EN1 | 2015 | 5 | 367 | 106 | 77,6 % | sí |
| sportmonks | EN1 | 2020 | 5 | 405 | 94 | 81,2 % | sí |
| sportmonks | EN1 | 2025 | 1 | 77 | 15 | 83,7 % | sí |
| sportmonks | ES1 | 2005 | 5 | 401 | 66 | 85,9 % | sí |
| sportmonks | ES1 | 2010 | 5 | 430 | 120 | 78,2 % | sí |
| sportmonks | ES1 | 2015 | 5 | 468 | 142 | 76,7 % | sí |
| sportmonks | ES1 | 2020 | 5 | 445 | 161 | 73,4 % | sí |
| sportmonks | ES1 | 2025 | 1 | 104 | 30 | 77,6 % | sí |
| sportmonks | FR1 | 2005 | 4 | 242 | 31 | 88,6 % | sí |
| sportmonks | FR1 | 2010 | 5 | 388 | 103 | 79,0 % | sí |
| sportmonks | FR1 | 2015 | 5 | 430 | 145 | 74,8 % | sí |
| sportmonks | FR1 | 2020 | 5 | 504 | 121 | 80,6 % | sí |
| sportmonks | FR1 | 2025 | 1 | 78 | 33 | 70,3 % | sí |
| sportmonks | IT1 | 2005 | 5 | 482 | 82 | 85,5 % | sí |
| sportmonks | IT1 | 2010 | 5 | 468 | 150 | 75,7 % | sí |
| sportmonks | IT1 | 2015 | 5 | 529 | 165 | 76,2 % | sí |
| sportmonks | IT1 | 2020 | 5 | 482 | 138 | 77,7 % | sí |
| sportmonks | IT1 | 2025 | 1 | 81 | 25 | 76,4 % | sí |
| transfermarkt_datasets | DE1 | 2010 | 3 | 185 | 0 | 100,0 % | no |
| transfermarkt_datasets | DE1 | 2015 | 5 | 340 | 0 | 100,0 % | no |
| transfermarkt_datasets | DE1 | 2020 | 5 | 377 | 0 | 100,0 % | no |
| transfermarkt_datasets | DE1 | 2025 | 1 | 86 | 0 | 100,0 % | no |
| transfermarkt_datasets | EN1 | 2010 | 3 | 204 | 0 | 100,0 % | no |
| transfermarkt_datasets | EN1 | 2015 | 5 | 367 | 0 | 100,0 % | no |
| transfermarkt_datasets | EN1 | 2020 | 5 | 425 | 0 | 100,0 % | no |
| transfermarkt_datasets | EN1 | 2025 | 1 | 77 | 0 | 100,0 % | no |
| transfermarkt_datasets | ES1 | 2010 | 3 | 258 | 0 | 100,0 % | no |
| transfermarkt_datasets | ES1 | 2015 | 5 | 468 | 0 | 100,0 % | no |
| transfermarkt_datasets | ES1 | 2020 | 5 | 473 | 0 | 100,0 % | no |
| transfermarkt_datasets | ES1 | 2025 | 1 | 104 | 0 | 100,0 % | no |
| transfermarkt_datasets | FR1 | 2010 | 3 | 233 | 0 | 100,0 % | no |
| transfermarkt_datasets | FR1 | 2015 | 5 | 424 | 0 | 100,0 % | no |
| transfermarkt_datasets | FR1 | 2020 | 5 | 533 | 0 | 100,0 % | no |
| transfermarkt_datasets | FR1 | 2025 | 1 | 78 | 0 | 100,0 % | no |
| transfermarkt_datasets | IT1 | 2010 | 3 | 281 | 0 | 100,0 % | no |
| transfermarkt_datasets | IT1 | 2015 | 5 | 529 | 0 | 100,0 % | no |
| transfermarkt_datasets | IT1 | 2020 | 5 | 504 | 0 | 100,0 % | no |
| transfermarkt_datasets | IT1 | 2025 | 1 | 81 | 0 | 100,0 % | no |

### Partidos de Sportmonks con un estado distinto de "acabado"

| Liga | Temporada | Estado | Partidos | Con eventos | Con marcador |
|---|---|---|---|---|---|
| ES1 | 2016 | 7, acabado tras prórroga | 13 | 13 | 13 |
| DE1 | 2024 | 17, adjudicado | 1 | 1 | 1 |
| FR1 | 2019 | 10, aplazado | 21 | 0 | 0 |
| FR1 | 2019 | 12, cancelado | 80 | 0 | 0 |
| FR1 | 2025 | 17, adjudicado | 1 | 0 | 1 |

### Competiciones europeas: tramo apto en Sportmonks

| Fuente | Medida | Liga | Primera apta | Última apta | Aptas | No aptas | Huecos |
|---|---|---|---|---|---|---|---|
| sportmonks | expulsiones | UCL | 2005 | 2025 | 21 | 5 | — |
| sportmonks | expulsiones | UECL | 2021 | 2025 | 5 | 0 | — |
| sportmonks | expulsiones | UEL | 2008 | 2025 | 18 | 8 | — |
| sportmonks | penaltis_fallados | UCL | 2005 | 2025 | 21 | 5 | — |
| sportmonks | penaltis_fallados | UECL | 2021 | 2025 | 5 | 0 | — |
| sportmonks | penaltis_fallados | UEL | 2008 | 2025 | 18 | 8 | — |
| sportmonks | penaltis_favor | UCL | 2005 | 2025 | 21 | 5 | — |
| sportmonks | penaltis_favor | UECL | 2021 | 2025 | 5 | 0 | — |
| sportmonks | penaltis_favor | UEL | 2008 | 2025 | 18 | 8 | — |

### Competiciones europeas: conversión de penaltis por bloque de cinco temporadas

| Fuente | Liga | Bloque | Temporadas | Goles de penalti | Fallados | Marcados | Entre 65 % y 90 % |
|---|---|---|---|---|---|---|---|
| sportmonks | UCL | 2005 | 5 | 76 | 27 | 73,8 % | sí |
| sportmonks | UCL | 2010 | 5 | 132 | 47 | 73,7 % | sí |
| sportmonks | UCL | 2015 | 5 | 157 | 64 | 71,0 % | sí |
| sportmonks | UCL | 2020 | 5 | 177 | 60 | 74,7 % | sí |
| sportmonks | UCL | 2025 | 1 | 59 | 20 | 74,7 % | sí |
| sportmonks | UECL | 2020 | 4 | 110 | 37 | 74,8 % | sí |
| sportmonks | UECL | 2025 | 1 | 24 | 12 | 66,7 % | sí |
| sportmonks | UEL | 2005 | 4 | 93 | 10 | 90,3 % | no |
| sportmonks | UEL | 2010 | 5 | 196 | 59 | 76,9 % | sí |
| sportmonks | UEL | 2015 | 5 | 199 | 54 | 78,7 % | sí |
| sportmonks | UEL | 2020 | 5 | 215 | 56 | 79,3 % | sí |
| sportmonks | UEL | 2025 | 1 | 41 | 19 | 68,3 % | sí |

Desde el 9 de diciembre las medidas de Sportmonks en las cinco ligas se cuentan partido a partido, en el esquema común: solo la fase regular, sin el desempate por el descenso de la Serie A 2022/23. Sus equipos se casaron con las claves existentes por los resultados de los partidos, sin mirar el parecido de los nombres; los 210 nombres salieron por encima del 90 % de los votos.

También el volcado de Transfermarkt se cuenta ya partido a partido: 25.241 partidos de 2012/13 a 2025/26, con sus 176 clubes casados por los resultados, todos por encima del 90 % de los votos. Como no anota los penaltis fallados, deja de figurar como fuente de `penaltis_favor`; sus goles de penalti quedan como medida de cotejo, fuera de esta matriz.

Además, `sportmonks_enlace.csv` muestra que en las 110 ligas y temporadas de Sportmonks todo partido jugado trae local, visitante y marcador final, que todo evento se atribuye a uno de los dos equipos y que todo árbitro de campo viene con nombre.

## Veredicto

### Fuente principal de cada medida

| Medida del protocolo | Fuente principal | Segunda fuente para el cotejo |
|---|---|---|
| Saldo de penaltis | Sportmonks | Kaggle (2008/09 a 2015/16) y, solo para los marcados, el volcado |
| Saldo de expulsiones | football-data.co.uk | Sportmonks, el volcado y Kaggle |
| Amarillas, faltas y tiros | football-data.co.uk | Ninguna para faltas y tiros; Sportmonks para amarillas |
| Árbitro de campo | Combinada por liga (ver abajo) | La otra fuente, donde coinciden |
| Árbitro de VAR | Ninguna | — |
| xG | Ninguna | — |

- **Penaltis.** Sportmonks es la única fuente que anota los fallados en casi todo el periodo, y su conversión es plausible en todos los bloques desde 2005. El volcado no anota ninguno.
- **Expulsiones.** Por la regla sale football-data.co.uk, que es apta en más ligas y temporadas. Da el total de rojas por equipo sin distinguir la roja directa de la doble amarilla ni al expulsado del banquillo; Sportmonks sí distingue las dos cosas, y el cotejo dirá si los totales coinciden.
- **Árbitro de campo.** Ninguna fuente cubre las cinco ligas en todo el periodo, así que se combina por liga, tomando en cada una la fuente apta en más temporadas: football-data.co.uk en la Premier, Sportmonks en la Bundesliga, la Serie A y la Ligue 1, y el volcado en La Liga, completado con las temporadas sueltas de Sportmonks. Es una propuesta: la decide Luis en la puerta.

### Tramos de las hipótesis sin datos

- **Hipótesis A (2001/02 a 2017/18).** En La Liga no hay penaltis con los fallados antes de 2006/07 ni expulsiones antes de 2005/06, en ninguna fuente autorizada. Faltan las cinco primeras temporadas de penaltis y las cuatro primeras de expulsiones.
- **Hipótesis B (2018/19 a 2025/26).** Completa en La Liga. Entre los comparables, la Premier 2020/21 solo trae eventos en 372 de sus 380 partidos en Sportmonks. Los otros ocho se completaron a mano con la regla añadida el 9 de diciembre, y con ellos la temporada entra en el saldo de penaltis. Todo contraste que la use se repetirá sin ella.
- **Hipótesis C.** El árbitro de campo de La Liga está completo desde 2012/13: basta para clasificar cada partido desde 2018/19 y para saber quién arbitraba ya antes del 1 de julio de 2018, con seis temporadas previas. Un árbitro que hubiera debutado antes de 2012 y no hubiera vuelto a pitar hasta después de 2018 se clasificaría mal; es improbable y se comprobará al construir la tabla de árbitros.
- **Comparables.** En el saldo de penaltis, la Ligue 1 no entra hasta 2008/09 y la Premier, la Serie A y La Liga hasta 2006/07. En el de expulsiones, las cinco ligas están desde 2005/06, y la Premier y la Bundesliga desde 2000/01, esta última sin 2002/03.
- **Árbitro de VAR.** Sin fuente: Sportmonks prevé el dato y no lo trae en ningún partido. La repetición exploratoria de la hipótesis C con el árbitro de VAR no puede hacerse.
- **xG.** Sin fuente: la especificación de robustez que lo añade al modelo no puede hacerse.

### Competiciones europeas

Son las del control de la sección 14 del protocolo v1.1. Se descargaron y midieron el 9 de diciembre de 2026, después de publicar esa versión. Cuentan los partidos desde la fase de grupos o de liga hasta la final. El ámbito se decide por el nombre de la fase, porque el tipo de fase que da Sportmonks marca como eliminatorias o como grupos rondas previas enteras (`sportmonks_fases.csv`); un nombre sin clasificar detiene el recuento.

- **Liga de Campeones:** apta de 2005/06 a 2025/26, con eventos en todos los partidos de las 21 temporadas.
- **Liga Europa:** apta de 2008/09 a 2025/26.
- **Liga Conferencia:** apta en sus cinco temporadas, de 2021/22 a 2025/26.
- La conversión de penaltis es plausible en todos los bloques aptos. El bloque 2005 de la Liga Europa sale en el 90,3 % porque incluye dos temporadas sin ningún fallado anotado, que no son aptas.
- El control europeo puede hacerse en los dos periodos: en el A, con la Liga de Campeones desde el principio y la Liga Europa desde 2008/09.
- Por comprobar al escribir el adaptador: que las tandas de penaltis no entran en el recuento, y por qué la proporción de marcados cambia tanto de una temporada a otra en la Liga de Campeones (55 marcados y 4 fallados en 2020/21; 33 y 20 en 2016/17).

### Estadísticas de equipo de Sportmonks

Además de los eventos, Sportmonks da por equipo y partido faltas, tiros, tiros a puerta, tarjetas y penaltis. Se descargaron el 9 de diciembre de 2026, solo esos tipos, para las cinco ligas y las tres competiciones europeas (`sportmonks_estadisticas.csv`).

- **Faltas aptas,** según `faltas_aptas.py`: el 98 % de los partidos trae el dato de los dos equipos y la media está entre 15 y 40 faltas por partido. La temporada se nombra por su año de inicio:

| Competición | Temporadas aptas | Con cobertura y total inverosímil |
|---|---|---|
| ES1 | 2014, 2016–2025 | ninguna |
| EN1 | 2016–2025 | ninguna |
| DE1 | 2014, 2016–2025 | ninguna |
| IT1 | 2014, 2016–2025 | ninguna |
| FR1 | 2016–2025 | ninguna |
| UCL | 2013–2014, 2016–2025 | 2015 |
| UEL | 2017–2025 | ninguna |
| UECL | 2021–2025 | ninguna |

- **La Liga de Campeones 2015/16 queda fuera.** Trae el campo en sus 125 partidos, pero suma 159 faltas: está casi vacío. El criterio de verosimilitud se añadió el 9 de diciembre de 2026 al verlo, sin mirar nada por equipo; el intervalo de 15 a 40 es de Claude y es revisable. Una versión anterior de este informe daba esa temporada por apta.
- **No cambian la fuente principal.** football-data.co.uk es apta en más ligas y temporadas y empieza antes. Sportmonks sirve de segunda fuente para cotejar desde 2016/17, y es la única con faltas en las competiciones europeas.
- **Cotejo de totales por liga y temporada** con `cotejo_faltas.py`, donde las dos fuentes son aptas. La razón es el total de Sportmonks entre el de football-data.co.uk:

| Medida | Liga | Temporadas comparadas | Dentro del 2 % | Razón mínima | Razón máxima |
|---|---|---|---|---|---|
| Faltas | DE1 | 11 | 8 | 0,988 | 1,062 |
| Faltas | EN1 | 10 | 10 | 0,985 | 1,008 |
| Faltas | ES1 | 11 | 10 | 0,985 | 1,026 |
| Faltas | FR1 | 10 | 10 | 0,981 | 1,015 |
| Faltas | IT1 | 11 | 8 | 0,971 | 1,024 |
| Tiros | DE1 | 11 | 10 | 1,000 | 1,022 |
| Tiros | EN1 | 11 | 11 | 1,000 | 1,005 |
| Tiros | ES1 | 11 | 11 | 0,999 | 1,005 |
| Tiros | FR1 | 10 | 10 | 0,998 | 1,010 |
| Tiros | IT1 | 10 | 7 | 0,999 | 1,362 |

- **Dos discrepancias que tiene que resolver el cotejo partido a partido:**
  - Los tiros de la Serie A de 2018/19 a 2020/21: Sportmonks da entre un 14 % y un 36 % más que football-data.co.uk.
  - Los penaltis de La Liga 2024/25: la estadística de Sportmonks suma 130, sus eventos traen 78 marcados y 26 fallados, y el volcado de Transfermarkt, 106 marcados. Todo apunta a que a los eventos de esa temporada les faltan penaltis. En 2025/26 la estadística y los eventos coinciden.

### Enmienda de datos

Hace falta, por la hipótesis A. El protocolo la prevé en su sección 4: el alcance se recorta a lo disponible, se anota en `DESVIACIONES.md` antes del desvelado y no puede cambiar medidas, modelo ni contrastes. Luis decidió el 9 de diciembre de 2026 recortar el periodo A en lugar de esperar a los permisos, antes de ver ningún resultado. El recorte quedó recogido ese mismo día en la versión 1.1 del protocolo, anotada como Desviación 1.

### Lo que depende de un permiso o de pagar

- Sportmonks es de pago y ya está contratado. Según confirmó Luis el 9 de diciembre de 2026, sus condiciones permiten publicar agregados; el bruto no se redistribuye.
- Las temporadas 2001/02 a 2005/06 de La Liga solo podrían salir de worldfootball.net, Transfermarkt o BDFutbol, con permiso. Las solicitudes están redactadas y sin enviar. Con el recorte ya no bloquean nada.

### Discrepancias vistas, a resolver en el cotejo partido a partido

- Los goles de penalti de La Liga no coinciden siempre entre fuentes. Entre Sportmonks y el volcado la diferencia es de un gol como mucho por temporada, salvo en 2024/25: 78 frente a 106 (`sportmonks_temporadas.csv` y `volcado_temporadas.csv`). Las cifras del volcado se recalcularon el 10 de diciembre sin los goles tras el rechace de un penalti, que antes contaban como goles de penalti.
- Las rojas directas de La Liga varían mucho de una temporada a otra en Sportmonks: de 21 en 2017/18 a 95 en 2022/23. El volcado da cifras parecidas esos dos años (27 y 89). Puede ser un cambio real o un cambio en cómo se reparte entre roja directa y doble amarilla; la medida del protocolo suma las dos, y el cotejo se hará con ese total.
- El European Soccer Database no anota fallados en La Liga 2012/13 ni en la Ligue 1 antes de 2013/14.
- Qué cuenta football-data.co.uk como roja cuando hay doble amarilla.

## Lo que decide Luis en la puerta

1. Las fuentes principales de la tabla, en particular la combinación por liga para el árbitro.
2. La Premier 2020/21: decidido y hecho el 9 de diciembre. Los ocho partidos sin eventos están completados a mano en `datos/correcciones.csv`.
3. El recorte del periodo A, ya decidido, cuando lea el texto de la enmienda.
