# Catálogo de fuentes de datos

Es el catálogo que cita la sección 4 del protocolo. El veredicto de cada fuente, que decide si el código puede descargar de ella, está en `datos/fuentes.csv`: mientras una fuente figure como `pendiente` o `no permitido`, `arbitraje.descarga` se niega a pedirle nada.

## Comprobaciones del 7 de diciembre de 2026

Hechas antes de sellar el protocolo, para saber qué existía. "Comprobado" significa que se pidió la página o el fichero y se miró su contenido. No se guardó ningún dato de partidos.

| Fuente | Qué da | Cobertura comprobada | Acceso | Pendiente |
|---|---|---|---|---|
| football-data.co.uk | Por partido: resultado, tiros, tiros a puerta, faltas, córners, amarillas, rojas | La Liga desde 2005/06; Premier desde 2000/01, con árbitro; Bundesliga 2000/01, 2001/02 y desde 2003/04; Serie A desde 2005/06; Ligue 1 sin estadísticas al menos hasta 2006/07. Resultados desde 1993/94. No trae penaltis | CSV directo, responde | Precisar el inicio de Ligue 1; comprobar si el árbitro de Serie A viene relleno |
| Transfermarkt | Penaltis uno a uno por temporada; lista de árbitros por temporada | Selector de temporadas hasta 1928. Árbitros de La Liga: 24 en 2001/02, 25 en 2005/06 | Responde, pero mostró verificación humana a la tercera petición seguida. No se sortea | Completitud de penaltis antiguos; árbitro por partido; vía de acceso legítima |
| Volcado abierto de Transfermarkt (`dcaribou/transfermarkt-datasets`) | Partidos y eventos: goles, tarjetas, cambios | No comprobada | GitHub y Kaggle | Licencia; temporadas cubiertas; si incluye árbitro y penaltis señalados |
| Understat | Tiros con xG | La página de La Liga 2014 responde | Responde | Cobertura real por liga al descargar |
| ClubElo | Elo histórico de clubes | No responde (tiempo de espera agotado) | No | Decidido: Elo propio a partir de resultados |
| BDFutbol | Fichas de partido de La Liga, con árbitro | No comprobada | Bloqueado por Cloudflare desde la nube | Probar desde el Mac, sin sortear barreras |
| FBref | Solo estadísticas básicas | Sin datos avanzados desde enero de 2026 | | Descartada para toques en área |
| Árbitro de VAR por partido | | Sin fuente localizada | | Buscar: designaciones de la RFEF, prensa |

## Consecuencias para el diseño

- **La Liga 2001–2005:** solo penaltis, expulsiones y resultados.
- **Toques en área:** se sustituyen por tiros y, desde 2014/15, xG.
- **Riesgo principal:** árbitro y penaltis por partido antes de la década de 2010. Es la primera tarea de la fase 2 y puede recortar el alcance.

## Condiciones de uso

Leídas el 8 de diciembre de 2026 con el lector web de Claude, sin descargar ningún dato de partidos. Donde el lector no pudo abrir una página se dice, y esa fuente no se da por permitida. La regla, fijada en el plan 2 antes de leer nada: si las condiciones callan sobre el uso automatizado o lo prohíben, el veredicto es `no permitido` y la vía es pedir permiso.

| Fuente | Qué decide | Veredicto |
|---|---|---|
| football-data.co.uk | Su [robots.txt](https://www.football-data.co.uk/robots.txt) deja pasar a cualquier agente genérico y excluye por nombre a una docena de rastreadores de IA, entre ellos los de Anthropic. Su [aviso legal](https://www.football-data.co.uk/disclaimer.php) solo habla de apuestas | Permitido con condiciones |
| Volcado `dcaribou/transfermarkt-datasets` | El [repositorio](https://github.com/dcaribou/transfermarkt-datasets) declara licencia CC0-1.0 y no menciona permiso de Transfermarkt. La página no dice desde qué temporada cubre ni nombra una columna de árbitro | Permitido con condiciones: Luis aceptó los volcados de terceros el 8 de diciembre de 2026 |
| worldfootball.net | Su robots.txt rechazó al lector de Claude. No se localizaron condiciones de uso. Declara detalle de partido completo de España desde 1928, Inglaterra desde 1888/89, Alemania desde 1963 e Italia desde 1929, y de Francia desde 1961/62 | No permitido; pedir permiso |
| BDFutbol | Su [llms.txt](https://www.bdfutbol.com/llms.txt) dice que el acceso automatizado de agentes de IA no está permitido por defecto ni lo está construir conjuntos de datos, y señala como vía autorizada su API de pago, plan Gold | No permitido por la web. La API Gold cuesta 250 euros al mes (dato de Luis, 8 de diciembre): descartada por precio |
| API-Football | Sus [condiciones](https://www.api-football.com/terms) prohíben revender los datos. El plan gratuito da solo las temporadas de hace cuatro a dos años; el histórico es de pago | Permitido con condiciones |
| Sportmonks | [Condiciones](https://www.sportmonks.com/terms-of-service/) de suscripción. El histórico de más de tres temporadas es un complemento de pago y el plan mayor anuncia hasta 14 años | Permitido con condiciones; no alcanza 2000/01 |
| FBref | Su [política de datos](https://www.sports-reference.com/data_use.html) considera el rastreo contrario a sus condiciones y prohíbe usar su contenido para instruir modelos de IA; el [límite](https://www.sports-reference.com/bot-traffic.html) es de diez peticiones por minuto | No permitido |
| Understat | Sin condiciones localizadas; su robots.txt devolvía un aviso de mantenimiento | No permitido; pedir permiso |
| Conjuntos de Kaggle | European Soccer Database: 2008 a 2016, licencia ODbL. Volcado de terceros con cuenta obligatoria | Permitido con condiciones: Luis aceptó los volcados de terceros el 8 de diciembre de 2026 |
| Webs oficiales | El aviso legal de la Bundesliga reserva la reproducción en bases de datos y las condiciones de la DFB prohíben el rastreo. Las de LaLiga quedan por leer enteras | No permitido para extraer; sí para consultar un acta a mano |
| Transfermarkt | Verificación humana el 7 de diciembre. El lector de Claude no accede al sitio y sus condiciones están sin leer | No permitido; pedir permiso |

### Conjuntos de Kaggle

Los descargó Luis con su cuenta el 8 de diciembre de 2026, después de aceptar los volcados de terceros. Están anotados en el manifiesto con la fuente `kaggle_eventos`.

| Conjunto | Licencia en su ficha | Qué trae | Qué se hizo |
|---|---|---|---|
| [European Soccer Database](https://www.kaggle.com/hugomathien/soccer) | Open Data | 2008/09 a 2015/16. Penaltis marcados, fallados y repetidos; tarjetas por tipo. Sin árbitro | Se usa |
| [Football Events](https://www.kaggle.com/secareanualin/football-events) | No declara ninguna | 2011/12 a 2015/16 completos y media temporada 2016/17. Penalti señalado como evento propio. Sin árbitro | Se usa |
| football-data-top-5-european-leagues | Sin comprobar | football-data.co.uk reempaquetado: mismas columnas, sin penaltis | Descartado por redundante y borrado del disco el 8 de diciembre |
| [player-scores](https://www.kaggle.com/datasets/davidcariboo/player-scores) | Sin comprobar | Copia del volcado `dcaribou/transfermarkt-datasets`. Sus tablas de competiciones, partidos y eventos son idénticas byte a byte a las descargadas del origen | Descartado por redundante y borrado del disco el 8 de diciembre |

Las filas del manifiesto de los dos conjuntos borrados se conservan: el manifiesto solo crece. Sus ficheros ya no están y ningún código los lee.

Football Events no declara licencia en su ficha. Luis decidió el 8 de diciembre de 2026 tratarlo como datos de uso libre, igual que los demás volcados de terceros. Que una ficha no declare licencia no equivale a que su autor conceda permiso; queda dicho aquí para que quien lea sepa en qué se apoya ese uso. Su bruto no se redistribuye, como el de ninguna fuente.

### Equivalencias de equipos decididas a mano

`datos/equivalencias/equipos.csv` sale de los nombres de football-data.co.uk. Tres casos no eran evidentes y se resolvieron mirando solo en qué temporadas aparece cada nombre:

| Nombre en la fuente | Temporadas | Clave | Motivo |
|---|---|---|---|
| Villareal | 1998/99 | `ES-villarreal` | Errata de "Villarreal", que aparece desde 2000/01 |
| Dusseldorf | 1995/96 y 1996/97 | `DE-fortuna-dusseldorf` | Mismo club que "Fortuna Dusseldorf" (2012/13, 2018/19, 2019/20) |
| Leipzig | 1993/94 | `DE-vfb-leipzig` | Club distinto de "RB Leipzig", que aparece desde 2016/17 |

### Equivalencias de árbitros

`datos/equivalencias/arbitros.csv` dice a qué clave corresponde cada nombre de árbitro de cada fuente. La construye `python -m arbitraje.arbitros escribir`.

- **Los nombres de dos fuentes se casan por los partidos que dirigieron,** nunca por su parecido. Las fuentes se recorren en este orden: volcado de Transfermarkt, Sportmonks y football-data.co.uk. La primera da una clave a cada nombre suyo; las siguientes se casan con esas claves.
- **Un nombre toma una clave** si esa clave reúne el 90 % de los partidos que comparte con las fuentes anteriores, con 10 o más. Con menos de 10 también, si el voto es unánime en los dos sentidos: todos sus partidos van a esa clave y, en los partidos de esa clave, la fuente no usa otro nombre sin casar. Lo decidió Luis el 9 de diciembre de 2026.
- **Un nombre sin ningún partido en común** recibe clave propia.
- **En la Premier League el árbitro entra desde 2009/10** (Desviación 3 del protocolo). Antes solo lo da football-data.co.uk, que escribe a un mismo árbitro de varias formas.
- football-data.co.uk no entra en la tabla de La Liga, la Bundesliga ni la Ligue 1: no comparte con las otras fuentes ningún partido con árbitro.

**Decididos a mano.** Veinte nombres no cumplían esas reglas. Luis los decidió el 9 de diciembre de 2026, viendo solo con qué árbitro de la otra fuente coincidía cada nombre y en cuántos partidos. Están en `datos/equivalencias/arbitros_a_mano.csv`, con su motivo:

- **Un mismo árbitro con dos nombres en el volcado.** La otra fuente usa un solo nombre en los partidos de los dos. Se unen en una clave "Nacho Iglesias Villanueva" e "Iglesias Villanueva" (La Liga), "Samuel Allison" y "Sam Allison" (Premier League), y "Andrea Colombo" y "Andrea Airaghi Colombo" (Serie A). Con eso, los nombres de Sportmonks y de football-data.co.uk que se repartían entre los dos se casan solos, salvo "Samuel Allison" y "S Allison", que tienen cuatro partidos y se asignan a mano a esa misma clave.
- **Las fuentes discrepan en pocos partidos.** El nombre se asigna al árbitro con el que coincide en la mayoría: "Fernando Teixeira Vitienes" de Sportmonks, "A. Giannoccaro" y "M. Mazzoleni" de football-data.co.uk, "Lorenzo Maggioni" de Sportmonks, y "Farai Hallam" y "F Hallam".
- **Nombres de football-data.co.uk con uno a tres partidos,** todos del mismo árbitro: "K Kavanagh", "Mn Atkinson", "O Oliver", "St Bennett", "l Mason", "S Scott", "O Langford" y "A. Damato". Lo mismo "Robert Schroder", de Sportmonks.
- **Clave propia:** "Robert Schörgenhofer", de Sportmonks, con un solo partido que el volcado da a otro árbitro.

Limitaciones que hay que decir al publicar:

- Fernando y José Antonio Teixeira Vitienes son dos árbitros. Sportmonks da a Fernando algunos partidos que el volcado da a José Antonio. Donde solo hay Sportmonks, antes de 2012/13, puede haber más partidos cambiados entre los dos.
- Si una fuente escribe a un mismo árbitro de dos formas y ninguna otra cubre esos partidos, sus partidos quedan repartidos entre dos claves sin que se note.
- Asignar "O Langford" al árbitro que dan las otras fuentes es fiarse de ellas en ese partido.

### Lo que esto cambia

- **Las comprobaciones del 7 de diciembre** se hicieron desde el entorno de Claude sin haber leído antes ningún robots.txt. No se guardó ningún dato. Desde hoy no se pide nada a football-data.co.uk ni a worldfootball.net con las herramientas de Claude.
- **football-data.co.uk** admite scripts genéricos, pero no a los agentes de Anthropic. La descarga se hace con el script del proyecto, en el Mac de Luis, con el agente declarado, y la lanza Luis.
- **Penaltis y árbitro por partido antes de 2010:** ninguna fuente gratuita queda permitida sin más. Las vías abiertas son la API de pago de BDFutbol para La Liga, un permiso de worldfootball.net o de Transfermarkt, y una API de pago general cuyo histórico hay que comprobar.
- **Solicitudes de permiso:** los borradores están en `docs/permisos/`. Las envía Luis, si quiere.

### Clubes de las competiciones europeas

En el control europeo, un club de las cinco ligas conserva su clave: se toma de su identificador de equipo en Sportmonks, que es el mismo en la liga y en Europa. Los demás clubes reciben como clave `sm-` y ese identificador, sin fila en `equipos.csv`. Limitación: un club que no aparece en los ficheros de liga de Sportmonks, que empiezan en 2005/06 (en la Premier League, en 2000/01), queda con clave `sm-` aunque tenga clave de liga por otra fuente.

### Clubes del European Soccer Database

Los 164 clubes de las cinco ligas en el European Soccer Database están en `equipos.csv` por su identificador en la base, con el prefijo `esd-`. Se casaron por los resultados de los partidos con football-data.co.uk y ninguno quedó por decidir a mano.

### Estadísticas por equipo de Sportmonks

Sportmonks da, además de los eventos de cada partido, estadísticas por equipo y partido. Son otro producto del mismo proveedor y se tratan como otra fuente, `sportmonks_estadisticas`, con la misma licencia y sin descargas nuevas: de ellas se toman los penaltis y las rojas. Solo dan recuentos en las ligas y temporadas que cumplen los criterios de las faltas. Su acuerdo con los eventos no es el de dos fuentes independientes.

## Lo medido en la fase 2

El informe está en `analisis/001-viabilidad-fuentes/README.md`, con la cobertura de cada fuente por medida, liga y temporada, la fuente principal que sale de la regla de elección y los tramos que quedan sin datos. En resumen, a 9 de diciembre de 2026:

- **Sportmonks,** que Luis contrató ese día (plan Starter con el complemento de datos históricos), da los eventos de las cinco ligas con su minuto, el equipo de cada evento, el marcador y el árbitro de campo. Anota los penaltis fallados desde 2006/07 en La Liga, la Premier y la Serie A, desde 2005/06 en la Bundesliga y desde 2008/09 en la Ligue 1. No trae el árbitro de VAR. Luis confirmó que sus condiciones permiten publicar agregados; el bruto no se redistribuye.
- **football-data.co.uk** da tarjetas, faltas y tiros desde 2000/01 en la Premier y la Bundesliga y desde 2005/06 en las otras tres ligas, y el árbitro solo en la Premier.
- **El volcado de Transfermarkt** da el árbitro de las cinco ligas desde 2012/13 y los goles de penalti, pero ningún penalti fallado.
- **Los dos conjuntos de Kaggle** sirven de segunda fuente entre 2008/09 y 2015/16.
- **API-Football,** en su plan gratuito, sirve de segunda fuente para 2022/23 a 2024/25. Falta confirmar que permite publicar agregados.
- **Competiciones europeas,** para el control de la sección 14 del protocolo v1.1: Sportmonks es apta en la Liga de Campeones desde 2005/06, en la Liga Europa desde 2008/09 y en la Liga Conferencia desde 2021/22, contando desde la fase de grupos.
- **Sin fuente autorizada:** penaltis y expulsiones de La Liga antes de 2005/06, el árbitro de VAR y el xG.

## Fuentes de recambio (protocolo v1.4)

Desde el 10 de diciembre de 2026 (Desviación 4), `consolidar` toma de otra fuente la medida en las ligas y temporadas en que la principal falla el cotejo frente a otro proveedor. La lista es cerrada y está en `consolidar.RECAMBIOS`:

| Medida | Liga y temporada | Fuente |
|---|---|---|
| Penaltis | Las cinco ligas, 2024/25 | Estadísticas por equipo de Sportmonks |
| Penaltis | Premier League 2008/09 y Bundesliga 2014/15 | European Soccer Database |
| Expulsiones | Premier League 2025/26 | Volcado de Transfermarkt |

- En lo consolidado y en la capa ciega, la columna `fuente` de cada recuento dice de dónde sale. Todo contraste que use una de esas ligas y temporadas se repite sin ella.
- El volcado no dice si un expulsado estaba en el banquillo; la medida cuenta solo a jugadores sobre el campo.
- Los códigos `npm` y `psm` del European Soccer Database, que se cuentan como penalti fallado, siguen sin confirmar en su documentación.
- Los penaltis de La Liga 2023/24 siguen saliendo de los eventos de Sportmonks. Para repetir su contraste con las estadísticas hay que llevar esos recuentos a la capa ciega: queda para la fase 3.
